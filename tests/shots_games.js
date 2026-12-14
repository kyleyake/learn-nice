// Practice, quartier tests (fail, then pass), My places and the lost tourist from a pin.
// Usage: serve app/, then: node shots_games.js [outdir]
const {chromium}=require('playwright');const M=require('../app/data/meta.json');
const out=process.argv[2]||'shots';require('fs').mkdirSync(out,{recursive:true});
const book=[...new Set(M.lessons.flatMap(l=>l.items))];const mem={};const t=Date.now();
book.slice(0,300).forEach((i,k)=>mem[i]={b:k%9===0?1:3,d:k%6===0?t-1000:t+5e8,t});
// know all of one quartier, so its test opens
const qOf=i=>{const v=M.items[i];return v.t==='q'?+i:v.t==='l'?v.q:(v.q||[])[0]};const Q0=+book.find(i=>M.items[i].t==='q');
book.filter(i=>qOf(i)===Q0).forEach(i=>mem[i]={b:3,d:t+5e8,t});
const days={goal:20,c:{},p:[{n:'Home',p:[7.2622,43.7005]}],pt:t};
const all=s=>s.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.addInitScript(([m,d])=>{localStorage.setItem('nicebyheart.v2',m);localStorage.setItem('nicebyheart.day',d)},[JSON.stringify(mem),JSON.stringify(days)]);
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:60000});await p.waitForTimeout(3000);
await p.evaluate(()=>__app.sheet('tall'));await p.waitForTimeout(600);await all(p);await p.evaluate(()=>document.querySelector('#practice').scrollIntoView());await p.waitForTimeout(400);
await p.screenshot({path:out+'/g_home.png'});
console.log('practice',await p.evaluate(()=>document.querySelector('#practice').innerText.replace(/\n/g,' | ')));
console.log('games',await p.evaluate(()=>[...document.querySelectorAll('.grp .mode b')].map(b=>b.textContent).join(', ')));
await p.click('#practice');await p.waitForTimeout(1500);await p.screenshot({path:out+'/g_practice.png'});
await p.click('#home');await p.waitForTimeout(800);await all(p);
await p.click('[data-free="qtests"]');await p.waitForTimeout(1500);await p.screenshot({path:out+'/g_qtests.png'});
const open=await p.$$eval('[data-qt]:not([disabled])',a=>a.map(b=>b.dataset.qt));console.log('open tests',open.length);
const run=async right=>{for(let k=0;k<20;k++){if(await p.$('#qta'))break;
  if(right)await p.evaluate(()=>{const c=document.querySelector('[data-c]');if(c)document.querySelector('[data-c="'+__app.cur()+'"]').click();else __app.resolveRight()});
  else if(await p.$('#skip'))await p.click('#skip');else{const id=await p.evaluate(()=>__app.cur());await p.click('[data-c]:not([data-c="'+id+'"])')}
  await p.waitForTimeout(250);if(k===0)await p.screenshot({path:out+'/g_test'+(right?'2':'')+'.png'});await p.click('#next');await p.waitForTimeout(450)}};
await p.click('[data-qt="'+open[0]+'"]');await p.waitForTimeout(1200);
console.log('hint button in test',!!(await p.$('#hint')));
await run(false);await p.screenshot({path:out+'/g_fail.png'});console.log('fail',await p.evaluate(()=>document.querySelector('#body h2').innerText+' | '+document.querySelector('#body h2').nextElementSibling.innerText));
await p.click('#qta');await p.waitForTimeout(1000);await run(true);await p.waitForTimeout(800);
await p.screenshot({path:out+'/g_pass.png'});console.log('pass',await p.evaluate(()=>document.querySelector('#body h2').innerText));
await p.click('#hm');await p.waitForTimeout(800);await all(p);await p.click('[data-free="progress"]');await p.waitForTimeout(1200);
await p.evaluate(()=>document.querySelector('.badges').scrollIntoView());await p.waitForTimeout(300);await p.screenshot({path:out+'/g_seals.png'});
await p.click('#hm');await p.waitForTimeout(800);await all(p);
await p.click('[data-free="pins"]');await p.waitForTimeout(1500);await p.screenshot({path:out+'/g_pins.png'});
await p.click('#add');await p.waitForTimeout(400);await p.click('#hand');await p.waitForTimeout(1200);await p.fill('#pn','Gym');await p.screenshot({path:out+'/g_pinadd.png'});await p.click('#pok');await p.waitForTimeout(800);
console.log('pins',await p.evaluate(()=>[...document.querySelectorAll('.pinl li')].map(b=>b.innerText.replace(/\n/g,' ')).join(' / ')));
let fromPin='';for(let k=0;k<16&&!fromPin;k++){await p.evaluate(()=>__app.routeStart());await p.waitForTimeout(150);const a=await p.evaluate(()=>document.querySelector('.ask').innerText);if(/You’re at/.test(a))fromPin=a}
await p.waitForTimeout(1500);await p.screenshot({path:out+'/g_tourist_pin.png'});console.log('tourist',fromPin.slice(0,120));
console.log('errs',errs);await b.close()})();
