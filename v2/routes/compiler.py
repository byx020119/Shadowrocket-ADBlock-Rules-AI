"""Assemble reviewed policies, reject cross-policy conflicts, render portable files."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import re
import tomllib

from . import sources
from .model import MODULES, ROOT, POLICY, Rule, check, entries, parse_list
from .sources import dumps, sha

TAIL = ("GEOIP,CN,DIRECT", "FINAL,PROXY")
BETA = ROOT / "beta"
BASE = "https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/"
GENERAL_KEYS = {
    "ipv6",
    "bypass-system",
    "skip-proxy",
    "dns-server",
    "direct-dns-server",
    "fallback-dns-server",
}


def general(protected):
    cfg = tomllib.loads((POLICY / "general.toml").read_text())
    check(set(cfg) == GENERAL_KEYS, "missing or unrecognized General key")
    lines = ["[General]"]
    for k, v in cfg.items():
        if k in {"ipv6", "bypass-system"}:
            check(type(v) is bool, "expected boolean: " + k)
            value = str(v).lower()
        else:
            check(isinstance(v, list) and v and len(v) == len(set(v)), k)
            for item in v:
                check(
                    isinstance(item, str) and re.fullmatch(r"[a-z0-9*.:/#-]+", item),
                    f"unsafe value for {k}",
                )
                if k == "skip-proxy":
                    check(
                        not any(
                            r.matches(item.removeprefix("*."))
                            or (item.startswith("*.") and r.value.endswith(item[1:]))
                            for r in protected
                        ),
                        f"skip-proxy intersects service: {item}",
                    )
                else:
                    check(
                        re.fullmatch(r"https://[a-z0-9.-]+/dns-query(#proxy)?", item)
                        and (item.endswith("#proxy") == (k != "direct-dns-server")),
                        f"DNS policy: {item}",
                    )
            value = ", ".join(v)
        lines.append(f"{k} = {value}")
    return lines


def load(name, action):
    return parse_list((POLICY / (name + ".list")).read_text(), action, name)


def services():
    profiles = tomllib.loads((POLICY / "profiles.toml").read_text())
    check(set(profiles) == set(MODULES), "missing or unexpected service")
    expanded = {}
    union = {}
    for name in MODULES:
        meta = profiles[name]
        check(
            meta.get("inherits") == ("siri2" if name == "siri3" else None),
            "Siri inheritance mismatch",
        )
        check(meta["title"].isprintable(), "invalid profile title")
        own = load("services/" + name, "PROXY")
        for rule in own:
            check(rule.item not in union, f"unexpected duplicate P0: {rule.item}")
            union[rule.item] = rule
        expanded[name] = expanded.get(meta.get("inherits"), []) + own
        # V1 compatibility floor: any removal must go through an explicit migration.
        baseline = set(entries((ROOT.parent / f"lists/{name}.list").read_text()))
        missing = baseline - {r.item for r in expanded[name]}
        check(not missing, f"P0 coverage lost in {name}: {sorted(missing)}")
    expanded["all"] = list(union.values())
    return expanded, profiles


def validate(local, p0, ads, external, cn, foreign):
    for r in p0:
        for other in local + ads + cn:
            check(not r.overlaps(other), f"P0 conflict: {r.line} / {other.line}")
    for r in local:
        for other in external + ads:
            check(not r.overlaps(other), f"local conflict: {r.line} / {other.line}")
    for r in ads + external + cn:
        check(
            r.kind in {"DOMAIN", "DOMAIN-SUFFIX"}, f"unexpected general rule: {r.item}"
        )
    for host in sorted(foreign):
        if any(r.matches(host) for r in cn):
            check(
                any(r.matches(host) for r in external),
                f"missing overseas exception: {host}",
            )
    check(len({x.item for x in cn}) == len(cn), "duplicate domestic entry")
    # Only a narrower exact, explicitly approved ad can override a generic parent.
    for ad in ads:
        for r in external + cn:
            if ad.overlaps(r):
                check(
                    r.kind == "DOMAIN-SUFFIX" and r.value != ad.value,
                    f"overlapping ad: {ad.item} / {r.item}",
                )
    for r in external:
        for d in cn:
            if r.overlaps(d):
                # The reviewed exception must be a strict child, not an
                # overlapping parent or a catch-all from a product feed.
                regional = (
                    d.kind == r.kind == "DOMAIN-SUFFIX"
                    and d.value in {"weibo.com", "chinamobile.com"}
                    and r.value.endswith("." + d.value)
                    and r.value in foreign
                )
                check(
                    regional
                    or (r.value, d.value)
                    in {("wetv.qq.com", "qq.com"), ("google.cn", "cn")},
                    f"unreviewed overseas/direct intersection: {r.value} / {d.value}",
                )


@dataclass
class Build:
    sets: dict
    titles: dict
    header: list
    local: list
    ads: list
    external: list
    cn: list
    lock: dict

    def rules(self, profile):
        key = "all" if profile in ("standard", "routing") else profile
        return (
            self.local
            + self.sets[key]
            + ([] if profile == "routing" else self.ads)
            + self.external
            + self.cn
        )

    def conf(self, profile):
        lines = [
            "# Shadowrocket Routes / V2 Beta / " + profile,
            "# https://github.com/byx020119/Shadowrocket-ADBlock-Rules-AI/tree/v2",
            "# No nodes included. Sources, modifications and licenses: v2/beta/NOTICE",
            "",
            *self.header,
            "",
            "[Rule]",
        ]
        source = None
        for r in self.rules(profile):
            if source != r.source:
                source = r.source
                lines += ["", f"# {source}"]
            lines.append(r.line)
        return "\n".join(lines + ["", "# fallback", *TAIL, ""])

    def files(self):
        files = {}
        for name, rules in self.sets.items():
            title = self.titles[name]["title"] if name != "all" else "All five services"
            files[f"lists/{name}.list"] = (
                f"# {title}\n# Shadowrocket RULE-SET / PROXY / V2 Beta\n"
                + "".join(r.item + "\n" for r in rules)
            ).encode()
        counts = {}
        for profile in ("routing", "standard", *MODULES):
            key = (
                f"{profile}.conf"
                if profile in ("routing", "standard")
                else f"single/{profile}.conf"
            )
            files[key] = self.conf(profile).encode()
            counts[key] = dict(Counter(r.action for r in self.rules(profile)))
            counts[key]["DIRECT"] += 1
            counts[key]["PROXY"] += 1
        files["NOTICE"] = (ROOT / "NOTICE").read_bytes()
        for group in sources.SOURCES:
            files[f"licenses/{group}.txt"] = (
                ROOT / f"vendor/{group}/LICENSE"
            ).read_bytes()
        index = {
            "channel": "beta",
            "base_url": BASE,
            "format": 1,
            "counts": counts,
            "services": {k: len(v) for k, v in self.sets.items()},
            "sources_lock_sha256": sha((ROOT / "sources.lock.json").read_bytes()),
            "policy_sha256": {
                x.relative_to(ROOT).as_posix(): sha(x.read_bytes())
                for x in sorted(POLICY.rglob("*"))
                if x.is_file() and not x.name.startswith(".")
            },
            "files": {k: sha(v) for k, v in files.items()},
        }
        files["manifest.json"] = dumps(index).encode()
        return files


def compile_beta():
    lock = sources.locked()
    groups, titles = services()
    local = load("local", "DIRECT")
    external = load("overseas", "PROXY")
    cn, foreign = sources.domestic(lock)
    ads = sources.ads()
    validate(local, groups["all"], ads, external, cn, foreign)
    return Build(groups, titles, general(groups["all"]), local, ads, external, cn, lock)
