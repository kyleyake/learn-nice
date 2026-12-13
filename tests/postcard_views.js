// Stand-in postcard pictures: the app's own 3D view of each landmark in the book, until real photos
// are fetched (pipeline/fetch_photos.py). Usage: serve app/, then: node postcard_views.js [ids...]
const {chromium}=require('playwright'),fs=require('fs');
const M=require('../app/data/meta.json');const out='../app/postcards/v';fs.mkdirSync(out,{recursive:true});
const book=new Set(M.lessons.flatMap(l=>l.items));
let ids=Object.keys(M.items).filter(k=>M.items[k].t==='l'&&book.has(+k));
if(process.argv.length>2)ids=process.argv.slice(2);
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:480,height:320},deviceScaleFactor:1});
await p.goto('http://localhost:8765/');await p.waitForSelector('[data-learn]',{timeout:90000});await p.waitForTimeout(2500);
await p.addStyleTag({content:'body>*:not(#map){display:none!important}'});
await p.evaluate(()=>{__map.resize();__map.getStyle().layers.filter(l=>l.type==='symbol'||l.type==='circle'||/^(contline|hit)/.test(l.id)).forEach(l=>__map.setLayoutProperty(l.id,'visibility','none'))});
for(const id of ids){const it=M.items[id];if(fs.existsSync(out+'/'+id+'.jpg')&&process.argv.length<=2)continue;
  const big=['park','port','stadium','view'].includes(it.k)||/Colline|Château/.test(it.n);
  await p.evaluate(([c,z])=>new Promise(r=>{__map.jumpTo({center:c,zoom:z,pitch:62,bearing:-15});const t=setTimeout(r,15000);__map.once('idle',()=>{clearTimeout(t);setTimeout(r,300)})}),[it.p,big?16:17.1]);
  await p.screenshot({path:out+'/'+id+'.jpg',type:'jpeg',quality:70});console.log(id,it.n)}
await b.close()})();
