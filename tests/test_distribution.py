import json
import unittest

from v2.qr_codes import targets
from v2.routes.compiler import ROOT, BETA, BASE, MODULES
from v2.routes.sources import sha


class Distribution(unittest.TestCase):
    def test_github_paths(self):
        self.assertEqual(
            BASE,
            "https://raw.githubusercontent.com/byx020119/Shadowrocket-ADBlock-Rules-AI/v2/v2/beta/",
        )
        readme = (ROOT.parent / "README.md").read_text()
        links = json.loads((ROOT / "qr/links.json").read_text())
        self.assertEqual(set(links), set(MODULES) | {"standard", "routing"})
        self.assertEqual(set(links), set(targets()))
        for name, url in targets().items():
            with self.subTest(name=name):
                item = links[name]
                self.assertEqual(item["url"], url)
                self.assertEqual(item["payload"], "shadowrocket://config/add/" + url)
                self.assertEqual(
                    item["sha256"], sha((ROOT / f"qr/{name}.png").read_bytes())
                )
                if name in ("standard", "routing"):
                    self.assertEqual(
                        item["url_png_sha256"],
                        sha((ROOT / f"qr/{name}-url.png").read_bytes()),
                    )
                    self.assertIn(f"v2/qr/{name}-url.png", readme)
                self.assertIn(url, readme)
                self.assertIn(f"v2/qr/{name}.png", readme)
                self.assertTrue((BETA / url.removeprefix(BASE)).is_file())
        for name in (*MODULES, "all"):
            self.assertIn(f"{BASE}lists/{name}.list", readme)
        self.assertNotIn("qrserver.com", readme)

    def test_ci_is_read_only(self):
        workflows = ROOT.parent / ".github/workflows"
        for path in [*workflows.glob("*.yml"), *workflows.glob("*.yaml")]:
            text = path.read_text()
            self.assertIn("contents: read", text)
            self.assertNotIn("git push", text)
            self.assertNotIn("contents: write", text)
            self.assertNotIn("pull_request_target", text)

    def test_ship_only_public_files(self):
        for p in BETA.rglob("*"):
            if p.is_file():
                self.assertTrue(
                    p.suffix in (".conf", ".json", ".list", ".txt")
                    or p.name == "NOTICE",
                    p,
                )
                for marker in (
                    "/Users/",
                    "wxid_",
                    "?clientip=",
                    "[Proxy]",
                    "[MITM]",
                    "[URL Rewrite]",
                    "[Script]",
                ):
                    self.assertNotIn(marker, p.read_text())
