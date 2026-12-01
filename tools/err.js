const fs=require('fs');const PORT=9223;
async function target(){const r=await fetch('http://127.0.0.1:'+PORT+'/json/list');const l=await r.json();const g=l.find(t=>t.type==='page'&&/127\.0\.0\.1:8123/.test(t.url));return g?g.webSocketDebuggerUrl:null;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();this.errs=[];ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.method==='Runtime.exceptionThrown')this.errs.push((m.params.exceptionDetails.text||'').slice(0,80));if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
(async()=>{const t=await target(); if(!t){console.log('NO TARGET');process.exit(0);} const sock=new WebSocket(t);await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});const cdp=new Cdp(sock);
 await cdp.send('Runtime.enable');await cdp.send('Page.enable');await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
 await cdp.send('Page.navigate',{url:'http://127.0.0.1:8123/'});await new Promise(r=>setTimeout(r,16000));
 console.log('ERR', JSON.stringify(cdp.errs));
 console.log('LOOK', await cdp.send('Runtime.evaluate',{expression:'(function(){var d=document.createElement("div");d.className="look-picker";var s=document.createElement("span");s.textContent="Cropped";d.appendChild(s);document.body.appendChild(d);return s.textContent;})()',returnByValue:true}).then(r=>r.result.value));
 sock.close();process.exit(0);})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
