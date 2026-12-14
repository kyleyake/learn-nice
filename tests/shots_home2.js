// Home (rank, continue, today line, folded groups with Review count), Progress (counts, goal) and Explore.
// Usage: serve app/, then: node shots_home2.js [outdir]
const {chromium}=require('playwright');const M=require('../app/data/meta.json');
const book=[...new Set(M.lessons.flatMap(l=>l.items))];const mem={};const t=Date.now();
book.slice(0,60).forEach((i,k)=>mem[i]={b:k%7===0?0:3,d:k%5===0?t-1000:t+5e8,t});
const out=process.argv[2]||'shots';require('fs').mkdirSync(out,{recursive:true});
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.addInitScript(m=>localStorage.setItem('nicebyheart.v2',m),JSON.stringify(mem));
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:60000});await p.waitForTimeout(4000);
await p.screenshot({path:out+'/h_home.png'});
await p.evaluate(()=>__app.sheet('tall'));await p.waitForTimeout(800);
await p.evaluate(()=>document.querySelector('.grp').scrollIntoView());await p.waitForTimeout(400);await p.screenshot({path:out+'/h_groups.png'});
console.log('groups',await p.evaluate(()=>[...document.querySelectorAll('.grp summary')].map(s=>s.textContent+(s.parentNode.open?' [open]':''))));
await p.evaluate(()=>{document.querySelectorAll('.grp').forEach(d=>d.open=true)});await p.click('[data-free=progress]');await p.waitForTimeout(1500);await p.screenshot({path:out+'/h_progress.png'});
await p.selectOption('#goalsel','40');await p.waitForTimeout(500);console.log('goal',await p.evaluate(()=>document.querySelector('#goalsel').value));
await p.click('#home');await p.waitForTimeout(1000);console.log('today',await p.evaluate(()=>document.querySelector('.todayline').textContent));
await p.evaluate(()=>{document.querySelectorAll('.grp').forEach(d=>d.open=true)});await p.click('[data-free=explore]');await p.waitForTimeout(1200);await p.screenshot({path:out+'/h_explore.png'});
console.log('errs',errs);await b.close()})();
