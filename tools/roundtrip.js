const fs=require('fs');const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
async function wsUrl(){const r=await fetch('http://127.0.0.1:9222/json/list');const l=await r.json();return l.find(t=>t.type==='page').webSocketDebuggerUrl;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const ev=(c,e)=>c.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true}).then(r=>r.result&&r.result.value);
const snap=(c)=>ev(c,"JSON.stringify({lang:document.documentElement.lang,play:document.getElementById('title-play')&&document.getElementById('title-play').textContent.trim(),stored:localStorage.getItem('freelance_language_v1')})");
(async()=>{
 const sock=new WebSocket(await wsUrl());await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});
 const cdp=new Cdp(sock);await cdp.send('Runtime.enable');await cdp.send('Page.enable');
 console.log('before:', await snap(cdp));
 // click the English flag button
 await ev(cdp,"document.querySelector('.title-language[lang=en]').click(); 'clicked en'");
 await sleep(9000);
 console.log('after click en:', await snap(cdp));
 // click the Chinese flag button
 await ev(cdp,"document.querySelector('.title-language[lang=zh]').click(); 'clicked zh'");
 await sleep(9000);
 console.log('after click zh:', await snap(cdp));
 sock.close();process.exit(0);
})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
