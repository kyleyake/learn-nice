// Home card and the sheet handle: drag down tucks the panel away, drag up brings it back.
const {chromium}=require('playwright');
(async()=>{const out=process.argv[2]||'shots';require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true});const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:60000});await p.waitForTimeout(4000);
await p.screenshot({path:out+'/home.png'});
const g=await p.$('#grab'),bb=await g.boundingBox(),x=bb.x+bb.width/2,y=bb.y+bb.height/2;
await p.mouse.move(x,y);await p.mouse.down();for(let i=1;i<=10;i++)await p.mouse.move(x,y+i*20);await p.mouse.up();await p.waitForTimeout(500);
const down=await p.evaluate(()=>document.querySelector('#sheet').classList.contains('min'));
const bb2=await (await p.$('#grab')).boundingBox();await p.mouse.move(x,bb2.y+10);await p.mouse.down();for(let i=1;i<=6;i++)await p.mouse.move(x,bb2.y+10-i*15);await p.mouse.up();await p.waitForTimeout(400);
const up=await p.evaluate(()=>!document.querySelector('#sheet').classList.contains('min'));
console.log('drag down tucks',down,'drag up restores',up,'errs',errs);await b.close()})();
