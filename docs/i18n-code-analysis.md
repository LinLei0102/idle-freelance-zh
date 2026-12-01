# Idle Freelance 源码 i18n 勘察报告

- 目标：<https://sezl.itch.io/idle-freelance>（itch 网页版，构建戳 `2026-11-30_224721-383ac8f206ae`）
- 结论时间：2026-12-01
- 底稿：`orig/`（原样保存，未改一个字节）

---

## 0. 一句话结论

**有 i18n，而且做得相当正规：键值式、四层结构、缺键回退英文、原生复数、按语言热切换并整页重载。**
但**没有中文**。现有 5 套语言：`en` / `de` / `fr` / `pt-BR` / `es-419`。

所以汉化走 **路线 I（内置 i18n 键值翻译）**：只新增一张 `zh` 表 + 一面国旗 + 一段 CJK 字体栈，**不改任何键名、不碰任何代码路径**。已实测跑通（见 §7）。

---

## 1. 构建形态

| 项 | 值 |
|---|---|
| 入口 | `index.html`（65 KB，注释密度极高，作者把设计决策写在 HTML 注释里） |
| 脚本 | 只有 `js/freelance.js`（**21,839,034 字符 / 21.9 MB / 13,937 行**，全量合并包） |
| 样式 | `css/freelance.css`（2.5 MB，同样合并） |
| 资源 | `assets/**`（SVG 图标另有内联副本在 JS 顶部 `window.FreelanceIconPack`） |
| 字体 | IBM Plex Mono（正文/数字/按钮）+ IM Fell English（仅剩页眉字样） |

`index.html` 里有这么几行注释，直接点出了上游的语言文件组织方式：

```html
<!-- Português (Brasil): js/strings/pt-BR/, its area files after core. -->
<!-- end of pt-BR -->
<!-- Español (Latinoamérica): js/strings/es-419/, its area files after core. -->
<!-- end of es-419 -->
<!-- Français: js/strings/fr/, its area files after core. -->
<!-- end of fr -->
```

也就是说**开发源仓里是 `js/strings/<locale>/<area>.js` 一个语种一个目录、按业务域分文件**，构建时（`tools/build-itch.js`）把每个语种的文件顺序拼进 `freelance.js`。这条路线上游已经走了 4 遍，我们加第 5 遍即可。

---

## 2. 四层机制（全部在 `js/freelance.js` 内）

| 模块 | 全局名 | 偏移 | 行 | 职责 |
|---|---|---|---|---|
| 注册表 | `window.FreelanceStrings` | 8,035,680 | 12887 | `add(lang, area, {key: value})`，重复键直接抛错 |
| 语言引擎 | `window.FreelanceLang` | 12,026,167 / 12,028,568 | 13425 | `create / choose / names / offered` |
| 数据文本层 | `window.FreelanceDataText` | 12,031,579 | 13426 | `data.TABLE.id.path` 型键，直接改写数据表字段 |
| DOM 翻译 | 匿名 `te()`（打包后函数名） | ~20,329,400 | 13548 | 扫 `[data-tr*]` 属性回填文本 |

### 2.1 注册表 `FreelanceStrings`

```js
(function (L) {
  var p = L.FreelanceStrings = L.FreelanceStrings || {};
  function m(lang, area, dict) {
    p[lang] || (p[lang] = {});
    var V = p[lang];
    Object.keys(dict).forEach(function (w) {
      if (Object.prototype.hasOwnProperty.call(V, w))
        throw new Error("FreelanceStrings: " + lang + ' "' + w + '" is defined twice (again in ' + area + ')');
      V[w] = dict[w];
    });
  }
  Object.defineProperty(p, "add", { value: m, enumerable: false });
})(window);
```

要点：
- 表是**扁平**的：`area` 只用于报错定位，键本身自带命名空间前缀（`title.play`、`bag.full.gathering`）。
- **同语种重复键会抛异常**，所以自建 zh 包时键集合必须去重（我这边用 JSON 全量导出后统一处理）。
- `add` 被设为不可枚举，所以 `Object.keys(FreelanceStrings)` 干净地只返回语种代码。

全包一共 **594 次 `add()`** 调用。

### 2.2 语言引擎 `FreelanceLang`

