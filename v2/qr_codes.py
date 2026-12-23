"""Regenerate offline QR images after a path change. Requires segno 1.6.6."""

from __future__ import annotations
from pathlib import Path
import json

from .routes.compiler import BASE, BETA
from .routes.sources import dumps, sha
from .routes.model import ROOT


def targets():
    files = json.loads((BETA / "manifest.json").read_text())["files"]
    return {Path(name).stem: BASE + name for name in files if name.endswith(".conf")}


def write():
    import segno

    info = {}
    directory = ROOT / "qr"
    directory.mkdir(exist_ok=True)
    for name, url in targets().items():
        payload = "shadowrocket://config/add/" + url
        path = directory / f"{name}.png"
        segno.make_qr(payload, error="m", boost_error=False).save(
            path, scale=9, border=4
        )
        info[name] = {"payload": payload, "url": url, "sha256": sha(path.read_bytes())}
        if name in {"standard", "routing"}:
            raw = directory / f"{name}-url.png"
            segno.make_qr(url, error="m", boost_error=False).save(
                raw, scale=9, border=4
            )
            info[name]["url_png_sha256"] = sha(raw.read_bytes())
    (directory / "links.json").write_text(dumps(info))


if __name__ == "__main__":
    write()
