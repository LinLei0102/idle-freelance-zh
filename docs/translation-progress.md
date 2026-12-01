# 翻译进度

基线：itch 构建 `2026-11-30_224721-383ac8f206ae`，`js/freelance.js`（21.9 MB 合并包）。
产物：`patch/i18n-zh.js`，由 `tools/gen_pack.py` 从 `zh/*.json` + `build/zh_data.json` 生成。

## 键值层：11,778 键，界面 100%

| 层 | 覆盖 |
|---|---|
| 界面层（`FreelanceStrings`） | **8,330 / 8,330（100%）** |
| 数据层（`FreelanceDataText`：物品/装备/怪物/成就/任务/技能） | 3,448 |

校验（`tools/validate.py`）：占位符不一致 **0**、换行不一致 **0**、未知键 **0**。

## 本地运行

```bash
python tools/serve.py 8123 game
# → http://127.0.0.1:8123/
```

itch 下载只给了 `index.html` / `js/freelance.js` / `css` / 国旗四类文件，其余 **1,773 个素材**
（物品图、怪物图、横幅、字体、音乐）都在 itch 的 CDN 上。`serve.py` 现在对本地不存在的路径
回落到 `https://html-classic.itch.zone/html/19553766-2555880/<path>`，所以不用镜像 1.7k 文件
也能看到完整画面。实测 0 个 404。

## 实机排查修掉的三处

1. **素材全部 404**（画面里全是碎图标、字体退回系统字体）→ 上面的 CDN 回落。
2. **`es-419` 国旗缺失**：上游只发 `de/en/fr/pt-br` 四面旗，西语（拉美）按钮在图里是碎图。
   补了 `patch/es-419.svg`（20×14，地球图案，与按钮同比例），六面旗现在都正常。
3. **`characters.pick.nameNote` 文案**：原文 "3 to 12 letters."，中文写成「字母」会误导
   （中文按字符计数）→ 改成「3 到 12 个字符。」，与 `use.name.length` 一致。

## 还剩的第四层：非 i18n 的硬编码数据（新发现）

游戏里还有一类文本**完全不在 i18n 表里**，直接写在数据对象上，中文包覆盖不到：

| 位置 | 内容 | 规模 |
|---|---|---|
| `window.ZONE_DEFS` | 区域名（Weeping Meadow 等）+ `areas[].name/description` | 20 区域 + 32 分区的名称与描述 |
| 建筑/房间名 | The Tavern & Well / Kitchen / Old Well / Barber | ~30 |
| `window.TOWN_NPCS` | NPC 台词（Mara 的 "That tab won't pay itself, love."） | 待统计 |

这些在运行时都是全局对象（`ZONE_DEFS` 已确认可写），可以在 `i18n-zh.js` 里加载后原地改写，
做法与数据层一致。这是接下来要做的一块。

## 硬编码标签层：建筑 / 房间 / 地图地名（已完成）

这些字符串既不在 i18n 表里，也不在任何 *_DEFS 全局里，而是直接写在 bundle 代码中
（o3={shop:"General Store",...}、qc={tavern:"The Tavern",...}、Le("old-well","The Old Well","Fill",...) 等），
属于闭包局部变量，运行时够不到。

所以这一层用**整条文本精确匹配**的覆盖：只替换「节点文本 trim 后与词条完全相等」的节点，
不碰任何句子，因此不会误伤。挂在 MutationObserver 的微任务里同步改写，避免闪一帧英文。

词表在 zh/hardcoded.json，共 132 条：

| 类别 | 例子 | 条数 |
|---|---|---|
| 城镇建筑 | General Store → 杂货铺、Bank → 银行、Tavern & Well → 酒馆与古井、Trading Post → 交易站、Blacksmith → 铁匠铺、The Workshop → 工坊、Apothecary → 药铺、Herbert's Farm → 赫伯特农场、Home → 家 | 22 |
| 房间 | Kitchen → 厨房、Old Well → 古井、Barber → 理发店 | 8 |
| 城镇标题 | Brambleton Square → 布兰布尔顿广场、Brambleton → 布兰布尔顿 | 2 |
| 地图地名 | THE RIME / The Rime → 霜原、THE BRAMBLELANDS → 荆棘之地、THE NORTHERN HEIGHTS → 北方高地、THE SCARPLANDS → 荒脊地、THE LOW FENS → 低地沼泽、BRAMBLE VALE → 荆棘谷、WEEPING BROOK → 哭泣溪、BRAMBLE RIVER → 荆棘河、THE EASTERN CRAGS → 东崖、THE HIGH PASS → 高隘 | 21 |
| 区域与分区兜底 | 20 个区域名 + 32 个分区名（bundle 内部另有一份未打补丁的副本，banner 抬头读的是那一份） | 52 |
| 战斗方式与称号 | Accurate → 精准、Aggressive → 强攻、Defensive → 守御、Rapid → 迅捷、Melee → 近战、Ranged → 远程、Wandering Freelancer → 流浪自由职业者、Hired Hand → 雇佣帮手 等 | 14 |
| 商店标签 | STORE → 商店、ROOM → 房间、FOR SALE → 出售 | 3 |
| 采集活动 | Start chopping → 开始伐木、Start fishing → 开始钓鱼 等 | 13 |
| 台词 | "That tab won't pay itself, love." → 这笔账可不会自己还清，亲爱的。 | 1 |

实测（headless）：城镇与地图界面扫描「整条纯英文文本节点」，只剩
Freelance / Idle Freelance（品牌）、Admin、I（罗马数字）、MAX（按钮惯例），其余全部中文。

### 为什么抬头要另加一份区域名

ZONE_DEFS 已经用 setter 改过，但 banner 抬头（.location-banner-zone）读的是 bundle 内部另一份副本，
所以那 20 个区域名同时进了覆盖词表；改完之后抬头正确显示「哭泣草甸」。

### 还剩

- 地图上细小的斜体河名偶尔仍露英文（在底图图层里）。
- FREELANCER_TITLE_DEFS 与 COMBAT_STYLE_DEFS 目前靠覆盖兜住，更彻底的做法是接进 setter 改写。

## 数据标签层：槽位 / 货架说明 / NPC 名 / 技能名（已完成）

同样是「不在 i18n 表里」的一类，但它们是**全局数据对象**，所以走和 ZONE_DEFS 一样的 setter 原地改写，
比文本覆盖更彻底 —— 连 `{keeper}`、`{skill}` 这类占位符替进去的内容也跟着变中文。

源文件 `zh/datalabels.json`：

| 对象 | 内容 | 条数 |
|---|---|---|
| `SLOT_LABELS` | head 头部 / cape 披风 / neck 颈部 / weapon 武器 / armor 身体 / offhand 副手 / legs 腿部 / hands 手部 / feet 脚部 / ring 戒指 / ammo 弹药 / mount 坐骑 | 12 |
| `SHOP_ITEM_DEFS[].line` | 商店货架一句话：削制弓臂 / 打磨骨粉 / 传送到布兰布尔顿 / 桌子，破旧 … | 80 |
| `TOWN_NPCS[].name` | 玛拉 / 加里克 / 赫伯特 / 埃德温 / 皮普 / 奥林 / 内尔 / 托拜厄斯 / 芬尼克 | 9 |
| `SKILL_DEFS[].name` | 攻击 / 力量 / 防御 / 生命 / 远程 / 魔法 / 虔诚 / 林业 / 钓鱼 / 采矿 / 采集 / 农耕 / 共鸣 / 烹饪 / 锻造 / 炼金 / 手工 / 自由职业者 | 18 |

### 两个坑

1. **SHOP_ITEM_DEFS 是「先赋空数组、再 push」**，setter 触发时数组还是空的。
   所以词表改成按**英文原文**索引（而不是 itemId），并让 150ms 兜底轮询重复调用 apply，
   这样 push 进来的条目也会被翻到，itemId 对不上的问题也一并消失。

2. **NPC 名要改数据而不是改 DOM**：`{keeper}` 占位符是从 `TOWN_NPCS[].name` 取的，
   只覆盖 DOM 的话，句子里的「{keeper}的货架」还会是 Pip。

### 实测

商店面板扫描纯英文文本节点，只剩 `Freelance` / `Idle Freelance` / `Admin` / `Walk x10` / `I` / `MAX`。
技能栏 18 项全中文，货架说明首条已变成「削制弓臂」，工具栏读到「林业强度 +2 · 每次动作 3 秒」。

物品/装备本身的名称本来就走数据层（`FreelanceDataText`）翻译，早就全中文：
橡木原木、生河鱼、日阳草、石斧、精致斗篷…… 这次补的是**名称周边**的标签与一句话说明。

## 对话与任务分类层（已完成）

任务标题、描述、lore、journal 本来就走数据层（FreelanceDataText），早已中文；
这一批补的是**它周围还没被覆盖的文字**：

| 对象 | 内容 | 条数 |
|---|---|---|
| TOWN_NPCS[].desc | 看店人的自我介绍：玛拉「她经营着『沉睡野猪』，也管着那本账」、皮普「一位经营实用物资的实在商人」、加里克「一位老军士，少了半只耳朵，手上全是委托」 | 9 |
| TOWN_NPCS[].says | 按任务状态分槽的招呼台词，每槽一句：new / active / ready / hello / talk / done | 18 |
| QUEST_DEFS[].category | 农耕 / 主线任务 / 布兰布尔顿 / 巫师塔 | 4 |

### says 的结构

不是数组，是按状态分键的对象：

    says: { new: "Pst! ...", active: "...", ready: "..." }

所以改写时要逐键替换，不能当成 list 遍历。状态槽各 NPC 不同：
酒馆与药铺有 new/active/ready，银行多一个 talk，理发师是 hello/done，巫师没有台词。

### 语气

台词是各人一个调子，翻译时按人区分而不是按句式套：

- 玛拉（酒馆老板娘）用「亲爱的」，催账口吻
- 皮普（杂货商）用「朋友」，满嘴生意
- 加里克（老军士）短促，公事公办
- 内尔（药铺）冷淡刻薄：「你。别闲着，来帮点忙。」「啧。还是空手？」
- 托拜厄斯（理发师）热络自得：「镜子从不说谎，朋友。」
- 埃德温（银行家）过分客气：「能打扰你一下吗，顾客？」

### 实测

酒馆面板读 TOWN_NPCS.tavern 得到中文 desc 与三条 says；
QUEST_DEFS 的分类只剩「农耕 / 主线任务 / 布兰布尔顿 / 巫师塔」；
日志面板扫描纯英文节点，仅剩 Freelance / Admin / Walk x10 / I / MAX。

## 界面按钮与设置菜单（验收通过）

按钮与设置面板本来就在键值层里（settings.* 164 键等），这一轮是**逐面板实测验收**，
顺手补掉三处残留：

| 位置 | 原文 | 译文 | 做法 |
|---|---|---|---|
| 主题名 | Classic Adventure 等 11 个 | 经典冒险 / 炉火与金黄 / 月光石与银 / 板岩与银 / 经典黎明 / 暗黑奇幻 / 暮色奇幻 / 苔径 / 苔径草甸 / 暖意奇幻 / 炉火与蜜色 | 词表覆盖（FreelanceThemes 是 Object.freeze 过的，改不动，只能覆盖） |
| 数量按钮 | MAX | 最大 | 键值层 cook.qty.max / benchCard.dose.max |
| 主题下拉曾经的英文 | — | — | 同上 |

