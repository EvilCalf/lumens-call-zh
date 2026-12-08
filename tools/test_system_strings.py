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
    def test_cheat_engine_line_translates_inserted_motif(self):
        entries = dicts.load_translations('host')
        entries.update(dicts.load_translations('common'))
        exact, templates = dicts.split_templates(entries)
        names = {'Geargiano Mk-II': '齿轮齿轮人 Mk-2',
                 'Karakuri Watchdog mdl 313 "Saizan"': '机巧守卫 三一三',
                 'Gem-Knight Pearl': '宝石骑士·珍珠'}
        tr = Translator({'exact': exact, 'templates': templates, 'names': names})
        line = ('Geargiano Mk-II and Karakuri Watchdog mdl 313 "Saizan" strike as one, '
                'twice the engine in a single blow: Gem-Knight Pearl gains 600 ATK until the End Phase!')
        result = tr.text(line)
        self.assertIn('双倍的引擎', result)
        self.assertNotIn('engine', result)
        self.assertEqual(tr.text('Engine Ascension'), '引擎升腾')

    def test_cheat_return_line_translates_each_card_name(self):
        common = dicts.load_translations('common')
        exact, templates = dicts.split_templates(common)
        names = {'Gem-Knight Pearl': '宝石骑士·珍珠', 'Mirror Force': '神圣防护罩-反射镜力-',
                 'Call of the Haunted': '活死人的呼声'}
        tr = Translator({'exact': exact, 'templates': templates, 'names': names})
        line = ("My Gem-Knight Pearl buries Mirror Force's destruction under the field and lets it erupt, "
                "turning it into a hook: Call of the Haunted comes back from my Graveyard to my hand!")
        self.assertEqual(tr.text(line), '我的宝石骑士·珍珠把神圣防护罩-反射镜力-的破坏之力埋入场下，'
                         '再让它喷发，化为钩索：活死人的呼声从我的墓地回到手卡！')

    def test_tide_shackles_boss_line_translates_card_names(self):
        exact, templates = dicts.split_templates(dicts.load_translations('host'))
        names = {'Ocean Dragon Lord - Kairyu-Shin': '海龙神-利维坦',
                 'Compulsory Evacuation Device': '强制脱出装置', 'Ryzeal Duo Drive': '雷火沸动油电双动机'}
        tr = Translator({'exact': exact, 'templates': templates, 'names': names})
        line = ("My Ocean Dragon Lord - Kairyu-Shin drags the pull of Compulsory Evacuation Device down into "
                "the depths, turning it into shackles: your Ryzeal Duo Drive is bound and can't attack "
                "until the end of your next turn!")
        self.assertEqual(tr.text('Tide Shackles'), '潮汐枷锁')
        self.assertEqual(tr.text(line), '我的海龙神-利维坦将强制脱出装置的牵引之力拖入海底，化作束缚的枷锁：'
                         '你的雷火沸动油电双动机被锁住，直到你的下个回合结束都不能攻击！')

    def test_zeus_effect_span_maps_to_correct_chinese_paragraph(self):
        original = 'Summon. (Quick Effect): You can detach 2 materials; send all other cards to the GY. Other effect.'
        translated = '召唤说明。\n①：取除素材，送去墓地。\n②：补充素材。'
        start = original.index('(Quick Effect)')
        end = original.index(' Other effect.')
        tr = Translator({'exact': {original: translated}, 'skip_keys': ['kind']})
        prompt = {'prompt_id': 'x', 'kind': 'option',
                  'card': {'name': 'Divine Arsenal AA-ZEUS - Sky Thunder', 'text': original},
                  'options': [{'label': 'send', 'effect_span': {'start': start, 'end': end}}]}
        result = tr.walk(prompt)
        span = result['options'][0]['effect_span']
        self.assertEqual(translated[span['start']:span['end']], '①：取除素材，送去墓地。')
        prompt['options'][0]['effect_span'] = {'start': 0, 'end': 7}
        self.assertIsNone(tr.walk(prompt)['options'][0]['effect_span'])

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
