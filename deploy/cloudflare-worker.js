// Idle Freelance 中文在线版 —— Cloudflare Worker 代理
// 作用：代理 itch CDN 的游戏，注入中文语言包，屏蔽 itch 的嵌入跳转。
// 仓库不存任何游戏文件。

const UPSTREAM = 'https://html-classic.itch.zone/html/19553766-2555880/';
const PACK = 'https://cdn.jsdelivr.net/gh/LinLei0102/idle-freelance-zh@main/patch/i18n-zh.js';
const FLAG = 'https://cdn.jsdelivr.net/gh/LinLei0102/idle-freelance-zh@main/patch/zh.svg';

// 游戏脚本之前执行的守卫：抹掉 itch 地址、拦截跳转
const GUARD = [
  '<script>(function(){',
  "var blank=function(c){try{if(c&&typeof c==='object'){c.ITCH_PAGE_URL='';c.itchPageUrl='';}}catch(e){}return c;};",
  "var cur=window.FreelanceConfig;",
  "try{Object.defineProperty(window,'FreelanceConfig',{configurable:true,get:function(){return cur;},set:function(v){cur=blank(v);}});}catch(e){}",
  'var tick=setInterval(function(){if(window.FreelanceConfig&&window.FreelanceConfig.ITCH_PAGE_URL){blank(window.FreelanceConfig);}},300);',
  'setTimeout(function(){clearInterval(tick);},120000);',
  'var rawOpen=window.open;',
  "window.open=function(u){var s=String(u||'');if(s.indexOf('itch.io')>=0)return null;return rawOpen.apply(window,arguments);};",
  "document.addEventListener('click',function(ev){var a=ev.target&&ev.target.closest?ev.target.closest('a[href]'):null;if(!a)return;var h=a.getAttribute('href')||'';if(h.indexOf('itch.io')>=0&&h.indexOf('/devlog')<0){ev.preventDefault();ev.stopPropagation();}},true);",
  '})();</scr' + 'ipt>'
].join('');

export default {
  async fetch(request) {
    const url = new URL(request.url);
    let path = url.pathname.replace(/^\/+/, '');
    if (path === '') path = 'index.html';

    if (path.endsWith('favicon.ico')) return new Response(null, { status: 204 });

    // itch 的嵌入包裹脚本会把页面导航到 itch.io，直接给空实现
    if (path.endsWith('htmlgame.js')) {
      return new Response('/* stubbed by idle-freelance-zh */', {
        status: 200,
        headers: { 'content-type': 'application/javascript; charset=utf-8' },
      });
    }

    // 语言包自带的国旗资源
    if (path.endsWith('zh.svg')) {
      const flag = await fetch(FLAG, { cf: { cacheEverything: true } });
      const fh = new Headers(flag.headers);
      fh.set('content-type', 'image/svg+xml');
      fh.set('cache-control', 'public, max-age=86400');
      return new Response(flag.body, { status: flag.status, headers: fh });
    }

    const res = await fetch(UPSTREAM + path, { cf: { cacheEverything: true } });
    const type = res.headers.get('content-type') || '';

    if (type.includes('text/html')) {
      let html = await res.text();
      // 去掉 static.itch.io 的嵌入脚本（按标签边界删除，不依赖属性顺序）
      const hk = html.indexOf('htmlgame.js');
      if (hk > -1) {
        const hs = html.lastIndexOf('<script', hk);
        const he = html.indexOf('</script>', hk);
        if (hs > -1 && he > hs) html = html.slice(0, hs) + html.slice(he + 9);
      }
      html = html.replace('</head>', GUARD + '<script src="' + PACK + '"></scr' + 'ipt></head>');
      return new Response(html, {
        status: res.status,
        headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' },
      });
    }

    if (type.includes('javascript') || path.endsWith('.js')) {
      let js = await res.text();
      js = js.split('https://sezl.itch.io/idle-freelance').join('');
      const h = new Headers(res.headers);
      h.delete('permissions-policy');
      h.set('access-control-allow-origin', '*');
      h.set('cache-control', 'public, max-age=300');
      return new Response(js, { status: res.status, headers: h });
    }

    const headers = new Headers(res.headers);
    headers.delete('permissions-policy');
    headers.set('access-control-allow-origin', '*');
    return new Response(res.body, { status: res.status, headers });
  },
};
