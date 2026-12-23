"""Small, strict subset of Shadowrocket syntax. All decisions are offline."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT / "policy"
MODULES = ("siri2", "siri3", "muse", "telegram", "claude")
LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
TYPES = {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD"}
NETS = {"IP-CIDR", "IP-CIDR6"}
ACTIONS = {"PROXY", "DIRECT", "REJECT"}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def hostname(s):
    return (
        len(s) <= 253
        and all(LABEL.fullmatch(x) for x in s.split("."))
        and not s.rsplit(".", 1)[-1].isnumeric()
    )


def entries(text):
    for line in text.splitlines():
        token = line.partition("#")[0].strip()
        if token:
            yield token


@dataclass(frozen=True)
class Rule:
    kind: str
    value: str
    action: str
    source: str

    @classmethod
    def parse(cls, raw, action, source):
        cols = raw.split(",")
        check(len(cols) >= 2 and action in ACTIONS, f"{source}: invalid rule {raw}")
        k, v, *options = cols
        if k in TYPES:
            check(not options and hostname(v), f"{source}: invalid domain {raw}")
            if k == "DOMAIN-SUFFIX":
                check(
                    "." in v
                    or (source == "local" and v in {"internal", "local", "lan"})
                    or (v == "cn" and source == "cn/local"),
                    f"unsafe suffix: {v}",
                )
        else:
            check(options == ["no-resolve"], f"{source}: require no-resolve: {raw}")
            if k in NETS:
                net = ipaddress.ip_network(v)
                check(
                    str(net) == v
                    and net.prefixlen > 0
                    and (net.version == 4) == (k == "IP-CIDR"),
                    f"invalid CIDR {raw}",
                )
            else:
                check(
                    k == "IP-ASN" and v.isdecimal() and 0 < int(v) < 2**32,
                    f"invalid type or ASN: {raw}",
                )
        return cls(k, v, action, source)

    @property
    def suffix(self):
        return "" if self.kind in TYPES else ",no-resolve"

    @property
    def item(self):
        return f"{self.kind},{self.value}{self.suffix}"

    @property
    def line(self):
        return f"{self.kind},{self.value},{self.action}{self.suffix}"

    def matches(self, host):
        if self.kind == "DOMAIN":
            return host == self.value
        if self.kind == "DOMAIN-SUFFIX":
            return host == self.value or host.endswith("." + self.value)
        return self.kind == "DOMAIN-KEYWORD" and self.value in host

    def overlaps(self, other):
        if self.kind in TYPES and other.kind in TYPES:
            return self.matches(other.value) or other.matches(self.value)
        if self.kind == other.kind and self.kind in NETS:
            return ipaddress.ip_network(self.value).overlaps(
                ipaddress.ip_network(other.value)
            )
        return self.item == other.item


def parse_list(text, action, source):
    rules = [Rule.parse(l, action, source) for l in entries(text)]
    check(rules and len(rules) == len(set(rules)), f"empty/duplicate list: {source}")
    return rules


def explain(rules, target, country=None, asn=None, ip=None):
    """Model textual order and known IPs. Never resolve, guess country or infer a node."""
    target = target.lower().removesuffix(".")
    try:
        address = ipaddress.ip_address(target)
    except ValueError:
        check(hostname(target), "expected host or IP, not URL or port")
        address = ipaddress.ip_address(ip) if ip else None
        host = target
    else:
        check(not ip, "give either a literal IP or a hostname with --ip")
        host = None
    check(
        not (country or asn) or address is not None, "country / ASN require an address"
    )
    if country:
        check(re.fullmatch("[A-Z]{2}", country), "country must be a two-letter code")
    if asn is not None:
        check(0 < asn < 2**32, "invalid ASN")
    hits = []
    for r in rules:
        if r.kind in TYPES:
            match = host is not None and r.matches(host)
        elif r.kind in NETS:
            match = address is not None and address in ipaddress.ip_network(r.value)
        else:
            match = asn is not None and int(r.value) == asn
        if match:
            hits.append({"rule": r.line, "source": r.source, "action": r.action})
    if hits:
        result = hits[0]
    elif not country:
        result = dict(action="UNRESOLVED", rule=None, source="need IP / GEOIP")
    elif country == "CN":
        result = dict(
            action="DIRECT", rule="GEOIP,CN,DIRECT", source="supplied country"
        )
    else:
        result = dict(action="PROXY", rule="FINAL,PROXY", source="supplied country")
    return dict(
        target=target,
        **result,
        also_matches=hits[1:],
        ip=str(address) if address else None,
        country=country,
        asn=asn,
        mode="static / supplied data only",
    )