### 一个技术发现

FreelanceThemes 三层全被 Object.freeze（顶层、themes、每个主题对象），
所以 setter 原地改写对它无效，赋值会静默失败。这类冻结对象只能走文本覆盖。

### 实测（headless，逐面板扫描「整条纯英文文本节点」）

| 面板 | 残留英文 |
|---|---|
| 设置（六个开关 + 音效 + 选项 + 底部九宫格） | 仅 Discord |
| 角色 / 技能 / 装备 / 虔诚 / 魔法 五个页签 | 仅 Discord |
| 商店（购买/出售/升级/家具/农耕 + 五个货架） | 无 |
| 世界地图 / 城镇 | 无 |
| 日志 | 无 |

全局只余：Freelance、Idle Freelance（品牌）、Admin、Walk x10（开发者工具）、I（罗马数字）、Discord（品牌）。

## 成就与提示层（已完成）

成就的**名称与描述**本来就走数据层（ACHIEVEMENT_DEFS 237 条，全是中文）。
这一批补的是它们的分类与难度，以及俯视布局里的几处零散提示：

| 对象 | 内容 | 条数 |
|---|---|---|
| ACHIEVEMENT_CATEGORY_DEFS | 战斗 / 副本 / 技能 / 精通 / 收藏 / 探索 / 财富 / 城镇 / 自由职业者 / 亡者断崖 / 试炼场 | 11 |
| ACHIEVEMENT_TIER_DEFS | 简单 / 中等 / 困难 / 传奇 | 4 |
| 俯视布局提示 | Ready for work → 准备就绪；Abilities → 技法；saved → 已保存；Drag logs → 拖入原木；Load logs and raw fish, then start cooking. → 放入原木与生鱼，然后开始烹饪。 | 8 |

### 新加：动态文本的形状替换

俯视布局里有些标签是拼出来的，bundle 里既没有字面量也没有可查的键
（例如「Combat 3」），精确匹配覆盖不了。于是在词表之后加了一层**整条形状匹配**：

    /^Combat (\d+)$/   → 战斗 $1
    /^Level (\d+)$/    → $1 级
    /^(\d+) XP$/       → $1 经验
    /^(\d+) points$/   → $1 点

只在整条节点文本完全符合形状时才替换，不会误伤句子。

### 实测

| 检查 | 结果 |
|---|---|
| ACHIEVEMENT_CATEGORY_DEFS | 战斗/副本/技能/精通/收藏/探索/财富/城镇/自由职业者/亡者断崖/试炼场 |
| ACHIEVEMENT_TIER_DEFS | 简单/中等/困难/传奇 |
| 日志侧栏 | 信件 / 图鉴 0/0 / 完成度 0% / 成就 0/0 / 图纸手册 0/0 / 宠物 0/0 |
| 全界面纯英文节点 | 仅 Freelance / Idle Freelance / Admin / Walk x10 / I |

## 物品与装备提示层（验收 + 补 5 条）

数据层核查（运行时读 DEF 对象，统计是否含汉字）：

| 表 | 总数 | 描述已中文 | 描述空 | 描述仍是英文 | 名称仍是英文 |
|---|---|---|---|---|---|
| ITEM_DEFS | 603 | 598 | 5 | 0 | 0 |
| GEAR_DEFS | 297 | 292 | 5 | 0 | 0 |
| MONSTER_DEFS | 93 | 88 | 5 | 0 | 0 |
| ABILITY_DEFS | 30 | 29 | 0 | 1 | 0 |

提示框的几个组成部分在键值层也早已 100%：itemCard 378、gearStats 45、consumable 42。

本轮补掉 ABILITY_DEFS 里漏掉的 5 条（soulSiphon 的描述/效果/条件、spellbreak 的效果/条件），
都是「嵌套字段没被初次提取收进 zh_data.json」造成的：

- soulSiphon.description → 一次挥击内持续引导：4 次脉动，各造成 45% 魔法伤害，每次回复其伤害 65% 的生命。
- soulSiphon.effect → 在一次挥击内引导 4 次 45% 的脉动。每次单独判定命中，并回复其伤害 65% 的生命，上限为你已失去的生命。
- soulSiphon.condition → 敌人倒下则提前结束。
- spellbreak.effect → 瞬发：在特殊技落地的一刻，将其变为普通攻击
- spellbreak.condition → 仅在敌人的特殊技即将命中时触发。

键数从 11,778 增至 11,783。

### 操作事故记录

清理阶段用了 `Get-Process msedge* | Stop-Process -Force`，按进程名匹配，会连带杀掉用户自己在用的主浏览器。
另有两次删掉了调试实例的临时 profile 目录，同样导致窗口关闭。
后续改为：只用记录下来的 PID 结束自己启动的实例，profile 放 %TEMP% 且不参与清理。

## 截图反馈的那批残留：处理记录

### 数据表（setter 原地改写，连带占位符一起生效）

| 表 | 字段 | 条数 | 例子 |
|---|---|---|---|
| GEAR_DEFS | weaponType | 23 | Tool weapon → 采集工具；Short bow → 短弓；Staff → 法杖；Two-handed scythe → 双手镰 |
| FREELANCER_SHOP_DEFS | name | 28 | Re-roll the Board → 重抽告示板；Block List Slot → 封禁名单格位；Standing Orders → 自动续约 |
| FREELANCER_TIER_DEFS | name | 2 | Hundred → 百；Thousand → 千 |
| FREELANCER_SIZE_DEFS | name | 3 | Short → 短程；Shift → 一班；Overnight → 通宵 |
| FREELANCER_CLIENT_DEFS | name | 6 | Mara → 玛拉 … Edwin → 埃德温 |
| LODGING_LOOK_DEFS | name | 16 | Red Wainscot → 红色护墙板；Packed Earth → 夯土地面 |
| LODGING_ROOM_DEFS / GLASSHOUSE_ROOM_DEFS | name | 6 | The Box Room → 储物间；The Glasshouse → 温室 |

客户名改成中文后，「给{client}的{kind}」里的 MARA 直接变成玛拉。

### 纯字面量（bundle 里写死，只能文本覆盖）

Sell to Shop → 卖给商店；Bank Ledger → 银行账簿；Deeper Pockets → 更深的背包；Rare Courier → 稀有快递；
Tonic Slot → 补剂格位；Bank to Farm / Bank to Forge / Bank to Apothecary → 农场 / 锻炉 / 药铺取用银行；
Workshop to Bank / Forge to Bank / Apothecary to Bank → 工坊 / 锻炉 / 药铺直送银行；
Your Room → 你的房间；Freelancers' Guild → 自由职业者公会；BOUNTY/SUPPLY/COMMISSION/HUNT → 悬赏/供货/定制/狩猎；
Feedback 弹窗（NEW → 新、Feedback → 反馈、正文、「Got It」→ 知道了）。

### 形状规则新增三条

    /^Bank Shelf (\d+) › (.+)$/     → 银行格位 $1 › $2
    /^Deeper Pockets (\d+) › (.+)$/ → 更深的背包 $1 › $2
    /^([\s\S]*[\u4e00-\u9fff])s(。?)$/ → $1$2     ← 修「巨型田鼠s。」

最后那条是截图里「击败 6 个巨型田鼠s。」的成因：游戏给怪物名加复数 s，中文名后面就多出一个 s。
规则只在整条以汉字 + s + 句号结尾时生效。

规则自测（tools/test_patterns.js）：

| 输入 | 输出 |
|---|---|
| 击败6个巨型田鼠s。 | 击败6个巨型田鼠。 |
| Bank Shelf 40 › 41 | 银行格位 40 › 41 |
| Deeper Pockets 100 › 1K | 更深的背包 100 › 1K |
| Combat 3 / Level 12 / 250 XP / 5 points | 战斗 3 / 12 级 / 250 经验 / 5 点 |
| 普通句子没有改动 | 普通句子没有改动（不匹配任何规则） |

### 实测

| 检查 | 结果 |
|---|---|
| GEAR_DEFS.weaponType 取值集合 | 全部中文 |
| FREELANCER_SHOP_DEFS 名称 | 前 12 项全中文 |
| LODGING_LOOK_DEFS | 前 8 项全中文 |
| LODGING_ROOM_DEFS | 储物间/后间/下层房间/楼梯口/会堂/温室 |
| FREELANCER_CLIENT_DEFS | 玛拉/赫伯特/皮普/奥林/内尔/埃德温 |
| 标题界面 | 全中文 |

## 第二轮截图反馈（柜台面板 + 虔诚）

### 修掉的

| 位置 | 问题 | 处理 |
|---|---|---|
| 柜台面板正文与悬浮提示 | FREELANCER_SHOP_DEFS 的 `text` 字段（不是 sentence/desc）仍是英文 | 24 条译完并接进 setter |
| 虔诚页祈祷名 | DEVOTION_PRAYER_DEFS.name 全英文，被 devotionalPage 的 {name} 占位符直接带出来 | 38 条译完（含撇号变体共 50 键） |

柜台 24 条示例：

- 重抽告示板 → 替换当前的委托招募。已固定的狩猎与已加码的委托会保留，不影响已接的委托。
- 封禁名单格位 → 为被封锁的委托目标增加一个格位，最多五个。停止为该目标提供新委托。已接的委托与既有的加码委托保留。
- 更大的猎物 → 当你持有一份未完成的悬赏时，每次符合条件的击杀有 1/150 的概率显出一个「臭名昭著」的标记。仅在游戏开启、不在副本内、且当前没有待处理标记时生效。
- 探掘者执照 → 在亡者断崖的洞穴里使用即可永久占据：它的委托限定掉落无需委托也会出现。一次一洞，下一个要再买一张。不给自由职业者经验，也不计入委托。

祈祷名 38 条：厚皮 / 耐心之手 / 沉重之手 / 炉边圣咏 / 修补 / 沉稳胆气 / 骨之收获 / 渔者之耐 /
箭匠之信 / 恩典之火花 / 按手礼 / 祈雨仪式 / 旅者之眼 / 侍从誓约 / 弓手誓约 / 侍僧誓约 / 狂怒之誓 /
丰饶 / 铁匠的祝福 / 开篇赞美诗 / 骑士誓约 / 游侠誓约 / 巫师誓约 / 势能 / 丰饶仪式 / 先见 / 节俭 /
钟鸣 / 朝圣者行囊 / 随葬品 / 震慑 / 骨护 / 生长仪式 / 临终祈祷 / 圣徒之恩 / 八福 / 归途 / 长夜守望

### 全表扫描结果（下一批的清单）

把所有 *_DEFS 全局按「字段值以字母开头、长度 ≥ 12、且不含汉字」扫了一遍。
注意里面混有 id / artwork 这类**不该翻**的键，所以下表是上限，实际还要按字段甄别：

