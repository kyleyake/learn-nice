// Mockup screenshots of the old-book looks: node shots_looks.js [url] [outdir] [looks...]
const {chromium}=require('playwright');
(async()=>{
const url=process.argv[2]||'http://localhost:8765/',out=process.argv[3]||'shots_looks';
const looks=process.argv.slice(4).length?process.argv.slice(4):['popup','atlas','journal','print'];
require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
for(const lk of looks){
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2});
const errs=[];p.on('pageerror',e=>errs.push('PAGEERR '+e.message));p.on('console',m=>{if(m.type()==='warning'||m.type()==='error')errs.push(m.text().slice(0,160))});p.on('response',r=>{if(r.status()>=400)errs.push(r.status()+' '+r.url())});
await p.goto(url+'?look='+lk,{waitUntil:'load'});
const idle=()=>p.waitForFunction(()=>window.__map&&window.__map.loaded()&&window.__map.areTilesLoaded(),null,{timeout:40000}).catch(()=>{}).then(()=>p.waitForTimeout(1800));
await p.waitForSelector('[data-learn]',{timeout:60000});await idle();
await p.screenshot({path:`${out}/${lk}-1-home.png`});
await p.click('[data-learn="0"]');await idle();await p.click('#go');await idle();await p.screenshot({path:`${out}/${lk}-2-tour.png`});
await p.evaluate(()=>{document.querySelector('#sheet').classList.add('min');window.__map.jumpTo(new URLSearchParams(location.search).get('look')==='atlas'?{center:[7.2762,43.6967],zoom:16.2,pitch:20,bearing:0}:{center:[7.2762,43.6967],zoom:16.3,pitch:62,bearing:70})});await idle();
await p.screenshot({path:`${out}/${lk}-3-3d.png`});
if(lk==='popup'){for(const [i,k] of [[0,.15],[1,.45],[2,.8],[3,1.08],[4,1]]){await p.evaluate(k=>window.__pop(k),k);await idle();await p.screenshot({path:`${out}/pop-${i}.png`})}}
console.log(lk,'errors:',errs);await p.close()}
await b.close()})();
