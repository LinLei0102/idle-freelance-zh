const fs=require('fs');const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
const PORT=process.env.PORT||9223;
async function target(){const r=await fetch('http://127.0.0.1:'+PORT+'/json/list');const l=await r.json();
  return l.find(t=>t.type==='page'&&/127\.0\.0\.1:8123/.test(t.url)).webSocketDebuggerUrl;}
class Cdp{constructor(ws){this.ws=ws;this.id=0;this.p=new Map();ws.onmessage=(ev)=>{const m=JSON.parse(ev.data);if(m.id&&this.p.has(m.id)){const{res,rej}=this.p.get(m.id);this.p.delete(m.id);m.error?rej(new Error(JSON.stringify(m.error))):res(m.result);}};}
send(method,params={}){const id=++this.id;return new Promise((res,rej)=>{this.p.set(id,{res,rej});this.ws.send(JSON.stringify({id,method,params}));});}}
const ev=(c,e)=>c.send('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true}).then(r=>r.result);
const shot=async(cdp,f)=>{const s=await cdp.send('Page.captureScreenshot',{format:'png'});fs.writeFileSync('screenshots/'+f,Buffer.from(s.data,'base64'));console.log('shot',f);};
(async()=>{
 const sock=new WebSocket(await target());await new Promise((r,j)=>{sock.onopen=r;sock.onerror=j;});
 const cdp=new Cdp(sock);await cdp.send('Runtime.enable');await cdp.send('Page.enable');
 await cdp.send('Network.enable');await cdp.send('Network.setCacheDisabled',{cacheDisabled:true});
 await cdp.send('Emulation.setDeviceMetricsOverride',{width:1440,height:900,deviceScaleFactor:1,mobile:false});
 await cdp.send('Page.reload',{ignoreCache:true});
 await sleep(14000);
 const flags=await ev(cdp,'JSON.stringify([...document.querySelectorAll(".title-language img")].map(i=>[i.naturalWidth, i.getAttribute("aria-label")||i.alt]))');
 console.log('FLAGS',flags.value);
 await shot(cdp,'view-title-flags.png');
 // close settings if open, then play
 await ev(cdp,'(function(){var b=document.querySelector(".title-screen-play");if(b){b.click();return "clicked";}return "none";})()');
 await sleep(2500);
 await shot(cdp,'view-after-play.png');
 console.log('SCREEN', await ev(cdp,'document.body.innerText.slice(0,260)').then(r=>r.value));
 sock.close();process.exit(0);
})().catch(e=>{console.error('ERR',e.message);process.exit(1);});
