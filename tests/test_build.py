"""Offline assertions on both the released (or staged) profiles and the updater."""

from pathlib import Path
import ipaddress as ip, json, os, tempfile, unittest
from unittest.mock import patch
import build as b
from sources import load

FOLDER = Path(os.environ.get("CHECK_DIR", b.OUT))


def match(text, h, cn=False, asn=None):
    addr = None
    try:
        addr = ip.ip_address(h)
    except ValueError:
        pass
    for line in b.rows(text.split("[Rule]")[1]):
        k, x, *a = line.split(",")
        if k == "FINAL":
            return x
        if (
            (k == "DOMAIN" and h == x)
            or (k == "DOMAIN-SUFFIX" and (h == x or h.endswith("." + x)))
            or (k == "DOMAIN-KEYWORD" and x in h)
            or (k == "IP-ASN" and x == asn)
            or (addr and k.startswith("IP-CIDR") and addr in ip.ip_network(x))
            or (k == "GEOIP" and cn)
        ):
            return a[0]
    raise AssertionError("no final")


class Profiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data, cls.lock = b.read(FOLDER)
        cls.cfg = {k: data[k + ".conf"].decode() for k in b.NAMES}

    def test_readme_matches_the_seven_published_or_staged_profiles(self):
        template = (b.ROOT / "README.md").read_text()
        published = b.ROOT if FOLDER == b.OUT else FOLDER
        actual = (published / "README.md").read_text()
        self.assertEqual(actual, b.counted_readme(b.read(FOLDER)[0], template))
        for name in b.NAMES:
            self.assertIn(
                f"<!--count:{name}.cn-->{self.lock['stats']['cn_product_rules']:,}",
                actual,
            )
            self.assertIn(
                f"<!--count:{name}.ads-->{self.cfg[name].count(',REJECT'):,}", actual
            )

    def test_same_route_and_tail(self):
        def common(s):
            return [r for r in b.rows(s) if ",REJECT" not in r]

        a, c = self.cfg.values()
        self.assertEqual(common(a), common(c))
        for s in self.cfg.values():
            self.assertEqual(b.rows(s)[-2:], ["GEOIP,CN,DIRECT", "FINAL,PROXY"])
            self.assertEqual(s.count("FINAL,"), 1)
            self.assertIn("dns-server = https://1.1.1.1/dns-query#proxy", s)
            self.assertIn("fallback-dns-server = https://dns.google/dns-query#proxy", s)
            self.assertEqual(s.count("[Rule]"), 1)
            self.assertNotIn("RULE-SET,", s)
            self.assertEqual(
                b.rows(s.split("[Rule]")[1])[:12],
                b.rows((b.POLICY / "base.conf.in").read_text().split("[Rule]")[1])[:12],
            )

    def test_every_p0_rule_before_both_ads(self):
        rules = b.service_rules()
        self.assertEqual(len(rules), 133)
        for s in self.cfg.values():
            self.assertEqual(b.rows(s.split("[Rule]")[1])[12 : 12 + len(rules)], rules)
            # Exercise actual first matches. Anything after P0 must not win, even with CN addressing.
            prefix = s.split("# Advertising")[0]
            for rule in rules:
                k, x, *_ = rule.split(",")
                if k.startswith("IP-CIDR"):
                    net = ip.ip_network(x)
                    for a in (net[0], net[-1]):
                        self.assertEqual(match(prefix, str(a), True), "PROXY")
                elif k == "IP-ASN":
                    self.assertEqual(match(prefix, "192.0.2.5", True, x), "PROXY")
                elif k == "DOMAIN-KEYWORD":
                    self.assertEqual(
                        match(prefix, "x" + x + ".example.cn", True), "PROXY"
                    )
                else:
                    self.assertEqual(match(prefix, x, True), "PROXY")
                    if k == "DOMAIN-SUFFIX":
                        self.assertEqual(match(prefix, "x." + x, True), "PROXY")

    def test_ad_conflicts_and_domestic(self):
        for s in self.cfg.values():
            for h in b.CANARIES:
                self.assertEqual(match(s, h), "DIRECT", h)
            for h in (
                "api.anthropic.com",
                "hatch.ecto1.ai",
                "an.facebook.com",
                "metrics.icloud.com",
                "push.apple.com",
                "wetv.qq.com",
                "anthropic.auth0.com",
            ):
                self.assertEqual(match(s, h, True), "PROXY", h)
            self.assertEqual(match(s, "googleads.g.doubleclick.net"), "REJECT")
            self.assertEqual(match(s, "unknown.example"), "PROXY")
            self.assertEqual(match(s, "unknown.example", True), "DIRECT")
            self.assertEqual(match(s, "other.zjcdn.com"), "PROXY")
            self.assertEqual(match(s, "other.aliapp.org"), "PROXY")

    def test_five_services_and_login_chains_in_complete_files(self):
        probes = {
            "siri2": "guzzoni.apple.com apple-relay.cloudflare.com gateway.icloud.com",
            "siri3": "seed.siri.apple.com api-siri-prod.apple.com metrics.icloud.com",
            "muse": "auth.meta.com www.meta.ai vibes.ai hatch.ecto1.ai node.hatch.one api.metaaivm.com meta.privacy-gateway.cloudflare.com",
            "telegram": "courier.push.apple.com 17.249.0.1 2620:149:a44::1",
            "claude": "claude.ai anthropic.auth0.com api.anthropic.com platform.claude.com downloads.claude.ai bridge.claudeusercontent.com mcp-proxy.anthropic.com code.claude.com challenges.cloudflare.com statsigapi.net",
        }
        for s in self.cfg.values():
            for name, items in probes.items():
                for host in items.split():
                    self.assertEqual(match(s, host, True), "PROXY", (name, host))
            self.assertEqual(match(s, "192.0.2.9", True, "399358"), "PROXY")

    def test_single_profiles_only_replace_the_lite_service_block(self):
        probes = {
            "claude": ("api.anthropic.com", "anthropic.auth0.com"),
            "muse": ("auth.meta.com", "hatch.ecto1.ai"),
            "siri2": ("guzzoni.apple.com", "apple-relay.cloudflare.com"),
            "siri3": ("guzzoni.apple.com", "seed.siri.apple.com"),
            "telegram": ("courier.push.apple.com", "17.249.0.1", "2620:149:a44::1"),
        }
        self.assertEqual(set(probes), set(b.SERVICES))
        prefix, rest = self.cfg["lite"].split("# P0\n")
        tail = rest.split("# Advertising\n")[1]
        for name, hosts in probes.items():
            key = f"single/{name}.conf"
            s = (FOLDER / key).read_text()
            with self.subTest(service=name):
                header, rest = s.split("# P0\n")
                block, common = rest.split("# Advertising\n")
                self.assertEqual(
                    header, prefix.replace("/ lite\n", f"/ single/{name}\n")
                )
                self.assertEqual(common, tail)
                raw = b.rows((b.OUT / "lists" / (name + ".list")).read_text())
                expected = []
                for row in raw:
                    parts = row.split(",")
                    parts.insert(2, "PROXY")
                    expected.append(",".join(parts))
                self.assertCountEqual(b.rows(block), expected)
                self.assertEqual(b.rows(block), b.service_rules(name))
                self.assertEqual(
                    len(b.rows(s.split("[Rule]")[1])),
                    self.lock["outputs"][key]["rules"],
                )
                for host in hosts:
                    self.assertEqual(match(s, host, True), "PROXY", host)
                self.assertEqual(match(s, "googleads.g.doubleclick.net"), "REJECT")
                self.assertEqual(match(s, "v.douyinvod.com"), "DIRECT")
                self.assertEqual(match(s, "unknown.example"), "PROXY")

    def test_updates_and_content_use_domain_rules_before_geoip(self):
        for key in b.CONFIGS:
            s = (FOLDER / key).read_text()
            for host in (
                "updates.cdn-apple.com", "updates-http.cdn-apple.com", "mesu.apple.com",
                "appldnld.apple.com", "gdmf.apple.com", "swcdn.apple.com",
                "updates.g.aaplimg.com", "is1-ssl.mzstatic.com",
                "p01.icloud.com.cn", "p01.icloud-content.com.cn",
            ):
                self.assertEqual(match(s, host, cn=False), "DIRECT", (key, host))
            # Shared iCloud content hosts must reach GEOIP, independent of account region.
            self.assertEqual(match(s, "cvws.icloud-content.com", cn=True), "DIRECT")
            self.assertEqual(match(s, "cvws.icloud-content.com", cn=False), "PROXY")
            for host in ("appleid.cdn-apple.com", "unlisted.aaplimg.com",
                         "unlisted.apple.com", "unlisted.icloud.com"):
                self.assertEqual(match(s, host, cn=False), "PROXY", (key, host))

    def test_p0_exceptions_are_narrow(self):
        for text in self.cfg.values():
            for host in (
                "mask.icloud.com", "mask-h2.icloud.com", "mask-api.icloud.com",
                "gateway.icloud.com", "metrics.icloud.com", "gspe1-ssl.ls.apple.com",
                "chatgpt.com", "api.openai.com", "http-intake.logs.us5.datadoghq.com",
                "o1158394.ingest.us.sentry.io", "cdn.sift.com", "cdn.siftscience.com",
            ):
                self.assertEqual(match(text, host, cn=True), "PROXY", host)
        self.assertLessEqual(set(self.lock["stats"]["p0_ad_priority"]), {"metrics.icloud.com"})
        # Exercise collisions even when the current upstream drops a particular ad.
        prefix = self.cfg["standard"].split("# Advertising")[0]
        for host in ("siftedcentro.com", "sentrydramm.com",
                     "browser-http-intake.logs.datadoghq.com", "metrics.mzstatic.com",
                     "adx.hupu.com", "tad.suning.com"):
            fixture = prefix + f"DOMAIN-SUFFIX,{host},REJECT\nFINAL,PROXY\n"
            self.assertEqual(match(fixture, host, cn=True), "REJECT", host)

    def test_cn_expansion_boundaries(self):
        for s in self.cfg.values():
            products = b.section(s, "cn/products")
            self.assertEqual(len(products) + 8, self.lock["stats"]["cn_product_rules"])
            apex = b.domains(products, "DOMAIN")
            self.assertEqual(apex, set(self.lock["stats"]["business_apex"]))
            for h in (
                "z.ai",
                "klingai.com",
                "meta.law",
                "bytedance.net",
                "cdnmama.com",
                "authing.co",
                "aliapp.org",
                "zjcdn.com",
            ):
                self.assertEqual(match(s, h), "PROXY", h)
            for h in ("hupu.com", "fqnovel.com", "36kr.com", "suning.com"):
                if h in apex:
                    self.assertEqual(match(s, h), "DIRECT")
                    self.assertNotEqual(match(s, "not-approved." + h), "DIRECT")
            for h in ("c.mi.com", "global.market.xiaomi.com", "wetv.qq.com"):
                self.assertEqual(match(s, h, True), "PROXY", h)

    def test_standard_covers_lite_without_duplicates(self):
        standard = b.section(self.cfg["standard"], "Advertising")
        lite = b.section(self.cfg["lite"], "Advertising")
        suffix = b.domains(standard, "DOMAIN-SUFFIX")
        self.assertEqual(
            b.domains(standard, "DOMAIN"),
            {h for h in b.domains(lite, "DOMAIN") if not b.under(h, suffix)},
        )

    def test_types_and_counts(self):
        for key, s in self.cfg.items():
            ad = b.section(s, "Advertising")
            self.assertEqual(
                len(b.rows(s.split("[Rule]")[1])),
                self.lock["outputs"][key + ".conf"]["rules"],
            )
            self.assertEqual(len(ad), s.count(",REJECT"))
            if key == "lite":
                self.assertTrue(all(r.startswith("DOMAIN,") for r in ad))
            else:
                self.assertTrue(
                    all(
                        r.startswith(("IP-CIDR,", "DOMAIN-SUFFIX,", "DOMAIN,"))
                        for r in ad
                    )
                )
                self.assertTrue(
                    all(r.endswith(",no-resolve") for r in ad if r.startswith("IP-"))
                )