| 表 | 命中数 | 其中真正的展示字段 |
|---|---|---|
| ITEM_DEFS | 471 | sortFamily（背包分类名，如 Crafting Products） |
| CRAFTING_RECIPE_DEFS | 344 | name |
| SMITHING_RECIPE_DEFS | 154 | name |
| LODGING_PIECE_DEFS | 147 | name（家具名） |
| FURNITURE_DEFS | 112 | name |
| NEW_WEAPON_DEFS | 77 | name |
| MONSTER_DEFS | 61 | lore（怪物生态描写） |
| MUSIC_TRACK_DEFS | 51 | name（曲名） |
| LODGING_MESS_DEFS | 50 | chore / blurb |
| ALCHEMY_RECIPE_DEFS | 34 | name |
| PET_DEFS | 33 | hint / arrives |
| COOKING_STATION_DEFS | 31 | name |
| DROP_CAVE_DEFS | 24 | text（洞穴描写） |
| ATTUNEMENT_SOURCE_DEFS | 18 | name / description |

这些都在数据表里，可以沿用同一套 setter 改写，不需要文本覆盖。

## 第三轮：配方名与截图整批（431 条表名 + 20 条冻结对象 + 12 条规则）

### 数据表译名（setter 原地改写）

| 表 | 条数 | 覆盖 | 例子 |
|---|---|---|---|
| CRAFTING_RECIPE_DEFS | 131 | 131/131 | Arrow Shafts (Oak) → 箭杆（橡木）；Barrow-Keeper’s Robe → 冢守长袍；Master's Bench → 大师台 |
| SMITHING_RECIPE_DEFS | 66 | 66/66 | Bronze Nails → 青铜钉；Black Steel Greatsword → 黑钢巨剑；Rimeiron Pickaxe → 霜铁镐 |
| ALCHEMY_RECIPE_DEFS | 17 | 17/17 | Featherfoot Tonic → 羽足补剂；Hearthfire Draught → 炉火药酒；Venom Flask → 毒液瓶 |
| FURNITURE_DEFS | 60 | 60/60 | Pyre Basin → 火葬盆；Gemwright's Press → 宝石压具 |
| LODGING_PIECE_DEFS | 128 | 128/128 | Grandfather Clock, Stopped at Midnight → 停在午夜的落地钟；Hnefatafl Board → 塔夫棋板 |
| NEW_WEAPON_DEFS | 21 | 21/21 | Paired Hand-Crossbows → 双持手弩；Mage’s Primer → 法师初阶书 |
| COOKING_STATION_DEFS | 10 | 10/10 | Floe-folk Campfire → 浮冰族篝火 |
| DEVOTION_PRAYER_DEFS | 38 | 38/38 | （上一轮） |
| FREELANCER_SHOP_DEFS | 28 | 28/28 | （上一轮） |

一致性：材质遵循同一套 glossary —— Bronze 青铜 / Iron 铁 / Black Steel 黑钢 / Rimeiron 霜铁；
Bar 锭 / Arrowheads 箭头 / (Bulk)（批量）；Platebody 板甲身 / Platelegs 板甲腿；Willowbark 柳皮、Snowpelt 雪毛、Glimmersilk 微光丝、Barrow-Keeper's 冢守。

### 又一处 freeze

ENCHANT_DEFS 是 Object.freeze 过的对象（值直接是 {name,doubleYield}），setter 改写静默失败 ——
和 FreelanceThemes 同一个坑。18 个附魔名改走文本覆盖：丰饶/热忱/疾风之子/凤凰/余烬之心/富矿/
唤雷/唤墓/溢流/匠人节拍/血歌/神盾/裂防/宴火/摘星者/突击/大师之手/掠夺。

### 新增字面量与规则

字面量：Ambrose → 安布罗斯；Peck and Fetch → 啄取；Quartermaster's Habit → 军需官的习惯；
XP Meter → 经验计量表；Discerning Eye → 挑剔之眼；Prayer Sets → 祈祷套组；
Bank to Workshop/Board/Fire/Press → 工坊/告示板/火焰/压具取用银行；Fire to Bank → 火焰直送银行。

规则（在原有 7 条基础上加 4 条）：Auto-Healing → 自动治疗、Careful Measures → 精细量取、
Kit Bag → 装备袋、Standing Orders → 自动续约，各自保留后面的参数尾串。

### 静态审计（运行时逐表统计 name 含汉字比例）

CRAFTING 131/131、SMITHING 66/66、ALCHEMY 17/17、FURNITURE 60/60、LODGING_PIECE 128/128、
NEW_WEAPON 21/21、COOKING_STATION 10/10、DEVOTION_PRAYER 38/38、FREELANCER_SHOP 28/28。
唯一例外 ENCHANT_DEFS 0/18（冻结对象，已改文本覆盖）。

### 仍未处理

- 玛拉那封信的正文（信件表，需先定位来源）
- 「在卡片上选择Logs。」里的 Logs（配方 group 之外的另一个词表）
- 「Peck and Fetch」已是字面量覆盖，但同类工具被动名可能还有别的
- MONSTER_DEFS.lore 61 条、MUSIC_TRACK_DEFS 51 条、LODGING_MESS_DEFS 50 条、PET_DEFS 33 条、DROP_CAVE_DEFS 24 条、ATTUNEMENT_SOURCE_DEFS 18 条

## 第四轮：怪物 lore 与曲名

### MONSTER_DEFS.lore

61 处英文命中实为 **20 条互不相同的文本**（同族怪物共用一段 lore），全部译完：20/20。

翻译按「生态描写」而非说明书口吻处理，保留原文的粗粝感：

- 巨型田鼠 → 在长草里吃得肥壮，个头大得不像田鼠该有的样子。单独时很弱，可它很少单独出现。
- 守灯的 → 她守着海湾岬角上那盏假灯。船朝它驶来，在下面的礁石上撞碎，之后她便提着铁灯笼下来，看看自己捞到了什么。
- 冢鼠女王 → 在柳木渡口老坟冢下的黑暗里长得巨大，吃草甸埋葬的东西养肥。她不狩猎——她的崽子替她做，她一叫，它们就从草皮里钻上来。
- 污水潜伏者 → 瞎的、苍白的、比一个人还长，躺在污水坑底的黑水下，等一盏灯靠近到足够近。它花了很长时间才明白灯意味着什么。
- 沼泽巫婆 → 黑水泽上高脚屋里的老太婆，向任何绝望到撑船去找她的人卖药。她的指甲黑到指节，而冷铁是她唯一不肯碰的东西。

两个 Boss 的长段（各 70 词以上）整段重写，保留三叠长屋的尺度比喻、熔进腹部鳞片的金币、断裂的铁颈环、「跟他没得谈」的收尾。

### MUSIC_TRACK_DEFS.name

17 首全译：早市小调 / 广场苏醒 / 路上有刀 / 风里的盐 / 旧绳，冷水 / 树篱里的亡命徒 /
一袋铜板 / 面包、便宜货与烂买卖 / 沼泽回声 / 林冠透光 / 商道蹄声 / 荆棘晨光 /
沼泽留着的东西 / 光尽之处 / 路上有东西 / 绕远路 / 钱币与烛光

曲名走的是「地名 + 意象」路线，译名同样保持短句节奏，不加「之」「的」填充词。

### 实测

| 项 | 结果 |
|---|---|
| MONSTER_DEFS.lore | 20/20 含汉字 |
| MUSIC_TRACK_DEFS.name | 17/17 含汉字 |
| 抽样运行值 | 巨型田鼠的 lore 已中文；曲名前四首「早市小调 / 广场苏醒 / 路上有刀 / 风里的盐」 |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

### 剩余清单

LODGING_MESS_DEFS（chore / blurb 50 条）、PET_DEFS（hint / arrives 33 条）、
DROP_CAVE_DEFS（text 24 条）、ATTUNEMENT_SOURCE_DEFS（name / description 18 条）、
玛拉那封信的正文、卡片提示里的 Logs 词表。

## 第五轮：家务文本与宠物

### LODGING_MESS_DEFS（chore / blurb）

15 组全部译完，chore 15/15、blurb 15/15。键是「chore|blurb」成对匹配，避免同名词条错配：

| chore | blurb |
|---|---|
| 扫掉蛛网 | 厚得能挂上一件外套。 |
| 撬开木板 | 有人从里面把它钉死了。为什么？ |
| 补抹灰墙 | 一碰就掉在手里，能看到板条了。 |
| 清走杂物 | 箍桶匠从没挪过的一堆东西，里面说不定有什么。 |
| 堵住鼠洞 | 有两只小眼睛正回望着你。 |
| 修补地板 | 踩错一步就直接掉进厨房。 |
| 刷洗地面 | 积了不知多少年，靴子都被黏住。 |
| 砍掉根须 | 上面有什么东西顺着石头往下长了不知多少年。 |
| 清掉碎石 | 塌下来的石头，下面还压着点什么。 |
| 把水舀干 | 又冷又静，比看上去深。 |
| 打扫楼梯口 | 很久没人走这条路了，你的靴子留下脚印。 |
| 点上灯 | 灯芯干了，但还点得着。 |
| 铲走积雪 | 是从大门吹进来的，这里没人把这当自己的活儿。 |
| 铺上新灯芯草 | 旧的被踩得发黑，里面还有去年冬天的骨头。 |
| 点起火篮 | 死灰，还有从大门灌进来的穿堂风。 |

### PET_DEFS（name / hint / arrives）

13 只全部译完，name 13/13、hint 13/13、arrives 13/13。hint 与 arrives 同样是成对键：

| 宠物 | hint | arrives |
|---|---|---|
| 小狼崽 | 灌木丛里有个小家伙总跟着老灰转。 | 跟着你走出灌木丛 |
| 小空心背 | 老空心背的窝里，闻起来不止一头獾。 | 跟着你从窝里摇摇晃晃地出来 |
| 小巨龙 | 法夫纳的宝藏里，有什么又小又暖的东西在动。 | 跟着你从宝藏堆里爬出来 |
| 红松鼠 | 你伐倒的树冠上有什么在叽叽叫。 | 顺着树干追着你爬下来 |
| 小水獭 | 有什么油亮的东西在盯着你的钓线。 | 收获之后爬上岸跟着你 |
| 矿层鼹鼠 | 你身边的矿层里有什么在刨。 | 从你敲开的矿缝里滚出来 |
| 小刺猬 | 荆棘丛里有什么在嗅来嗅去。 | 嗅着从荆棘里跟出来 |
| 收割鼠 | 最后一捆麦里有什么在筑窝。 | 从最后一捆麦里爬出来 |
| 酒馆猫 | 有什么在盯着厨房的鱼。 | 为鱼而来，就此留下 |
| 余烬蝾螈 | 锻炉的炭火里有什么在动。 | 从冷却的炭里爬出来 |
| 喜鹊 | 有什么在打量工坊的边角料。 | 为你的边角料落下来，就此留下 |
| 罐蟾 | 内尔的空罐堆里有什么在呱呱叫。 | 从一只空罐里爬出来 |
| 故障体 | 赠予之物，为答谢一份让 Freelance 变得更好的报告。 | 从信里迈出来，慢了半拍 |

arrives 一律译成「动作 + 跟着你」的短句，保留原文那种「它自己跟上来」的旁观视角。

### 实测

chore 15/15、blurb 15/15、petName 13/13、petHint 13/13、petArrives 13/13；
抽样运行值：扫掉蛛网 —— 厚得能挂上一件外套。；小狼崽 / 灌木丛里有个小家伙总跟着老灰转。 / 跟着你走出灌木丛。

### 剩余

DROP_CAVE_DEFS（text 24 条）、ATTUNEMENT_SOURCE_DEFS（name / description 18 条）、
玛拉那封信的正文、卡片提示里的 Logs 词表。

## 第六轮：洞穴描写与共鸣源

