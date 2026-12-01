const fs=require('fs');const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
const PORT=process.env.PORT||9223;
async function target(){const r=await fetch('http://127.0.0.1:'+PORT+'/json/list');const l=await r.json();
  return l.find(t=>t.type==='page'&&/127\.0\.0\.1:8123/.test(t.url)).webSocketDebuggerUrl;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const ev=(c,e)=>c.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true}).then(r=>r.result);
(async()=>{
 const sock=new WebSocket(await target());await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});
 const cdp=new Cdp(sock);await cdp.send('Runtime.enable');await cdp.send('Page.enable');
 await cdp.send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 await sleep(1000);
 console.log('URL',await ev(cdp,'location.href').then(r=>r.value));
 console.log('LANG',await ev(cdp,'document.documentElement.lang').then(r=>r.value));
 console.log('KEYS',await ev(cdp,'Object.keys(window.FreelanceStrings.zh||{}).length').then(r=>r.value));
 let s=await cdp.send('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync('screenshots/view-title.png',Buffer.from(s.data,'base64'));
 // open settings
 const btn=await ev(cdp,'(function(){var a=[...document.querySelectorAll("[data-tr],button,.btn")].map(e=>e.textContent.trim());return JSON.stringify(a.slice(0,40));})()');
 console.log('LABELS',btn.value);
 sock.close();process.exit(0);
})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
