"""The translation tables in ``translations/``: ``ui.json``, and the content texts split by category into
``translations/content/<category>.json`` (``_unused.json``: finished translations of texts the game no longer
has, kept in case they come back)."""
import json

from .paths import ROOT

TRANSLATIONS = ROOT / "translations"
CONTENT_DIR = TRANSLATIONS / "content"
UNUSED = "_unused"


def category(rel):
    """The table a content file's texts go to: ``game/relics.json`` → relics, ``game/dialogue/x.json`` →
    dialogue, ``puzzles/x.json`` → puzzles."""
    parts = rel.replace("\\", "/").split("/")
    if parts[0] == "game":
        parts = parts[1:]
    return parts[0] if len(parts) > 1 else parts[0].removesuffix(".json")


def _read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def _write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="")


def files(name):
    """The files of table ``name``: content's per-category files (and the old single file if still there)."""
    if name == "content":
        out = sorted(CONTENT_DIR.glob("*.json"))
        legacy = TRANSLATIONS / "content.json"
        return out + ([legacy] if legacy.is_file() else [])
    return [TRANSLATIONS / f"{name}.json"]


def load(name):
    """Every entry of table ``name``, translated or not: {English: Chinese or ""}."""
    out = {}
    for path in files(name):
        for en, zh in _read(path).items():
            if zh or en not in out:
                out[en] = zh
    return out


def update(name, translations):
    """Put ``translations`` ({English: Chinese}) into the files that hold those texts. Returns how many."""
    done = 0
    for path in files(name):
        data = _read(path)
        hits = {en: zh for en, zh in translations.items() if en in data}
        if hits:
            data.update(hits)
            _write(path, data)
            done += len(hits)
    return done


def save_content(by_category):
    """Rewrite the content tables from ``by_category`` ({category: [English, ...]} in game order), keeping
    every finished translation. Returns {category: (entries, new)}."""
    old = load("content")
    seen, report = set(), {}
    for cat, texts in sorted(by_category.items()):
        data = {}
        for en in texts:
            if en not in seen:
                seen.add(en)
                data[en] = old.get(en, "")
        _write(CONTENT_DIR / f"{cat}.json", data)
        report[cat] = (len(data), sum(1 for en in data if en not in old))
    unused = {en: zh for en, zh in old.items() if en not in seen and zh}
    _write(CONTENT_DIR / f"{UNUSED}.json", unused)
    for path in CONTENT_DIR.glob("*.json"):
        if path.stem not in by_category and path.stem != UNUSED:
            path.unlink()  # a category the game no longer has: its finished texts are in _unused
    legacy = TRANSLATIONS / "content.json"
    if legacy.is_file():
        legacy.unlink()  # moved into content/
    return report
