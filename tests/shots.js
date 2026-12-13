// Phone-sized screenshot check with real WebGL (SwiftShader).
// Usage: serve app/ (python3 -m http.server 8765 -d app), then: node shots.js [url] [outdir]
const {chromium}=require('playwright');
(async()=>{
const url=process.argv[2]||'http://localhost:8765/',out=process.argv[3]||'shots';
require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
const errs=[];p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});p.on('pageerror',e=>errs.push('PAGEERR '+e.message));
let bytes=0;p.on('response',async r=>{try{const l=+(r.headers()['content-length']||0);bytes+=l}catch(e){}});
await p.goto(url,{waitUntil:'load'});
const idle=()=>p.waitForFunction(()=>window.__map&&window.__map.loaded()&&window.__map.areTilesLoaded(),null,{timeout:30000}).catch(()=>{}).then(()=>p.waitForTimeout(1500));
await p.waitForSelector('[data-learn]',{timeout:60000});await idle();await p.screenshot({path:out+'/1-home.png'});
await p.click('[data-learn="0"]');await idle();await p.click('#go');await idle();await p.screenshot({path:out+'/2-tour.png'});
await p.click('#nx');await idle();await p.screenshot({path:out+'/3-tour2.png'});
await p.click('#home');await idle();
await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="find"]');await idle();await p.screenshot({path:out+'/4-find.png'});
console.log('FIND:',(await p.textContent('#body')).replace(/\s+/g,' ').slice(0,120));
await p.mouse.click(200,180);await idle();await p.screenshot({path:out+'/5-wrong.png'});
console.log('AFTER:',(await p.textContent('#body')).replace(/\s+/g,' ').slice(0,200));
const fps=await p.evaluate(()=>new Promise(r=>{const m=window.__map;let n=0;const t0=performance.now();if(m)m.easeTo({bearing:m.getBearing()+40,duration:3000});function f(){n++;if(performance.now()-t0<3000)requestAnimationFrame(f);else r(n/3)}requestAnimationFrame(f)}));
console.log('fps while rotating (SwiftShader CPU, phone GPU is faster):',fps.toFixed(1));
console.log('bytes loaded:',(bytes/1e6).toFixed(2),'MB');
console.log('errors:',errs.filter(e=>!/GL Driver/.test(e)).slice(0,10));
await b.close();})();
