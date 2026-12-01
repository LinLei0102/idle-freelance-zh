// Idle Freelance 中文在线版 —— Cloudflare Worker 代理
// 作用：把 itch CDN 的游戏原样代理出来，并在 index.html 里注入中文语言包。
// 仓库不存任何游戏文件；玩家直接访问 Worker 域名即可玩到中文版。

const UPSTREAM = 'https://html-classic.itch.zone/html/19553766-2555880/';
const PACK = 'https://cdn.jsdelivr.net/gh/LinLei0102/idle-freelance-zh@main/patch/i18n-zh.js';

export default {
  async fetch(request) {
    const url = new URL(request.url);
    let path = url.pathname.replace(/^\/+/, '');
    if (path === '') path = 'index.html';

    // 语言包自带的国旗资源与 favicon 由本代理补齐（游戏目录里没有）
    if (path === 'favicon.ico') {
      return new Response(null, { status: 204 });
    }
    // itch 的嵌入包裹脚本：会把页面导航到 itch.io/embed-hotlink，直接替换成空实现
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

    const upstream = UPSTREAM + path;
    const res = await fetch(upstream, { cf: { cacheEverything: true } });
    const type = res.headers.get('content-type') || '';

    // 只改 HTML：在 </head> 前插入语言包 + 一句字体栈
    if (type.includes('text/html')) {
      let html = await res.text();
      const guard = "<script>/* 在游戏脚本之前安装守卫：FreelanceConfig 一旦被赋值，就把 itch 页面地址抹掉；   同时拦截点击，任何指向 itch 商店页的跳转都不生效。 */(function(){  var blank=function(c){try{if(c&&typeof c==='object'){c.ITCH_PAGE_URL='';c.itchPageUrl='';}}catch(e){}return c;};  var cur=window.FreelanceConfig;  try{Object.defineProperty(window,'FreelanceConfig',{configurable:true,get:function(){return cur;},set:function(v){cur=blank(v);}});}catch(e){}  var tick=setInterval(function(){if(window.FreelanceConfig&&window.FreelanceConfig.ITCH_PAGE_URL){blank(window.FreelanceConfig);}},300);
  var rawOpen=window.open;
  window.open=function(u){var s=String(u||'');if(s.indexOf('sezl.itch.io')>=0)return null;return rawOpen.apply(window,arguments);};  setTimeout(function(){clearInterval(tick);},120000);  document.addEventListener('click',function(ev){    var a=ev.target&&ev.target.closest?ev.target.closest('a[href]'):null;    if(!a)return;var h=a.getAttribute('href')||'';    if(h.indexOf('sezl.itch.io/idle-freelance')>=0&&h.indexOf('/devlog')<0){ev.preventDefault();ev.stopPropagation();}  },true);})();</script>";
      const inject = guard + '<link rel="stylesheet" href="data:text/css," onerror="">' +
        '<script src="' + PACK + '"></scr' + 'ipt>';
      // 去掉 itch 的嵌入包裹脚本（static.itch.io/htmlgame.js 会把页面推到 embed-hotlink）
      var hk = html.indexOf('htmlgame.js');
      if (hk > -1) {
        var hs = html.lastIndexOf('<script', hk);
        var he = html.indexOf('</script>', hk);
        if (hs > -1 && he > hs) html = html.slice(0, hs) + html.slice(he + 9);
      }
      html = html.replace('</head>', inject + '</head>');
      return new Response(html, {
        status: res.status,
        headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' },
      });
    }

    // 游戏脚本：把 ITCH_PAGE_URL 置空，否则切语言会跳回 itch.io
    if (type.includes('javascript') || path.endsWith('.js')) {
      let js = await res.text();
      const before = js;
      js = js.split('https://sezl.itch.io/idle-freelance').join('');
      const h2 = new Headers(res.headers);
      h2.set('access-control-allow-origin', '*');
      h2.set('cache-control', 'public, max-age=300');
      if (js !== before) h2.set('x-zh-patched', '1');
      return new Response(js, { status: res.status, headers: h2 });
    }

    // 其余资源（js/css/assets）原样透传
    const headers = new Headers(res.headers);
    headers.delete('permissions-policy');
    headers.set('access-control-allow-origin', '*');
    return new Response(res.body, { status: res.status, headers });
  },
};