class Updates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # No external data or network needed. Fixture keeps real counts and parser formats.
        spec = b.tomllib.loads((b.POLICY / "cn.toml").read_text())
        fly = {}
        fast = set(spec["felix"])
        for group in ("primary", "dual", "apex"):
            for name, items in spec[group].items():
                fly[name] = fly.get(name, "") + "\n".join(items) + "\n"
                if group != "primary":
                    fast.update(items)
        fly["xiaomi"] += "c.mi.com @!cn\n"
        fly["geolocation-cn"] += "".join(
            "include:" + g + " @-!cn\n" for g in sorted(fly) if g != "geolocation-cn"
        )
        for g in (
            "geolocation-!cn",
            "category-ai-!cn",
            "category-ai-cn",
            "category-ads-all",
            "category-ads-and-telemetry",
            "category-httpdns-cn",
            "category-cdn-cn",
            "category-cdn-!cn",
            "anthropic",
            "meta-ai",
            "apple-intelligence",
            "telegram",
            "openai",
        ):
            fly[g] = fly.get(g, "") + "# Empty synthetic catalog\n"
        fast.update("test" + str(i) + ".example" for i in range(85000))
        cls.fast = fast
        cls.spec = spec
        cls.fly = fly
        cls.standard = (b.OUT / "standard.conf").read_text()
        cls.lite = (b.OUT / "lite.conf").read_text()
        cls.raw = {
            "felix": "".join("server=/" + h + "/1.1.1.1\n" for h in sorted(fast)),
            "v2fly": fly,
            "johnshall": "[Rule]\n"
            + "\n".join(
                r.replace(",no-resolve", "")
                for r in sorted(b.section(cls.standard, "Advertising"))
                if not r.startswith("DOMAIN,")
            )
            + "\n",
            "anti": "#TOTAL_LINES=80002\nDOMAIN-SUFFIX,doubleclick.net\nDOMAIN-SUFFIX,fresh.example\n"
            + "".join(f"DOMAIN-SUFFIX,ad{i}.example\n" for i in range(80000)),
            "awa": "#Total lines: 501\nDOMAIN,googleads.g.doubleclick.net\n"
            + "".join(f"DOMAIN,ad{i}.example\n" for i in range(500)),
        }

    def test_both_add_and_delete(self):
        old = b.render(self.raw)[0]
        tag = "DOMAIN-SUFFIX,fixture.example,REJECT"
        removed = next(
            h
            for h in b.section(self.standard, "Advertising")
            if h.startswith("DOMAIN-SUFFIX,") and "doubleclick" not in h
        )
        clean = {
            **self.raw,
            "johnshall": self.raw["johnshall"].replace(removed + "\n", tag + "\n"),
            "awa": self.raw["awa"].replace(
                "DOMAIN,ad4.example\n", "DOMAIN,fresh.example\n"
            ),
        }
        new = b.render(clean)[0]
        b.delta(old, new)
        self.assertIn(tag, new["standard"])
        self.assertNotIn(removed + "\n", new["standard"])
        self.assertIn("DOMAIN,fresh.example,REJECT", new["lite"])
        self.assertNotIn("DOMAIN,ad4.example,REJECT", new["lite"])

    def test_veto_does_not_copy_parent_or_retain_a_withdrawn_host(self):
        new = b.render(
            {
                **self.raw,
                "anti": self.raw["anti"].replace(
                    "DOMAIN-SUFFIX,ad4.example\n", "DOMAIN-SUFFIX,other.example\n"
                ),
            }
        )[0]
        for s in new.values():
            self.assertNotIn("DOMAIN,ad4.example,REJECT", s)
            self.assertNotIn("DOMAIN-SUFFIX,other.example,REJECT", s)
            self.assertIn("DOMAIN,ad5.example,REJECT", s)
        self.assertNotIn("DOMAIN-SUFFIX,doubleclick.net,REJECT", new["lite"])
        with self.assertRaises(ValueError):
            b.corroborated(set(), self.raw["anti"][:200])

    def test_brand_requires_two_sources_and_region(self):
        h = "dongchediassets.net"
        fly = dict(self.fly)
        fly["dongchedi"] += h + "\nother-example.com\n"
        fast = (
            self.raw["felix"]
            + f"server=/{h}/1.1.1.1\nserver=/other-example.com/1.1.1.1\n"
        )
        self.assertNotIn(h, b.domestic(self.raw["felix"], fly, self.spec)[0])
        direct, excepts, _ = b.domestic(fast, fly, self.spec)
        self.assertIn(h, direct)
        self.assertNotIn("other-example.com", direct)
        self.assertIn(("DOMAIN-SUFFIX", "c.mi.com"), excepts)
        fly["xiaomi"] = fly["xiaomi"].replace("c.mi.com @!cn", "")
        fly["dongchedi"] = (
            fly["dongchedi"]
            .replace(h + "\n", h + " @!cn\n")
            .replace("dcarapi.com\n", "")
        )
        direct, excepts, _ = b.domestic(fast, fly, self.spec)
        self.assertNotIn(h, direct)
        self.assertNotIn("dcarapi.com", direct)
        self.assertNotIn(("DOMAIN-SUFFIX", "c.mi.com"), excepts)
        self.assertNotIn(
            "dongchedi.com",
            b.domestic(
                fast.replace("server=/dongchedi.com/1.1.1.1\n", ""), fly, self.spec
            )[0],
        )

    def test_expanded_app_eligibility_and_retraction(self):
        def chosen(text, fly, ads=()):
            return b.domestic(text, fly, self.spec, ads)[0]

        fast = self.raw["felix"]
        fly = dict(self.fly)
        self.assertIn("huazhu.com", chosen(fast, fly))
        self.assertNotIn(
            "huazhu.com", chosen(fast.replace("server=/huazhu.com/1.1.1.1\n", ""), fly)
        )
        self.assertNotIn("huazhu.com", chosen(fast, fly, {"ad.huazhu.com"}))
        for source in (
            "geolocation-!cn",
            "anthropic",
            "meta-ai",
            "category-ads-all",
            "category-cdn-cn",
            "category-ai-cn",
        ):
            with self.subTest(source=source):
                self.assertNotIn(
                    "huazhu.com", chosen(fast, {**fly, source: "child.huazhu.com"})
                )
        for row in (
            "huazhu.com @!cn",
            "huazhu.com @ads",
            "full:huazhu.com",
            "regexp:^huazhu[.]com$",
        ):
            changed = {
                **fly,
                "geolocation-cn": fly["geolocation-cn"].replace(
                    "huazhu.com\n", row + "\n"
                ),
            }
            self.assertNotIn("huazhu.com", chosen(fast, changed))
        self.assertIn("dcarapi.com", chosen(fast, fly))
        fly["geolocation-cn"] = fly["geolocation-cn"].replace(
            "include:dongchedi @-!cn\n", ""
        )
        self.assertNotIn("dcarapi.com", chosen(fast, fly))

    def test_apex_retraction_and_inheritance_errors(self):
        fly = dict(self.fly)
        fast = self.raw["felix"]
        direct, _, info = b.domestic(fast, fly, self.spec)
        self.assertNotIn("hupu.com", direct)
        self.assertIn("hupu.com", info["business_apex"])
        self.assertNotIn(
            "hupu.com",
            b.domestic(fast, fly, self.spec, {"hupu.com"})[2]["business_apex"],
        )
        self.assertNotIn(
            "hupu.com",
            b.domestic(fast.replace("server=/hupu.com/1.1.1.1\n", ""), fly, self.spec)[
                2
            ]["business_apex"],
        )
        for line in ("include:geolocation-cn", "include:not-a-real-file"):
            with self.assertRaises(ValueError):
                b.domestic(fast, {**fly, "geolocation-cn": line}, self.spec)

    def test_cn_guard_rejects_p0_parent_subdomain_and_keyword(self):
        for h in (
            "anthropic.com",
            "evil.claude.ai",
            "ecto1.ai",
            "push.apple.com",
            "apple.com",
            "siri.apple.com",
            "apple-intelligence-probe.example",
            "apple-relay.example",
        ):
            with self.subTest(domain=h), self.assertRaisesRegex(ValueError, "P0"):
                b.protect(b.service_rules(), "", {h}, set(), set(), set())

    def test_mass_domestic_withdrawal_rejected(self):
        original = {k: (b.OUT / (k + ".conf")).read_text() for k in b.NAMES}
        new = {**original}
        for r in sorted(b.section(original["standard"], "cn/products"))[:230]:
            new["standard"] = new["standard"].replace(r + "\n", "")
        with self.assertRaisesRegex(ValueError, "excessive churn"):
            b.delta(original, new)

    def test_truncation_and_tampering(self):
        with self.assertRaises(ValueError):
            b.parse_lite(self.raw["awa"] + "DOMAIN,foo.com\n")
        with self.assertRaises(ValueError):
            b.parse_ads("[Rule]\nDOMAIN-SUFFIX,a.com,REJECT")
        with self.assertRaises(ValueError):
            b.parse_ads(self.raw["johnshall"] + "FINAL,DIRECT\n")
        with self.assertRaises(ValueError):
            b.parse_ads(self.raw["johnshall"] + "IP-CIDR,8.8.8.8/8,REJECT\n")
        with self.assertRaises(ValueError):
            b.domestic(self.raw["felix"], {}, self.spec)
        with self.assertRaises(ValueError):
            b.domestic("", self.fly, self.spec)

    def test_priority_and_protected_media_fail_closed(self):
        for h in (
            "anthropic.com",
            "muse.ai",
            "push.apple.com",
            "siri.apple.com",
            "guzzoni.apple.com",
            "p3-tt.byteimg.com",
            "aliapp.org",
        ):
            with self.subTest(h=h), self.assertRaises(ValueError):
                b.render(
                    {
                        **self.raw,
                        "johnshall": self.raw["johnshall"]
                        + f"DOMAIN-SUFFIX,{h},REJECT\n",
                    }
                )

    def test_noop_and_failure_never_edit_committed(self):
        before = b.read(b.OUT)[0]
        with patch.object(
            b, "generate", return_value={**before, "manifest.json": b"new lock only"}
        ):
            self.assertEqual(b.plan(b.OUT, {}, {}), {})
        with self.assertRaises(ValueError):
            b.plan(b.OUT, {**self.raw, "johnshall": ""}, {})
        self.assertEqual(before, b.read(b.OUT)[0])

    def test_readme_rejects_missing_or_duplicate_counts(self):
        files, _ = b.read(b.OUT)
        template = (b.ROOT / "README.md").read_text()
        mark = "<!--count:standard.total-->"
        for bad in (template.replace(mark, ""), template + mark + "0"):
            with self.assertRaisesRegex(ValueError, "README counter"):
                b.counted_readme(files, bad)

    def test_lite_change_stages_all_singles_and_rejects_corruption(self):
        before, manifest = b.read(b.OUT)
        candidate = dict(before)
        for name in b.CONFIGS:
            if name == "standard.conf":
                continue
            payload = candidate[name].replace(
                b"# Advertising\n", b"# Advertising\nDOMAIN,added.example,REJECT\n"
            )
            candidate[name] = payload
            info = manifest["outputs"][name]
            info.update(
                bytes=len(payload), sha256=b.digest(payload), rules=info["rules"] + 1
            )
        manifest["stats"]["lite_exact"] += 1
        candidate["manifest.json"] = json.dumps(manifest).encode()
        with tempfile.TemporaryDirectory() as temp:
            stage = Path(temp) / "candidate"
            with (
                patch.object(b, "load", return_value=({}, {})),
                patch.object(b, "generate", return_value=candidate),
                patch("sys.argv", ["build.py", "update", "--out", str(stage)]),
            ):
                b.main()
            self.assertEqual(b.read(stage)[0], candidate)
            stats = (stage / "README.md").read_text()
            for key in b.CONFIGS:
                count = manifest["outputs"][key]["rules"]
                name = Path(key).stem
                self.assertIn(f"<!--count:{name}.total-->{count:,}", stats)
            self.assertEqual(
                b.counted_readme(before, stats), (b.ROOT / "README.md").read_text()
            )
            (stage / "single/claude.conf").write_bytes(b"corrupt")
            with self.assertRaisesRegex(ValueError, "corrupt single/claude"):
                b.read(stage)
        self.assertEqual(b.read(b.OUT)[0], before)

    def test_reject_paired_mass_replacement(self):
        originals = {k: (b.OUT / (k + ".conf")).read_text() for k in b.NAMES}
        tampered = {
            **originals,
            "lite": originals["lite"].replace(",REJECT", ".example,REJECT"),
        }
        with self.assertRaises(ValueError):
            b.delta(originals, tampered)

    def test_address_change_limits(self):
        b.verify_ips(set(), {"IP-CIDR,9.9.9.2/32,REJECT,no-resolve"})
        b.verify_ips({"IP-CIDR,9.9.9.0/24,REJECT,no-resolve"}, set())
        with self.assertRaises(ValueError):
            b.verify_ips(set(), {"IP-CIDR,9.9.9.0/24,REJECT,no-resolve"})
        with self.assertRaises(ValueError):
            b.verify_ips({"IP-CIDR,9.9.8.0/22,REJECT,no-resolve"}, set())

    def test_locked_cache_integrity(self):
        lock = b.read(b.OUT)[1]["inputs"]
        with tempfile.TemporaryDirectory() as tmp:
            for key, v in lock.items():
                (Path(tmp) / (key + "-" + v["revision"])).write_bytes(b"invalid")
            with self.assertRaises(ValueError):
                load(tmp, lock, True)


class Migration(unittest.TestCase):
    def test_subscription_links_and_legacy_paths(self):
        doc = (b.ROOT / "README.md").read_text()
        base = "https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/beta/"
        self.assertNotIn(base.replace("/beta/", "/main/"), doc)
        for name in b.CONFIGS:
            self.assertIn(base + name, doc)
            self.assertTrue(
                (b.ROOT / "assets/qr" / (Path(name).stem + ".png")).is_file()
            )
        for key in ("all", *b.SERVICES):
            self.assertIn(base + "lists/" + key + ".list", doc)
            path = b.ROOT / "configs" / ("sr_top500_whitelist_ad_" + key + ".conf")
            rules = b.rows(
                path.read_text().split("[Rule]")[1].split("[URL Rewrite]")[0]
            )
            self.assertEqual(rules[-1], "FINAL,PROXY")
            self.assertEqual(rules.count("FINAL,PROXY"), 1)
        self.assertNotIn("/v2/v2/beta/", doc)
        self.assertTrue(doc.startswith("> [!NOTE]"))
