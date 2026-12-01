import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lumens_zh import dicts
from lumens_zh.zh_hook import Translator


class SystemStringsTest(unittest.TestCase):
    def test_prompt_translation_uses_text_and_keeps_option_order(self):
        labels = ["Add the card(s) to your hand", "Send the card(s) to the GY", "A new option"]
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "strings.conf"
            config.write_text("\n".join(f"!system {number} {label}"
                                        for number, label in zip((575, 1117, 573), labels, strict=True)),
                              encoding="utf-8")
            exact, templates = dicts.system_strings()
            options = [{"option_id": str(i), "label": text}
                       for i, text in enumerate(dicts.system_sources(config))]
        tr = Translator({"system": exact, "templates": templates, "skip_keys": ["kind"]})
        prompt = {"prompt_id": "resolve-1", "kind": "option", "options": options}
        self.assertEqual(tr.walk(prompt)["options"], [
            {"option_id": "0", "label": "加入手卡"},
            {"option_id": "1", "label": "送去墓地"},
            {"option_id": "2", "label": "A new option"},
        ])
        self.assertEqual(tr.text('Use the effect of "Foo" from [Bar]?'), '要从【Bar】发动「Foo」的效果吗？')

    def test_card_effect_labels_skip_empty_database_slots(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            en_dir = root / "en"
            en_dir.mkdir()
            zh_path = root / "zh.cdb"
            columns = ", ".join(f"{name} text" for name in dicts._EFFECT_COLUMNS)
            rows = [
                (en_dir / "cards.cdb", ["Destroy that opponent's battling monster", "", "Special Summon this card"]),
                (zh_path, ["", "破坏对方怪兽", "特殊召唤这张卡"]),
            ]
            for path, labels in rows:
                with sqlite3.connect(path) as con:
                    con.execute(f"create table texts (id integer, name text, desc text, {columns})")
                    con.execute("insert into texts (id, name, desc, str1, str2, str3) values (1, 'Card', '', ?, ?, ?)",
                                labels)
                con.close()
            with patch.object(dicts, "ZH_CDB", zh_path):
                _, texts = dicts.card_dicts(en_dir)
        self.assertEqual(texts["Destroy that opponent's battling monster"], "破坏对方怪兽")
        self.assertEqual(texts["Special Summon this card"], "特殊召唤这张卡")


if __name__ == "__main__":
    unittest.main()
