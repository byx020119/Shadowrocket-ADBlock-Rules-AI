"""Public/synthetic fixtures only. No phone logs, credentials or live requests."""

import ipaddress
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from v2.routes import sources
from v2.routes.compiler import ROOT, BETA, MODULES, TAIL, compile_beta, validate
from v2.routes.model import Rule, entries, explain, parse_list
from v2.routes.__main__ import persist, verify, diagnostic, delta


class Routing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.b = compile_beta()
        cls.standard = cls.b.rules("standard")
        cls.routing = cls.b.rules("routing")

    def test_p0_list_members_and_configs(self):
        p0 = set()
        for m in MODULES:
            original = set(entries((ROOT.parent / f"lists/{m}.list").read_text()))
            fresh = set(entries((BETA / f"lists/{m}.list").read_text()))
            self.assertTrue(original <= fresh, m)
            p0.update(fresh)
            for path in ("routing.conf", "standard.conf", f"single/{m}.conf"):
                conf = set(entries((BETA / path).read_text()))
                self.assertTrue({r.line for r in self.b.sets[m]} <= conf, path)
        all_items = list(entries((BETA / "lists/all.list").read_text()))
        self.assertEqual(set(all_items), p0)
        self.assertEqual(len(all_items), len(p0))
        self.assertTrue(
            set(entries((ROOT.parent / "lists/all.list").read_text())) <= p0
        )

    def test_p0_routing_and_coverage(self):
        for m in MODULES:
            for r in self.b.sets[m]:
                if r.kind == "DOMAIN":
                    probes = [r.value]
                elif r.kind == "DOMAIN-SUFFIX":
                    probes = [r.value, "synthetic." + r.value]
                elif r.kind == "DOMAIN-KEYWORD":
                    probes = ["test-" + r.value + ".example"]
                elif r.kind == "IP-ASN":
                    probes = ["203.0.113.12"]
                else:
                    net = ipaddress.ip_network(r.value)
                    probes = [str(net[0]), str(net[-1])]
                for host in probes:
                    for rules in (self.standard, self.routing, self.b.rules(m)):
                        kwargs = {"asn": int(r.value)} if r.kind == "IP-ASN" else {}
                        hit = explain(rules, host, **kwargs)
                        self.assertEqual(hit["action"], "PROXY", host)
                        self.assertTrue(hit["source"].startswith("services/"), host)
                        self.assertNotEqual(hit["rule"], "FINAL,PROXY")

    def test_critical_paths(self):
        cases = {
            "siri2": "guzzoni.apple.com apple-relay.cloudflare.com gspe1-ssl.ls.apple.com gateway.icloud.com",
            "siri3": "seed-sequoia.siri.apple.com api-siri-prod.apple.com seed-swallow.siri.apple.com",
            "muse": "muse.ai auth.meta.com static.xx.fbcdn.net hatch.ecto1.ai meta.ai",
            "telegram": "courier.push.apple.com 17.249.1.2 2403:300:a42::1",
            "claude": "api.anthropic.com claude.ai claude.com platform.claude.com sso.claude.com js.hcaptcha.com challenges.cloudflare.com downloads.claude.ai mcp-proxy.anthropic.com bridge.claudeusercontent.com",
        }
        for m, hosts in cases.items():
            for host in hosts.split():
                self.assertEqual(
                    explain(self.standard, host)["source"], "services/" + m, host
                )

    def test_no_silent_drop(self):
        from v2.routes import compiler

        load = compiler.load

        def removed(name, policy):
            rules = load(name, policy)
            return rules[1:] if name == "services/telegram" else rules

        with patch.object(compiler, "load", side_effect=removed):
            with self.assertRaisesRegex(ValueError, "P0 coverage lost"):
                compiler.services()

    def test_dns_and_no_side_effects(self):
        for key in self.b.files():
            if not key.endswith(".conf"):
                continue
            text = (BETA / key).read_text()
            self.assertEqual(
                [x for x in text.splitlines() if x.startswith("[")],
                ["[General]", "[Rule]"],
            )
            self.assertNotIn("RULE-SET,", text)
            lines = list(entries(text.split("[Rule]")[1]))
            self.assertEqual(lines[-2:], list(TAIL))
            self.assertEqual(sum(l.startswith("FINAL,") for l in lines), 1)
            self.assertEqual(sum(l.startswith("GEOIP,") for l in lines), 1)
            for l in lines:
                if l.startswith("IP-"):
                    self.assertTrue(l.endswith(",no-resolve"), l)
                    self.assertIn(l.split(",")[2], ["DIRECT", "PROXY"])
            head = text.split("[Rule]")[0]
            self.assertNotIn("seed-sequoia", head)
            self.assertNotIn("*.ls.apple.com", head)
            for dns in (
                "dns-server = https://1.1.1.1/dns-query#proxy",
                "direct-dns-server = https://dns.alidns.com/dns-query, https://doh.pub/dns-query",
                "fallback-dns-server = https://dns.google/dns-query#proxy",
            ):
                self.assertEqual(head.splitlines().count(dns), 1)

    def test_domestic_and_media(self):
        for host in (
            "v5-dy-ov-experiment.zjcdn.com v3-dy-o.zjcdn.com WWW.Douyin.com. v.douyinvod.com p3-tt.byteimg.com "
            "api.ecombdapi.com grpc.biliapi.net i0.hdslb.com v.bilivideo.com img.xhscdn.com www.xiaohongshu.com "
            "weixin.qq.com www.qq.com mail.163.com www.dewu.com www.taobao.com g.alicdn.com mapi.m.jd.com "
            "www.meituan.com www.alipay.com apps.apple.com time.apple.com m.dianping.com"
        ).split():
            for rules in (self.routing, self.standard):
                self.assertEqual(explain(rules, host)["action"], "DIRECT", host)

    def test_parent_exceptions_and_shared_hosts(self):
        for host in (
            "wetv.qq.com x.wetv.qq.com tiktok.com bilibili.tv github.com google.cn storage.googleapis.com dns.google"
        ).split():
            self.assertEqual(explain(self.standard, host)["source"], "overseas")
        for (
            h
        ) in "notclaude.ai notdouyin.com notqq.com x.zjcdn.com www.cloudflare.com x.alibabacloud.com unknown.example".split():
            self.assertEqual(explain(self.standard, h)["action"], "UNRESOLVED", h)

    def test_no_guessing_ip_or_geoip(self):
        for ip in ("192.168.1.2", "fc00::1", "::1"):
            self.assertEqual(explain(self.standard, ip)["source"], "local")
        for ip in ("203.0.113.1", "2001:db8::2", "17.248.255.255", "17.250.0.0"):
            self.assertEqual(explain(self.standard, ip)["action"], "UNRESOLVED")
            self.assertEqual(explain(self.standard, ip, "CN")["rule"], TAIL[0])
            self.assertEqual(explain(self.standard, ip, "SG")["rule"], TAIL[1])
        self.assertEqual(
            explain(self.standard, "x.example", "CN", ip="203.0.113.5")["action"],
            "DIRECT",
        )
        self.assertEqual(
            explain(self.standard, "claude.ai", "CN", ip="203.0.113.5")["source"],
            "services/claude",
        )
        self.assertRaises(ValueError, explain, self.standard, "x.example", "CN")
        self.assertRaises(ValueError, explain, self.standard, "https://claude.ai/path")

    def test_ads_are_the_only_difference(self):
        self.assertEqual(
            [r for r in self.standard if r.action != "REJECT"], self.routing
        )

        def remaining(profile):
            text = (BETA / (profile + ".conf")).read_text()
            return [
                l
                for l in text.splitlines()[1:]
                if l and l != "# ads/awa" and not l.endswith(",REJECT")
            ]

        self.assertEqual(remaining("routing"), remaining("standard"))
        for r in self.b.ads:
            self.assertEqual(r.kind, "DOMAIN")
            self.assertEqual(
                explain(self.standard, r.value)["action"], "REJECT", r.item
            )
        for h in ("ad.qq.com", "ad.doubleclick.net", "sdk.e.qq.com"):
            self.assertNotEqual(explain(self.routing, h)["action"], "REJECT")
        self.assertEqual(explain(self.standard, "other.ad.qq.com")["action"], "DIRECT")

    def test_cross_policy_conflict_blocks_build(self):
        for r in (
            "DOMAIN,api.anthropic.com",
            "DOMAIN-SUFFIX,cloudflare.com",
            "DOMAIN,seed.siri.apple.com",
            "DOMAIN,sso.meta.com",
            "DOMAIN,push.apple.com",
            "DOMAIN,challenges.cloudflare.com",
        ):
            bad = Rule.parse(r, "REJECT", "ads")
            with self.assertRaisesRegex(ValueError, "P0 conflict"):
                validate([], self.b.sets["all"], [bad], [], [], set())
        with self.assertRaisesRegex(ValueError, "missing overseas"):
            validate([], [], [], [], self.b.cn, {"wetv.qq.com"})

    def test_v1_broad_match_is_visible(self):
        # Beta keeps legacy keyword semantics until an A/B device run can retire them.
        for h in ["sentry.example.cn", "sift.example.cn", "datadog.example.cn"]:
            hit = explain(self.standard, h)
            self.assertIn("DOMAIN-KEYWORD", hit["rule"])
            self.assertEqual(hit["also_matches"][0]["action"], "DIRECT")

    def test_canonical_offline_rebuild(self):
        with patch("urllib.request.urlopen", side_effect=AssertionError):
            self.assertEqual(self.b.files(), compile_beta().files())
        verify(BETA, self.b.files())
        manifest = json.loads((BETA / "manifest.json").read_text())
        for key, digest in manifest["files"].items():
            self.assertEqual(sources.sha((BETA / key).read_bytes()), digest)

    def test_diagnostics_reversible(self):
        before = (ROOT.parent / "configs/sr_top500_whitelist_ad_all.conf").read_bytes()
        variants = diagnostic(before.decode())
        for n, expected in (("B1", 7), ("B2", 2), ("B3", 9)):
            data = variants[n + ".conf"]
            a, b = data.split(f"# BEGIN local {n}\n".encode())
            added, c = b.split(f"# END local {n}\n".encode())
            self.assertEqual(a + c, before)
            self.assertEqual(len(added.splitlines()), expected)


