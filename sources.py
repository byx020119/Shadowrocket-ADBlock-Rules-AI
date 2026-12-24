"""Fetch five immutable snapshots. External text is data, never executed."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import io, json, os, re, tarfile, time
from urllib.request import Request, urlopen
from pathlib import Path

SOURCES = {
    "anti": ("privacy-protection-tools/anti-AD", "master", "anti-ad-surge.txt"),
    "johnshall": (
        "Johnshall/Shadowrocket-ADBlock-Rules-Forever",
        "release",
        "sr_ad_only.conf",
    ),
    "awa": (
        "TG-Twilight/AWAvenue-Ads-Rule",
        "main",
        "Filters/AWAvenue-Ads-Rule-Surge-RULE-SET-Only.Ads.list",
    ),
    "felix": (
        "felixonmars/dnsmasq-china-list",
        "master",
        "accelerated-domains.china.conf",
    ),
    "v2fly": ("v2fly/domain-list-community", "master", "data/"),
}


def check(value, why):
    if not value:
        raise ValueError(why)


def digest(data):
    return sha256(data).hexdigest()


def fetch(url, limit=12_000_000):
    err = None
    for n in range(3):
        try:
            headers = {"User-Agent": "Shadowrocket-Routes/2"}
            if url.startswith("https://api.github.com/") and os.getenv("GH_READ_TOKEN"):
                headers["Authorization"] = "Bearer " + os.environ["GH_READ_TOKEN"]
            with urlopen(Request(url, headers=headers), timeout=35) as r:
                data = r.read(limit + 1)
                check(
                    r.status == 200 and 0 < len(data) <= limit,
                    "invalid response " + url,
                )
                return data
        except OSError as exc:
            err = exc
            if n < 2:
                time.sleep(2**n)
    raise err


def products(blob):
    data = {}
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as archive:
        size = 0
        for i, item in enumerate(archive):
            size += item.size
            check(i < 10000 and size < 32_000_000, "unexpected archive size")
            path = item.name.partition("/")[2]
            if item.isfile() and re.fullmatch(r"data/[^/]+", path):
                key = path[5:]
                check(key not in data, "duplicate product")
                data[key] = archive.extractfile(item).read()
    check(len(data) >= 1200, "incomplete v2fly snapshot")
    return data


def load(cache, lock=None, offline=False):
    check(not offline or lock, "offline requires lock")

    def one(key):
        repo, branch, path = SOURCES[key]
        if lock:
            rev = lock[key]["revision"]
        else:
            url = f"https://api.github.com/repos/{repo}/commits/{branch}"
            rev = json.loads(fetch(url))["sha"]
        check(re.fullmatch("[a-f0-9]{40}", rev), "invalid revision")
        url = (
            f"https://codeload.github.com/{repo}/tar.gz/{rev}"
            if key == "v2fly"
            else f"https://raw.githubusercontent.com/{repo}/{rev}/{path}"
        )
        target = Path(cache) / (key + "-" + rev)
        if target.exists() and lock:
            blob = target.read_bytes()
        else:
            check(not offline, "missing local snapshot " + key)
            blob = fetch(url)
        if key == "v2fly":
            data = products(blob)
            # Archive metadata may vary. Pin sorted product path and content hashes.
            checksum = digest(
                json.dumps(
                    {k: digest(v) for k, v in data.items()}, sort_keys=True
                ).encode()
            )
            result = {k: v.decode("utf-8-sig") for k, v in data.items()}
        else:
            checksum = digest(blob)
            result = blob.decode("utf-8-sig")
        meta = dict(repo=repo, revision=rev, path=path, sha256=checksum)
        if lock:
            check(meta == lock[key], "snapshot mismatch " + key)
        if not offline:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(blob)
        return key, result, meta

    with ThreadPoolExecutor(4) as pool:
        pairs = list(pool.map(one, SOURCES))
    return {k: v for k, v, _ in pairs}, {k: m for k, _, m in pairs}