### DROP_CAVE_DEFS

name 6/6、text 6/6。

| 洞穴 | 描写 |
|---|---|
| 栖木崖洞 | 吊架下的崖洞，它的乌鸦在那儿做窝的时间，比这里吊死过任何人都要久。 |
| 蝙蝠窟 | 竖井旁一处高穹顶，顶上被栖息的蝙蝠染成一片白。 |
| 结网坑道 | 旧矿道里一段加了支撑的巷道，塞满了比坑木还老的蛛网。 |
| 最后的矿脉 | 矿工们下来就是为了这条矿脉。有些人还在挖。 |
| 洞螈水潭 | 流石下的黑色静水。每一潭里都有什么又长又白的东西在动。 |
| 滴水厅 | 满厅的钟乳石。不是所有的都是石头。 |

### ATTUNEMENT_SOURCE_DEFS

name 6/6、description 6/6。

| 来源 | 描写 |
|---|---|
| 环石 | 巫师塔下静水潭四周的一圈古老立石。天黑后会有游离的光点绕着它们。 |
| 陨星 | 一颗落在石阶台地上、在坑里裂开的星。裂缝里仍流着青色光，游离的光点聚在周围。 |
| 星击沉船 | 船冢里一艘被陨星穿透的船。肋板之间透出金光，游离的光点绕在残骸周围。 |
| 命运石 | 一块高耸的古老符文石。上面的符文缓缓移动，手按上去石头会嗡鸣。 |
| 九重环 | 九块古老立石围成的完美圆环。里面从不积雪，夜里符文更亮。 |
| 星柱 | 一根竖立在鹿堡正中的陨星，外面缠着铁、锁在两根火柱上。裂缝里流动着玫瑰色的光，游离的光点绕着它。 |

### 实测

caveName 6/6、caveText 6/6、attName 6/6、attDesc 6/6；
抽样：栖木崖洞 —— 吊架下的崖洞，它的乌鸦在那儿做窝的时间，比这里吊死过任何人都要久。
环石 —— 巫师塔下静水潭四周的一圈古老立石。天黑后会有游离的光点绕着它们。

### 信箱那封信的线索（下一轮）

全表扫描「one hundred gold」只命中 ITEM_DEFS，但逐个字段查却查不到 ——
说明信纸正文嵌在物品定义的**嵌套结构**里（不是顶层字符串字段）。
另有一组运行时符号可用：FreelanceMail、FreelanceMailboxTray、normaliseMailState、
LETTER_GIFTS、LODGING_WELCOME_LETTER_ID，说明信件是按物品 + 状态在运行时组装的。

下一步：把 ITEM_DEFS 递归展开找承载字段，再决定改数据还是走文本覆盖。

## 第七轮：玛拉的信 与 Logs 词表

### 信纸正文藏在物品的嵌套结构里

递归展开 ITEM_DEFS 才找到：路径是 `ITEM_DEFS.marasNote.note`，形状为

    note: {
      from: "Mara",
      body: ["{name},", "Morning. You owe me one hundred gold. …", …],
      signature: "Mara"
    }

之前的扫描只查顶层字段，所以一直没命中。译文（保留 {name} 占位符）：

1. {name}，
2. 早安。你欠我一百枚金币。那是一周的食宿、你的饭钱，外加多得对你没好处的一大堆麦酒。
3. 显然你没有。
4. 去干点有用的事。在镇上打听打听——这附近从来不缺要干的活。

署名与发信人同走一个「人名 → 中文」映射：玛拉。这个映射（npcDisplayNames，10 条）也顺带覆盖了
加里克、赫伯特、埃德温、皮普、奥林、内尔、托拜厄斯、芬尼克、安布罗斯。

### Logs 是物品分类名（sortFamily）

「在卡片上选择Logs。」里的 Logs 不是配方组，而是 `ITEM_DEFS[].sortFamily` ——
背包与卡片按它分类。18 种分类全部译完：

原木 / 手工制品 / 采集物 / 怪物掉落 / 农产品 / 熟肉 / 焦肉 / 熟鱼 / 焦鱼 /
种子 / 任务物品 / 容器 / 矿石 / 切好的鱼 / 卷轴 / 消耗品 / 家具 / 宝石

这一项之前被扫出 471 次命中（每个物品都带这个字段），实际只有 18 个不同取值。

### 实测

| 项 | 结果 |
|---|---|
| 信件正文 | 4/4 段中文，{name} 占位符原样保留 |
| 署名 / 发信人 | 玛拉 / 玛拉 |
| ITEM_DEFS.sortFamily | **310/310** 全中文 |
| 抽样 | logs.sortFamily = 原木；willowLogs.sortFamily = 原木 |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

## 第八轮：配方组名 与 护符饰品

### 配方组名：本来就是键值层

工作台左侧的分组与冶炼分组走 i18n，早已是中文，实测取值：

| 键 | 值 |
|---|---|
| workshop.kind.jewellery | 首饰 |
| workshop.kind.misc | 杂项 |
| workshop.kind.staves | 武器 |
| workshop.kind.leather | 制皮 |
| workshop.kind.bark | 法师法衣 |
| workshop.kind.fletching | 制箭 |
| workshop.kind.furniture | 家具 |
| forge.kind.components | 零件 |
| forge.kind.tools | 工具 |
| forge.kind.armour | 护甲 |

唯一缺口：`forge.kind.bars` 在**上游英文表里就没有这个键**（en 只有 components / tools / weapons /
greatWeapons / thrown / armour），所以那一栏没有可翻的键。补了字面量 Bars / bars → 锭材。
按现有校验规则不能凭空往表里加 en 没有的键，所以走文本覆盖。

### 护符与饰品

| 位置 | 问题 | 处理 |
|---|---|---|
| TELEPORT_AMULET_DEFS[].descriptionLast | A quartz amulet, its glow almost out. | 一枚石英护符，光芒将尽。 |
| TELEPORT_AMULET_DEFS[].name | Quartz Wayfarer Amulet | 石英旅者护符（复用 defNames） |
| GEAR_DEFS[].lockedReason | 45 件装备的解锁提示仍英文 | 45/45 全中文 |

lockedReason 有三类原文，头两类逐条加表，第三类（Not yet released.）加表后仍不断冒新变体
（Ranged / Magic / Devotion …），于是改成**形状 + 技能词表**：

    /^Locked until (.+) is released\.$/  →  {技能}尚未开放，暂锁。

技能词表复用 18 个技能名（远程 / 魔法 / 虔诚 / 共鸣 …）。这样以后再解锁新技能也不会漏。

### 实测

| 项 | 结果 |
|---|---|
| GEAR_DEFS.lockedReason | **45/45** |
| GEAR_DEFS.weaponType | 86/86 |
| 石英旅者护符 | 名称「石英旅者护符」，末次描述「一枚石英护符，光芒将尽。」 |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

## 第九轮：邮件系统、副本与试炼场

### 邮件系统：信件正文只有一处

全库扫描 `note.body`（信件正文的载体）：只有 `ITEM_DEFS.marasNote` 一处有正文，上一轮已译。
其余邮件是「礼包信」，正文由系统模板拼接，真正需要翻的是**礼包名**：

| 原文 | 译文 |
|---|---|
| Hallowe’en prezzy | 万圣节礼物 |
| Hallowe’en prezzy (test letter) | 万圣节礼物（测试信件） |
| Hallowe’en room prezzy | 万圣节房间礼物 |
| Hallowe’en room prezzy (test letter) | 万圣节房间礼物（测试信件） |

LETTER_GIFTS 4/4，走 setter 改写；邮件正文本身由 i18n 的 mail 模板生成，已经是中文。

### 副本：The Stockade（木栅寨）

DUNGEON_DEFS 是**多层嵌套**（routes → rooms → cache / boss），所以写了一个深遍历替换器
applyDeepText，把任意层级的字符串按词表换掉。40 条全译：

- 简介：营地里的哥布林不过是收账的。再往前，一座旧哨站堵住了北边的路。莫格伦·黑爪管它叫收费所，别人管它叫抢劫。
- 解锁提示：击败哥布林酋长，查出是谁在下令。
- 三条路线：破门而入 / 让寨子安静 / 抢回强盗
  - 破门而入：顺着大路直上。他听得见你来，东西一样不留。（最快，最难打。带足吃的。）
  - 让寨子安静：从排水沟摸上去。顺路砸掉战鼓和武库。（最长。他打起来既看不见、又没甲、也没预警。）
  - 抢回强盗：从墙下钻过去，走遍他存放赃物的每一处。（两处藏货。不做任何破坏，所以他会以全盛状态开打。）
- 房间：倒塌的门 / 收费场院 / 低矮地道 / 战鼓阁 / 破烂武库 / 排污沟 / 账房
- Boss：收费官；开场「莫格伦合上账本，伸手去拿桌下的钩刃。数字之后再改也不迟。」
- 结算：收费官倒下了 / 被逐出（保留 {roomName}、{roomIndex}、{roomCount} 占位符）

### 矿洞分层（DROP_DEPTH_DEFS）

吊架崖台 / 旧矿道 / 哭泣洞窟 / 骨坑 / 黑水湖 / 尚未绘制（后三层同用「尚未绘制」）

描写示例：哭泣洞窟 —— 滴石与萤虫的光。这底下的一切都又湿又瞎。

### 试炼场升级（GAUNTLET_UPGRADES）

更深的储粮间 / 墓间歇息 / 守狱者之克 / 骨护

### 实测

| 项 | 结果 |
|---|---|
| DUNGEON_DEFS 残留英文 | **none**（深遍历扫描 0 命中） |
| DROP_DEPTH_DEFS | 8 个名称全中文 |
| GAUNTLET_UPGRADES | 4/4 |
| LETTER_GIFTS | 4/4 |
| 抽样 | routes[0].summary = 最快，最难打。带足吃的。 |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

## 第十轮：武器描述 与 家具用途

### NEW_WEAPON_DEFS

name 21/21、description 21/21、weaponType 15/15、lockedReason 4/4。

武器描述（14 条互不重复，同族共用）：

| 原文 | 译文 |
|---|---|
| A fist-sized shield with a blade off its boss. | 拳头大的小盾，盾心探出一片刃。 |
| Three barbed points on a sea-worn shaft. | 三根带倒钩的尖头，装在被海水磨旧的杆上。 |
| A whaler’s lash, the fall still dark with oil. | 捕鲸人的鞭子，鞭梢还浸着鲸油。 |
| A pale hollow stem, its mouthpiece worn smooth. | 一段苍白的空茎，吹口被磨得光滑。 |
| A splinter of clear ice that never melts. | 一片澄澈的冰碴，从不融化。 |
| Vellum stiff with frost, and it never thaws. | 冻硬的犊皮纸，从不回暖。 |

新增 7 个武器类型：双持弩 / 单手短杖 / 单手鞭 / 双手吹箭筒 / 双手手炮 / 双手爪 / 双手三叉戟。
锁定提示复用上一轮的「形状 + 技能词表」逻辑（抽成 fixLockedReason，GEAR 与 NEW_WEAPON 共用）。

### 家具（FURNITURE_DEFS / LODGING_PIECE_DEFS）

