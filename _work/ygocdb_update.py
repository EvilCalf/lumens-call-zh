r"""Bring _work\ygocdb up to date from ygocdb.com (百鸽): cards.zip → _work\ygocdb-cards.zip and
_work\ygocdb\cards.json. Kept as they were when the site cannot be reached or the download is not a full card list.

    python\python.exe _work\ygocdb_update.py

Then rerun what is built from it: fields_from_desc.py --write, align_names.py, name_index.py (PIPELINE.md).
"""
import hashlib, io, json, sys, urllib.request, zipfile

ROOT = r"d:\Games\lumens-call\zh-patch"
URL = "https://ygocdb.com/api/v0/cards.zip"
MD5_URL = URL + ".md5"
ZIP = ROOT + r"\_work\ygocdb-cards.zip"
JSON = ROOT + r"\_work\ygocdb\cards.json"
HEADERS = {"User-Agent": "lumens-call-zh-patch"}
TIMEOUT_S = 60


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=TIMEOUT_S) as r:
        return r.read()


def main():
    try:
        old = open(ZIP, "rb").read()
    except OSError:
        old = b""
    try:
        remote_md5 = get(MD5_URL).decode("ascii", "replace").strip().strip('"').lower()
    except Exception:
        remote_md5 = ""
    if old and remote_md5 and hashlib.md5(old).hexdigest() == remote_md5:
        print("ygocdb：已是最新。")
        return 0
    try:
        data = get(URL)
    except Exception as e:
        print(f"ygocdb：下载失败（{type(e).__name__}: {e}），保留本地版本。")
        return 1
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            name = next(n for n in z.namelist() if n.endswith(".json"))
            raw = z.read(name)
        cards = json.loads(raw)
        if len(cards) < 10000 or "cn_name" not in next(iter(cards.values())):
            raise ValueError(f"only {len(cards)} cards")
    except Exception as e:
        print(f"ygocdb：下载的文件不完整（{e}），保留本地版本。")
        return 1
    before = 0
    try:
        before = len(json.load(open(JSON, encoding="utf-8")))
    except (OSError, ValueError):
        pass
    for path, content in ((ZIP, data), (JSON, raw)):
        with open(path + ".part", "wb") as f:
            f.write(content)
    import os
    os.replace(ZIP + ".part", ZIP)
    os.replace(JSON + ".part", JSON)
    print(f"ygocdb：已更新，{before} → {len(cards)} 张卡。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