```js
create({ tables, language, fallback, onMissing, pluralRule })
  → { tr(key, params), has(key), language(), locale() }
choose(tables, preferred[], fallback)   → 语种代码
names(tables, fallback)                 → [[code, 显示名], ...]（fallback 排第一）
offered(tables, only, fallback)         → 过滤后的 tables
```

关键行为（逐条读过实现）：

1. **回退链**：`当前语种 → fallback("en") → 返回 key 本身`，并触发 `onMissing("key", key)`。
   启动处接的 `onMissing` 是：
   ```js
   onMissing: function (t, a) {
     var n = t + " " + a;
     u[n] || (u[n] = !0, window.FreelanceErrors && window.FreelanceErrors.note(new Error("Missing word (" + t + "): " + a), "tr"));
   }
   ```
   ——**漏键会被记进游戏内部错误面板，同一键只记一次**。这等于自带漏译探针，验收极方便。
2. **复数**：不用 ICU，用 `Intl.PluralRules(语种).select(count)` 选 `one/other/few/many`；
   条目是对象时必须有 `count` 参数，否则走 `other`；`Intl` 不可用时退化成 `count===1?"one":"other"`。
   中文会被选到 **`other`**，所以中文条目**可以全部写成纯字符串**，无需复数对象。
3. **占位符**：`/\{([A-Za-z_][A-Za-z0-9_]*)\}/g`，只认 `{word}`，不认 `{0}`/ICU/`%`。
   找不到值就保留原样并记 `("value", key:name)` 错误 —— 占位符写错会立刻被抓到。
4. **`language.locale`**：表里存在则作为本语种的 locale 返回（用于 `rZ(locale)`，即界面数字/日期格式）。

### 2.3 数据文本层 `FreelanceDataText`

物品/技能/怪物/任务/成就这些**在数据表里写死英文**的字符串，走这一层：

```
data.<表名>.<id>.<字段路径...>
例：data.ITEM_DEFS.ghostlyEssence.description
    data.QUEST_DEFS.fennick-quarry.stages.1.progress.remind.you
```

`apply(dict)` 的流程：
1. 解析键 → 在 `{ITEM_DEFS, GEAR_DEFS, MONSTER_DEFS, QUEST_DEFS, ...}` 这 30 多张表里定位 `holder[field]`；
2. 校验，五种拒绝原因：`shape` / `table` / `def` / `field` / `value`，以及两条硬规则：
   - `twice`：同一个字段被翻译两次；
   - **`lines`：译文换行数必须与英文原文完全相同**（`u(text) = text.split("\n").length`）。
3. 通过校验才写入，并把英文原文快照进 `def.englishText[path]`（`writable:false`，切回英文时恢复）。

启动时只有一句判断：

```js
function X() {
  var e = w.language();
  if (e === "en") return 0;      // 英文直接用数据表原值，不加载 data.* 键
  var t = F.apply(m[e]);
  t.refused.forEach(...)          // 被拒的键进 FreelanceErrors，kind "dataText"
  return t.applied;
}
```

所以：**`en` 表里没有 `data.*` 键（0 条），其余 4 个语种各有 2,157 条**。中文表也要有这 2,157 条。

### 2.4 DOM 层：`data-tr` 家族

`index.html` 里的静态文案不写死，而是挂属性，由 `te()` 统一回填：

| 属性 | 作用 |
|---|---|
| `data-tr="key"` | 替换元素全部子文本（先清空再写，能吞掉内部注释/空白） |
| `data-tr-label="key"` | 写 `aria-label` |
| `data-tr-tip="-title="-note` | 写 `data-tip` / `data-tip-title` / `data-tip-note`（自定义 tooltip） |
| `data-tr-hole="name"` | **打洞**：把子元素占位成 `\0name\0` 让译文决定它落在句子的哪个位置 |

打洞是这套系统最聪明的地方 —— 句子里要嵌一个 Discord 链接时，英文是 `contact Sezl on {link}.`，中文可以把 `{link}` 挪到任意位置，链接仍然是真 DOM 节点（`title.notice.support` 就是例子，实测输出「需要帮助请在 Discord 联系 Sezl。」，`Discord` 仍是可点链接）。

回填完成后还会执行 `document.documentElement.setAttribute("lang", 语种)`，于是 `<html lang="zh">`，CSS 的 `:lang()` 与字体栈可以直接吃到。

### 2.5 语言选择 / 切换 / 国旗

偏移 20,326,352 起的那个 IIFE 是语言启动块：

