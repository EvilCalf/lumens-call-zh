"""Untranslated texts in batches for translators, and their translations back into the tables.

    python\\python.exe tools\\batches.py split <ui|content|host|effects> <max_chars> <tag>   untranslated texts
                                                                          -> _work/batches/<name>_<tag><nn>.json
    python\\python.exe tools\\batches.py merge                              _work/batches/*.out.json -> translations/
    python\\python.exe tools\\batches.py check                              per batch: how many are translated

A batch is a JSON list of English texts; a translator writes ``<batch>_a.out.json``, ``<batch>_b.out.json`` ...
each a JSON object {English: Chinese}.
"""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from lumens_zh import tables  # noqa: E402

B = os.path.join(ROOT, "_work", "batches")


def split(name, max_chars, tag):
    todo = [en for en, zh in tables.load(name).items() if not zh]
    os.makedirs(B, exist_ok=True)
    groups, cur, chars = [], [], 0
    for en in todo:
        if cur and chars + len(en) > max_chars:
            groups.append(cur)
            cur, chars = [], 0
        cur.append(en)
        chars += len(en)
    if cur:
        groups.append(cur)
    for n, part in enumerate(groups):
        with open(os.path.join(B, f"{name}_{tag}{n:02d}.json"), "w", encoding="utf-8") as f:
            json.dump(part, f, ensure_ascii=False, indent=0)
    print(name, len(todo), "texts", sum(map(len, todo)), "chars in", len(groups), "batches")


def _outputs(prefix):
    out = {}
    for f in sorted(glob.glob(os.path.join(B, prefix + "_*.out.json"))):
        try:
            out.update(json.load(open(f, encoding="utf-8")))
        except ValueError as e:
            print("unreadable", os.path.basename(f), e)
    return {en: zh for en, zh in out.items() if isinstance(zh, str) and zh.strip()}


def merge():
    for name in ("ui", "content", "host", "effects"):
        done = tables.update(name, _outputs(name))
        data = tables.load(name)
        print(name, "merged", done, "translated", sum(1 for v in data.values() if v), "/", len(data))


def check():
    for src in sorted(glob.glob(os.path.join(B, "*.json"))):
        if src.endswith(".out.json"):
            continue
        name = os.path.basename(src)[:-5]
        want = json.load(open(src, encoding="utf-8"))
        have = _outputs(name)
        got = sum(1 for w in want if w in have)
        print(f"{name}: {got}/{len(want)}" + ("" if got == len(want) else "  <-- missing"))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "split" and len(sys.argv) == 5:
        split(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif cmd == "merge":
        merge()
    elif cmd == "check":
        check()
    else:
        print(__doc__)
