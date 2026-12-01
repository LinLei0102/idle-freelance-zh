// Cloudflare Pages Functions：把 itch CDN 的游戏代理出来，并注入中文语言包。
// 仓库不存游戏文件；访问站点根路径即进入中文版游戏。

const UPSTREAM = 'https://html-classic.itch.zone/html/19553766-2555880/';
const PACK = 'https://cdn.jsdelivr.net/gh/LinLei0102/idle-freelance-zh@main/patch/i18n-zh.js';

export async function onRequest(context) {
  const url = new URL(context.request.url);
  let path = url.pathname.replace(/^\/+/, '');
  if (path === '') path = 'index.html';

  if (path === 'favicon.ico') return new Response(null, { status: 204 });
  if (path.endsWith('htmlgame.js')) {
    return new Response('/* stubbed by idle-freelance-zh: itch 嵌入脚本已移除 */', {
      status: 200,
      headers: { 'content-type': 'application/javascript; charset=utf-8', 'cache-control': 'public, max-age=86400' },
    });
  }
  if (path.endsWith('zh.svg')) {
    const flag = await fetch('https://cdn.jsdelivr.net/gh/LinLei0102/idle-freelance-zh@main/patch/zh.svg', { cf: { cacheEverything: true } });
    const h = new Headers(flag.headers);
    h.set('content-type', 'image/svg+xml');
    h.set('cache-control', 'public, max-age=86400');
    return new Response(flag.body, { status: flag.status, headers: h });
  }

  const res = await fetch(UPSTREAM + path, { cf: { cacheEverything: true } });
  const type = res.headers.get('content-type') || '';

  if (type.includes('text/html')) {
    let html = await res.text();
    // 注入语言包：只需一行，游戏启动时会自己接管
    const tag = '<script src="' + PACK + '"></scr' + 'ipt>';
    var hk = html.indexOf('htmlgame.js');
    if (hk > -1) {
      var hs = html.lastIndexOf('<script', hk);
      var he = html.indexOf('</script>', hk);
      if (hs > -1 && he > hs) html = html.slice(0, hs) + html.slice(he + 9);
    }
    html = html.replace('</head>', tag + '</head>');
    return new Response(html, {
      status: res.status,
      headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' },
    });
  }

  if (type.includes('javascript') || path.endsWith('.js')) {
    let js = await res.text();
    js = js.split('https://sezl.itch.io/idle-freelance').join('');
    const h2 = new Headers(res.headers);
    h2.set('access-control-allow-origin', '*');
    h2.set('cache-control', 'public, max-age=300');
    return new Response(js, { status: res.status, headers: h2 });
  }

  const headers = new Headers(res.headers);
  headers.delete('permissions-policy');
  headers.set('access-control-allow-origin', '*');
  return new Response(res.body, { status: res.status, headers });
}
