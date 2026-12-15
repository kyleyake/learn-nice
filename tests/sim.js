// Simulates a learner in a fake browser: map calls are recorded, style is validated.
const fs=require('fs'),path=require('path');
const {JSDOM}=require('jsdom');
const spec=require('@maplibre/maplibre-gl-style-spec');
const APP=require('path').resolve(__dirname,'../app')+'/';
const html=fs.readFileSync(APP+'index.html','utf8');
const dom=new JSDOM(html.replace(/<script src="maplibre-gl.js"><\/script>/,'').replace(/<script>[\s\S]*<\/script>\s*<\/body>/,'</body>'),{url:'http://x.test/_f/v1/',pretendToBeVisual:true,runScripts:'outside-only'});
const w=dom.window;
w.HTMLCanvasElement.prototype.getContext=()=>({});w.Element.prototype.scrollIntoView=()=>{};
w.fetch=(u)=>{const p=APP+u.replace(/^.*?_f\/v1\//,'');return Promise.resolve({ok:fs.existsSync(p),json:()=>Promise.resolve(JSON.parse(fs.readFileSync(p,'utf8')))})};
const log=[];let handlers={};let style,layers=[],sources={};const images=new Set();
class Map{constructor(o){style=o.style;layers=[...style.layers];sources={...style.sources};this.z=13;setTimeout(()=>handlers.load&&handlers.load(),0)}
 on(e,f){handlers[e]=f} addSource(id,s){sources[id]=s} addLayer(l){layers.push(l)}
 getSource(id){return {setData:d=>log.push(['setData',id])}}
 getLayer(id){return layers.find(l=>l.id===id)} addImage(n){images.add(n)} hasImage(n){return images.has(n)} setTerrain(t){log.push(['terrain',!!t])} getBearing(){return 0} getPitch(){return 45} getCenter(){return{lng:7.27,lat:43.7}} stop(){} off(){} moveLayer(){} once(e,f){setTimeout(f,0)} isMoving(){return false}
 setFilter(id,f){const r=spec.validate? null:null;log.push(['filter',id,JSON.stringify(f).slice(0,80)]);checkExpr(id,'filter',f)}
 setPaintProperty(id,k,v){log.push(['paint',id,k]);checkExpr(id,k,v)} setLayoutProperty(id,k,v){log.push(['layout',id,k]);checkExpr(id,k,v,true)}
 fitBounds(b,o){log.push(['fit',JSON.stringify(b),o.pitch])} flyTo(o){log.push(['fly',JSON.stringify(o.center)])} easeTo(){}
 removeImage(n){images.delete(n)} setLight(){} setSky(){} getPaintProperty(){return null}
 getZoom(){return this.z} getStyle(){return {}} getCanvas(){return {style:{},width:390,height:844,getBoundingClientRect(){return{top:0,bottom:844,left:0,right:390,width:390,height:844}}}} unproject(p){return{lng:7.27,lat:43.7}} project(ll){return{x:1000,y:1000}} getBounds(){return{contains(){return false},getCenter(){return{lng:7.27,lat:43.7}}}} queryRenderedFeatures(){return w.__q||[]}}
function checkExpr(id,k,v,isLayout){const l=layers.find(x=>x.id===id);if(!l){console.log('NO LAYER',id);return}
 const copy=JSON.parse(JSON.stringify(l));if(k==='filter')copy.filter=v;else if(isLayout)copy.layout={...copy.layout,[k]:v};else copy.paint={...copy.paint,[k]:v};
 const st={version:8,glyphs:style.glyphs,sources,layers:[copy]};const errs=spec.validateStyleMin(st);if(errs.length)console.log('STYLE ERR',id,k,errs.map(e=>e.message))}
w.__proto=1;class Marker{constructor(o){this.el=o.element}setLngLat(){return this}addTo(){return this}getElement(){return this.el}remove(){}}
Object.assign(w,{TextEncoder,TextDecoder,CompressionStream,DecompressionStream,Response,Blob:require('buffer').Blob});
w.maplibregl={Map,Marker,addProtocol:(n,f)=>{w.__nb=f}};w.pmtiles={Protocol:class{constructor(){this.tile=()=>{}}}};
w.Image=class{constructor(){setTimeout(()=>this.onload&&this.onload(),0)}};
const code=html.match(/<script>\n(\{[\s\S]*?)<\/script>/)[1].replace(/\n}\s*$/,'\nwindow.__t={q:()=>Qcur,item};\n}');
w.eval(fs.readFileSync(APP+'looks.js','utf8'));if(!w.applyLook)console.log('FAIL looks.js did not load');
w.NBH_SUPABASE={url:'https://p.supabase.co',key:'pk'};w.eval(fs.readFileSync(APP+'sync.js','utf8'));if(!w.NBHSync)console.log('FAIL sync.js did not load');
w.eval(code);
const $=s=>w.document.querySelector(s);const click=el=>{if(!el)throw new Error('missing button');el.dispatchEvent(new w.MouseEvent('click',{bubbles:true}))};
const txt=()=>$('#body').textContent.replace(/\s+/g,' ').slice(0,260);
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await wait(400);
 const st={version:8,glyphs:style.glyphs,sources,layers};
 const errs=spec.validateStyleMin(st);console.log('full style errors:',errs.map(e=>e.message));
 console.log('HOME:',txt());
 // learner: start lesson 1 tour
 click($('[data-learn="0"]'));console.log('TITLE PAGE:',txt());click($('#go'));console.log('LEARN1:',txt());
 for(let i=0;i<6;i++)click($('#nx'));console.log('LEARN END:',txt());
 click($('#qz'));console.log('Q1:',txt());
 // answer: find mode first -> simulate taps through onPick using map click handler with hits
 for(let n=0;n<20;n++){
   const t=$('#body').textContent;
   if(/Perfect round|to keep practising/.test(t)){console.log('SUMMARY:',txt());break}
   const ch=$('[data-c]');
   if(ch){ // name mode: pick first choice (maybe wrong)
     click(ch);console.log(' name ->',$('#out').textContent.slice(0,90));
   }else{
     // find mode: fake a tap hitting street id 1 (likely wrong) on odd n, else tap the right one
     const target=w.__t.q().id;const tid=n%3===0?1:target;
     w.__q=[{properties:{id:tid}}];
     handlers.click({point:{x:10,y:10},lngLat:{lng:7.27,lat:43.70}});w.__q=[];
     console.log(' find',w.__t.item(target).n,'tap',tid===target?'right':'wrong','->',($('#out')||{}).textContent?.slice(0,110));
   }
   if($('#next'))click($('#next'));
 }
 click($('#hm')||$('#home'));console.log('HOME2:',txt());
 click($('[data-free="route"]'));console.log('ROUTE:',txt());
 for(let i=0;i<6&&$('[data-r]');i++){click($('[data-r]'));}
 console.log('ROUTE after:',txt());
 click($('#hm'));click($('[data-free="explore"]'));const inp=$('#q');inp.value='gambetta';inp.dispatchEvent(new w.Event('input'));console.log('SEARCH:',$('#sug').textContent);click($('#sug button'));console.log('INFO:',$('#info').textContent.slice(0,200));
 click($('#hm'));click($('[data-free="progress"]'));console.log('PROG:',txt());console.log('SYNCBOX:',$('#sync')?$('#sync').textContent:'FAIL no sync box');
 click($('#hm'));click($('[data-quiz="2"]'));console.log('QUARTIER QUIZ:',txt());
 click($("#home"));console.log('PRACTICE btn:',$('#practice').textContent,$('#practice').disabled);click($('#practice'));console.log('PRACTICE:',txt().slice(0,120));
 click($("#home"));click($('[data-free="qtests"]'));console.log('QTESTS:',txt().slice(0,300));const qt=[...w.document.querySelectorAll('[data-qt]')].find(b=>!b.disabled);if(qt){click(qt);console.log('QTEST:',txt().slice(0,160));if(/Hint/.test(txt()))console.log('FAIL hint in a quartier test')}
 click($("#home"));click($('[data-free="pins"]'));console.log('PINS:',txt().slice(0,160));click($('#add'));click($('#hand'));$('#pn').value='Home';click($('#pok'));console.log('PINS after:',txt().slice(0,200));if(!/Home/.test(txt()))console.log('FAIL pin not added');
 if(/say|Hear it/.test(w.document.body.innerHTML))console.log('FAIL pronunciation button still present');
 click($('#hm'));click($('[data-free="explore"]'));inp.value='masséna';inp.dispatchEvent(new w.Event('input'));click($('#sug button'));click($('#walk'));console.log('WALK:',txt());await wait(300);click($('#wstop'));console.log('after walk:',txt().slice(0,60));
 click($('#hm'));click($('[data-free="progress"]'));click($('#exp'));await wait(300);const code=$('#code').value;console.log('CODE',code.slice(0,12),code.length);const before=JSON.stringify(w.localStorage.getItem('nicebyheart.v2')).length;click($('#reset'));click($('#reset'));click($('#imp'));$('#code').value=code;click($('#go'));await wait(300);console.log('RESTORE:',$('#bkout').textContent,'same size',JSON.stringify(w.localStorage.getItem('nicebyheart.v2')).length===before);
 const err=log.filter(l=>l[0]==='err');console.log('done',log.length,'map calls');
})().catch(e=>console.log('FAIL',e.stack));
w.addEventListener('error',e=>console.log('PAGE ERROR',e.message));
