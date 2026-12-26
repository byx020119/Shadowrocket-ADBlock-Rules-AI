"""Build the two bundles and per-service Lite subscriptions. No git writes."""

import argparse, ipaddress as ip, json, os, re, tempfile, tomllib
from pathlib import Path
from string import Template
from sources import check, digest, load

ROOT = Path(__file__).resolve().parent
OUT = ROOT
POLICY = ROOT / "policy"
NAMES = ("standard", "lite")
SERVICES = ("siri2", "siri3", "muse", "telegram", "claude")
PROFILES = NAMES + tuple("single/" + name for name in SERVICES)
CONFIGS = tuple(name + ".conf" for name in PROFILES)
FILES = CONFIGS + ("manifest.json",)
P0 = "9797a5a2c14bc41ea8295e5740b826cdf7e7a83c3140f529e29f6c44590314de"
FAMILIES = re.compile(
    r"(?:api|app|img|image|pic|video|vod|static|live|media|music|file|res|cache|assets)\.(?:com|net|org)"
)
HOST = re.compile(
    r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+"
)
SHARED = set(
    "apple.com icloud.com cloudflare.com fastly.net amazonaws.com aliyuncs.com aliapp.org zjcdn.com tencent.com bcebos.com akamaized.net googleapis.com azureedge.net github.io cloudfront.net".split()
)
CANARIES = "p3-tt.byteimg.com cdn.ynuf.aliapp.org v3-dy-o.zjcdn.com v5-dy-ov-experiment.zjcdn.com api.doupay.com lf3-static.bytednsdoc.com lf3-infras.bytetos.com v.douyinvod.com www.amemv.com wx.qq.com www.xiaohongshu.com www.bilibili.com www.jd.com www.taobao.com www.meituan.com www.alipay.com".split()


def hosts(h):
    pieces = h.split(".")
    return (".".join(pieces[i:]) for i in range(len(pieces)))


def under(h, parents):
    return any(x in parents for x in hosts(h))


def valid(h):
    return len(h) <= 253 and HOST.fullmatch(h) and not h.split(".")[-1].isdigit()


def rows(text):
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def service_rules(service="all"):
    path = OUT / "lists"
    data = (path / "all.list").read_bytes()
    check(digest(data) == P0, "P0 changed, explicit review required")
    parts = [rows((path / (n + ".list")).read_text()) for n in SERVICES]
    check(
        [len(p) for p in parts] == [21, 32, 33, 10, 60]
        and set(parts[0]) <= set(parts[1]),
        "service inheritance",
    )
    # Keep the V1 list files intact and preserve the V2 Siri inheritance order.
    parts[1] = list(dict.fromkeys(parts[0] + parts[1]))
    allrows = list(dict.fromkeys(r for p in parts for r in p))
    check(allrows == rows(data.decode()), "individual P0 list drift")
    selected = allrows if service == "all" else parts[SERVICES.index(service)]
    return [
        ",".join([k, h, "PROXY", *rest])
        for k, h, *rest in (r.split(",") for r in selected)
    ]


def parse_ads(raw):
    suffix = set()
    networks = set()
    malformed = set()
    seen_section = False
    for line in rows(raw):
        if line == "[Rule]" and not seen_section:
            seen_section = True
            continue
        kind, h, action = line.lower().split(",")
        check(seen_section and action == "reject", "unsupported Johnshall format")
        if kind == "domain-suffix":
            check(valid(h), "invalid ad suffix " + h)
            suffix.add(h)
        else:
            check(kind == "ip-cidr", "unexpected ad type")
            net = ip.ip_network(h, strict=False)
            check(
                net.version == 4 and net.is_global and net.prefixlen >= 22,
                "unsafe ad IP " + h,
            )
            (networks if str(net) == h else malformed).add(net)
    check(malformed <= networks, "ambiguous IP range")
    check(
        48000 <= len(suffix) <= 90000 and 60 <= len(networks) <= 300, "Johnshall size"
    )
    return suffix, set(ip.collapse_addresses(networks))


def parse_lite(raw):
    rules = rows(raw)
    total = re.search(r"(?im)^#total lines:\s*(\d+)", raw)
    check(total and len(rules) == int(total[1]), "incomplete AWAvenue")
    exact = set()
    for line in rules:
        k, h, *rest = line.split(",")
        check(
            k in ("DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD", "IP-CIDR", "IP-CIDR6"),
            "AWAvenue format",
        )
        if k == "DOMAIN":
            check(not rest and valid(h.lower()), "invalid ad host")
            exact.add(h.lower())
    check(450 <= len(exact) <= 1500, "AWAvenue size")
    return exact


