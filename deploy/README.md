# 在线版部署（玩家打开网址即玩）

两种做法，任选其一。**仓库里都不放游戏文件**，只在服务端代理 itch CDN 并注入语言包。

## 方案 A：Cloudflare Pages（可连接本仓库，推荐）

部署后自动跟随仓库更新，玩家访问根路径就是中文版游戏。

1. Cloudflare Dashboard → Workers & Pages → Create → **Pages** → Connect to Git
2. 选择仓库 `LinLei0102/idle-freelance-zh`
3. 构建设置：
   - Framework preset：**None**
   - Build command：**留空**
   - Build output directory：**public**
4. Save and Deploy，得到 `https://<项目名>.pages.dev`

关键文件：`functions/[[path]].js`

- 把 `/<path>` 代理到 `https://html-classic.itch.zone/html/19553766-2555880/<path>`
- 响应是 HTML 时，在 `</head>` 前插入 `<script src=".../patch/i18n-zh.js">`
- 其余资源透传，并补 `access-control-allow-origin: *`
- `public/` 故意空着（只有 .keep），让函数接管 `/`，否则静态 index 会先命中

## 方案 B：Cloudflare Worker（单文件，不连仓库）

1. Workers & Pages → Create → **Worker**
2. 粘贴 `deploy/cloudflare-worker.js` → Deploy

适合不想让部署跟随仓库更新时使用；改语言包后需要手动重新部署。

## 常见坑

| 坑 | 说明 |
|---|---|
| CDN 缓存 | 语言包走 jsDelivr，推送后约几分钟生效；急着看可以给 URL 加 `?v=时间戳` |
| 构建 ID 变化 | 上游发新版会换 `19553766-2555880`，改 `UPSTREAM` 常量 |
| 上游防盗链 | 若 itch 加限制，代理会被波及，需要加缓存或换源 |
| 存档 | 存档在浏览器 localStorage，换域名等于换存档，尽量固定一个域名 |

## 方案 C：自建服务器

`tools/serve.py` 内置同样的 CDN 回退逻辑，放到任意能跑 Python 的机器 + 域名 HTTPS 即可。