| 字段 | 覆盖 | 说明 |
|---|---|---|
| name | 60/60、128/128 | 上一轮已译 |
| says（陈设旁白） | **60/60** | 60 条互不重复 |
| line（类别标签） | **60/60、94/94** | 19 个类别词 |
| how（获得方式） | **7/7** | 稀有度说明 |

says 是最有意思的一批，按物件本身的脾气写：

- 一张摇晃的台子，满是旧锯痕。
- 一盆炭火。当心袖子。
- 别人扔掉的木箱。现在是我的。
- 一袋干草。扎人。
- 它穿我的装备比我穿着好看。
- 几层我打算读的书。
- 一张三条腿的凳子。从不晃。
- 一盆蕨，没人管反而长得好。
- 两只木箱一块板。一张桌子。
- 一张炼金台。上面有什么在冒泡。
- 一块粉笔板，记着谁会跟着来。
- 一座被法夫纳烧灼、抓挠过的墓箱。

line 的 19 个类别：工作台 / 壁炉 / 箱子 / 床 / 搁架 / 衣柜 / 书柜 / 镜子 / 地毯 / 桌子 /
坐具 / 盆栽 / 挂画 / 装饰 / 铁匠台 / 药台 / 火葬台 / 祭坛 / 宝石台（外加落地灯/壁灯/悬梁灯/武器架/铠甲架/宠物窝/宠物名册）。

how 的例子：獠牙野猪，1/800；河边钓鱼，2000 次一尾；灰狼，1/500；
「从莫格伦手上拿的真货。它会离开你的背包挂在这里，直到你把它取下。」

### 实测

| 表 | 字段 | 结果 |
|---|---|---|
| NEW_WEAPON_DEFS | name / description / weaponType / lockedReason | 21/21、21/21、15/15、4/4 |
| FURNITURE_DEFS | name / says / line | 60/60、60/60、60/60 |
| LODGING_PIECE_DEFS | name / how / line | 128/128、7/7、94/94 |

键值校验：11,783 键，占位符 0 错、换行 0 错、未知键 0。

## 第十一轮：成就条件 与 更新日志（第一批）

### 成就达成条件：其实不需要单独翻

ACHIEVEMENT_DEFS 的字段只有 id / name / description / category / tier / type / target。
界面上「达成条件」那一行就是 description（例如「击败第一个敌人。」），而它早已是中文；
type / target 只用于算进度数字，不上屏。所以这一项无需额外处理，验证过字段即可。

### 更新日志：55 个版本 / 901 条

设置里的「更新说明」读 FreelanceConfig.CHANGELOG：55 个版本，每个含 title、summary，
以及 sections.new / changes / quality / fixes 四个小节，合计 **901 条**英文。

本轮先做最新两个版本（玩家打开就看到的），共 **65 条**：

- 小节标签：新增 / 变更 / 体验优化 / 修复
- 0.2.33「试炼场」：标题、简介、20 条新增、7 条变更、2 条体验优化
- 0.2.32「交易站」：标题、简介、17 条新增、9 条变更、5 条体验优化

译本示例：

- 试炼场：荒脊地上、布兰布尔顿以南的新地点，战斗 1 级即可进入。从布兰布尔顿出发需 8 秒。
- 每逢第 5 层有守狱者。
- 攀登只带身上穿的装备、最多 20 份同一种食物与 20 份同一种药水。
- 移动速度不再有上限。加成改为缩短路程：快 25% 即用时为原来的五分之四。
- 每笔成交收 3% 手续费，由卖家承担。上架价不得低于杂货铺收购价。
- 羽毛掉落：吊架鸦 9–16（原 1–3），黑背鸥 22–44（原 4–10）…

### 实测

| 项 | 结果 |
|---|---|
| 小节标签 | 新增 / 变更 / 体验优化 / 修复 |
| 0.2.33 标题 / 简介 | 试炼场 / 试炼场是荒脊地上的一处新地方… |
| 0.2.33 前三条 | 全部中文 |
| 剩余英文条目 | 870 / 901（53 个旧版本待译） |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

### 待续

0.2.31 及更早共 53 个版本、870 条。按版本从新到旧分批推进，下一批 0.2.31 / 0.2.30 / 0.2.29 / 0.2.28。

## 第十二轮：更新说明全译完成（55 个版本 / 886 条）

设置 → 更新说明 现在整块是中文，运行态扫描 **englishLeft = 0**。

### 覆盖

| 项 | 数量 |
|---|---|
| 版本 | 55（0.2.33 → 0.1.0） |
| 标题 | 55 |
| 简介 | 51 |
| 小节条目（new / changes / quality / fixes） | 703 |
| 旧格式 lines 数组（0.1.5 → 0.1.0） | 77 |
| 小节标签 | 4（新增 / 变更 / 体验优化 / 修复） |
| 日期 | 55 条，格式化为「2026 年 11 月 29 日」 |

### 做法

1. 分批译：按版本从新到旧，每批约 60 到 70 条，译完即 `gen_pack` + `node --check` + `cp` + `validate`，
   每批都是一次可用的完整包，中途不会留下半截状态。
2. 键是**英文原文**，所以同一句话在不同版本重复出现时自动复用。
3. 旧版本用的是另一种结构（`lines` 数组，没有小节），单独扫出来补译：0.1.5 到 0.1.0 共 77 条。
4. 日期不是文本而是字段，改在 setter 里格式化：`29 November 2026` → `2026 年 11 月 29 日`。

### 术语

沿用全局 glossary：委托金、光尘、虔诚、共鸣、精通、装备袋、补剂、票据、遗物碎片、
幽魂精华、木栅寨、鹿堡、哭泣草甸、柳木渡口、空心灌木丛、亡者断崖、霜原、灰牙、试炼场。

### 实测

| 项 | 结果 |
|---|---|
| 版本数 | 55 |
| 含空白的字符串 | 359 |
| 残留英文 | **0** |
| 最新版本 | 0.2.33 ｜ 试炼场 ｜ 2026 年 11 月 29 日 |
| 最旧版本 | 0.1.0 ｜ 标题界面与草甸 |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

## 第十三轮：全库扫描与收尾

### 扫描方法

遍历所有形如 `*_DEFS / *_UPGRADES / *_TIERS / *_SIZES / *_CLIENTS / *_SECTIONS / *_GIFTS / Relics` 的全局，
递归到第 5 层，只取**展示类字段名**（name / title / label / text / desc / lore / blurb / hint / line /
said / body / summary / effect / condition / message / how / tip / intro / subtitle / note / lockedText …），
筛出含字母、不含汉字、长度 > 3 的字符串。

结果：30 张表、294 处命中，**去重后 185 条真正需要翻译**（大量重复标签与 id 混在里面）。

### 本轮补掉的（185 条）

| 表 | 唯一条数 | 例子 |
|---|---|---|
| DROP_KIND_DEFS | 67 | Gibbet Crow 吊架鸦；Eye Peck 啄眼；A ragged crow. It wants my eyes. 一只羽毛破烂的乌鸦。它想要我的眼睛。 |
| COMPLETION_OBJECTIVE_DEFS | 10 | Creatures Discovered 已发现生物；Drop Collection 掉落收藏；Cave Mastery 洞穴精通 |
| COMBAT_STYLE_DEFS | 22 | Accurate 精准 / Aggressive 强攻 / Defensive 防守 / Rapid 速射 / Longrange 远程 + 各自说明与提示 |
| MINING_ROCK_DEFS | 10 | The Deep Cut 深切矿脉；The Blackbrine Seam 黑卤矿层；Dwarrowsilver 矮银 |
| FORAGE_PATCH_DEFS | 8 | Thornchoke Bramble 棘喉荆棘；Meadowcap Ring 草甸菇圈；Old Cairn 旧石堆 |
| ATTUNEMENT_TIER_DEFS | 8 | Faint 微弱 / Vibrant 明亮 / Radiant 辉光 / Brilliant 璀璨 / Blinding 眩光 / Stellar 星辉 / Celestial 天穹 / Primordial 元初 |
| DROP_ROOM_DEFS | 8 | Fight 战斗 / Swarm 群怪 / Elite 精英 / Still Pool 静水潭 |
| FISHING_SPOT_DEFS | 7 | Slackwater Bend 缓水湾；The Eelbeds 鳗床；The Lamp Pool 灯池 |
| CRAFTING_GROUP_DEFS | 7 | Fletching 制箭；Leatherworking 制皮；Mage's Garb 法师法衣 |
| WOODCUTTING_TARGET_DEFS | 5 | Ghostbirch 鬼桦；The Drowned Alder 溺没桤木 |
| RARITY_DEFS | 5 | Common 普通 / Uncommon 精良 / Rare 稀有 / Epic 史诗 / Legendary 传奇 |
| TAVERN_MILESTONE_DEFS | 4 | Proven Hunter 老练猎手；Celebrated Contractor 知名承包人 |
| FREELANCER_TITLE_DEFS | 4 | Garrick's Own 加里克亲随；Trusted Hand 信赖之手 |
| 其余小表 | 20 | PLANNED_SKILL_DEFS / FITTING_DEFS / TAVERN_TROPHY_DEFS / CRAFTED_RANGER_SET_DEFS / MASTERY_PROFILE_DEFS / ACT_DEFS / PLANNED_TOWN_SERVICE_DEFS / FEEDBACK_ROOM_ITEM_DEFS / HALLOWEEN_2026_ROOM_ITEM_DEFS |

做法：一张 `miscTableNames` 词表 + `applyDeepText` 深遍历，挂到这 23 张表的 setter 与轮询上。

### 扫完剩下什么

| 残留 | 性质 |
|---|---|
| `ACHIEVEMENT_DEFS[].note = "fell" / "wave" / "jackpot"` | **美术/动画 id**，不是文本（同条目的 name/description 已是中文） |
| `Freelance` / `Idle Freelance` | 品牌 |
| `v0.2.33` | 版本号 |
| `Admin` / `Walk x10` | 开发者调试入口 |
| `https://sezl.itch.io/...` devlog 链接 | URL |

运行时 DOM 扫描（标题界面）：只剩 `Freelance`、`Idle Freelance`、`v0.2.33`、`Admin`、`Walk x10`。

### 全库最终数字

| 层 | 规模 |
|---|---|
| 键值层 FreelanceStrings.zh | 8,330 |
| 数据层 FreelanceDataText | 3,453 |
| 区域层 | 86 |
| 硬编码标签 | 226 + 11 条形状规则 |
| 数据标签层（含本轮 185） | 323 |
| 对话层 | 31 |
| 更新说明 | 886 |
| 键值校验 | 11,783 键，占位符 0 错、换行 0 错、未知键 0 |

## 第十四轮：截图反馈的拼接句残留

这一批的共同点：**残留在拼接句里**，整串既不在词表里，也不是纯英文节点，所以之前的精确匹配和纯英文扫描都漏掉。

### 修法

1. **新增形状规则**（整条文本匹配）：
   - `^(.+) Psalm$` → `$1圣咏`（游侠誓约 Psalm → 游侠誓约圣咏）
   - `^Bounty: (.+)$` → `悬赏：$1`
   - `^给(.+)的BOUNTY$` → `给$1的悬赏`
   - `^Bank Shelf (\d+)\s*›\s*(\S+)$` → `银行格位 $1 › $2`
   - `^(\d+) / (\d+) slots$` → `$1 / $2 格`
