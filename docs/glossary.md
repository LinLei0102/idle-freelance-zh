# 跨层术语表（Idle Freelance 汉化）

本表是唯一权威：新译、改译、补译都先查这里；查不到的新词，译完立刻回填。

由 tools/gen_glossary.py 从 zh/datalabels.json、zh/zones.json、zh/hardcoded.json 自动汇总 ——
这几份也正是运行时 setter 使用的数据，所以表里写什么，游戏里就是什么。

## 使用规则

1. 先查表再动手，同一件东西只允许一个中文名。
2. 以数据层为准：物品、怪物、技能、地点以玩家在背包与图鉴里看到的为准（镀根草，不是金根）。
3. 专名风格：地名意译（柳木渡口）、NPC 音译（加里克）、技能按功能译（林业）。
4. 不译：品牌（Freelance / Discord / iPhone / Android）、版本号、开发者入口、美术与动画 id。
5. 冲突判定顺序：数据层玩家可见名 > 更新说明 > 内部注释。

## 技能

SKILL_DEFS 的显示名，按英文对齐。

| 原文 | 中文 |
|---|---|
| Attunement | 共鸣 |
| Farming | 农耕 |
| Strength | 力量 |
| Crafting | 手工 |
| Attack | 攻击 |
| Forestry | 林业 |
| Alchemy | 炼金 |
| Cooking | 烹饪 |
| Hitpoints | 生命 |
| Freelancer | 自由职业者 |
| Devotion | 虔诚 |
| Faith | 虔诚 |
| Ranged | 远程 |
| Mining | 采矿 |
| Foraging | 采集 |
| Fishing | 钓鱼 |
| Smithing | 锻造 |
| Defence | 防御 |
| Magic | 魔法 |


## 装备槽位

| 原文 | 中文 |
|---|---|
| offhand | 副手 |
| mount | 坐骑 |
| head | 头部 |
| ammo | 弹药 |
| ring | 戒指 |
| hands | 手部 |
| cape | 披风 |
| weapon | 武器 |
| feet | 脚部 |
| legs | 腿部 |
| armor | 身体 |
| neck | 颈部 |


## NPC

| 原文 | 中文 |
|---|---|
| Nell | 内尔 |
| Garrick | 加里克 |
| Edwin | 埃德温 |
| Orin | 奥林 |
| Ambrose | 安布罗斯 |
| Tobias | 托拜厄斯 |
| Mara | 玛拉 |
| Pip | 皮普 |
| Fennick | 芬尼克 |
| Herbert | 赫伯特 |


## 区域与地点

| 原文 | 中文 |
|---|---|
| theNinefoldRing | 九重环 |
| drop | 亡者断崖 |
| barrowdowns | 冢原 |
| glacier | 呻吟冰川 |
| theWyrdstone | 命运石 |
| goblinCamp | 哥布林营地 |
| meadow | 哭泣草甸 |
| theGnawingCaves | 啃噬洞窟 |
| theCauseway | 堤道 |
| coldbarrow | 失落山谷 |
| stockade | 寨子 |
| theSealedPass | 封锁隘口 |
| tower | 巫师塔 |
| theFlatIce | 平冰原 |
| coast | 拆船者海岸 |
| skrimpHollow | 斯克林普洼地 |
| theOldDelving | 旧矿道 |
| quarry | 旧采石场 |
| holdStar | 星柱 |
| willowCrossing | 柳木渡口 |
| rimeworks | 格勒兹海姆 |
| wyrmcrag | 格尼塔荒原 |
| theTentRing | 毡帐环 |
| theSump | 污水池 |
| marsh | 沉陷沼泽 |
| fishermansHuts | 渔人小屋 |
| flotsamBeach | 漂流物滩 |
| frostbitten | 灰牙岭 |
| theGreySkerries | 灰礁群 |
| kingshoweMoor | 王冢荒原 |
| ringstones | 环石阵 |
| whitepine | 白松林 |
| steppe | 白野 |
| hundredHowes | 百冢 |
| theSaltbones | 盐骨滩 |
| theBenches | 石阶台 |
| lair | 空心根穴 |
| oldHollowbackDen | 空心根穴 |
| hollowThicket | 空心灌木丛 |
| reekmere | 臭水湖 |
| theRibs | 船肋滩 |
| thePaleWood | 苍白林地 |
| bramblelands | 荆棘之地 |
| gauntlet | 试炼场 |
| theLongSnows | 长雪原 |
| rime | 霜原 |
| glassmere | 静水湖 |
| theHush | 静默林 |
| theWindstair | 风阶 |
| whaleroad | 鲸路 |
| coldharbour | 鹿堡 |
| blackwater | 黑水 |
| blackwaterInlet | 黑水湾 |
| fafnirsLair | 龙巢 |


