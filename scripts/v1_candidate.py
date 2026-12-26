"""Build the six V1 configs from the legacy checkout without touching either branch."""

import datetime as dt
from pathlib import Path
import re
import sys

legacy = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(legacy / "scripts"))
import patch_johnshall as v1

out = Path(sys.argv[2]) / "configs"
out.mkdir(parents=True)
now = dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
base = v1.fetch_upstream()
names = {"all", "siri2", "siri3", "muse", "telegram", "claude"}
if {item["list"].stem for item in v1.TARGETS} != names or len(v1.TARGETS) != 6:
    raise ValueError("V1 target set changed")


def rules(text):
    block = text.split("[Rule]", 1)[1].split("[URL Rewrite]", 1)[0]
    return [
        x.strip() for x in block.splitlines() if x.strip() and not x.startswith("#")
    ]


for item in v1.TARGETS:
    filename = "sr_top500_whitelist_ad_" + item["list"].stem + ".conf"
    old = (legacy / "configs" / filename).read_text()
    overlay = v1.load_ai_rules(item["list"])
    new = v1.patch(base, overlay, now, item["title"])
    before, after = rules(old), rules(new)
    if (
        after[-1] != "FINAL,PROXY"
        or sum(r.startswith("FINAL,") for r in after) != 1
        or after[: len(overlay.splitlines())] != overlay.splitlines()
        or len(set(after) ^ set(before)) > len(before) * 0.10
        or abs(len(after) - len(before)) > len(before) * 0.10
    ):
        raise ValueError("Check V1 scope, priority or fallback: " + filename)
    if re.findall(r"^\[.+\]$", new, re.M) != [
        "[General]",
        "[Rule]",
        "[URL Rewrite]",
        "[MITM]",
    ]:
        raise ValueError("Unexpected V1 sections")
    # Ignore timestamp-only refreshes. Review changes outside the public ad block.
    if (
        new.split("[General]")[1].split("[Rule]")[0]
        != old.split("[General]")[1].split("[Rule]")[0]
    ):
        raise ValueError("V1 network settings changed")
    if new.split("[URL Rewrite]")[1] != old.split("[URL Rewrite]")[1]:
        raise ValueError("V1 rewrite or MITM change")
    if before == after:
        new = old
    print(filename, "rules", len(after), "delta", len(after) - len(before))
    (out / filename).write_text(new)
