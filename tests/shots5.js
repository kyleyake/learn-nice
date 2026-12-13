// Screenshots: tour card with start/end/becomes on the map and the story, "Where does it lead?" question and answer.
// Usage: serve app/, then: node shots5.js [url] [outdir]
const {chromium}=require('playwright');
(async()=>{
const url=process.argv[2]||'http://localhost:8765/',out=process.argv[3]||'shots5';
require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
const errs=[];p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
await p.goto(url,{waitUntil:'load'});
const idle=()=>p.waitForFunction(()=>window.__map&&window.__map.loaded()&&window.__map.areTilesLoaded(),null,{timeout:30000}).catch(()=>{}).then(()=>p.waitForTimeout(1500));
await p.waitForSelector('[data-learn]',{timeout:60000});await idle();
await p.click('[data-learn="0"]');await idle();await p.click('#go');await idle();await p.screenshot({path:out+'/1-tour.png'});
await p.evaluate(()=>document.querySelector('#body').scrollTo(0,9999));await p.waitForTimeout(300);await p.screenshot({path:out+'/2-tour-scrolled.png'});
console.log('TOUR:',(await p.textContent('#body')).replace(/\s+/g,' ').slice(0,700));
await p.click('#home');await idle();
await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="lead"]');await idle();await p.screenshot({path:out+'/3-lead.png'});
console.log('LEAD:',(await p.textContent('#body')).replace(/\s+/g,' ').slice(0,200));
await p.click('[data-ld]');await idle();await p.screenshot({path:out+'/4-lead-answer.png'});
console.log('errors:',errs);await b.close();})();