## 房间与建筑

| 原文 | 中文 |
|---|---|
| The Room Below | 下层房间 |
| The Hall | 会堂 |
| The Box Room | 储物间 |
| The Back Room | 后间 |
| The Landing | 楼梯口 |
| The Glasshouse | 温室 |


## 家具类别

| 原文 | 中文 |
|---|---|
| Bookcase | 书柜 |
| Rug | 地毯 |
| Seat | 坐具 |
| Wall Light | 壁灯 |
| Hearth | 壁炉 |
| Lapidary | 宝石台 |
| Pet Roster | 宠物名册 |
| Pet Bed | 宠物窝 |
| Workbench | 工作台 |
| Bed | 床 |
| Rafters Light | 悬梁灯 |
| Picture | 挂画 |
| Shelf | 搁架 |
| Table | 桌子 |
| Weapon Rack | 武器架 |
| Pyre | 火葬台 |
| Plant | 盆栽 |
| Altar | 祭坛 |
| Chest | 箱子 |
| Apothecary | 药台 |
| Floor Light | 落地灯 |
| Wardrobe | 衣柜 |
| Decoration | 装饰 |
| Blacksmith | 铁匠台 |
| Armour Stand | 铠甲架 |
| Mirror | 镜子 |


## 墙纸与地板

| 原文 | 中文 |
|---|---|
| Log Wall | 原木墙 |
| Packed Earth | 夯土地面 |
| Pine Stave Panelling | 松木条板 |
| Slate Flags | 板岩铺地 |
| Oak Board and Batten | 橡木板条墙 |
| Tarred Split Log | 沥青劈木 |
| Dark Planks | 深色木板 |
| Whitewashed Wattle and Daub | 白灰篱抹墙 |
| Flagstone | 石板地 |
| Flagstones | 石板地 |
| Red Wainscot | 红色护墙板 |
| Red Diamond Weave | 红色菱纹 |
| Green Sprig Print | 绿枝印花 |
| Honey Wide Plank | 蜜色宽板 |
| Gilt-Inlaid Boards | 鎏金嵌板 |
| Wyrm Knot | 龙纹结 |


## 宠物

| 原文 | 中文 |
|---|---|
| Ember Newt | 余烬蝾螈 |
| Magpie | 喜鹊 |
| Hoglet | 小刺猬 |
| Wyrmling | 小巨龙 |
| Otter Kit | 小水獭 |
| Wolf Pup | 小狼崽 |
| Little Hollowback | 小空心背 |
| Harvest Mouse | 收割鼠 |
| The Glitch | 故障体 |
| Pit Mole | 矿层鼹鼠 |
| Red Squirrel | 红松鼠 |
| Jar Toad | 罐蟾 |
| Tavern Cat | 酒馆猫 |


## 成就分类与难度

| 原文 | 中文 |
|---|---|
| medium | 中等 |
| drop | 亡者断崖 |
| legendary | 传奇 |
| dungeon | 副本 |
| hard | 困难 |
| town | 城镇 |
| combat | 战斗 |
| skills | 技能 |
| exploration | 探索 |
| collection | 收藏 |
| easy | 简单 |
| mastery | 精通 |
| freelancer | 自由职业者 |
| gauntlet | 试炼场 |
| wealth | 财富 |


## 武器类型

