const fs=require('fs');const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
async function wsUrl(){const r=await fetch('http://127.0.0.1:9222/json/list');const l=await r.json();return l.find(t=>t.type==='page').webSocketDebuggerUrl;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const ev=(c,e)=>c.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true}).then(r=>r.result&&r.result.value);
(async()=>{
 const sock=new WebSocket(await wsUrl());await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});
 const cdp=new Cdp(sock);await cdp.send('Runtime.enable');await cdp.send('Page.enable');await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
 await ev(cdp,"localStorage.setItem('freelance_language_v1','en')").catch(()=>{});
 await cdp.send('Page.navigate',{url:'http://127.0.0.1:8123/index.capture.html'});
 await sleep(13000);
 const out=await ev(cdp, `(()=>{
   const T=window.__TABLES__||{};
   const rows=[];
   const MAX=5;
   const walk=(base,val,depth)=>{
     if(depth>MAX||val==null) return;
     if(typeof val==='string'){ if(val.trim().length>1) rows.push([base,val]); return; }
     if(Array.isArray(val)){
       val.forEach((v,i)=>{
         if(v&&typeof v==='object'&&v.id!=null) walk(base+'.'+v.id, v, depth+1);
         else walk(base+'.'+i, v, depth+1);
       });
       return;
     }
     if(typeof val==='object') Object.keys(val).forEach(k=>{ if(k==='englishText'||k==='icon'||k==='assetCategory'||k==='assetKey') return; walk(base+'.'+k, val[k], depth+1); });
   };
   Object.keys(T).forEach(name=>{
     const tb=T[name]; if(!tb||typeof tb!=='object') return;
     if(Array.isArray(tb)) tb.forEach(d=>{ if(d&&d.id!=null) walk('data.'+name+'.'+d.id+'', d, 0); });
     else Object.keys(tb).forEach(id=>walk('data.'+name+'.'+id, tb[id], 0));
   });
   return JSON.stringify({count:rows.length,rows,lang:document.documentElement.lang});
 })()`);
 const parsed=JSON.parse(out);
 fs.writeFileSync('build/en_all.json', out);
 console.log('rows',parsed.count,'lang',parsed.lang);
 sock.close();process.exit(0);
})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
