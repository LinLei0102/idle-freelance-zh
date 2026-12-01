# 在线版部署（玩家直接玩中文版）

目标是让玩家打开一个网址就能玩，**不需要下载游戏、不需要装补丁**。

因为 itch 的 CDN 不带 `Access-Control-Allow-Origin`，纯静态页（GitHub Pages）没法在浏览器里
把游戏内容取过来再注入，所以需要一个**服务端代理**。这里给 Cloudflare Worker 版本（免费额度足够）。

## 方案 A：Cloudflare Worker（推荐）

特点：仓库里**不存任何游戏文件**，只做运行时代理 + 注入语言包。

步骤：

1. 打开 https://dash.cloudflare.com → Workers & Pages → Create → Worker
2. 把 `deploy/cloudflare-worker.js` 整个粘贴进去，Deploy
3. 得到一个 `https://<名字>.<账号>.workers.dev` 地址，发给玩家即可

Worker 做的事：

- 把 `<workers.dev>/<path>` 转发到 `https://html-classic.itch.zone/html/19553766-2555880/<path>`
- 若响应是 HTML，在 `</head>` 前插入一行 `<script src=".../patch/i18n-zh.js">`
- 其余资源原样透传，并补上 `access-control-allow-origin: *`

### 注意

- 语言包通过 jsDelivr 拉取（`cdn.jsdelivr.net/gh/LinLei0102/idle-freelance-zh@main/patch/i18n-zh.js`），
  所以**推送到 main 分支后才会生效**；改了包大约有几分钟 CDN 缓存延迟。
- 游戏更新（上游换了 `19553766-2555880` 这个构建 ID）时，要改 `UPSTREAM` 常量。
- 上游如果有防盗链或频控，Worker 会被波及，到时要加缓存或换源。

## 方案 B：GitHub Pages（需把游戏文件放进仓库）

把 `game/` 整个目录提交进仓库并开启 Pages。
技术上可行，但等于**公开分发游戏本体**（美术、音频、代码都归作者 Sezl），仓库体积也会到几十 MB。
需要你自己判断是否接受；`.gitignore` 目前把 `game/` 排除在外。

## 方案 C：自建服务器

`tools/serve.py` 已经内置同一套逻辑（本地缺文件就去 itch CDN 取），
放到任意能跑 Python 的机器上，前面加个域名和 HTTPS 即可，做法同 Worker。
