const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
async function wsUrl(){const r=await fetch('http://127.0.0.1:9222/json/list');const l=await r.json();return l.find(t=>t.type==='page').webSocketDebuggerUrl;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();this.events=[];ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}else if(m.method)this.events.push(m);};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const ev=(c,e)=>c.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true}).then(r=>r.result&&r.result.value);
(async()=>{
 const sock=new WebSocket(await wsUrl());await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});
 const cdp=new Cdp(sock);await cdp.send('Runtime.enable');
 console.log(await ev(cdp,`new Promise(res=>{
   const img=new Image();
   img.onload=()=>res('LOADED '+img.naturalWidth+'x'+img.naturalHeight);
   img.onerror=()=>res('ERROR');
   img.src='assets/ui/flags/en.svg';
   setTimeout(()=>res('TIMEOUT'),4000);
 })`));
 console.log('perf:', await ev(cdp,`JSON.stringify(performance.getEntriesByType('resource').filter(e=>e.name.indexOf('flags')>=0).map(e=>[e.name.split('/').pop(), Math.round(e.duration), e.transferSize]))`));
 console.log('csp:', await ev(cdp,`document.querySelector('meta[http-equiv]') && document.querySelector('meta[http-equiv]').outerHTML`));
 console.log('imgAttrs:', await ev(cdp,`JSON.stringify(Array.from(document.querySelectorAll('.title-language img')).slice(0,2).map(i=>({src:i.getAttribute('src'), complete:i.complete, nw:i.naturalWidth})))`));
 sock.close();process.exit(0);
})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