def corroborated(exact, raw, *, include_index=False):
    # anti-AD is a veto, not a source of new hosts or wildcard scopes.
    total = re.search(r"(?m)^#TOTAL_LINES=(\d+)", raw)
    data = rows(raw)
    check(total and len(data) == int(total[1]), "incomplete anti-AD")
    allowed = set()
    for line in data:
        typ, h = line.split(",")
        check(typ == "DOMAIN-SUFFIX" and valid(h.lower()), "anti-AD format " + h)
        allowed.add(h.lower())
    check(80000 <= len(allowed) <= 170000, "anti-AD size")
    confirmed = {h for h in exact if under(h, allowed)}
    check(len(confirmed) >= 0.80 * len(exact), "unexpected ad source divergence")
    return (confirmed, allowed) if include_index else confirmed


def products(text):
    normal = set()
    deny = set()
    foreign = set()
    for line in text.splitlines():
        words = line.partition("#")[0].lower().split()
        if not words:
            continue
        item, *tags = words
        typ, sep, h = item.partition(":")
        if not sep:
            typ, h = "domain", item
        if typ not in ("domain", "full") or not valid(h):
            continue
        if "@!cn" in tags:
            foreign.add(("DOMAIN" if typ == "full" else "DOMAIN-SUFFIX", h))
        if set(tags) - {"@cn"}:
            deny.add(h)
        elif typ == "domain":
            normal.add(h)
    return normal - deny, foreign


def catalog(fly):
    """Follow v2fly include filters as data. Never execute upstream regexes."""
    from functools import lru_cache

    @lru_cache(None)
    def parse(name):
        check(name in fly and fly[name].strip(), "empty or missing file " + name)
        out = []
        for line in fly[name].splitlines():
            fields = line.partition("#")[0].lower().split()
            if not fields:
                continue
            token, *tags = fields
            kind, sep, h = token.partition(":")
            if not sep:
                kind, h = "domain", token
            if kind == "include" or (kind in ("domain", "full") and valid(h)):
                out.append((kind, h, frozenset(tags), name))
        return out

    stack = set()

    @lru_cache(None)
    def expand(name):
        check(name not in stack and len(stack) < 45, "bad include chain at " + name)
        stack.add(name)
        result = set()
        for row in parse(name):
            kind, h, tags, _ = row
            if kind != "include":
                result.add(row)
                continue
            for member in expand(h):
                attrs = member[2]
                if all(
                    ("@" + t[2:] not in attrs) if t.startswith("@-") else t in attrs
                    for t in tags
                ):
                    result.add(member)
        stack.remove(name)
        return frozenset(result)

    china = {
        (group, h)
        for kind, h, tags, group in expand("geolocation-cn")
        if kind == "domain" and not tags - {"@cn"}
    }
    # These catalogs provide vetoes only. They do not expand the project's P0 rules.
    overseas = set()
    for name in (
        "geolocation-!cn",
        "category-ai-!cn",
        "anthropic",
        "meta-ai",
        "apple-intelligence",
        "telegram",
        "openai",
        "category-cdn-cn",
        "category-cdn-!cn",
        "category-ai-cn",
    ):
        for kind, h, tags, _ in expand(name):
            if "@cn" not in tags or name != "geolocation-!cn":
                overseas.add(h)
    ads = {
        h
        for name in (
            "category-ads-all",
            "category-ads-and-telemetry",
            "category-httpdns-cn",
        )
        for _, h, _, _ in expand(name)
    }
    for name in fly:
        for kind, h, tags, _ in parse(name):
            if kind == "include":
                continue
            if "@!cn" in tags:
                overseas.add(h)
            if tags & {"@ads", "@telemetry"}:
                ads.add(h)
    return china, overseas, ads


