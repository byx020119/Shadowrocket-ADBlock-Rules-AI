"""Domestic app coverage and its boundaries. All requests are synthetic."""

import unittest

from v2.routes.compiler import MODULES, ROOT, TAIL, compile_beta, validate
from v2.routes.model import Rule, entries, explain
from v2.routes.sources import product


class Domestic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.build = compile_beta()
        cls.profiles = {
            p: cls.build.rules(p) for p in ("standard", "routing", *MODULES)
        }

    def test_product_paths_before_geoip(self):
        # Require domain decisions even for a simulated non-CN CDN IP.
        cases = {
            "tencent": "channels.weixin.qq.com work.weixin.qq.com res.wx.qq.com "
            "weixinbridge.com live.wxlivecdn.com v.qq.com y.qq.com img.weiyun.com "
            "cdn.meeting.tencent.com meeting.tencent.com qiyeweixin.com",
            "byte": "lf3-static.bytednsdoc.com lf3-infras.bytetos.com api.doupay.com "
            "render.ecombdpage.com v3-dy-o.zjcdn.com v5-dy-ov-experiment.zjcdn.com "
            "www.toutiao.com p3.douyinvod.com",
            "social": "sns.xhscdn.com xhsrcdn.com www.weibo.com passport.weibo.com "
            "video.weibocdn.com www.zhihu.com video.vzuu.com img2.doubanio.com",
            "media": "www.bilibili.com upos.bilivideo.com www.kuaishou.com "
            "api.ksapisrv.com img.kwimgs.com www.iqiyi.com img.iqiyipic.com "
            "media.71edge.com www.youku.com img.ykimg.com www.mgtv.com static.hitv.com "
            "cdn.douyuscdn.com img.msstatic.com p1.music.126.net audio.kugouaudio.com",
            "commerce": "gw.alipayobjects.com cdn.ynuf.aliapp.org www.goofish.com "
            "img.alicdn.com item.taobao.com m.jd.com img.360buyimg.com "
            "img.pddcdn.com p0.meituan.net img.elemecdn.com www.cainiao.com",
            "travel": "www.amap.com gaode.com map.autonavi.com img.didistatic.com "
            "dimg04.c-ctrip.com qunarcdn.com www.12306.cn",
            "storage": "pan.baidu.com d.baidupcs.com ndstatic.cdn.bcebos.com "
            "pan.quark.cn drive-pc.quark.cn www.alipan.com cdn.aliyundrive.net "
            "www.123pan.com statics.123957.com dl.115cdn.com cloud.189.cn",
            "office": "www.feishu.cn p1-hera.feishucdn.com www.dingtalk.com "
            "img.dingtalk.net www.wps.cn static.wpscdn.com docs.qq.com",
            "ai": "www.doubao.com img.doubaocdn.com api.deepseek.com chat.deepseek.com "
            "static.yuanbao.tencent.com hunyuan.tencent.com www.qianwen.com "
            "qianwen-portal-cdn.tongyi.com kimi.moonshot.cn www.kimi.com",
            "finance": "www.icbc.com.cn www.cmbchina.com www.ccb.com www.psbc.com "
            "www.cebbank.com www.webank.com www.95516.com www.chinapay.com "
            "quote.eastmoney.com img.dfcfw.com www.xueqiu.com",
            "operators": "www.10086.cn www.chinamobile.com www.10010.com "
            "www.chinaunicom.com www.189.cn",
        }
        for profile, rules in self.profiles.items():
            for group, names in cases.items():
                for host in names.split():
                    with self.subTest(profile=profile, group=group, host=host):
                        hit = explain(rules, host, country="SG", ip="203.0.113.8")
                        self.assertEqual(hit["action"], "DIRECT", hit)
                        self.assertTrue(hit["rule"].startswith("DOMAIN"), hit)

    def test_shared_hosts_are_exact_and_unknown_addresses_keep_the_tail(self):
        exact = [r for r in self.build.cn if r.source in {"cn/hosts", "cn/media"}]
        self.assertTrue(exact)
        cases = (
            "aliapp.org umdc.aliapp.org other.ynuf.aliapp.org "
            "zjcdn.com v123-dy-o.zjcdn.com tencent.com cloud.tencent.com "
            "example.myqcloud.com example.tencent-cloud.net other.cdn.bcebos.com "
            "unrelated.aliyuncs.com unrelated.aliyun.com other.bytecdn.com "
            "notdoupay.com bytetos.com.example fakebytednsdoc.com "
            "119.28.28.88 163.181.82.1"
        ).split()
        for r in exact:
            self.assertEqual(r.kind, "DOMAIN")
            cases.append("other." + r.value)
            self.assertEqual(
                explain(self.profiles["standard"], r.value)["rule"], r.line
            )
        for profile in ("standard", "routing"):
            for host in cases:
                rules = self.profiles[profile]
                self.assertEqual(explain(rules, host)["action"], "UNRESOLVED", host)
                ip = None if host[0].isdigit() else "203.0.113.8"
                for country, expected in (("CN", TAIL[0]), ("SG", TAIL[1])):
                    hit = explain(rules, host, country=country, ip=ip)
                    self.assertEqual(hit["rule"], expected, host)

    def test_regional_exceptions_and_overseas_siblings(self):
        for profile in ("standard", "routing"):
            rules = self.profiles[profile]
            for host in (
                "wetv.qq.com sub.wetv.qq.com tiktok.com bilibili.tv rednote.com "
                "hk.weibo.com sg.weibo.com overseas.weibo.com my.weibo.com "
                "th.weibo.com tw.weibo.com us.weibo.com speedtest.hk.chinamobile.com "
                "speedtestbb.hk.chinamobile.com"
            ).split():
                hit = explain(rules, host, "CN", ip="203.0.113.8")
                self.assertEqual(hit["source"], "overseas", host)
                self.assertEqual(hit["action"], "PROXY", host)
            for host in (
                "iq.com larksuite.com qwen.ai kimi.ai moonshot.ai coze.com "
                "didiglobal.com trip.com ak-s.tripcdn.com kwai.com alipay.hk "
                "unionpayintl.com aliexpress.com tenpayglobal.com"
            ).split():
                hit = explain(rules, host, "SG", ip="203.0.113.8")
                self.assertEqual(hit["action"], "PROXY", host)

    def test_no_unapproved_overseas_exception(self):
        parent = Rule.parse("DOMAIN-SUFFIX,weibo.com", "DIRECT", "test")
        child = Rule.parse("DOMAIN-SUFFIX,news.weibo.com", "PROXY", "test")
        with self.assertRaisesRegex(ValueError, "unreviewed overseas"):
            validate([], [], [], [child], [parent], set())
        with self.assertRaisesRegex(ValueError, "missing overseas"):
            validate([], [], [], [], [parent], {"us.weibo.com"})

    def test_tagged_foreign_hosts_cannot_be_silently_directed(self):
        for name in self.build.lock:
            if name.startswith("v2fly/"):
                _, foreign = product((ROOT / "vendor" / name).read_text())
                for host in foreign:
                    hit = explain(self.profiles["standard"], host)
                    self.assertNotEqual(hit["action"], "DIRECT", (name, hit))

    def test_service_precedence_in_every_emitted_configuration(self):
        for profile, rules in self.profiles.items():
            key = profile if profile in MODULES else "all"
            path = (f"single/{profile}" if profile in MODULES else profile) + ".conf"
            lines = list(entries((ROOT / "beta" / path).read_text().split("[Rule]")[1]))
            prefix = self.build.local + self.build.sets[key]
            self.assertEqual(lines[: len(prefix)], [r.line for r in prefix], profile)
            self.assertEqual(lines[-2:], list(TAIL))
            self.assertEqual(lines[:-2], [r.line for r in rules], profile)

    def test_domestic_cannot_capture_protected_services(self):
        for parent in ("anthropic.com", "meta.com", "apple.com", "cloudflare.com"):
            broad = Rule.parse("DOMAIN-SUFFIX," + parent, "DIRECT", "test")
            with self.assertRaisesRegex(ValueError, "P0 conflict"):
                validate([], self.build.sets["all"], [], [], [broad], set())
