// Screenshots of the step-4 learning features: walk it, where am I, progress with badges and backup.
// Usage: serve app/, then: node shots4.js [url] [outdir]
const {chromium}=require('playwright');
(async()=>{
const url=process.argv[2]||'http://localhost:8765/',out=process.argv[3]||'shots4';
require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
const errs=[];p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
await p.goto(url,{waitUntil:'load'});
const idle=()=>p.waitForFunction(()=>window.__map&&window.__map.loaded()&&window.__map.areTilesLoaded(),null,{timeout:30000}).catch(()=>{}).then(()=>p.waitForTimeout(1500));
await p.waitForSelector('[data-learn]',{timeout:60000});await idle();
await p.click('[data-learn="0"]');await idle();
await p.click('#walk');await p.waitForTimeout(6000);await p.screenshot({path:out+'/1-walk.png'});
await p.click('#home');await idle();
await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="where"]');await idle();await p.screenshot({path:out+'/2-where.png'});
console.log('WHERE:',(await p.textContent('#body')).replace(/\s+/g,' ').slice(0,160));
await p.click('#home');await idle();
await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="progress"]');await idle();await p.screenshot({path:out+'/3-progress.png'});
await p.click('#exp');await p.waitForTimeout(500);await p.evaluate(()=>document.querySelector('#bk').scrollIntoView());await p.screenshot({path:out+'/4-backup.png'});
console.log('CODE:',(await p.inputValue('#code')).slice(0,40));
console.log('errors:',errs);await b.close();})();