```js
var p = "freelance_language_v1";                                   // localStorage 键
var m = FreelanceLang.offered(window.FreelanceStrings || {}, LANGUAGES_RELEASED || LANGUAGES_DEVELOPMENT_PREVIEW, "en");
// LANGUAGES_RELEASED = true → 注册了哪个语种就提供哪个语种
function c() {                                                     // 候选顺序
  var e = [];
  var l = safeLocalGet(p);
  l && l !== "auto" && e.push(l);                                  // 1. 玩家手动选的
  navigator.languages ? e = e.concat(navigator.languages) : ...    // 2. 浏览器语言列表
  return e;
}
var w = FreelanceLang.create({ tables: m, language: FreelanceLang.choose(m, c(), "en"), fallback: "en", onMissing: ... });
```

- `choose` 先精确匹配（`zh-cn`），再主语言匹配（`zh`）→ **中文系统开箱即中文，不用手动切**（实测：headless Edge（zh-CN 系统）首屏直接是中文）。
- 切语言 = 写 `localStorage.freelance_language_v1` → `sessionStorage.freelance_reload_slot` → `location.reload()`；开局动画靠 `sessionStorage.freelance_returning_word` 记住「Continue/继续」这类词。
- 国旗键名规则（偏移 20,330,429）：
  ```js
  function Q(code) { return "flag" + code.split("-").map(s => s.charAt(0).toUpperCase() + s.slice(1)).join(""); }
  // en → flagEn，pt-BR → flagPtBR，zh → flagZh
  ```
  取不到资源就退化为文字（`code.toUpperCase()`），所以**没国旗也能用**，只是丑一点。
- 设置面板的语言行（偏移 20,963,578）：`[["auto", 自动]].concat(FreelanceLang.names(m, "en"))`，即自动 + 每个语种的 `language.name`。**这就是验收要的中英切换入口，原生就有，位置在设置面板里**，不用我另造。

---

## 3. 文本体量与分布

| 语种 | 键数 | 含复数条目 | 相对 en 的差集 |
|---|---|---|---|
| en | 8,330 | 240 | 基准 |
| de | 10,487 | 240 | +2,157（全是 `data.*`） |
| fr | 10,487 | 240 | +2,157 |
| pt-BR | 10,487 | 239 | +2,157 |
| es-419 | 10,487 | 239 | +2,157 |

**中文要写的是 8,330 + 2,157 = 10,487 条。**

- 界面键 8,330 条，110 个前缀，前 20 名：
  `petTree 907 / freelancer 384 / itemCard 378 / glasshouse 326 / market 312 / lapidary 254 / lodging 227 / combat 167 / arena 165 / settings 164 / shopPage 161 / onboarding 154 / farm 148 / contractBoard 138 / lodgingRules 138 / itemMenu 127 / away 124 / dungeonScreen 114 / quest 111 / eventPage 111`
- 复数条目 240 条，形态 `{one, other}` 239 + `{other}` 1。
- 占位符最高频：`{n} 508 / {pct} 347 / {item} 328 / {name} 214 / {level} 205 / {foe} 129 / {keeper} 104`。
- 数据键 2,157 条，主要落在：
  `ITEM_DEFS 604 / QUEST_DEFS 333 / GEAR_DEFS 330 / ACHIEVEMENT_DEFS 217 / MONSTER_DEFS 113 / ABILITY_DEFS 83 / LODGING_MESS_DEFS 45 / SHOP_ITEM_DEFS 44 / ZONE_DEFS 41 / DEVOTION_PRAYER_DEFS 33 / DUNGEON_DEFS 28 / TOWN_NPCS 27`
- 英文平均长度 33 字符，最长的是引导与规则说明。

已导出成可直接开工的产物：

- `build/i18n/en.json`（8,330 条原文）
- `build/i18n/{de,fr,pt-BR,es-419}.json`（对照语料，**同一个键看别人怎么处理 UI 长度**，比英译中更靠谱）
- `build/manifest.csv`（`key,english,zh,layer,plural` 10,487 行，zh 列留空）

---

## 4. 加中文的完整改动清单

