// Sketchbook screenshots: home (diorama), chapter title page, reading a street (ink), 3D Vieux-Nice, 2D readability,
// quiz (flattened buildings), progress (seals). Usage: serve app/, then node shots6.js [url] [outdir]
const {chromium}=require('playwright');
(async()=>{
const url=process.argv[2]||'http://localhost:8765/',out=process.argv[3]||'shots6';
require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
const errs=[];p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
p.on('console',m=>{if(m.type()==='error'||(m.type()==='warning'&&!/GPU stall|GL Driver/.test(m.text())))errs.push(m.text().slice(0,200))});
await p.goto(url,{waitUntil:'load'});
// a few known streets so the ink map shows
await p.evaluate(()=>{const m={};[2,667,10245,9,617,14,120,1447].forEach(i=>m[i]={b:4,d:Date.now()+9e9});localStorage.setItem('nicebyheart.v2',JSON.stringify(m))});
await p.reload({waitUntil:'load'});
const idle=(t=1500)=>p.waitForFunction(()=>window.__map&&window.__map.loaded()&&window.__map.areTilesLoaded(),null,{timeout:40000}).catch(()=>{}).then(()=>p.waitForTimeout(t));
await p.waitForSelector('[data-learn]',{timeout:60000});await idle(2500);
await p.screenshot({path:out+'/1-home.png'});
await p.evaluate(()=>document.querySelector('#body').scrollTo(0,420));await p.waitForTimeout(300);await p.screenshot({path:out+'/2-home-contents.png'});
await p.click('.bookmark [data-learn]');await idle(2200);await p.screenshot({path:out+'/3-title-page.png'});
await p.click('#go');await idle(300);await p.screenshot({path:out+'/4-reading-ink.png'});await idle(2000);await p.screenshot({path:out+'/5-reading.png'});
await p.click('#home');await idle();
await p.evaluate(()=>{document.querySelector('#sheet').classList.add('min');window.__map.jumpTo({center:[7.2762,43.6967],zoom:16.3,pitch:58,bearing:70})});await idle(2000);
await p.screenshot({path:out+'/6-3d.png'});
await p.evaluate(()=>window.__map.jumpTo({center:[7.266,43.700],zoom:14.6,pitch:0,bearing:0}));await idle(2000);await p.screenshot({path:out+'/7-2d.png'});
await p.evaluate(()=>window.__map.jumpTo({center:[7.235,43.69],zoom:13.6,pitch:0,bearing:0}));await idle(2000);await p.screenshot({path:out+'/8-2d-west.png'});
await p.click('#home');await idle();await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="find"]');await idle(2000);await p.screenshot({path:out+'/9-quiz.png'});
await p.click('#home');await idle();await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="progress"]');await idle(2000);await p.evaluate(()=>document.querySelector('#body').scrollTo(0,200));await p.waitForTimeout(300);await p.screenshot({path:out+'/10-progress.png'});
console.log('errors:',errs);await b.close()})();
