"""Pinned, vendored inputs. Refresh is a separate read-only operation."""

from __future__ import annotations

import hashlib
import json
import re
import tomllib
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen

from .model import POLICY, ROOT, Rule, check, entries, hostname, parse_list

SOURCES = {
    "v2fly": ("v2fly/domain-list-community", "master", "data/", "MIT"),
    "awa": (
        "TG-Twilight/AWAvenue-Ads-Rule",
        "main",
        "Filters/AWAvenue-Ads-Rule-Surge-RULE-SET-Only.Ads.list",
        "GPL-3.0",
    ),
    "felix": (
        "felixonmars/dnsmasq-china-list",
        "master",
        "accelerated-domains.china.conf",
        "WTFPL-2.0",
    ),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dumps(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False, indent=2) + "\n"


def locked():
    lock = json.loads((ROOT / "sources.lock.json").read_text())
    check(
        set(lock)
        == {
            p.relative_to(ROOT / "vendor").as_posix()
            for p in (ROOT / "vendor").glob("*/*")
            if p.name != "LICENSE" and not p.name.startswith(".")
        },
        "unexpected or missing source",
    )
    for key, meta in lock.items():
        group, name = key.split("/")
        repo, _, path, license_id = SOURCES[group]
        check(re.fullmatch("[a-z0-9.-]+", name) and name not in {".", ".."}, key)
        check(
            meta["repo"] == repo
            and meta["license"] == license_id
            and meta["path"] == (path + name if group == "v2fly" else path)
            and re.fullmatch("[0-9a-f]{40}", meta["commit"])
            and re.fullmatch("[0-9a-f]{64}", meta["sha256"]),
            f"invalid lock: {key}",
        )
        raw = (ROOT / "vendor" / key).read_bytes()
        check(
            raw
            and sha(raw) == meta["local_sha256"]
            and (group == "felix" or meta["local_sha256"] == meta["sha256"]),
            f"hash mismatch: {key}",
        )
    return lock


def product(text):
    allowed = set()
    overseas = set()
    for line in entries(text):
        value, *tags = line.lower().split()
        if value.startswith("include:"):
            continue  # only explicitly listed files
        value = value.removeprefix("domain:")
        if "." not in value and hostname(value):
            continue  # brand TLDs are never product approvals
        check(
            hostname(value.removeprefix("full:")) and "." in value,
            f"bad v2fly entry: {value}",
        )
        check(
            set(tags) <= {"@!cn", "@cn", "@ads", "@telemetry"},
            f"unknown v2fly tags: {tags}",
        )
        if "@!cn" in tags:
            overseas.add(value.removeprefix("full:"))
        elif not set(tags) - {"@cn"}:
            allowed.add(value)
    check(allowed, "no product entries")
    return allowed, overseas


def domestic(lock):
    products = tomllib.loads((POLICY / "cn/products.toml").read_text())
    check(
        set(products) == {s.split("/")[1] for s in lock if s.startswith("v2fly/")},
        "unmapped product",
    )
    rules = []
    foreign = set()
    for name, selected in products.items():
        src = "v2fly/" + name
        allowed, excluded = product((ROOT / "vendor" / src).read_text())
        foreign.update(excluded)
        check(
            selected
            and len(set(selected)) == len(selected)
            and set(selected) <= allowed,
            f"unavailable, tagged or duplicate: {name} {set(selected)-allowed}",
        )
        for token in selected:
            kind = "DOMAIN" if token.startswith("full:") else "DOMAIN-SUFFIX"
            rules.append(
                Rule.parse(kind + "," + token.removeprefix("full:"), "DIRECT", src)
            )
    for host in entries((ROOT / "vendor/felix/selected.txt").read_text()):
        rules.append(Rule.parse("DOMAIN-SUFFIX," + host, "DIRECT", "felix"))
    for name in ("media", "hosts", "local"):
        selected = parse_list(
            (POLICY / f"cn/{name}.list").read_text(), "DIRECT", f"cn/{name}"
        )
        if name in {"media", "hosts"}:
            check(
                all(r.kind == "DOMAIN" for r in selected),
                f"shared hosts require exact DOMAIN: {name}",
            )
        rules.extend(selected)
    return rules, foreign


def ads():
    basis = set(entries((ROOT / "vendor/awa/only-ads.list").read_text()))
    approved = parse_list(
        (POLICY / "ads/approved.list").read_text(), "REJECT", "ads/awa"
    )
    for r in approved:
        check(
            r.kind == "DOMAIN" and r.item in basis,
            f"unapproved type or missing ad: {r.item}",
        )
    return approved


def download(url, limit=6_000_000):
    with urlopen(
        Request(url, headers={"User-Agent": "Shadowrocket-Routes-audit"}), timeout=25
    ) as res:
        data = res.read(limit + 1)
    check(
        0 < len(data) <= limit
        and b"\x00" not in data
        and not data.lstrip().startswith(b"<"),
        "invalid upstream response",
    )
    return data


def refresh():
    """Fetch latest public inputs by immutable commit. Never write policy or lock."""
    lock = locked()
    heads = {}
    for source, (repo, branch, *_) in SOURCES.items():
        data = json.loads(
            download(f"https://api.github.com/repos/{repo}/commits/{branch}", 2_000_000)
        )
        heads[source] = data["sha"]
        check(re.fullmatch("[0-9a-f]{40}", heads[source]), "unexpected GitHub response")

    def review(pair):
        key, meta = pair
        group = key.split("/")[0]
        head = heads[group]
        current = (ROOT / "vendor" / key).read_text()
        raw = download(
            f"https://raw.githubusercontent.com/{meta['repo']}/{head}/{meta['path']}"
        )
        text = raw.decode("utf-8")
        check(
            len(raw) >= max(10, len(current.encode()) // 2),
            f"unexpectedly short input: {key}",
        )
        if group == "felix":
            hosts = {x.split("/")[1] for x in entries(text) if x.startswith("server=/")}
            check(len(hosts) > 50000, "incomplete DNS list")
            # Avoid suggesting 100k unreviewed names as direct candidates.
            before = set(entries(current))
            after = before & hosts
        else:
            if group == "v2fly":
                product(text)
            else:
                check(text.count("DOMAIN,") > 100, "incomplete advertising list")
            before = set(entries(current))
            after = set(entries(text))
        return key, dict(
            sha256=sha(raw),
            changed=sha(raw) != meta["sha256"],
            added=sorted(after - before),
            removed=sorted(before - after),
        )

    with ThreadPoolExecutor(4) as pool:
        return {
            "heads": heads,
            "changes": dict(pool.map(review, lock.items())),
            "note": "review only; felix compares pinned members only",
        }
