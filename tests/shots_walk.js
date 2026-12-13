// Walk mode at street level: three moments along the first lesson's first street.
// Usage: serve app/, then: node shots_walk.js [outdir] [lesson]
const {chromium}=require('playwright');
(async()=>{const out=process.argv[2]||'shots',li=process.argv[3]||'0';require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:60000});await p.waitForTimeout(3000);
await p.click('[data-learn="'+li+'"]');await p.waitForTimeout(800);await p.click('#go');await p.waitForTimeout(2500);
await p.click('#walk');for(const i of [0,1,2]){const t=[6000,12000,12000][i];await p.waitForTimeout(t);await p.screenshot({path:out+'/walk'+(i+1)+'.png'});console.log('bld',await p.evaluate(()=>[__map.queryRenderedFeatures({layers:['bld']}).length,__map.getPaintProperty('bld','fill-extrusion-opacity'),JSON.stringify(__map.getPaintProperty('bld','fill-extrusion-height'))]))}
console.log('errs',errs);await b.close()})();
