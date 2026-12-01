const fs=require('fs');const PORT=9223;
async function target(){const r=await fetch('http://127.0.0.1:'+PORT+'/json/list');const l=await r.json();const g=l.find(t=>t.type==='page'&&/127\.0\.0\.1:8123/.test(t.url));return g?g.webSocketDebuggerUrl:null;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{const t=await target(); if(!t){console.log('NO TARGET');process.exit(0);} const sock=new WebSocket(t);await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});const cdp=new Cdp(sock);await cdp.send('Runtime.enable');
 await cdp.send('Runtime.evaluate',{expression:'(function(){var a=document.createElement("div");a.className="look-picker";a.id="zt1";var s=document.createElement("span");s.textContent="Cropped";a.appendChild(s);document.body.appendChild(a);var b=document.createElement("div");b.id="zt2";var u=document.createElement("span");u.textContent="Cropped";b.appendChild(u);document.body.appendChild(b);})()'});
 await sleep(800);
 console.log('scoped:', await cdp.send('Runtime.evaluate',{expression:'document.querySelector("#zt1 span").textContent',returnByValue:true}).then(r=>r.result.value));
 console.log('outside:', await cdp.send('Runtime.evaluate',{expression:'document.querySelector("#zt2 span").textContent',returnByValue:true}).then(r=>r.result.value));
 await cdp.send('Runtime.evaluate',{expression:'document.querySelectorAll("#zt1,#zt2").forEach(function(e){e.remove();})'});
 sock.close();process.exit(0);})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
