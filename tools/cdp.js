// Minimal CDP driver: node cdp.js <url> <shot.png> [script]
const [,, url, shot, script] = process.argv;
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

async function wsUrl() {
  for (let i = 0; i < 40; i++) {
    try {
      const r = await fetch('http://127.0.0.1:9222/json/list');
      const list = await r.json();
      const page = list.find(t => t.type === 'page');
      if (page) return page.webSocketDebuggerUrl;
    } catch (e) {}
    await sleep(250);
  }
  throw new Error('no debug target');
}

class Cdp {
  constructor(ws) { this.ws = ws; this.id = 0; this.p = new Map(); this.events = [];
    ws.onmessage = (ev) => { const m = JSON.parse(ev.data);
      if (m.id && this.p.has(m.id)) { const { res, rej } = this.p.get(m.id); this.p.delete(m.id); m.error ? rej(new Error(JSON.stringify(m.error))) : res(m.result); }
      else if (m.method) this.events.push(m);
    };
  }
  send(method, params = {}) { const id = ++this.id;
    return new Promise((res, rej) => { this.p.set(id, { res, rej }); this.ws.send(JSON.stringify({ id, method, params })); });
  }
}

(async () => {
  const sock = new WebSocket(await wsUrl());
  await new Promise((res, rej) => { sock.onopen = res; sock.onerror = rej; });
  const cdp = new Cdp(sock);
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 900, deviceScaleFactor: 1, mobile: false });
  await cdp.send('Page.navigate', { url });
  await sleep(6000);
  if (script) {
    const r = await cdp.send('Runtime.evaluate', { expression: script, awaitPromise: true, returnByValue: true });
    console.log('EVAL:', JSON.stringify(r.result && r.result.value).slice(0, 4000));
    await sleep(1500);
  }
  if (shot) {
    const s = await cdp.send('Page.captureScreenshot', { format: 'png' });
    require('fs').writeFileSync(shot, Buffer.from(s.data, 'base64'));
    console.log('SHOT', shot);
  }
  const errs = cdp.events.filter(e => e.method === 'Runtime.exceptionThrown').map(e => JSON.stringify(e.params.exceptionDetails.text || e.params.exceptionDetails.exception));
  console.log('EXC:', errs.slice(0, 5).join(' | ').slice(0, 1000));
  sock.close();
  process.exit(0);
})().catch(e => { console.error('ERR', e.message); process.exit(1); });