| 原文 | 中文 |
|---|---|
| One-handed sword | 单手剑 |
| One-handed dagger | 单手匕首 |
| One-handed warhammer | 单手战锤 |
| One-handed war pick | 单手战镐 |
| One-handed axe | 单手斧 |
| One-handed club | 单手棍 |
| One-handed wand | 单手短杖 |
| One-handed hookblade | 单手钩刃 |
| One-handed gaff | 单手钩杆 |
| One-handed shiv | 单手锐器 |
| One-handed pickaxe | 单手镐 |
| One-handed whip | 单手鞭 |
| One-handed harpoon | 单手鱼叉 |
| Two-handed trident | 双手三叉戟 |
| Two-handed sword | 双手剑 |
| Two-handed blowpipe | 双手吹箭筒 |
| Two-handed maul | 双手大锤 |
| Two-handed cannon | 双手手炮 |
| Two-handed axe | 双手斧 |
| Two-handed claws | 双手爪 |
| Two-handed scythe | 双手镰 |
| Two-handed spear | 双手长矛 |
| Dual crossbow | 双持弩 |
| Crossbow | 弩 |
| Throwing spikes | 投掷尖刺 |
| Staff | 法杖 |
| Short bow | 短弓 |
| Tool weapon | 采集工具 |
| Long bow | 长弓 |
| Throwing knife | 飞刀 |


## 委托客户与档位

| 原文 | 中文 |
|---|---|
| Shift | 一班 |
| Nell | 内尔 |
| Thousand | 千 |
| Edwin | 埃德温 |
| Orin | 奥林 |
| Mara | 玛拉 |
| Hundred | 百 |
| Pip | 皮普 |
| Short | 短程 |
| Herbert | 赫伯特 |
| Overnight | 通宵 |


## 主题

| 原文 | 中文 |
|---|---|
| cosy | 暖意奇幻 |
| dark | 暗黑奇幻 |
| dusk | 暮色奇幻 |
| moonstone | 月光石与银 |
| slate | 板岩与银 |
| honey | 炉火与蜜色 |
| hearth | 炉火与金黄 |
| classic | 经典冒险 |
| daybreak | 经典黎明 |
| mossroad | 苔径 |
| meadow | 苔径草甸 |


## 附魔

| 原文 | 中文 |
|---|---|
| Plenty | 丰饶 |
| Emberheart | 余烬之心 |
| Phoenix | 凤凰 |
| Smith's Rhythm | 匠人节拍 |
| Smith’s Rhythm | 匠人节拍 |
| Gravecall | 唤墓 |
| Stormcall | 唤雷 |
| Master's Touch | 大师之手 |
| Master’s Touch | 大师之手 |
| Feastfire | 宴火 |
| Motherlode | 富矿 |
| Plunder | 掠夺 |
| Starcatcher | 摘星者 |
| Overflow | 溢流 |
| Fervour | 热忱 |
| Galeborn | 疾风之子 |
| Aegis | 神盾 |
| Onslaught | 突击 |
| Bloodsong | 血歌 |
| Sunder | 裂防 |


## 战斗姿态、稀有度与共鸣档位

| 原文 | 中文 |
|---|---|
| Legendary | 传奇 |
| Primordial | 元初 |
| Epic | 史诗 |
| Celestial | 天穹 |
| Aggressive | 强攻 |
| Faint | 微弱 |
| Vibrant | 明亮 |
| Stellar | 星辉 |
| Common | 普通 |
| Standard | 普通 |
| Cave | 洞穴 |
| Brilliant | 璀璨 |
| Blinding | 眩光 |
| Rare | 稀有 |
| Accurate | 精准 |
| Uncommon | 精良 |
| Radiant | 辉光 |
| Longrange | 远程 |
| Rapid | 速射 |
| Defensive | 防守 |
| Boss | 首领 |


## 物品与配方名（354 条）

完整清单见 zh/datalabels.json 的 defNames。材质遵循同一译法：

- 金属：青铜 / 铁 / 黑钢 / 霜铁；锭、钉子、铆钉、箭头
- 皮革：柳皮 / 霜皮 / 雪毛 / 海豹皮 / 蝙蝠皮 / 洞螈皮 / 鸦羽 / 毛皮
- 织物：微光丝 / 丝织 / 帆布

## 维护

- 改 zh/datalabels.json 或 zh/hardcoded.json 后，跑 python tools/gen_pack.py 与 python tools/gen_glossary.py 重新生成。