# Lumen's Call 汉化术语表（所有译者必须遵守）

游戏：Lumen's Call，一款基于游戏王规则的 roguelike 卡牌游戏（PC，单人/双人合作），玩家在多个"宇宙"里爬塔、对战首领、收集遗物与诅咒。

## 规则
- 译成简体中文，语气自然口语化，简短的按钮/标签译得简短。
- 占位符原样保留，不能翻译、不能删除、不能改编号：`{0}` `{1}` `{card1}` `{effect}` `{n}` `{buyer}` `{pct}` `{owner}` `{partner}` `{target}` 等。可以根据中文语序调整它们的位置。
- 原文开头/结尾的空格、标点片段（如 `", your Familiar"`、`": costs "`）要保留同样的拼接作用：开头是逗号就以"，"开头，结尾有空格表示后面接别的文字。
- 游戏王卡名：如果你确定简体中文官方/YGOPro(MyCard)通用译名就用中文译名，加「」；不确定就保留英文原名。
- 遗物、强化等原创名称：优先采用有游戏王风格、贴合意象且简洁有力的译名，不拘泥于逐字直译；已有通用卡名保持一致。
- 卡名用 ygocdb（`_work/ygocdb/cards.json`）的 `cn_name`，和游戏显示的 MyCard 卡名一致。
- 系列/字段名（引号里的 "Labrynth"、"Traptrix"）：用 `fields.json` 的译名并加「」。它按中文卡文（ygocdb `text.desc`）里的写法生成，如 Labrynth → 「拉比林斯迷宫」（卡文「「拉比林斯迷宫」卡」，卡名仍是「白银之城的拉比林斯」）、Traptrix → 「虫惑魔」。
- 例外（人工指定，优先于卡文）：True Draco → 「真龙士」、True King → 「真龙皇」（卡文里两者都写作「真龙」）。以「真龙」开头的卡名照卡名（「真龙剑皇 卓辉星·拼图」等）。
- 人名/角色名（Yugi, Kaiba, Joey, Jaden 等）用国内常用译名：游戏、海马、城之内、十代(游城十代)、万丈目、明日香、游星、杰克、游马、游矢、游作等；原创角色名可音译或意译，保持简短。
- 不认识的专有名词、品牌、网络用语可意译；明显是开发者调试信息的文字照常翻译即可。
- 不要添加原文没有的内容，不要解释。

## 固定译名

卡片效果选项统一写入 `effects.json`。用 `_work/effect_sources.jsonl` 查对应的卡和选项槽位，结合卡文确认对象、数量、区域和是否为可选效果。原文是询问时保留问号。只差句末标点的选项可以共用无标点译文，补丁会补上对应的中文标点。
- LP → 基本分（"8000 LP" → "8000基本分"）
- Deck / Main Deck / Extra Deck / Side Deck → 卡组 / 主卡组 / 额外卡组 / 副卡组
- Graveyard / GY → 墓地；banish → 除外；Tribute → 解放；discard → 丢弃；Set → 盖放
- Hand → 手卡；Field → 场上；Monster Zone → 怪兽区；Spell & Trap Zone → 魔法与陷阱区
- Spell / Trap / Monster → 魔法 / 陷阱 / 怪兽；Quick-Play → 速攻；Continuous → 永续；Field Spell → 场地魔法；Counter Trap → 反击陷阱
- Normal Summon / Special Summon / Flip Summon → 通常召唤 / 特殊召唤 / 反转召唤
- Fusion / Synchro / Xyz / Link / Ritual / Pendulum → 融合 / 同调 / 超量 / 连接 / 仪式 / 灵摆
- Tuner → 调整；Effect Monster → 效果怪兽；Normal Monster → 通常怪兽；Token → 衍生物
- Draw Phase / Standby Phase / Main Phase / Battle Phase / End Phase → 抽卡阶段 / 准备阶段 / 主要阶段 / 战斗阶段 / 结束阶段
- Chain / Chain Link → 连锁 / 连锁块；activate → 发动；negate → 无效；target → 对象/作为对象
- ATK / DEF / Level / Rank → 攻击力 / 守备力 / 等级 / 阶级
- duel → 决斗；duelist → 决斗者；turn → 回合；opponent → 对手；teammate / partner → 队友 / 搭档
- run (一局 roguelike 冒险) → 冒险；Campaign → 战役；Weekly Run → 每周挑战；Custom Run → 自定义冒险
- stage → 阶段（地图层）；node → 节点；map → 地图；Universe → 宇宙；World → 世界；World Entrance → 世界入口
- Boss → 首领；Mini-Boss → 小首领；Elite → 精英；Rival → 劲敌；minion → 杂兵
- Relic → 遗物；Curse → 诅咒；Familiar → 使魔；Charmer → 凭依使；Treasure → 宝藏；Bounty → 悬赏；Mission → 任务；Trophy → 奖杯；Badge → 徽章
- Bonfire → 篝火；Elite Rest → 精英营地；Shop / Shopkeeper → 商店 / 店主；Pack Vendor → 卡包商人；Card Bazaar → 卡牌集市
- Binder → 卡册；Core / Deck Core → 核心 / 卡组核心；Expansion → 扩展包；Starter → 入门套组；booster / pack → 补充包 / 卡包；tin → 铁盒
- upgrade → 强化；Slab / Slabbed → 评级卡砖 / 已封砖；Misprint → 错印；Alt-Art → 异画；Foil → 闪卡
- rarity: Common / Rare / Super Rare / Ultra Rare / Secret Rare / Legendary Rare → 普通 / 稀有 / 超稀有 / 极稀有 / 隐藏稀有 / 传说稀有
- gold → 金币；Starchips → 星片；EXP → 经验；Rank (玩家等级) → 段位
- cheat (首领作弊) → 作弊；Head Judge / judge → 首席裁判 / 裁判；Call the judge → 叫裁判
- Lumen → 卢门（游戏里的神灵角色）；Aether → 以太
- Rift → 裂隙；Rift Bonfire → 裂隙篝火；corruption / corrupted → 腐化 / 腐化者；Cycle → 轮（第 {n} 轮）；depth → 深度
- Settings → 设置；Continue → 继续；Quit → 退出；How to Play → 玩法说明；Join a Friend → 加入好友；Coming soon → 敬请期待