def domestic(felix, fly, policy, review_ads=()):
    """Keep the reviewed primary set separate from two-source, revocable additions."""
    fast = set()
    for line in rows(felix):
        m = re.fullmatch(r"server=/([a-zA-Z0-9.-]+)/[^/\s]+", line)
        check(m, "felix format")
        fast.add(m[1].lower())
    check(85000 <= len(fast) <= 160000, "felix size")
    base = fast.intersection(policy["felix"])
    china, excluded, ad_names = catalog(fly)
    ad_names.update(review_ads)
    # An ad/foreign child disqualifies a new parent suffix, never an unrelated sibling.
    unsafe = excluded | ad_names | SHARED
    parents = {a for h in unsafe for a in hosts(h)}
    dual, extra, regional, apex = set(), set(), set(), set()
    for name in sorted(
        set(policy["primary"]) | set(policy["dual"]) | set(policy["apex"])
    ):
        check(fly.get(name, "").strip(), "missing product " + name)
        good, foreign = products(fly[name])
        regional.update(foreign)
        base.update(good.intersection(policy["primary"].get(name, [])))
        supported = {h for h in good & fast if (name, h) in china}
        dual.update(supported.intersection(policy["dual"].get(name, [])))
        apex.update(supported.intersection(policy["apex"].get(name, [])))
        for brand in policy["families"].get(name, []):
            for h in supported:
                if h.startswith(brand) and FAMILIES.fullmatch(h[len(brand) :]):
                    extra.add(h)
    approved = dual | extra
    eligible = {h for h in approved if h not in parents and not under(h, unsafe)}
    # Full host matches have no authority over their children.
    apex = {
        h
        for h in apex
        if not under(h, unsafe) and h not in eligible and not under(h, base)
    }
    blocked = {h for k, h in regional if k == "DOMAIN-SUFFIX"}
    direct = {h for h in (base | eligible) if not under(h, blocked)}
    check(
        all(valid(h) and h not in SHARED for h in direct | apex),
        "shared or invalid CN root",
    )
    check(3250 <= len(direct) <= 4550 and len(apex) <= 60, "CN scope changed")
    # AI domains that appear in public product files must never enter the DIRECT layer.
    for name in ("anthropic", "apple-intelligence", "meta-ai", "telegram", "openai"):
        for line in fly[name].splitlines():
            item = line.partition("#")[0].strip().split()
            if not item:
                continue
            h = item[0].lower().removeprefix("full:").removeprefix("domain:")
            if valid(h):
                check(
                    not under(h, direct) and h not in apex,
                    "service alias conflict " + h,
                )
    meta = dict(
        felix_domains=len(fast),
        primary=len(base & direct),
        dual=len((dual - base) & direct),
        new_family=len(direct - base - dual),
        business_apex=sorted(apex),
        vetoed=sorted(approved - eligible),
        active_families=len(policy["families"]),
    )
    return direct, sorted((k, h) for k, h in regional if under(h, direct)), meta


def domains(lines, kind):
    return {r.split(",")[1] for r in lines if r.startswith(kind + ",")}


def protect(p0, base, direct, standard, networks, lite):
    p0suffix = domains(p0, "DOMAIN-SUFFIX")
    keywords = domains(p0, "DOMAIN-KEYWORD")
    named = p0suffix | domains(p0, "DOMAIN")
    for h in direct:
        check(
            not under(h, p0suffix) and not any(k in h for k in keywords),
            "P0 intersection " + h,
        )
    for h in named:
        check(not under(h, direct), "CN parent of P0 " + h)
        if h == "metrics.icloud.com":
            check(not under("icloud.com", standard), "broad iCloud block")
        else:
            check(not under(h, standard), "P0 blocked by ad parent " + h)
        check(h not in lite, "P0 exact ad collision " + h)
    check(
        not any(under(h, p0suffix) for h in standard | lite),
        "ad inside protected service",
    )
    reserved = {
        ip.ip_network(r.split(",")[1])
        for r in p0 + rows(base)
        if r.startswith("IP-CIDR,")
    }
    check(
        not any(n.overlaps(m) for n in networks for m in reserved),
        "protected IP overlap",
    )
    for h in (
        SHARED
        | direct
        | set(CANARIES)
        | domains(rows(base), "DOMAIN")
        | domains(rows(base), "DOMAIN-SUFFIX")
    ):
        check(not under(h, standard) and h not in lite, "critical domain blocked " + h)
    for h in CANARIES:
        check(
            under(h, direct) or "DOMAIN," + h + ",DIRECT" in base,
            "critical route missing " + h,
        )
    check(
        under("googleads.g.doubleclick.net", standard)
        and "googleads.g.doubleclick.net" in lite,
        "missing ad control",
    )
    check(not (SHARED & direct), "shared parent")
    return {
        h
        for h in standard | lite
        if any(k in h for k in keywords) or h == "metrics.icloud.com"
    }