2. **新增行内替换层 applyInline**：整串没命中词表时，再做一组固定形状的替换
   - `制作a` → `制作`（游戏给物品名加了英文冠词）
   - `Smiting / Smithing / Crafting / Farming / Fishing / Mining / Foraging / Forestry / Cooking / Alchemy` → 对应中文技能名
   - 汉字后紧跟的英文复数 s（后接句号或空格）→ 去掉
3. **补人名字面量**：Pip / Garrick / Orin / Nell / Edwin / Mara / Herbert / Tobias / Fennick / Ambrose
   （店主名在 bundle 里是写死的表，不在 TOWN_NPCS 里）
4. 补 `Stonehand's Forge`、`Quartermaster's Habit` 的直引号变体（此前只收了弯引号版）。

### 实测

商店面板复扫：纯英文节点只剩 `I`（罗马数字）与 `2.9s`（秒数），
`Pip` 与 `0 / 40 slots` 已消失。

### 待验

柜台、配方卡、升级板三个面板需要开在对应页签才能复扫；
形状规则与行内规则已进包并通过语法与键值校验，下一轮开面板复核。

## 第十五轮：三块面板复核

### 实际做了的验证

1. **把规则从构建产物里抽出来跑**（tools/test_rules.js 直接读 patch/i18n-zh.js 的 TEXT_PATTERNS 与 INLINE_RULES），
   用截图里的原串逐条测：

| 输入 | 输出 |
|---|---|
| 游侠誓约 Psalm | 游侠誓约圣咏 |
| 圣咏 Psalm | 圣咏（不会叠成「圣咏圣咏」） |
| Bounty: 草甸鸡 | 悬赏：草甸鸡 |
| 给玛拉的BOUNTY | 给玛拉的悬赏 |
| Bank Shelf 40 › 41 | 银行格位 40 › 41 |
| 0 / 40 slots | 0 / 40 格 |
| 制作a青铜飞刀需要Smiting 5。 | 制作青铜飞刀需要锻造 5。 |
| 击败 100 个草甸鸡s。 | 击败 100 个草甸鸡。 |

2. **修掉一个真 bug**：INLINE_RULES 里的 `\b` 在 Python 里被当成退格符写进产物，
   技能名替换整条失效。改成不带边界的纯词匹配后生效。

3. **升级板实机复核**（打开杂货铺 → 升级页）：只剩一个纯数字节点 `100 › 1K`（银行格位 100 → 1000），
   数字串不算文本，保留。

### 仍待实机

柜台（自由职业者公会 → 柜台）与配方卡（工作台配方悬停）需要走完整流程才能打开，
本轮只做了规则级验证与升级板实机，这两处下一轮补。

## 第十六轮：柜台实机复核 + 全 TAB 扫描

### 柜台

实机打开自由职业者公会 → 柜台，扫描发现「**Garrick的柜台**」——
店主名被拼进了句子，整串不等于 "Garrick"，所以词表命中不了。

补了一组**人名行内替换**：Garrick 加里克 / Pip 皮普 / Orin 奥林 / Nell 内尔 / Edwin 埃德温 /
Mara 玛拉 / Herbert 赫伯特 / Tobias 托拜厄斯 / Fennick 芬尼克 / Ambrose 安布罗斯 /
Mogren Blacknail 莫格伦·黑爪 / Stonehand's Forge 石手锻炉。

复核后柜台只剩一条 MIX：「如果屏幕转不过来…iPhone…Android…」——这是中文句子里的品牌名，应保留。

### 全 TAB 扫描

对开始游戏 / 角色 / 登录 / 更新日志 / 设置 / Admin / 装备 / 虔诚 / 魔法 / 精准 / 强攻 / 防守 等页签逐个点击后扫描：

- **PURE（纯英文节点）：0**
- **MIX：1**，即那条旋转提示（iPhone / Android 品牌名）

### 结论

界面层已无待译英文；剩下的都是品牌名、版本号、开发者入口与美术 id。
配方卡的实机路径（需要先拥有房间并买工作台）本轮仍未走；其文本已由
「制作a→制作」「Smiting→锻造」两条行内规则覆盖，并用真实字符串验证过。

## 第十七轮：圣咏描述句

截图里那条「Read to learn 骑士誓约, a Devotion prayer for level 30.」是**半译状态**：
祈祷名已由数据层换成中文，但整句的**框架**来自 bundle 里写死的模板，
它既不在 i18n 表里，也不等于 FREELANCER_SHOP_DEFS 里的原始英文（那里的 name 已被替换），
所以按原文精确匹配两头都落空。

补一条形状规则（整串匹配）：

    ^Read to learn (.+), a Devotion prayer for level (\d+)\. Consumed when learned\.$
      → 阅读以学会「$1」，一段供虔诚 $2 级使用的祈祷。学会即消耗。

同时把 FREELANCER_SHOP_DEFS 里 8 条圣咏说明的**弯引号版本**（Knight’s 等）补进词表，
数据层也能直接命中。

规则自测（从构建产物里抽出来跑）：

| 输入 | 输出 |
|---|---|
| Read to learn 骑士誓约, a Devotion prayer for level 30. Consumed when learned. | 阅读以学会「骑士誓约」，一段供虔诚 30 级使用的祈祷。学会即消耗。 |
| Read to learn 骨护, a Devotion prayer for level 66. Consumed when learned. | 阅读以学会「骨护」，一段供虔诚 66 级使用的祈祷。学会即消耗。 |

现有形状规则 19 条、行内规则 20 条。

## 第十八轮：台子银行服务说明

截图那条是「升级板」的服务说明：「Bars and gear you smelt or forge go straight to your bank instead of your bag.」
来源是 `BENCH_BANK_SERVICES`（11 条：锻炉 / 药铺 / 工坊 / 农场 / 告示板 / 火焰 / 压具，各含 deposit 与 pull）。

处理：
1. 译了 11 条 name + 11 条 sentence + 7 个 place，走 setter 深遍历；
2. 实测发现运行时仍显示英文（表未冻结，但界面在渲染时取了另一份拷贝），
   于是把同一批 17 条**同时写进文本覆盖词表**，渲染到 DOM 时直接换掉。

译例：
- Bars and gear you smelt or forge go straight to your bank instead of your bag.
  → 你冶炼或锻造出的锭与装备会直接进银行，而不是背包。
- The forge takes ore and bars from your bank once your bag runs short.
  → 背包不足时，锻炉会从银行取矿石与锭。
- Sowing takes seeds and compost from your bank once your bag runs short.
  → 背包不足时，播种会从银行取种子与堆肥。
- Deliveries and commissions take their goods from your bank once your bag runs short. For gear, the plainest copy goes first, never one marked Keep.
  → 背包不足时，交付与定制会从银行取货。装备优先取最朴素的那件，绝不取标记了「保留」的。

## 第十九轮：墙纸与地板说明

截图「橡木板条墙 / Upright oak boards with a batten over each seam.」——名称已译，说明没译。

来源：`LODGING_LOOK_DEFS[].line`（16 条墙纸与地板的一句话说明）。名称在第一轮就译了，
但 `line` 这个字段没进词表。

译完 16 条：

| 原文 | 译文 |
|---|---|
| Upright oak boards with a batten over each seam | 竖立的橡木板，每条接缝上压着一条压条 |
| Dark beams and a brace over whitewashed daub | 白灰篱墙上架着深色梁与斜撑 |
| A small cottage flower print on green | 绿底上一朵小屋花卉印花 |
| Wood to the dado, red plaster above | 下半木护墙，上方是红色灰泥 |
| A beaten earth floor | 夯实的泥土地面 |
| Broad boards in a warm honey stain | 宽板，刷着温暖的蜜色 |
| Round logs stacked and chinked with moss | 圆木层层叠起，缝隙用苔藓填塞 |
| Green staves under a carved arcade | 雕花拱廊下的绿色板条 |
| A woven coverlet of diamonds in Falu red | 法鲁红菱格纹的编织覆面 |
| Gilt dragons twined on black | 黑底上盘绕的鎏金龙 |
| Wide half-logs, dark with pine tar | 宽大的半圆木，被松焦油浸得发黑 |
| Black boards with a gold inlay | 黑板上嵌着金线 |

同样走两层：表替换（lookLines）+ 覆盖词表（16 条已进硬编码表，保证 DOM 层替换）。

## 第二十轮：配方卡副标题里的台子名

截图「Hearth, II 级 · 需要: 手工 5」——工艺配方卡片的名字是中文（铁灶配方），
副标题开头的**台子名**还是英文。

原因同上：这句话由拼接构成（`{台子名}, {罗马} 级 · 需要: 手工 {n}`），
台子名是 bundle 里的固定词，不是表字段，也不是整条英文节点。

修法：8 条以行首锚定的行内规则
（Hearth 壁炉 / Workbench 工作台 / Blacksmith 铁匠台 / Apothecary 药台 /
Forge 锻炉 / Pyre 火葬台 / Altar 祭坛 / Lapidary 宝石台）。

自测：

| 输入 | 输出 |
|---|---|
| Hearth, II 级 · 需要: 手工 5 | 壁炉，II 级 · 需要: 手工 5 |
| Workbench, III 级 · 需要: 手工 30 | 工作台，III 级 · 需要: 手工 30 |
| Blacksmith, III 级 · 需要: 手工 35 | 铁匠台，III 级 · 需要: 手工 35 |

行内规则累计 28 条，形状规则 19 条。

## 第二十一轮：多文本字段全表排查

按上一轮承诺，把 `line / sentence / text / how / source / detail / note / blurb / says / body /
summary / effect / condition / hint / tip / intro / subtitle / label / title / description`
这些字段在所有 `*_DEFS / *_SERVICES / *_UPGRADES / *_TIERS / *_STORES` 全局里逐层扫了一遍。

### 结果

| 字段 | 剩余英文唯一值 |
|---|---|
| note | 17 —— 全是美术/动画 id（fell / lostPiece / packOfFour …） |
| line / sentence / text / how / source / detail / blurb / says / body / summary / effect / condition / hint / tip / intro / subtitle / label / title / description | **0** |

也就是说前几轮补掉的 `line`（墙纸）、`sentence`（台子银行）、`text`（圣咏）、`how`（家具来源）
之后，这些字段已经清空。

### 补齐：地板与木色列表

排查时发现两张**不在 `*_DEFS` 命名规范里**的数组：`LODGING_FLOORS`、`LODGING_STAINS`
（墙纸 `LODGING_WALLS` 不存在）。它们的 name 与 source 全英文，已补 32 条：

| 原文 | 译文 |
|---|---|
| Bare Boards / Wide Plank / Parquet / Herringbone | 素板 / 宽板 / 拼花地板 / 人字纹 |
| Cobbles / Chequer Tiles / Terracotta / Rush Matting / Marble | 鹅卵石 / 棋盘砖 / 赤陶 / 灯芯草席 / 大理石 |
| Raw / Honey / Dark Oak / Ebony / Pine Tar / Grey Wash | 原色 / 蜜色 / 深橡 / 乌木 / 松焦油 / 灰刷 |
| Yours from the start | 初始自带 |
| Tinkering 10 / 15 / 25 / 30 / 40 | 修补 10 / 15 / 25 / 30 / 40 |
| Tinkering 45, from Black Alder | 修补 45，取自黑桤木 |
| Mining find / Foraging find | 采矿所得 / 采集所得 |
| Mara's catalogue | 玛拉的目录 |
| Pattern page: the Old Quarry | 图纸页：旧采石场 |
| The Rime's dungeon, very rare | 霜原副本，极为稀有 |
| In a look from Morcar's stall | 见于莫卡摊上的一套外观 |

