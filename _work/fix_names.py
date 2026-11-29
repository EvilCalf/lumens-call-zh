r"""Hand-picked name replacements in the given tables' translations (the game's bosses and unlock items, quoted
game cards), for the ones the other tools do not catch.

    python\python.exe _work\fix_names.py ui common
"""
import json, re, sys

ROOT = r"d:\Games\lumens-call\zh-patch"
sys.path.insert(0, ROOT)
sys.path.insert(0, ROOT + r"\_work")
from lumens_zh import tables
from short_names import table_path

known = {**tables.load("content"), **tables.load("ui"), **tables.load("host")}


def own(en):
    return "「" + known[en] + "」"


FIXES = [
    (r"Forbidden Sage", own("Forbidden Sage")),
    (r"Viktor Nether", own("Viktor Nether")),
    (r"(?:「艾克佐迪亚」|Exodia) ?I: The Head", own("Exodia I: The Head")),
    (r"'Gearwright Overseer'", own("Gearwright Overseer")),
    (r"'Brass Vambrace'", own("Brass Vambrace")),
    (r"'Starfall Archivist'", own("Starfall Archivist")),
    (r"Big Starfall Archivist", "【巨大】" + own("Starfall Archivist")),
    (r"Glider #2", "「高速疾行机人 滑翔骑手2飞镖式」"),
]
if known.get("Exodia II: The Arms"):
    FIXES.append((r"(?:「艾克佐迪亚」|Exodia) ?II: The Arms", own("Exodia II: The Arms")))
SPACE = re.compile(r"(?<=[\u4e00-\u9fff，。；：、（）]) +(?=[「【])|(?<=」) +(?=[\u4e00-\u9fff，。；：、（）])")
CJK = re.compile(r"[\u4e00-\u9fff]")

for name in sys.argv[1:]:
    path = table_path(name)
    data = json.loads(path.read_text(encoding="utf-8"))
    n = 0
    for en, zh in data.items():
        if not isinstance(zh, str) or not CJK.search(zh) or en in known and known[en] == zh and len(en) < 40:
            continue
        new = zh
        for pat, repl in FIXES:
            new = re.sub(pat, lambda m: repl, new)
        new = SPACE.sub("", new)
        if new != zh:
            data[en] = new
            n += 1
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="")
    print(path.name, n)