def render(raw):
    policy = tomllib.loads((POLICY / "cn.toml").read_text())
    template = (POLICY / "base.conf.in").read_text()
    p0 = service_rules()
    standard, nets = parse_ads(raw["johnshall"])
    lite = parse_lite(raw["awa"])
    suffix_p0 = domains(p0, "DOMAIN-SUFFIX")
    exact_p0 = domains(p0, "DOMAIN")
    keywords_p0 = domains(p0, "DOMAIN-KEYWORD")
    ignored = {
        h
        for h in lite
        if under(h, suffix_p0) or h in exact_p0 or any(k in h for k in keywords_p0)
    }
    lite -= ignored
    confirmed, review_ads = corroborated(lite, raw["anti"], include_index=True)
    held = lite - confirmed
    lite = confirmed
    complement = {h for h in lite if not under(h, standard)}
    direct, foreign, meta = domestic(
        raw["felix"], raw["v2fly"], policy, review_ads | standard | lite
    )
    exact = set(meta["business_apex"])
    regional = [
        f"{k},{h},PROXY"
        for k, h in foreign
        if f"{k},{h},PROXY" not in template
        and f"DOMAIN-SUFFIX,{h},PROXY" not in template
    ]
    # The explicit wetv.qq.com exception is intentionally broader than the upstream exact host.
    for r in rows(template):
        if r.startswith(("DOMAIN-SUFFIX,", "DOMAIN,")) and r.endswith(",PROXY"):
            h = r.split(",")[1]
            check(
                not under(h, direct) or h == "wetv.qq.com",
                "unexpected proxy conflict " + r,
            )
    exceptions = protect(
        p0, template + "\n" + "\n".join(regional), direct | exact, standard, nets, lite
    )
    ad = {
        "standard": ["DOMAIN," + h + ",REJECT" for h in sorted(complement)]
        + ["DOMAIN-SUFFIX," + h + ",REJECT" for h in sorted(standard)]
        + ["IP-CIDR," + str(n) + ",REJECT,no-resolve" for n in sorted(nets)],
        "lite": ["DOMAIN," + h + ",REJECT" for h in sorted(lite)],
    }
    configs = {}
    for key in PROFILES:
        selected = p0 if key in NAMES else service_rules(key.removeprefix("single/"))
        configs[key] = Template(template).substitute(
            profile=key,
            services="\n".join(selected),
            ads="\n".join(ad["standard" if key == "standard" else "lite"]),
            domestic="\n".join(
                ["DOMAIN," + h + ",DIRECT" for h in sorted(exact)]
                + ["DOMAIN-SUFFIX," + h + ",DIRECT" for h in sorted(direct)]
            ),
            regional="\n".join(regional),
        )
        route_rows = rows(configs[key].split("[Rule]")[1])
        check(route_rows[12 : 12 + len(selected)] == selected, "P0 priority drift")
        check(route_rows[-2:] == ["GEOIP,CN,DIRECT", "FINAL,PROXY"], "fallback drift")
    # Statistics describe only this build. Preserve the old manifest if the payload is unchanged.
    meta.update(
        held_exact=sorted(held),
        standard_exact=len(complement),
        lite_excluded_p0=sorted(ignored),
        cn_product_rules=len(direct) + len(exact) + 8,
        regional_added=regional,
        p0=len(p0),
        p0_ad_priority=sorted(exceptions),
        standard_suffix=len(standard),
        standard_net=len(nets),
        lite_exact=len(lite),
    )
    return configs, meta


def section(conf, label):
    return set(rows(conf.split("# " + label + "\n", 1)[1].split("\n# ", 1)[0]))


def verify_ips(before, after):
    def ip_set(lines):
        return {
            a
            for row in lines
            if row.startswith("IP-CIDR,")
            for a in ip.ip_network(row.split(",")[1])
        }

    original = ip_set(before)
    proposed = ip_set(after)
    check(
        len(proposed - original) <= 4 and len(original - proposed) <= 256,
        "large IP changes require review",
    )


def delta(old, new):
    for name, group, cap in [
        ("standard", "Advertising", 0.05),
        ("lite", "Advertising", 0.10),
        ("standard", "cn/products", 0.05),
        ("standard", "overseas", 0.20),
    ]:
        a, b = (section(d[name], group) for d in (old, new))
        add, remove = b - a, a - b
        print(f"{name} {group} +{len(add)} -{len(remove)}")
        check(
            len(add) + len(remove) <= max(3, len(a) * cap),
            "excessive churn " + name + " " + group,
        )
        if group == "Advertising" and name == "standard":
            verify_ips(a, b)
            for r in add:
                h = r.split(",")[1]
                check(
                    not re.fullmatch(r"(co|org|net|gov|com|edu|ac)\.[a-z]{2}", h),
                    "broad new suffix",
                )
    check(section(old["standard"], "P0") == section(new["standard"], "P0"), "P0 drift")


