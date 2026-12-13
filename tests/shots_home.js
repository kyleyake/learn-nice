// Home card and the panel drag with real touch events: handle drag down tucks, flick up from the heading goes tall,
// pulling the content down at the top shrinks it, content still scrolls when tall, buttons still tap.
const {chromium}=require('playwright');
(async()=>{const out=process.argv[2]||'shots';require('fs').mkdirSync(out,{recursive:true});
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const ctx=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,hasTouch:true,isMobile:true});const p=await ctx.newPage();
const errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:60000});await p.waitForTimeout(4000);
await p.screenshot({path:out+'/home.png'});
const cdp=await ctx.newCDPSession(p);
const T=(type,x,y)=>cdp.send('Input.dispatchTouchEvent',{type,touchPoints:type==='touchEnd'?[]:[{x,y}]});
async function drag(x,y,dy,steps,ms){await T('touchStart',x,y);for(let i=1;i<=steps;i++){await T('touchMove',x,y+dy*i/steps);await p.waitForTimeout(ms)}await T('touchEnd');await p.waitForTimeout(1200)}
const st=()=>p.evaluate(()=>{const s=document.querySelector('#sheet');return (s.classList.contains('min')?'min':s.classList.contains('tall')?'tall':'half')+' '+Math.round(Math.min(innerHeight,s.getBoundingClientRect().bottom)-s.getBoundingClientRect().top)+(document.documentElement.classList.contains('nsheet')?' native':' js')});
const box=async sel=>{const r=await (await p.$(sel)).boundingBox();return [r.x+r.width/2,r.y+Math.min(r.height/2,20)]};
let [x,y]=await box('#grab');await drag(x,y,220,12,25);console.log('handle drag down:',await st());
[x,y]=await box('#grab');await drag(x,y,-300,10,25);console.log('handle drag up from tucked:',await st());
[x,y]=await box('#body h2');await drag(x,y,-120,4,10);console.log('flick up on heading:',await st());
await drag(195,600,-250,10,25);console.log('scroll content when tall: scrollTop',await p.evaluate(()=>document.querySelector('#body').scrollTop),await st());
await p.evaluate(()=>document.querySelector('#body').scrollTop=0);await drag(195,500,260,12,25);console.log('pull content down at top:',await st());
await p.tap('#grab');await p.waitForTimeout(400);console.log('tap handle:',await st());
await p.tap('#grab');await p.waitForTimeout(400);console.log('tap handle again:',await st());
await p.tap('[data-learn="0"]');await p.waitForTimeout(800);console.log('tap a button still works:',!!(await p.$('#go')));
console.log('errs',errs);await b.close()})();