| # | 改什么 | 位置 | 说明 |
|---|---|---|---|
| 1 | 新增 `zh` 表（8,330 界面键） | 打包前：`js/strings/zh/*.js`；打包后：唯一入口 `window.FreelanceStrings.add("zh", area, {...})` | 必须含 `language.name = "简体中文"`、`language.locale = "zh-CN"` |
| 2 | 新增 `data.*`（2,157 条） | 同表内，键前缀 `data.` | **换行数必须与英文一致**，否则被 `lines` 拒绝 |
| 3 | 国旗 `assets/ui/flags/zh.svg` + 清单键 `flagZh` | `window.FreelanceIconPack.ui` / `GameAssets.manifest.ui` | 不做也行，退化成 `ZH` 文字块 |
| 4 | 语种放行开关 | `LANGUAGES_RELEASED = !0`（已是 true） | 已放行，**无需改** |
| 5 | CJK 字体栈 | CSS `--font-display / --font-body` | 不加就落到系统宋体，见 §6.4 |
| 6 | 断行/字距 | CSS | 中文无词边界，部分窄栏（`-webkit-line-clamp` 卡名、容量条）要单独看 |

> 注意 `#1/#2` 是同一个扁平表的两种键，写在一个文件里也行；上游按业务域拆文件只是方便维护。

---

## 5. 三种注入路线（按侵入性排序）

| 路线 | 做法 | 侵入 | 适用 |
|---|---|---|---|
| **A 预加载 shim（推荐，已实测）** | `index.html` 里在 `js/freelance.js` **之前**插一行 `<script src="js/i18n-zh.js"></script>`，脚本内 `window.FreelanceStrings = { zh: { ...全表 } }` | 改 1 个 HTML 文件 + 加 1 个 JS 文件，**bundle 零改动** | 汉化补丁层、跟版维护 |
| B 包内插入 | 在 `freelance.js` 第 11,817,290 条 `add()` 之后、下一个模块之前插一段 `add("zh", ...)` | 改 bundle（1 处锚点） | 要单文件分发时 |
| C 上游源仓 | 新建 `js/strings/zh/`，走 `tools/build-itch.js` 重新构建 | 改源码 | 想给作者提 PR |

**A 为什么成立**：`FreelanceLang.offered()` 是在 bundle 载入时对 `window.FreelanceStrings` 做的一次快照，只要**在 bundle 执行前**把 `zh` 塞进那个对象，它就会被当成原生语种，后续 `create/names/choose` 全部无感。实测 6 面国旗、设置面板语言行、`<html lang="zh">`、自动识别中文，全部正常。

唯一需要小技巧的是国旗：`window.GameAssets` 是 bundle 里赋值的，所以在 shim 里给它挂一个 setter 拦截首次赋值，顺手补 `manifest.ui.flagZh`（见 `patch/i18n-zh.js`）。

---

## 6. 约束与坑（实测 + 读码）

### 6.1 硬约束
1. **`data.*` 译文换行数 = 英文换行数**。中文习惯把长句合成一段，这里不行；要么保持段数，要么先改英文。被拒的键会在 `FreelanceErrors` 里留 `Data text refused (lines): key`。
2. **同语种不得重复键**，否则整包在 `add()` 时抛异常（会白屏）。
3. 占位符只认 `{word}`；写完必须做多重集比对，写错不会被静默吞掉（会记 `value` 错，但界面上会露出 `{item}`）。
4. `data.*` 键里的 id 段**原样保留**（`ghostlyEssence`、`fennick-quarry` 这类 camelCase/kebab id 不可翻译）。

### 6.2 复数
中文走 `Intl.PluralRules("zh") → "other"`，条目写成纯字符串即可；若英文该条是 `{one,other}`，中文直接给字符串，引擎在 `typeof entry === "string"` 分支就返回了，不会报错。**但不要把中文写成 `{one:"...",other:"..."}` 两套**（多余且易漂移）。

### 6.3 大小写与样式
- `.title-screen-play` 有 `text-transform: uppercase`（中文无影响，英文模式会变全大写，翻译时别手动写大写）。
- 大量按钮有 `letter-spacing`，中文会显得松散，已在 shim 里对 `html:lang(zh)` 归零。

### 6.4 字体（必须处理）
`--font-display: "IBM Plex Mono", "Courier New", monospace;` —— **三个都没有汉字**，浏览器只能落到系统 serif（Windows 上是宋体），实测第一版截图就是宋体，笔画细、字重对不上 UI 的像素风。
修法（已写进 `patch/i18n-zh.js`）：

