const fs = require('fs');
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
async function wsUrl() {
  const r = await fetch('http://127.0.0.1:9222/json/list');
  const list = await r.json();
  const page = list.find(t => t.type === 'page');
  return page.webSocketDebuggerUrl;
}
class Cdp {
  constructor(ws) { this.ws = ws; this.id = 0; this.p = new Map(); this.events = [];
    ws.onmessage = (ev) => { const m = JSON.parse(ev.data);
      if (m.id && this.p.has(m.id)) { const { res, rej } = this.p.get(m.id); this.p.delete(m.id); m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result); }
      else if (m.method) this.events.push(m); };
  }
  send(method, params = {}) { const id = ++this.id;
    return new Promise((res, rej) => { this.p.set(id, { res, rej }); this.ws.send(JSON.stringify({ id, method, params })); }); }
}
const ev = (cdp, expr) => cdp.send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }).then(r => r.result && r.result.value);

(async () => {
  const sock = new WebSocket(await wsUrl());
  await new Promise((res, rej) => { sock.onopen = res; sock.onerror = rej; });
  const cdp = new Cdp(sock);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Network.enable');
  await cdp.send('Network.setCacheDisabled', { cacheDisabled: true });
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await cdp.send('Page.navigate', { url: 'http://127.0.0.1:8123/index.html' });
  await sleep(9000);
  console.log('EN state:', JSON.stringify(await ev(cdp, `JSON.stringify({
    lang: document.documentElement.lang,
    play: document.getElementById('title-play') && document.getElementById('title-play').textContent.trim(),
    flags: Array.from(document.querySelectorAll('.title-language')).map(b => b.getAttribute('lang') + ':' + (b.querySelector('img') ? 'img' : b.textContent.trim()))
  })`)));
  fs.writeFileSync('tmp/shot-en.png', Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png' })).data, 'base64'));

  await ev(cdp, `localStorage.setItem('freelance_language_v1','zh')`);
  await cdp.send('Page.reload', { ignoreCache: true });
  await sleep(11000);
  const state = await ev(cdp, `JSON.stringify({
    lang: document.documentElement.lang,
    htmlClass: document.documentElement.className,
    play: document.getElementById('title-play') && document.getElementById('title-play').textContent.trim(),
    chars: document.getElementById('title-characters') && document.getElementById('title-characters').textContent.trim(),
    settings: document.getElementById('title-settings') && document.getElementById('title-settings').textContent.trim(),
    notice: document.querySelector('.title-screen-notice') && document.querySelector('.title-screen-notice').innerText.replace(/\\s+/g,' ').trim(),
    flags: Array.from(document.querySelectorAll('.title-language')).map(b => b.getAttribute('lang') + ':' + (b.querySelector('img') ? 'img:' + b.querySelector('img').getAttribute('src') : b.textContent.trim())),
    strings: window.FreelanceStrings && Object.keys(window.FreelanceStrings),
    langName: window.FreelanceStrings && window.FreelanceStrings.zh && window.FreelanceStrings.zh['language.name'],
    flagLoad: Array.from(document.querySelectorAll('.title-language img')).map(i => i.alt || i.getAttribute('src').split('/').pop() + ':' + i.naturalWidth + 'x' + i.naturalHeight)
  })`);
  console.log('ZH state:', state);
  fs.writeFileSync('tmp/shot-zh.png', Buffer.from((await cdp.send('Page.captureScreenshot', { format: 'png' })).data, 'base64'));
  const exc = cdp.events.filter(e => e.method === 'Runtime.exceptionThrown').map(e => e.params.exceptionDetails.text + ' ' + (e.params.exceptionDetails.exception && e.params.exceptionDetails.exception.description || ''));
  console.log('EXC:', exc.slice(0, 6).join(' || ').slice(0, 1500));
  sock.close(); process.exit(0);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