## 强化名（upgrade）
强化名会拼在卡名前（【壁垒·巨大】某卡），也出现在强化说明、host.json 的「名称：效果」行、特殊遭遇等文本里，所有地方必须用同一个译名。正文里提到强化名时加「」（「裁切」卡、「时械神」强化）。来源：`content/upgrades.json` 与 `words.json`（多词或页面比对用的名字），两处不能互相矛盾；和系列同名的强化用 `fields.json` 的系列译名。
- Big → 巨大；Wise → 贤者；Lesser → 下级；Holy → 神圣；Chieftain → 酋长；Professor → 教授；Archmage → 大法师；Divine → 神之（属性 DIVINE 仍是"神"）
- Swift → 迅捷；Aligned → 契合；Airborne → 空降；Fusible → 可融合；Starter → 入门（不是入门套组）；Rogue → 盗贼；Eliminator → 歼灭者；Ranked → 阶级
- Lancer → 枪兵；Bulwark → 壁垒；Spellproof → 防魔法；Trapproof → 防陷阱；Relentless → 不屈；Alt-Art → 异画；Crossover → 联动；Vanilla → 白板；Blazing → 炽焰
- Inevitable → 必然；Alchemic → 炼金；Speed Spell - → 速度魔法-；Rank-Up → 升阶；Plus One → 加一；Trimmed → 裁切；Recycled → 回收；Mending → 愈合；Binding → 束缚
- Signal → 信号；Scrap-Iron → 废铁；Hair-Trigger → 一触即发；Counter → 反击；Hand → 手卡；Trackside → 赛道旁；Detonating → 引爆；Decoy → 诱饵；Concealed → 隐匿
- 系列名：Cyber → 电子；Dark World → 暗黑界；Junk → 废品；Gagaga → 我我我；Toon → 卡通；Number {n} → No.{n}；Timelord → 时械神；Earthbound → 地缚；LV → LV；Crystal → 宝玉；/Assault Mode → /爆裂体；ZW → ZW；Synchron（后缀）→ 同调士；Majestic → 救世
- Clear → 透明；Duel Dragon → 决斗龙；Pre-Errata → 勘误前；Topdecked → 顶抽；Dub-Edited → 配音版；Ghost Rare → 幽灵稀有；1st Edition → 初版；Side-Decked → 副卡组
- Evil → 邪恶；Illegal Print → 非法印刷；Tuner → 调整；Bootleg → 盗版；Contact → 接触；Mythyrian → 神话；Shining → 闪耀；Prize Card → 奖品卡；Slabbed → 封砖（说状态时可写"已封砖"）
- Constructed → 拼装；Misprint → 错印；Sealed in Stone → 封石；Tiny → 迷你；Signed → 签名；Not for Use in a Duel → 非决斗用；Deck Leader → 卡组领袖
- 凭依使结缘：Dharc's / Lyna's / Aussa's / Hiita's / Eria's / Wynn's → 达克的 / 莱娜的 / 奥丝的 / 希塔的 / 艾莉娅的 / 薇茵的