class Guardrails(unittest.TestCase):
    def test_invalid_inputs(self):
        for raw in (
            "FINAL,PROXY",
            "GEOIP,CN",
            "DOMAIN-KEYWORD,*",
            "DOMAIN,claude.ai,DIRECT",
            "DOMAIN-SUFFIX,com",
            "DOMAIN-SUFFIX,*",
            "DOMAIN,https://a.co",
            "DOMAIN,a..b",
            "IP-CIDR,0.0.0.0/0,no-resolve",
            "IP-CIDR,192.168.1.1/24,no-resolve",
            "IP-CIDR6,127.0.0.0/8,no-resolve",
            "IP-CIDR,10.0.0.0/8",
            "IP-ASN,0,no-resolve",
            "IP-ASN,1,PROXY,no-resolve",
        ):
            self.assertRaises(ValueError, Rule.parse, raw, "DIRECT", "test")
        self.assertRaises(ValueError, parse_list, "# empty", "PROXY", "x")
        self.assertRaises(
            ValueError, parse_list, "DOMAIN,x.co\nDOMAIN,x.co", "PROXY", "x"
        )

    def test_source_tags(self):
        tags = "include:other\nqq.com\nfull:wetv.qq.com @!cn\nbeacon.qq.com @telemetry\nads.test @ads"
        self.assertEqual(sources.product(tags), ({"qq.com"}, {"wetv.qq.com"}))
        self.assertRaises(ValueError, sources.product, "new.test @untrusted")
        self.assertRaises(ValueError, sources.product, "<html>error</html>")

    def test_change_of_policy_or_files_fails(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            folder = root / "beta"
            files = {"a": b"old"}
            persist(folder, files)
            (folder / "note").write_text("keep")
            self.assertRaises(ValueError, persist, folder, {"a": b"new"})
            self.assertEqual((folder / "a").read_bytes(), b"old")
            self.assertRaises(ValueError, verify, folder, files)
            self.assertIn("+b", delta("a\nb", "b\na"))

    def test_hash_lock_tampering(self):
        old = sources.sha
        with patch.object(sources, "sha", side_effect=lambda x: "x" + old(x)):
            self.assertRaisesRegex(ValueError, "hash mismatch", sources.locked)

    def test_refresh_is_report_only(self):
        def fake(url, *args):
            if "api.github.com" in url:
                return b'{"sha":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"}'
            return b"<html>upstream down</html>"

        before = (ROOT / "sources.lock.json").read_bytes()
        with patch.object(sources, "download", side_effect=fake):
            self.assertRaises(ValueError, sources.refresh)
        self.assertEqual(before, (ROOT / "sources.lock.json").read_bytes())


if __name__ == "__main__":
    unittest.main()
