# _work：翻译维护工具

在 `zh-patch` 目录下运行（`python\python.exe _work\<脚本>`）。卡名和卡文使用 `data/zh-cards.cdb` 中的 MyCard 数据。

## 卡名、系列名核对

`fields_from_desc.py` 按卡片 ID 配对游戏英文卡文和 MyCard 中文卡文，生成 `fields_desc.json` / `.txt` 候选报告。`--write` 会同时修改 `translations/fields.json`，结果需要人工审阅；人工指定的系列名优先。之后可以使用 `align_names.py --report` 和 `name_index.py` 检查译名。

## 把译文里剩下的英文名写回翻译表

打补丁时这些替换本来就会临时做一遍，写回表里是为了让翻译表本身读起来和游戏里一致。新文本翻译完后按顺序跑：

1. `bake_fields.py` 引号里的系列名/卡名 → 「中文」（`--dry` 只看数量）
2. `bake_game_cards.py` 游戏原创卡（Grave Moon Rite 等）→ 它们自己表里的译名
3. `bake_names.py` 没加引号的完整英文卡名 → 「中文卡名」（只改 content）
4. `bake_series.py` 没加引号的系列名（Horus、Kozmo…；游戏英文里小写出现过的普通单词不算）→ 「中文」（`--dry` 预览）

## 对齐与记录

- `align_names.py`：`--report` 把剩下的不一致写到 `align_report.tsv`（文件、英文名、应为、译文里的「」名、译文）。不带参数时依次：把译文里留着的英文卡名换成中文；把 `ALIASES` 里审过的旧译名换成游戏卡名；把 `fields_desc_changes.json` 记的旧系列名换成新的。只改英文原文提到那个名字的条目。新发现的旧译名加进 `ALIASES`，不是卡名的加进 `NOT_NAMES`，然后重跑。加 `--partial` 时还会把只写了卡名一部分的英文名（Nibiru、Gameciel）换成中文，前提是含这个词的卡都对应同一个中文名；`--report --partial` 先把要换的写到 `align_partial.tsv` 预览。
- `name_index.py` → `translations/NAME_INDEX.md`：译名不一致的条目、译文里还是英文的名字（完整名可直接换，简称列出候选卡）、全部名称的中英对照。

## 检查与查询

- `check_misses.py`：用当前翻译表重跑 `translations/_misses.jsonl`，列出仍带英文的输出
- 漏译处理：查看 `translations/_misses.jsonl`，按文本类型补入对应翻译表；处理完删除该文件，再运行 `汉化补丁.bat` 选 `3`。应用补丁也会清理旧记录，游戏重启后开始记录新一轮漏译。
- `scan_quoted_en.py`：引号里还剩的英文；带参数时查一个名字（`scan_quoted_en.py Labrynth`）
- `probe_names.py 名字…`：卡片库里英文名含这些词的卡及中文名 → `probe.txt`；`--text "…"` 按英文卡文搜索
- `find_mojibake.py`：找出并尝试修复被当成 GBK 读坏的中文
- `js_probe.py 脚本名前缀 片段 [显示字数]`：用当前翻译表在内存里替换一个界面脚本（含类型/属性名、复数 s 的处理），看某段代码会变成什么（不写文件），如 `js_probe.py labels- "var i=e=>"`
- `js_check.py`：把全部界面脚本按当前翻译表替换后写到 `_jscheck\`，再用 `tools\node.exe --experimental-vm-modules --no-warnings tools\check_js.mjs _work\_jscheck` 做语法检查（不碰游戏文件，查完可删 `_jscheck`）
- `fix_names.py 表名…`：手工挑出的名字替换（首领名、解锁物品、带引号的游戏原创卡），其他工具抓不到的放这里
- `host_strings.py 文件.py…`：主机源码里引号中的英文，按当前翻译表（3 级）翻完仍带英文的列出来（小游戏的奖品、条件等提取不到的短句）
- `short_names.py 表名`：译文里剩下的英文简称（Tenki、Castor…）→ `short_names_<表名>.tsv`，按英文原文的上下文给出最可能的卡及中文名。审一遍、改第 3 列（留空＝不换），再 `short_names.py --apply 表名` 写回
- `common_homes.py`：`translations/common.json` 每条在别的表里有没有同一句英文（`同` 译文相同、`异` 不同、`无` 只在运行时拼出）
- `clean_common.py`（`--dry` 预览）：`common.json` 里属于 content 的长句挪回对应的 content 表；ui/host 里也有的，把那边的译文改成和 `common.json` 一样。Yes/No/Boss 这类短词留在 `common.json`，统一所有地方的译法

改完翻译表后重新打补丁（`汉化补丁.bat` 选 3）。
