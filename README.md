# Idle Freelance 简体中文汉化

给 itch.io 网页游戏 [Idle Freelance](https://sezl.itch.io/idle-freelance)（作者 Sezl）做的中文补丁。
游戏自带 i18n 系统，本补丁**不修改游戏逻辑**，只注入一个语言包 + 一层文本覆盖。

## 完成度

| 层 | 规模 | 状态 |
|---|---|---|
| 界面键值 (`FreelanceStrings.zh`) | 11,783 键 | 100% |
| 数据层 (`FreelanceDataText`) | 3,453 条 | 100% |
| 区域与地点 | 86 条 | 100% |
| 表内译名（怪物/物品/配方/藏品…） | 800+ 条 | 100% |
| 更新日志 | 886 条（55 个版本） | 100% |
| 硬编码标签 + 规则 | 828 条 + 约 130 条行内/形状规则 | 100% |
| 运行时残留 | 纯英文节点 0 | 完成 |

## 安装

前提：已把游戏文件（`index.html` / `js/` / `assets/`）放在本地，例如 `game/`。

```
python tools/patch_bundle.py      # 1. 屏蔽切语言时跳转 itch.io（幂等）
python tools/gen_pack.py          # 2. 生成语言包
node --check patch/i18n-zh.js     # 3. 语法检查
cp patch/i18n-zh.js game/js/i18n-zh.js   # 4. 部署
python tools/validate.py          # 5. 校验（占位符/换行/未知键）
```

然后用任意静态服务器打开 `game/`：

```
python tools/serve.py 8123
```

进游戏 → 设置 → 语言 → 简体中文。

## 目录结构

```
patch/i18n-zh.js      生成的完整语言包（1.2 MB，唯一需要部署的文件）
zh/                   翻译源：ui 键值、数据层、标签、外观、地名
tools/                生成器、校验器、静态服务器、CDP 巡检脚本
docs/glossary.md      跨层术语表（唯一权威）
docs/translation-progress.md  逐轮工作记录与踩坑清单
screenshots/          实机截图
```

## 技术要点

- **四层注入**：i18n 键值 / 数据层字典 / 全局 setter 钩子 / 文本覆盖层。
- **文本覆盖层**：`MutationObserver` + 微任务扫描，只替换整条文本节点，天然幂等。
- **限定选择器**：外观词（Short/Long/Black…）与法术词（Fire/Earth…）只在对应面板容器内替换，避免误伤。
- **冻结对象**：`FreelanceThemes`、`ENCHANT_DEFS`、`GEM_FACETS` 被 `Object.freeze`，一律走覆盖层。
- **能编译的不碰数据**：`says`（正则取首句）、`act`（按名查表）、`weaponType`（推单手/双手）等被代码解析的字段，只在渲染层替换。
- **bundle 补丁**：仅 `ITCH_PAGE_URL` 一处，用于阻止切语言跳走。

## 已知限制

- 游戏更新后需重跑 `patch_bundle.py` 与全部生成步骤。
- 云端功能（市场、完整性校验）在本地运行时请求失败，属预期。
- 少数写死在 bundle 里的长句只能逐条补，遇到再修。

## 版权

翻译文本、脚本、文档以 MIT 发布。游戏本体及美术、音频、代码版权归作者 **Sezl** 所有，
本仓库不包含任何游戏文件，使用需自行拥有游戏。