def generate(raw, lock):
    configs, meta = render(raw)
    files = {k + ".conf": v.encode() for k, v in configs.items()}
    obj = {
        "inputs": lock,
        "stats": meta,
        "outputs": {
            k: {
                "sha256": digest(v),
                "bytes": len(v),
                "rules": len(rows(v.decode().split("[Rule]")[1])),
            }
            for k, v in files.items()
        },
    }
    files["manifest.json"] = (
        json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    ).encode()
    return files


def read(directory):
    files = {k: (directory / k).read_bytes() for k in FILES}
    manifest = json.loads(files["manifest.json"])
    check(set(manifest["outputs"]) == set(CONFIGS), "incomplete manifest")
    for key in CONFIGS:
        info = manifest["outputs"][key]
        check(
            len(files[key]) == info["bytes"] and digest(files[key]) == info["sha256"],
            "corrupt " + key,
        )
    return files, manifest


def counted_readme(files, template):
    """Replace only marked numbers. Count active [Rule] rows, not comments or hosts."""
    counts = {}
    manifest = json.loads(files["manifest.json"])
    for profile in PROFILES:
        key = profile + ".conf"
        text = files[key].decode().split("[Rule]\n", 1)[1]
        total = len(rows(text))
        check(total == manifest["outputs"][key]["rules"], "wrong rule count " + key)
        name = profile.removeprefix("single/")
        counts[name + ".total"] = total
        counts[name + ".p0"] = len(section(text, "P0"))
        if profile in NAMES:
            counts[name + ".ads"] = len(section(text, "Advertising"))
            counts[name + ".cn"] = sum(
                len(section(text, label))
                for label in ("cn/media", "cn/hosts", "cn/products")
            )
            counts[name + ".other"] = sum(
                len(section(text, label))
                for label in ("local", "overseas", "cn/local", "fallback")
            )
            check(
                sum(counts[name + "." + k] for k in ("p0", "cn", "ads", "other"))
                == total,
                "unclassified or duplicate rules " + key,
            )

    def number(match):
        key = match[2]
        check(key in counts, "unknown or duplicate README counter " + key)
        return match[1] + format(counts.pop(key), ",")

    result = re.sub(r"(<!--count:([a-z0-9.]+)-->)[0-9][0-9,]*", number, template)
    check(not counts, "missing README counters " + str(sorted(counts)))
    return result


def plan(directory, raw, lock):
    before, manifest = read(directory)
    files = generate(raw, lock)
    for key, info in lock.items():
        print(key, info["revision"][:12])
    if all(before[k] == files[k] for k in CONFIGS):
        print("No rule changes. Keep last published provenance.")
        return {}
    old_count = manifest["stats"]["felix_domains"]
    check(
        abs(json.loads(files["manifest.json"])["stats"]["felix_domains"] - old_count)
        <= old_count * 0.05,
        "felix change exceeds 5%",
    )
    delta(*({p: d[p + ".conf"].decode() for p in NAMES} for d in (before, files)))
    return files


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["update", "verify", "offline"])
    parser.add_argument("--cache", default=ROOT / ".cache")
    parser.add_argument(
        "--out", type=Path, help="Empty, new staging directory for update"
    )
    args = parser.parse_args()
    before, manifest = read(OUT)
    if args.mode == "update":
        check(args.out and not args.out.exists(), "use --out NEW_DIRECTORY")
        files = plan(OUT, *load(args.cache))
        if files:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
                stage = Path(tmp) / "stage"
                (stage / "single").mkdir(parents=True)
                for k, v in files.items():
                    (stage / k).write_bytes(v)
                check(read(stage)[0] == files, "staging error")
                (stage / "README.md").write_text(
                    counted_readme(files, (ROOT / "README.md").read_text())
                )
                os.rename(stage, args.out)
            print("Ready:", args.out)
    else:
        files = generate(
            *load(args.cache, manifest["inputs"], offline=args.mode == "offline")
        )
        check(files == before, "committed output not reproducible")
        print(f"All {len(CONFIGS)} profiles reproduced.")


if __name__ == "__main__":
    main()
