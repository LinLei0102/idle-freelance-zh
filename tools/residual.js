const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
async function wsUrl(){const r=await fetch('http://127.0.0.1:9222/json/list');const l=await r.json();return l.find(t=>t.type==='page').webSocketDebuggerUrl;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const ev=(c,e)=>c.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true}).then(r=>r.result&&r.result.value);
(async()=>{
 const sock=new WebSocket(await wsUrl());await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});
 const cdp=new Cdp(sock);await cdp.send('Runtime.enable');
 const expr=`(()=>{
   const out=[];
   const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);
   let n;
   while((n=w.nextNode())){
     const t=(n.nodeValue||'').trim();
     if(!t||!/[A-Za-z]{2,}/.test(t)) continue;
     const p=n.parentElement;
     if(!p||/^(SCRIPT|STYLE|NOSCRIPT)$/.test(p.tagName)) continue;
     const r=p.getBoundingClientRect();
     if(r.width===0||r.height===0) continue;
     out.push(t.slice(0,40));
   }
   return JSON.stringify({count:out.length, sample:Array.from(new Set(out)).slice(0,40)});
 })()`;
 console.log(await ev(cdp, expr));
 sock.close();process.exit(0);
})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
