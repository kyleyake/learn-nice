// node shot_at.js out.png "query" lng,lat,zoom,pitch,bearing [more views as out2.png ...]
const {chromium}=require('playwright');
(async()=>{const a=process.argv.slice(2);const q=a[0];const views=[];for(let i=1;i<a.length;i+=2)views.push([a[i],a[i+1].split(',').map(Number)]);
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/'+q);await p.waitForSelector('[data-learn]',{timeout:60000});
const idle=()=>p.waitForFunction(()=>window.__map.loaded()&&window.__map.areTilesLoaded(),null,{timeout:40000}).catch(()=>{}).then(()=>p.waitForTimeout(1200));
await p.evaluate(()=>document.querySelector('#sheet').classList.add('min'));
for(const [f,[x,y,z,pi,be]] of views){await p.evaluate(v=>window.__map.jumpTo({center:[v[0],v[1]],zoom:v[2],pitch:v[3]||0,bearing:v[4]||0}),[x,y,z,pi,be]);await idle();await p.screenshot({path:f})}
console.log('errs',errs);await b.close()})();
