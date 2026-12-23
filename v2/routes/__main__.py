"""Project CLI. Only 'refresh --report-only' uses the network."""

from __future__ import annotations

import argparse
import difflib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.error import URLError

from .compiler import BETA, ROOT, MODULES, compile_beta
from .model import check, explain, entries
from .sources import dumps, refresh, sha


def verify(folder, files):
    actual = {
        p.relative_to(folder).as_posix()
        for p in folder.rglob("*")
        if p.is_file() and p.name != ".DS_Store"
    }
    check(
        actual == set(files),
        f"unexpected or missing files: {sorted(actual ^ set(files))}",
    )
    for key, data in files.items():
        path = folder / key
        check(not path.is_symlink() and path.read_bytes() == data, f"stale file: {key}")


def persist(folder, files):
    """Validate everything before swapping. Refuse to clobber unrelated files."""
    check(not folder.is_symlink(), "refusing symlinked destination")
    if folder.exists():
        for p in folder.rglob("*"):
            check(
                not p.is_symlink()
                and (
                    p.is_dir()
                    or p.relative_to(folder).as_posix() in files
                    or p.name == ".DS_Store"
                ),
                f"unexpected file, refusing replacement: {p}",
            )
    folder.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder.parent) as tmp:
        new = Path(tmp) / "new"
        old = Path(tmp) / "previous"
        for key, data in files.items():
            dest = new / key
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        verify(new, files)
        if folder.exists():
            folder.rename(old)
        try:
            new.rename(folder)
        except BaseException:
            if old.exists():
                old.rename(folder)
            raise


def diagnostic(base):
    """Produce V1 plus exactly one insertion. Preserve all other original bytes."""
    anchors = [i for i, l in enumerate(base.splitlines(True)) if l.strip() == "[Rule]"]
    check(len(anchors) == 1, "need one [Rule] section")
    start = sum(map(len, base.splitlines(True)[: anchors[0] + 1]))
    b1 = [
        "DOMAIN-SUFFIX," + x + ",DIRECT"
        for x in "douyin.com douyincdn.com douyinpic.com douyinstatic.com douyinvod.com idouyinvod.com amemv.com".split()
    ]
    b2 = [l + ",DIRECT" for l in entries((ROOT / "policy/cn/media.list").read_text())]
    check(
        len(b2) == 2 and all(l.startswith("DOMAIN,") for l in b2),
        "B2 must use exactly two media hosts",
    )
    result = {}
    for name, block in (("B1", b1), ("B2", b2), ("B3", b1 + b2)):
        patch = f"# BEGIN local {name}\n" + "\n".join(block) + f"\n# END local {name}\n"
        result[name + ".conf"] = (base[:start] + patch + base[start:]).encode()
    return result


def delta(before, after):
    # Keep line order: identical sets with different precedence must produce a diff.
    return "\n".join(
        difflib.unified_diff(
            before.splitlines(),
            after.splitlines(),
            fromfile="base",
            tofile="candidate",
            lineterm="",
            n=1,
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build", help="offline and locked by default, writes v2/beta")
    p.add_argument(
        "--locked", action="store_true", help="explicitly request the default"
    )
    p.add_argument(
        "--offline", action="store_true", help="explicitly request the default"
    )
    sub.add_parser("verify", help="compare the entire beta tree to a clean build")
    p = sub.add_parser(
        "explain", help="static decision, without making a network request"
    )
    p.add_argument("target")
    p.add_argument(
        "--profile", choices=("standard", "routing", *MODULES), default="standard"
    )
    p.add_argument("--ip", help="known destination address, no DNS performed")
    p.add_argument(
        "--country",
        type=str.upper,
        help="user-supplied address country, no embedded GeoIP",
    )
    p.add_argument("--asn", type=int, help="user-supplied AS number")
    p = sub.add_parser("diff", help="compare local configuration files in order")
    p.add_argument("--base", type=Path, default=BETA / "routing.conf")
    p.add_argument("--candidate", type=Path, default=BETA / "standard.conf")
    p = sub.add_parser("refresh", help="read-only GitHub source delta, no updates")
    p.add_argument("--report-only", action="store_true", required=True)
    sub.add_parser(
        "diagnostics", help="write three local-only V1 variants under build/"
    )
    args = parser.parse_args()
    if args.cmd == "diff":
        print(delta(args.base.read_text(), args.candidate.read_text()))
    elif args.cmd == "refresh":
        print(dumps(refresh()), end="")
    elif args.cmd == "diagnostics":
        path = ROOT.parent / "configs/sr_top500_whitelist_ad_all.conf"
        persist(
            ROOT.parent / "build/diagnostics", diagnostic(path.read_bytes().decode())
        )
        print("build/diagnostics: B1 B2 B3 (local only)")
    else:
        compiled = compile_beta()
        if args.cmd == "explain":
            print(
                dumps(
                    explain(
                        compiled.rules(args.profile),
                        args.target,
                        args.country,
                        args.asn,
                        args.ip,
                    )
                ),
                end="",
            )
            return
        files = compiled.files()
        if args.cmd == "build":
            persist(BETA, files)
        verify(BETA, files)
        print(
            "Verified v2/beta:",
            len(files),
            "files. Manifest SHA-256:",
            sha(files["manifest.json"]),
        )
        print("Services:", json.loads(files["manifest.json"])["services"])


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, URLError) as exc:
        print("error:", exc, file=sys.stderr)
        sys.exit(1)