```css
html:lang(zh) {
  --font-display: "IBM Plex Mono", "PingFang SC", "Microsoft YaHei", "Noto Sans SC", "Hiragino Sans GB", "Source Han Sans SC", sans-serif;
  --font-body: var(--font-display);
  --font-mono: var(--font-display);
}
html:lang(zh) body, html:lang(zh) button, html:lang(zh) input { letter-spacing: 0; }
```

### 6.5 静态文本残留
`index.html` 里仍有一批**不挂 `data-tr`** 的英文（`<html lang="en">`、静态 `saved` 标记、部分 `aria-label` 之外的说明），属路线 I 覆盖不到的死角；实测标题+设置两屏 39 个可见英文文本节点，其中绝大多数是**未翻译的键回退**（本该英文），真正的硬编码只有个位数。汉化后期用同一套 DOM 巡检区分「回退」与「硬编码」。

### 6.6 其他
- 语言切换是**整页 reload**，所以游戏内状态靠 `sessionStorage` 接力，改语言不会丢档（实测已存角色可正常回到）。
- `es-419` 在 itch 构建里**没有发布 `assets/ui/flags/es-419.svg`**（清单有键、文件 404），那是上游自己的小 bug，与中文无关。

---

## 7. 实测记录（headless Edge 158，本地静态服务器）

| 项 | 结果 |
|---|---|
| 自动识别 | 系统 zh-CN → 首屏 `document.documentElement.lang === "zh"`，无手动操作 |
| 标题界面 | 「开始游戏 / 角色 / 更新日志 / 设置」+ 底部须知整段中文，`{link}` 打洞正确（Discord 仍是链接） |
| 国旗行 | 6 面（en/de/es-419/fr/pt-BR/zh），zh 为自绘五星旗，`aria-pressed=true` 高亮 |
| 设置面板 | 语言行显示「简体中文」并被选中；语言行标题取自 `settings.language.title` |
| 缺键回退 | 未翻译键全部显示英文，**无 `undefined`、无裸 key** |
| 往返切换 | zh →（点 en 旗）`lang=en`、按钮回到 `Play` →（点 zh 旗）`lang=zh`、按钮回到「开始游戏」，localStorage 同步 |
| JS 异常 | 0 |

截图：`screenshots/title-zh.png`、`screenshots/settings-zh.png`。

---

## 8. 工作量与建议

1. **术语表先行**（`docs/glossary.md`）：`Brambleton`（起始镇）、`Freelancers' Guild`（自由职业者公会）、`Devotion`（虔诚值）、`Guilders`（金币）、`Ghostly Essence`、`Motes`、`Fitting`（镶嵌/改装）、`Gauntlet` 等专名要先定死，否则 1 万条会漂移。
2. **按前缀切片翻译**，每片给术语表 + 占位符约束：`petTree 907` 与 `freelancer 384` 是两块硬骨头（宠物树与转职），建议单独排期。
3. **数据层 2,157 条优先做 `ITEM_DEFS 604 / GEAR_DEFS 330 / MONSTER_DEFS 113`**，这三块直接决定「看得懂在打什么、捡了什么」。
4. **跟版**：上游每次构建都会重打 `?v=` 戳并把字符串并进 bundle，键集合 diff 用 `build/i18n/en.json` 做基线即可；新增键允许先回退英文再补译。
5. **验收**：直接读 `FreelanceErrors` 里 `kind==="tr"` 与 `"dataText"` 的条目，等于拿到官方的漏译清单，比 DOM 扫残留更准。

---

## 附：本目录产物

| 路径 | 内容 |
|---|---|
| `orig/` | 原版底稿（index.html / js / css / 国旗 SVG） |
| `game/` | 打完中文 shim 的测试副本（可直接 `python tools/serve.py 8123 game` 打开） |
| `patch/i18n-zh.js` | 中文语言包 + 国旗注册 + 字体栈（POC：24 键） |
| `patch/zh.svg` | 五星旗（`viewBox 0 0 5 3`，与其它国旗同规格） |
| `build/i18n/*.json` | 5 个语种的扁平键表 |
| `build/manifest.csv` | 10,487 行翻译工单 |
| `build/i18n_region.js` | 从 bundle 切出的纯数据区（3.78 MB，可直接 node 载入取表） |
| `tools/` | 切片/导出/静态服务器/CDP 驱动/往返验证/残留巡检 |