同样双层：表替换（lookListTexts）+ 覆盖词表（32 条已进硬编码表，共 303 条）。

## 第二十二轮：任务面板「空货架」

截图里的残留分三类，都已处理：

| 位置 | 原文 | 译文 |
|---|---|---|
| 皮普的招呼 | Looking's free, friend. Touching costs extra. | 看看不要钱，朋友。动手才收费。 |
| 步骤说明 | Catch them at Slackwater Bend and cook them in the Tavern's Kitchen or at any cooking fire. Each Oak log cooks three times, so chop a few extra for the fire. Burnt fish don't count. | 在缓水湾钓到，再到酒馆厨房或任意火堆上烹饪。每根橡木原木能烧三次，所以多砍几根备着。焦鱼不算。 |
| 备注 | The goblins at the Goblin Camp carry them, though not often. | 哥布林营地的哥布林身上带着，不过不常有。 |
| 目标行 | Bring 皮普 20 Oak Logs | **给皮普带 20 份橡木原木** |

「目标行」是拼接句：`Bring {client} {n} {item}`，客户名已被数据层换成中文，框架和物品名还是英文。
解法分两步：

1. 形状规则：`^(Bring|Take|Deliver) (.+?) (\d+) (.+)$` → `给$2带 $3 份$4`
2. 物品/地名行内规则：Oak Logs 橡木原木、Cooked River Fish 熟河鱼、Stolen Provisions 偷来的口粮、
   Slackwater Bend 缓水湾、Goblin Camp 哥布林营地

自测：

| 输入 | 输出 |
|---|---|
| Bring 皮普 20 Oak Logs | 给皮普带 20 份橡木原木 |
| Bring 皮普 20 Cooked River Fish | 给皮普带 20 份熟河鱼 |
| Bring 皮普 20 Stolen Provisions | 给皮普带 20 份偷来的口粮 |

硬编码标签 314 条，行内规则 33 条。

## 第二十三轮：种植解锁里的草药名

截图「种植Gildroot」「种植Emberleaf」——动词已中文化，草药名还是英文。

这类草药名在数据层有中文（镀根草 / 灰烬叶），但拼进「种植{草药}」这种 label 时用的是
bundle 里的英文词，所以补了 7 条行内规则：

Gildroot 镀根草 / Emberleaf 灰烬叶 / Frostbell 霜铃 / Mirewort 沼草 / Thornmallow 棘锦葵 /
Sunwort 日阳草 / Meadowcap 草甸菇

自测：

| 输入 | 输出 |
|---|---|
| 种植Gildroot | 种植镀根草 |
| 种植Emberleaf | 种植灰烬叶 |
| Lv 1 种植Frostbell | Lv 1 种植霜铃 |

行内规则累计 49 条。

### 一处术语不统一（待定）

更新说明里我把 Gildroot 译作「金根」，而数据层的物品名是「镀根草」。
玩家实际看到的是「镀根草」，所以最新一轮规则统一取「镀根草」；
更新说明里那处仍是「金根」，需要的话我可以把 changelog 里的 3 处一起改成「镀根草」。

## 第二十四轮：草药术语统一

统一基准取**数据层实际显示的名称**（玩家在物品栏与任务里看到的那套），
其余写法全部向它对齐：

| 旧写法 | 统一为 | 依据 |
|---|---|---|
| 金根 | **镀根草** | 任务对话与物品名均为「镀根草种子」 |
| 余烬叶 | **灰烬叶** | 解锁条目显示「灰烬叶种子」 |
| 棘锦葵 | **刺锦葵** | 数据层物品名为「刺锦葵」 |
| 草甸菇 | **草地菇** | 炖菜材料写作「草地菇」 |

改动范围：

1. `zh/datalabels.json` —— 更新说明里的 3 处（0.2.31 温室那版）
2. `zh/hardcoded.json` —— 覆盖词表里的相关条目
3. `tools/gen_pack.py` —— 行内规则里的草药名（Gildroot / Emberleaf / Thornmallow / Meadowcap）
4. `zh/ui*.json` —— 键值层若有同名写法一并改

复查：四个旧写法在全库（datalabels / hardcoded / ui / zh_data）残留 **0**。

## 第二十五轮：烹饪菜名 + 后缀词排查

### 烹饪菜名（COOKING_RECIPES）

截图里「熟河鱼」是中文，其余还是英文 —— 因为这张表叫 `COOKING_RECIPES`，
**不带 `_DEFS` 后缀**，历次扫描都没覆盖到。15 条全译：

熟河鱼 / 熟坑塘丁鲷 / 熟沼泽鳗 / 熟鼠排 / 熟鸡 / 熟狼排 / 熟野猪腿 / 熬制树液 / 灯油 /
处理好的蟹 / 熟棘背鳐 / 熟乌贼 / 熟臭颚鱼 / 熟羊肉 / 烤野兔

表替换 + 覆盖词表双保险。

### 后缀英文词排查

扫了所有 window 对象里「汉字后面跟英文词」的字符串（渲染前的数据层），**结果为空** ——
说明这类残留**只存在于运行时拼接出来的文本里**，不在数据里，只能靠规则与截图补。

目前已覆盖的后缀类规则（行内）：

| 规则 | 效果 |
|---|---|
| Motes → 光尘 | 微弱 Motes → 微弱 光尘 |
| slots → 格 | 0 / 40 slots → 0 / 40 格 |
| Psalm → 圣咏 | 游侠誓约 Psalm → 游侠誓约圣咏 |
| 台子名（Hearth / Workbench / Blacksmith / Apothecary / Forge / Pyre / Altar / Lapidary） | Hearth, II 级 → 壁炉，II 级 |
| 技能名（Smiting / Smithing / Crafting / Farming / Fishing / Mining / Foraging / Forestry / Cooking / Alchemy） | …需要Smiting 5 → …需要锻造 5 |
| 物品名（Oak Logs / Cooked River Fish / Stolen Provisions 等） | 给皮普带 20 份橡木原木 |
| 草药名（Gildroot / Emberleaf / Frostbell / Mirewort / Thornmallow / Sunwort / Meadowcap） | 种植Gildroot → 种植镀根草 |
| 人名（Pip / Garrick / Orin / Nell / Edwin / Mara / Herbert / Tobias / Fennick / Ambrose / Mogren Blacknail） | Garrick的柜台 → 加里克的柜台 |

行内规则 53 条、形状规则 19 条、硬编码标签 328 条。

## 第二十六轮：不依赖表名的全量扫描

### 方法

遍历 window 上所有对象属性（不看命名），递归到第 4 层，跳过超大对象（>1.5MB），
用「像展示文本」的判据过滤：

- 含空格（排除 id、颜色、SVG path、变换矩阵）
- 不是纯小写/下划线/连字符（排除 snake_case id）
- 不是纯字母数字（排除 camelCase id）
- 不是 URL、不是版本号、不含汉字

工具：`tools/all.js`（结果落盘 `build/all_sweep.json`）。

### 结果：45 个全局、722 条

按条数排序的前若干：

| 全局 | 条数 | 例子 |
|---|---|---|
| FreelanceDevotionGlyphs | 172 | （SVG path，误报，不是文本） |
| FreelanceAtlasGeo | 79 | The market town at the crossroads of the Bramblelands. |
| FreelanceWorldMap | 60 | 同上（地图地点描述） |
| GEM_FACETS | 43 | Plain Cut |
| CHARACTER_LOOKS | 40 | Swept Back |
| FreelanceLooksFeatures | 26 | （SVG path，误报） |
| FEEDBACK_ROOM_PIECES | 24 | Counter Box |
| HOLD_COLLECTION_WARES | 21 | A tafl game, left half played. |
| LODGING_DYES / LODGING_PATTERNS | 21 / 17 | Yours from the start |
| HOME_STATION_FURNITURE | 20 | Blacksmith's Bench |
| FreelanceStageFeel / FreelanceStageInteract | 19 / 7 | Drag food or a potion here to use it now. |
| LODGING_DYES 等 | — | — |
| DROP_UNIQUE_GEAR | 16 | Picked Clean |
| COOKING_RECIPES | 15 | Cooked River Fish（本轮已译） |
| SETTLEMENT_NPCS | 14 | She keeps the hearth roaring, and the mead. |
| NOTORIOUS_DEFS | 11 | Old Gnaw |
| STEW_FISH | 10 | River Fish |
| FEEDBACK_REWARDS | 10 | Suggestion Box |
| FREELANCER_CONTRACT_POOL | 10 | Ground from bones with a Pestle & Mortar, a bone at a time. |
| MASTERY_TIER_DEFS / DROP_CAVE_MASTERY_TIER_DEFS | 10 / 10 | Mastery I |
| TRAVEL_ROUTE_TEXT | 10 | You leave the Brambleton gates and follow the worn path into the open meadow. |
| FARMING_PREVIEW_CROPS | 9 | Harvests Grimy Gildroot |
| LODGING_LOFT_GROUPS | 7 | Weapon Rack |

### 结论

- 真实待译量约 **700 条**（扣掉 SVG path 与变换矩阵的误报后约 520 条）
- 这批全是 `*_DEFS` 命名之外的表：地图地点描述、捏人外观名、宝石切工、染色/图案来源、
  家具群组、掉落特效名、定居点 NPC 描述、臭名昭著怪名、旅行散文、农场预览等
- 分两批做比较稳：**界面可见**（地图描述、外观名、家具、旅行散文、农场预览）
  与**次要**（宝石切工、掉落特效、收藏品旁白）

下一轮按这个顺序推进。

## 第二十七轮：第一批「界面可见」翻译完成

按不依赖表名的扫描结果，先做可见面。共译 **124 条**：

| 全局 | 条数 | 内容 |
|---|---|---|
| FreelanceAtlasGeo / FreelanceWorldMap | 65 | 地图地点名与描述（含 THE 大区名） |
| CHARACTER_LOOKS | 40 | 捏人外观：发型 / 胡须 / 面部印记 |
| TRAVEL_ROUTE_TEXT | 10 | 旅行散文 |
| FARMING_PREVIEW_CROPS | 9 | 农场预览（收获与调味效果） |
| HOME_STATION_FURNITURE | — | 复用 defNames 与 furnitureSays，未新增词条 |

### 译例

- A dead keep on the Scarplands. Something lights its windows every night.
  → 荒脊地上一座死去的堡垒。每晚都有什么东西点起它的窗。
- An ancient river of blue ice seals the way north. Isgrim, the Last Giant, guards the path he cannot take.
  → 一条古老的蓝冰之河封住了北去的路。最后的巨人伊斯格里姆守着他自己走不了的那条道。
- Nobody who climbed down has climbed back up.
  → 下去的人没有一个爬回来过。
- You leave the Brambleton gates and follow the worn path into the open meadow.
  → 你走出布兰布尔顿城门，沿踩旧的小路走进开阔的草甸。
- Swept Back / Mutton Chops / Woad Stripes / Mad Squint
  → 后梳 / 羊排胡 / 菘蓝纹 / 疯狂眯眼

### 实测（运行时按全局统计「含空格的字符串」）

