// Ranks, postcards and chain routes with a seeded learner. Usage: serve app/, then: node shots_rewards.js [outdir]
const {chromium}=require('playwright');const M=require('../app/data/meta.json');
const out=process.argv[2]||'shots';require('fs').mkdirSync(out,{recursive:true});
const book=[...new Set(M.lessons.flatMap(l=>l.items))];const N=book.length;
// know the first 20% of the book minus one landmark, so the next right answer makes Visiteur and earns a postcard
const lm=book.filter(i=>M.items[i].t==='l');const last=lm[3];
const kn=book.filter(i=>i!==last).slice(0,Math.ceil(.2*N)-1);
const mem={};const t=Date.now();kn.forEach(i=>mem[i]={b:3,d:t+5*864e5,t:t-864e5});mem[last]={b:2,d:t-1000,t:t-2*864e5};
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
await p.addInitScript(m=>localStorage.setItem('nicebyheart.v2',m),JSON.stringify(mem));
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:60000});await p.waitForTimeout(3000);
await p.screenshot({path:out+'/rw_home.png'});
console.log('rank before',await p.evaluate(()=>__app.RANKS[__app.rankOf()][1]),await p.evaluate(()=>document.querySelector('.rank').innerText.replace(/\n/g,' | ')));
await p.evaluate(id=>__app.grade(id,true),last);await p.waitForTimeout(1800);
console.log('rankup',await p.evaluate(()=>!!document.querySelector('.rankup')),'pcnew',await p.evaluate(()=>!!document.querySelector('.pcnew')));
await p.screenshot({path:out+'/rw_rankup.png'});await p.click('.rankup button');
await p.evaluate(()=>__app.postcards());await p.waitForTimeout(1500);await p.evaluate(()=>__app.sheet('tall'));await p.waitForTimeout(800);
await p.screenshot({path:out+'/rw_album.png'});
console.log('album',await p.evaluate(()=>[document.querySelectorAll('.pcs.got').length,document.querySelectorAll('.pcs').length]));
await p.click('.pcs.got');await p.waitForTimeout(800);await p.screenshot({path:out+'/rw_card_front.png'});
await p.click('.pcard');await p.waitForTimeout(900);await p.screenshot({path:out+'/rw_card_back.png'});
await p.click('[data-x=close]');
await p.evaluate(()=>__app.routeStart());await p.waitForTimeout(2500);await p.screenshot({path:out+'/rw_route1.png'});
const best=await p.evaluate(()=>__app.RT().best.slice(1));
for(const id of best){await p.click('[data-r="'+id+'"]');await p.waitForTimeout(300)}
await p.screenshot({path:out+'/rw_route2.png'});await p.click('#rcheck');await p.waitForTimeout(2000);await p.screenshot({path:out+'/rw_route3.png'});
console.log('route',await p.evaluate(()=>__app.RT().best.map(i=>__app.qn(i)).join(' > ')),'|',await p.evaluate(()=>document.querySelector('#body h2').textContent));
await p.click('#hm');await p.waitForTimeout(1500);await p.evaluate(()=>{__app.sheet('tall');const d=document.querySelector('details.part[open] details.inside');d.open=true;d.scrollIntoView()});await p.waitForTimeout(800);
console.log('inside',await p.evaluate(()=>document.querySelector('details.inside[open] div').innerText.slice(0,160).replace(/\n/g,' | ')));
await p.screenshot({path:out+'/rw_inside.png'});
await p.evaluate(()=>document.querySelector('#review').scrollIntoView());await p.waitForTimeout(500);await p.screenshot({path:out+'/rw_groups.png'});
console.log('errs',errs);await b.close()})();