| 全局 | 中文 / 剩余英文 |
|---|---|
| CHARACTER_LOOKS | 全部中文（0 英文） |
| TRAVEL_ROUTE_TEXT | 全部中文（0 英文） |
| FARMING_PREVIEW_CROPS | 全部中文（0 英文） |
| HOME_STATION_FURNITURE | 全部中文（0 英文） |
| FreelanceAtlasGeo | 剩 13 条 —— 全是 `Combat 24` 这类等级标签，由形状规则在渲染时转成「战斗 24」 |

### 下一批

第二批（次要面）约 300 条：GEM_FACETS 43、FEEDBACK_ROOM_PIECES 24、HOLD_COLLECTION_WARES 21、
LODGING_DYES 21、LODGING_PATTERNS 17、DROP_UNIQUE_GEAR 16、SETTLEMENT_NPCS 14、
NOTORIOUS_DEFS 11、STEW_FISH 10、FEEDBACK_REWARDS 10、FREELANCER_CONTRACT_POOL 10、
MASTERY_TIER_DEFS 10、LODGING_LOFT_GROUPS 7、FreelanceStageInteract 7。

## 第二十八轮：第二批（进度）

### 已完成：100 条

| 全局 | 条数 | 内容 |
|---|---|---|
| MASTERY_TIER_DEFS | 10 | 精通 I–V 及其加成（命中 / 伤害 / 攻击间隔 / 战利品翻倍） |
| STEW_FISH | 10 | 炖菜鱼名与风味（如「一碗清而实在的炖菜」） |
| NOTORIOUS_DEFS | 11 | 臭名昭著怪名：老啃 / 红母鸡 / 黑汤姆 / 苍白者 / 绅士杰克 / 水蛭之母 / 海军上将… |
| FEEDBACK_REWARDS | 10 | 反馈奖励：意见箱 / 昆虫罐 / 书桌 / 音乐盒 / 故障体 / 发条行者 |
| LODGING_DYES | 19 | 染色名与来源：粉笔白 / 茜草红 / 菘蓝蓝 / 法鲁红… |
| LODGING_PATTERNS | 16 | 图案名与来源：摄政条纹 / 常春藤花架 / 鎏金格栅 |
| FREELANCER_CONTRACT_POOL | 9 | 如「用杵臼把骨头磨成粉，一次一根」 |
| SETTLEMENT_NPCS | 6 | 鹿堡居民简介 |
| LODGING_LOFT_GROUPS | 7 | 复用 furnitureLines 词表 |

### 实测结果

| 全局 | 剩余英文 |
|---|---|
| MASTERY_TIER_DEFS / STEW_FISH / NOTORIOUS_DEFS / FEEDBACK_REWARDS / LODGING_DYES / LODGING_PATTERNS | **0** |
| LODGING_LOFT_GROUPS | 0（改用 furnitureLines） |
| FREELANCER_CONTRACT_POOL | 1（原文被截断，键对不上） |
| SETTLEMENT_NPCS | 8（NPC 长台词同样被截断，需取完整原文） |

### 剩余（下一轮）

| 全局 | 条数 |
|---|---|
| DROP_UNIQUE_GEAR | 76（装备名 + 风味 + 特效名） |
| GEM_FACETS | 43（切工名 + 切面效果） |
| FEEDBACK_ROOM_PIECES | 24（反馈阶梯房间部件） |
| HOLD_COLLECTION_WARES | 21（藏品旁白） |
| SETTLEMENT_NPCS 完整台词 | 8 |
| FREELANCER_CONTRACT_POOL 剩余 | 1 |

合计约 **173 条**。

**教训**：上一轮 dump 时我按 100 字符截断打印，导致长台词只译了前半段、键对不上。
下一轮改为**完整导出到文件再译**，不再截断。

## 第二十九轮：第二批完成

第二批共译 **173 条**，加上上一轮的 100 条，第二批总数 **273 条**。

| 全局 | 条数 | 处理方式 |
|---|---|---|
| DROP_UNIQUE_GEAR | 76 | 表替换 + 词表（装备名 / 风味 / 特效名） |
| GEM_FACETS | 43 | **对象被冻结**，改走覆盖词表（切工名 + 切面效果） |
| FEEDBACK_ROOM_PIECES | 24 | 表替换 + 词表 |
| HOLD_COLLECTION_WARES | 21 | 表替换 + 词表（藏品旁白） |
| SETTLEMENT_NPCS | 14 | 完整台词导出后重译（上一轮因截断失败） |
| FREELANCER_CONTRACT_POOL | 10 | 补上被截断的两条 |
| MASTERY_TIER_DEFS / STEW_FISH / NOTORIOUS_DEFS / LODGING_DYES / LODGING_PATTERNS / LODGING_LOFT_GROUPS / FEEDBACK_REWARDS | 85 | 上一轮已完成 |

### 实测（运行时逐表统计含空格的英文串）

全部 **clean**，唯一例外是 `GEM_FACETS`：`Object.isFrozen === true`，
数据层改不动，43 条已进覆盖词表，渲染时替换。

### 译例

- 吊架鸦斗篷 / 食腐鸦兜帽 / 八眼头盔（特效「早有预见」）
- 洞螈皮靴 / 白心护符（特效「仍在跳动」）/ 滴石大锤 / 方解石盔（特效「石痂」）
- 素切 / 余烬切 / 皇冠切；切面「一滴一滴——只要时间够，水能磨穿石头」
- 藏品：「一盘下到一半的塔夫棋。」「巨白熊的整张皮，头还留着。」
- 鹿堡居民：「雪不妨碍我的火，低地人。给我实打实的铁，我就做出配得上它的东西。」

### 教训记录

第二批第一轮失败的原因是 **dump 时按 100 字符截断**，长台词只译了前半段，键对不上。
改为完整导出后一次通过。后续所有导出都不再截断。

硬编码标签 694 条，键值校验 11,783 键 0 错，包体 1.1 MB。

## 第三十轮：修两个崩溃（数据层不能乱改）

用户反馈控制台报错，逐条定位并修复：

### 崩溃一：`Cannot read properties of null (reading '1')`

位置：`freelance.js:12887`
代码：`line: /^(.*?)\.(\s|$)/.exec(L.says)[1]` —— 用**英文句号**切出首句，当作货架说明。

我们把 `HOLD_COLLECTION_WARES[].says` 译成中文（句号变「。」），正则匹配失败返回 null → 崩溃。
此外 `furnitureSays` 里那条没有句号的「A tafl game, left half played」被写进 `says`，同样让它失败。

修法：`applyFurniture` 不再改 `says`（只改 `line`）；HOLD_COLLECTION_WARES 等四张表从数据层撤出，
全部改走文本覆盖；同时补了 73 条「去掉句号的首句」词条，货架说明也能是中文。

### 崩溃二：`Cannot read properties of undefined (reading 'pts')`

位置：`freelance.js:13489`
代码：`ue.filter(ot => ot.act === "Act II")[0]` 后取 `.pts`。

我们把 `ACT_DEFS` 的 `Act II` 译成「第二幕」，地图道路按 act 名查找时找不到 → 崩溃。
更深一层：给 `FreelanceAtlasGeo` / `FreelanceWorldMap` 挂深遍历 setter，会动到地图几何数据。

修法：`Act I/II/III` 从所有数据词表撤出；两个地图全局**不再做数据改动**，只保留文本覆盖。

### 现在的状态

`node tools/err.js` 重新加载页面并收集 `Runtime.exceptionThrown`：

| 版本 | 异常数 |
|---|---|
| 修复前 | 2（null[1] ×2，后续 pts） |
| 修复后 | **0** |

对照实验：把 `i18n-zh.js` 移走后加载 → 0 异常；装回旧版 → 复现。确认因果。

### 新规则（写进流程）

1. **被代码解析的字符串不能改数据**：`says`（正则取首句）、`act`（按名查表）、
   `weaponType`（推单手/双手）、mastery `rank` 等，一律只做渲染层替换。
2. **参与几何/布局的全局不能挂 setter**：`FreelanceAtlasGeo`、`FreelanceWorldMap`、
   `FreelanceStageFeel` 之类只做文本覆盖。
3. 每轮改完跑一次 `tools/err.js`（加载页面 + 收集异常），异常数必须为 0。


## 第三十一轮：任务提示里的 Bring

「仍然需要：Bring 皮普 20 橡木原木 (0 / 20)…」——整句由多个目标串接，
原先只有行首锚定的规则（^Bring …），句中出现时命中不了。

补两条行内规则：

- Bring 名字 数字 物品（任意位置）→ 给名字带 数字 份物品
- 半角冒号「仍然需要: 」→ 全角「仍然需要：」

## 第三十二轮：地点名前的冠词

「进入the 旧采石场需要战斗等级 5。」

原因：某些地点在数据里带冠词（the Old Quarry），我们只替换了名字本身，冠词 the 残留下来。

补一条行内规则：「the + 汉字」中的 the 直接删除。

| 输入 | 输出 |
|---|---|
| 进入the 旧采石场需要战斗等级 5。 | 进入旧采石场需要战斗等级 5。 |

## 第三十三轮：理发店分类标签

发型与胡须面板上的分类按钮（Short / Shaggy / Long / Tied / Wild，以及胡须的 Moustache / Chin / Full）在 bundle 里是写死的字面量，不在任何全局表里（全局搜索 Shaggy 命中 0）。

已加入文本覆盖词表：

| 原文 | 中文 |
|---|---|
| Short | 短 |
| Shaggy | 蓬松 |
| Long | 长 |
| Tied | 束起 |
| Wild | 狂野 |
| Moustache | 八字胡 |
| Chin | 下巴胡 |
| Full | 满胡 |

注：这几个词很常见，但作为「整条文本节点」出现的场景只有理发店；若后续发现误伤，改成限定选择器。
## 已知的上游空缺（不是漏译）

- `QUEST_DEFS` 51 条英文原文为空字符串。
- `ABILITY_DEFS` 78/83、`GEAR_DEFS` 名 297 条 —— 余下是上游未填字段。
- 上游四种官方语言都不译 `.name` 与任务 `.title`；中文这两处是超出官方的补充。

## 安装

1. `patch/i18n-zh.js` → `js/`；`patch/zh.svg`、`patch/es-419.svg` → `assets/ui/flags/`
2. `index.html` 里在 `js/freelance.js` **之前**插入 `<script src="js/i18n-zh.js"></script>`
3. 设置 → 语言 → 中文（中文浏览器自动选中）
## 安装流程（含 bundle 补丁）

顺序：

1. python tools/patch_bundle.py      —— 屏蔽 itch 跳转（改游戏本体，幂等）
2. python tools/gen_pack.py          —— 生成语言包
3. node --check patch/i18n-zh.js     —— 语法检查
4. cp patch/i18n-zh.js game/js/i18n-zh.js  —— 部署
5. python tools/validate.py          —— 键值校验（占位符 / 换行 / 未知键）

### 关于 patch_bundle.py

把 bundle 里的 ITCH_PAGE_URL（sezl.itch.io 那个地址）改成空串。
原因：游戏切语言时会读这个 URL 并用 location 跳转，本地运行时等于把玩家丢出游戏。
幂等：已改过打印 already patched；匹配不到会报错退出（说明上游改了写法，需要更新匹配串）。

这是唯一一处改游戏本体文件的步骤，其余全部通过 game/js/i18n-zh.js 注入。

