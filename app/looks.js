// Old-book looks. The travel sketchbook ('journal') is the app's look; ?look=popup | atlas | print show the other
// mockups and ?look=classic the original modern style. Each look restyles the real map (MapLibre paint and layout)
// and the panels (CSS).
// Fonts: EB Garamond and IM Fell English (SIL Open Font License), glyphs in fonts/Garamond*, fonts/IMFell*.
(function(){
const LQ=new URLSearchParams(location.search).get('look');
const LOOK=LQ||'journal';
if(LOOK==='classic')return;

// ---------- palettes: warm paper, dark ink, colours pulled towards the paper
const L={
 popup:{name:'Pop-up book',paper:'#efe4cc',ink:'#2f261c',ink2:'#6d5f4b',sea:'#a9bab5',seaDeep:'#8c9f9c',park:'#c5c79c',wood:'#aeb487',beach:'#e6d8b6',road:'#fbf4e3',roadCase:'#8c7a62',bld:'#ffffff',roof:'#f1e6cc',red:'#a33a26',blue:'#3b5a78',hill:'#6e5a40',bldEx:1.3,bldOp:1,font:'Garamond',fontI:'GaramondItalic',light:.7,footprints:true},
 atlas:{name:'Engraved atlas',paper:'#ead9b5',ink:'#3a2a1a',ink2:'#7b6446',sea:'#d6c6a2',seaDeep:'#cbb995',park:'#d9c9a0',wood:'#cdbd92',beach:'#e8d8b2',road:'#f1e4c6',roadCase:'#4a3826',bld:'#d4bf96',roof:'#c9b287',red:'#8e2f1f',blue:'#3d4f63',hill:'#5a4329',bldEx:.45,bldOp:1,font:'IMFell',fontI:'IMFellItalic',light:.35,waterLines:true,hatch:true},
 journal:{name:'Travel sketchbook',clean:true,paper:'#f5eee0',ink:'#3f3226',ink2:'#7a6a58',sea:'#a3bcc0',seaDeep:'#8eaab0',park:'#bccb9f',wood:'#a9bb8b',beach:'#eadcbd',road:'#fffbf2',roadCase:'#5a4a3a',bld:null,roof:null,red:'#b2533a',blue:'#4b6f8a',hill:'#7c6a55',bldEx:1,bldOp:.92,font:'Garamond',fontI:'IMFellItalic',light:.45,sketch:true,diorama:true},
 print:{name:'Letterpress print',paper:'#eee2c6',ink:'#26221e',ink2:'#5f564b',sea:'#4d5d63',seaDeep:'#45545a',park:'#a3a98a',wood:'#959c7d',beach:'#e2d1aa',road:'#f6ecd4',roadCase:'#26221e',bld:'#f4ead2',roof:'#a9705c',red:'#a8432f',blue:'#2e4256',hill:'#3e352b',bldEx:1.1,bldOp:1,font:'IMFell',fontI:'IMFellItalic',light:.6,caps:true}
}[LOOK];
if(!L)return;
document.documentElement.dataset.look=LOOK;
window.LOOKTHEME={ink:L.ink,red:L.red};

// ---------- paper texture: grain and fibres, drawn once, used by the map overlay and the panels
function paperTexture(size,alpha){
  const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d');if(!g||!g.fillRect)return '';
  let s=11;const r=()=>(s=(s*16807)%2147483647)/2147483647;
  for(let i=0;i<size*size*.18;i++){const v=60+r()*60|0;g.fillStyle='rgba('+(v+40)+','+(v+20)+','+v+','+(r()*alpha)+')';g.fillRect(r()*size,r()*size,1+r()*1.4,1+r()*1.4)}
  g.lineWidth=.6;for(let i=0;i<size/6;i++){g.strokeStyle='rgba(110,85,55,'+(r()*alpha*.7)+')';g.beginPath();const x=r()*size,y=r()*size;g.moveTo(x,y);g.quadraticCurveTo(x+r()*14-7,y+r()*14-7,x+r()*24-12,y+r()*24-12);g.stroke()}
  for(let i=0;i<6;i++){const x=r()*size,y=r()*size,rad=10+r()*40;const gr=g.createRadialGradient(x,y,0,x,y,rad);gr.addColorStop(0,'rgba(150,110,60,'+alpha*.18+')');gr.addColorStop(1,'rgba(150,110,60,0)');g.fillStyle=gr;g.fillRect(x-rad,y-rad,rad*2,rad*2)}
  return c.toDataURL();
}
const TEX=paperTexture(260,.22),TEXP=paperTexture(260,.08);

// ---------- panels and buttons: a page of an old book
const css=`
@font-face{font-family:'EB Garamond';font-weight:400;src:url(fonts/web/eb-garamond-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'EB Garamond';font-weight:600 700;src:url(fonts/web/eb-garamond-latin-600-normal.woff2) format('woff2')}
@font-face{font-family:'EB Garamond';font-style:italic;font-weight:400;src:url(fonts/web/eb-garamond-latin-400-italic.woff2) format('woff2')}
@font-face{font-family:'IM Fell English';src:url(fonts/web/im-fell-english-latin-400-normal.woff2) format('woff2')}
@font-face{font-family:'IM Fell English';font-style:italic;src:url(fonts/web/im-fell-english-latin-400-italic.woff2) format('woff2')}
:root{--tex:url("${TEXP}");--ink:${L.ink};--mute:${L.ink2};--line:${L.ink2}55;--card:${L.paper};--deep:${L.ink};--acc:${L.red};--ok:#4f6b3a;--bad:${L.red};--gold:#a07a2c}
body{font:17px/1.4 'EB Garamond',Georgia,serif;background:${L.paper}}
#paperfx{position:fixed;inset:0;pointer-events:none;z-index:2;background:url("${TEX}"),radial-gradient(ellipse at 50% 40%,transparent 55%,rgba(90,60,25,.28) 100%);mix-blend-mode:multiply;opacity:${LOOK==='print'?.5:.65}}
h2,h3,.big,.target,.brand{font-family:'IM Fell English',Georgia,serif;font-weight:400;letter-spacing:.01em}
h2{font-size:27px}
#sheet{background:${L.paper} var(--tex);box-shadow:0 -6px 24px rgba(60,40,15,.28),inset 0 0 0 1px ${L.ink2}40;border-radius:6px 6px 0 0}
#sheet::before{content:"";position:absolute;inset:6px 6px 0;border:1px solid ${L.ink2}55;border-bottom:0;border-radius:3px 3px 0 0;pointer-events:none}
#grab::before{background:${L.ink2}66;height:3px}
.brand{background:${L.paper} var(--tex);color:${L.ink};border-radius:4px;box-shadow:0 2px 8px rgba(60,40,15,.3),inset 0 0 0 1.5px ${L.ink},inset 0 0 0 4px ${L.paper},inset 0 0 0 5px ${L.ink}88;font-size:19px;padding:9px 16px}
.brand small{color:${L.ink2};font-family:'EB Garamond',serif;font-style:italic;font-size:13px}
.tool{background:${L.paper} var(--tex);color:${L.ink};border-radius:4px;box-shadow:0 2px 6px rgba(60,40,15,.28),inset 0 0 0 1.5px ${L.ink}aa}
.tool[aria-pressed=true]{background:${L.ink};color:${L.paper}}
.btn{background:${L.ink};color:${L.paper};border-radius:4px;font-weight:600;letter-spacing:.02em}
.btn.alt{background:transparent;color:${L.ink};box-shadow:inset 0 0 0 1.2px ${L.ink}99}
.mode,.choices button,.badge,.seg button{background:transparent;border:1px solid ${L.ink2}77;border-radius:4px}
input[type=search],input[type=text],#sync input,textarea,select{background:${L.ink2}12;border:1px solid ${L.ink2}77;border-radius:4px;color:${L.ink}}input::placeholder{color:${L.ink2}}
.mode b{font-family:'IM Fell English',serif;font-weight:400;font-size:18px}
.kpi,.goal{background:${L.ink}0d;border-radius:4px;box-shadow:inset 0 0 0 1px ${L.ink2}44}
.kpi b{font-family:'IM Fell English',serif;font-weight:400;font-size:30px}
.kind{background:transparent;border:1px solid ${L.ink2}88;border-radius:2px;color:${L.ink2};font-style:italic;font-weight:400}
.ring{background:conic-gradient(${L.ink} calc(var(--p)*1%),${L.ink2}33 0)}.ring i{background:${L.paper}}
.bar{background:${L.ink2}30}.bar i{background:${L.ink}}
.facts li{border-bottom:1px dotted ${L.ink2}66}
.facts li .mute{font-variant:small-caps;letter-spacing:.06em;font-size:15px}
.lesson{border-top:1px solid ${L.ink2}44}
.sign{background:#2f4766;box-shadow:inset 0 0 0 3px #2f4766,inset 0 0 0 5px #efe6d2,0 2px 6px rgba(40,30,10,.3);color:#efe6d2;font-family:'EB Garamond',serif;letter-spacing:.06em;border-radius:5px}
.fb.ok{background:#4f6b3a1f;color:#3d5a2a}.fb.bad{background:${L.red}1c;color:${L.red}}.fb.info{background:${L.ink}10;color:${L.ink}}
.choices button.ok{background:#4f6b3a;border-color:#4f6b3a}.choices button.bad{background:${L.red};border-color:${L.red}}
.small{font-style:italic}
${LOOK==='atlas'?`#compass{position:fixed;right:12px;top:calc(64px + env(safe-area-inset-top));width:64px;height:64px;z-index:3;pointer-events:none;opacity:.85}`:''}
${L.caps?`.brand{text-transform:uppercase;letter-spacing:.12em;font-size:16px}.brand small{text-transform:none;letter-spacing:0}h2{text-transform:uppercase;letter-spacing:.06em;font-size:22px}`:''}
`;
// the sketchbook is clean: flat warm paper, no grain on the map or the panels
const clean=`
:root{--tex:none}
#paperfx{display:none}
#sheet{background:${L.paper};box-shadow:0 -4px 18px rgba(60,40,15,.16)}
.brand,.tool{background:${L.paper}}
`;
const st=document.createElement('style');st.textContent=css+(L.clean?clean:'');
addEventListener('DOMContentLoaded',()=>{document.body.appendChild(st);
  const fx=document.createElement('div');fx.id='paperfx';document.body.appendChild(fx);
  if(LOOK==='atlas'){const k=document.createElement('div');k.innerHTML=compass();document.body.appendChild(k.firstChild)}
});
function compass(){const i=L.ink;return `<svg id="compass" viewBox="-50 -50 100 100"><circle r="44" fill="none" stroke="${i}" stroke-width="1"/><circle r="40" fill="none" stroke="${i}" stroke-width=".5"/>`+
  [0,90,180,270].map(a=>`<path d="M0-40L6 0 0 40-6 0z" fill="${i}" transform="rotate(${a})" opacity="${a%180?.45:.9}"/>`).join('')+
  [45,135,225,315].map(a=>`<path d="M0-26L3 0 0 26-3 0z" fill="${i}" opacity=".35" transform="rotate(${a})"/>`).join('')+
  `<text y="-45" text-anchor="middle" font-family="IM Fell English,serif" font-size="13" fill="${i}">N</text></svg>`}

// ---------- map images: patterns and ink medallion pins
function img(size,draw){const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d');if(!g||!g.fillRect)return null;draw(g,size);return g.getImageData(0,0,size,size)}
function add(map,name,data,opt){if(!data)return;try{if(map.hasImage(name))map.removeImage(name);map.addImage(name,data,opt||{pixelRatio:2})}catch(e){}}
function mix(a,b,t){const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));const x=p(a),y=p(b);return '#'+x.map((v,i)=>Math.round(v+(y[i]-v)*t).toString(16).padStart(2,'0')).join('')}
const PIN=(k,col)=>'<svg xmlns="http://www.w3.org/2000/svg" width="68" height="84" viewBox="0 0 34 42"><path d="M17 40l-4-7h8z" fill="'+L.ink+'"/><circle cx="17" cy="17" r="14" fill="'+col+'" stroke="'+L.ink+'" stroke-width="1.6"/><circle cx="17" cy="17" r="11.5" fill="none" stroke="'+L.paper+'" stroke-width=".8" opacity=".8"/><g transform="translate(8 8) scale(.75)" fill="none" stroke="'+L.paper+'" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'+ICON[k]+'</g></svg>';
function pins(map){return Promise.all(Object.keys(KIND).map(k=>new Promise(res=>{const im=new Image(68,84);im.onload=()=>{try{if(map.hasImage('pin-'+k))map.removeImage('pin-'+k);map.addImage('pin-'+k,im,{pixelRatio:2})}catch(e){}res()};im.onerror=()=>res();
  const col=LOOK==='print'?(k==='church'||k==='history'||k==='culture'?L.red:L.ink):mix(KIND[k][1],L.paper,.35);
  im.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(PIN(k,mix(col,'#3a2c1c',.25)))})))}

// ---------- the restyle
let KIND,ICON;
window.applyLook=async function(map,kind,icon){KIND=kind;ICON=icon;
  const P=(id,k,v)=>{try{if(map.getLayer(id))map.setPaintProperty(id,k,v)}catch(e){console.warn(id,k,e.message)}};
  const Y=(id,k,v)=>{try{if(map.getLayer(id))map.setLayoutProperty(id,k,v)}catch(e){console.warn(id,k,e.message)}};
  await pins(map);
  // paper, land cover, hills
  P('bg','background-color',L.paper);
  P('lc','fill-color',['match',['get','k'],'park',L.park,'garden',L.park,'grass',mix(L.park,L.paper,.35),'wood',L.wood,'scrub',mix(L.wood,L.paper,.3),'farm',mix(L.park,L.paper,.5),'cemetery',mix(L.wood,L.paper,.45),'pitch',mix(L.park,L.paper,.2),'beach',L.beach,'airport',mix(L.paper,L.ink2,.08),'runway',mix(L.paper,L.ink2,.2),mix(L.paper,L.ink2,.05)]);
  P('lc','fill-opacity',LOOK==='journal'?.6:.85);
  P('beach','fill-opacity',.35);
  P('hills','hillshade-shadow-color',L.hill);P('hills','hillshade-highlight-color',mix(L.paper,'#ffffff',.5));P('hills','hillshade-accent-color',L.hill);P('hills','hillshade-exaggeration',LOOK==='atlas'?.7:.5);
  P('mask','fill-color',L.paper);P('mask','fill-opacity',.55);
  // sea
  P('water','fill-color',L.sea);P('ocean','fill-color',L.seaDeep);
  P('depth','fill-color',['interpolate',['linear'],['get','d'],-3000,L.seaDeep,-20,L.sea]);P('depth','fill-opacity',LOOK==='atlas'?0:.9);
  P('shore','line-color',L.ink);P('shore','line-width',['interpolate',['linear'],['zoom'],11,.6,16,1.4]);P('shore','line-blur',0);P('shore','line-opacity',.75);
  P('river','line-color',mix(L.sea,L.ink,.15));
  if(L.waterLines){
    add(map,'waves',img(48,(g,s)=>{g.strokeStyle=L.ink2;g.globalAlpha=.55;g.lineWidth=1;for(let y=6;y<s;y+=12){g.beginPath();for(let x=0;x<=s;x+=2)g.lineTo(x,y+Math.sin(x/s*Math.PI*2)*1.6);g.stroke()}}),{pixelRatio:2});
    map.addLayer({id:'waves',type:'fill',source:'base','source-layer':'water',filter:['==',['get','k'],'sea'],paint:{'fill-pattern':'waves','fill-opacity':.7}},'shore');
    [[4,.5],[9,.32],[15,.2],[23,.12]].forEach(([o,a],i)=>map.addLayer({id:'wl'+i,type:'line',source:'base','source-layer':'water',filter:['==',['get','k'],'coast'],paint:{'line-color':L.ink,'line-width':.8,'line-offset':o,'line-opacity':a}},'shore'));
    add(map,'stipple',img(32,(g,s)=>{g.fillStyle=L.ink2;let q=5;const r=()=>(q=(q*16807)%2147483647)/2147483647;for(let i=0;i<14;i++){g.globalAlpha=.5;g.beginPath();g.arc(r()*s,r()*s,.9,0,7);g.fill()}}),{pixelRatio:2});
    map.addLayer({id:'stip',type:'fill',source:'base','source-layer':'landcover',filter:['match',['get','k'],['park','wood','scrub','grass','cemetery'],true,false],paint:{'fill-pattern':'stipple','fill-opacity':.8}},'hills');
  }
  // streets: paper fill and ink casing, or a single pen line
  if(L.sketch){
    // a clear hierarchy: expressways as a double ink line with an ochre wash, main roads as wide paper bands
    // with an ink edge, small streets as narrow bands with a pencil edge, tunnels as dashed ghosts
    P('rdcase','line-color',['match',['get','c'],'hw',L.ink,'hwl',L.ink2,'major',L.ink,mix(L.ink2,L.paper,.25)]);
    P('rdcase','line-opacity',['case',['has','tn'],.25,['match',['get','c'],'minor',.7,.95]]);
    P('rdcase','line-width',['interpolate',['linear'],['zoom'],12,['match',['get','c'],'hw',1,'major',.8,.4],17,['match',['get','c'],'hw',1.8,'major',1.5,.9]]);
    P('rd','line-color',['match',['get','c'],'hw','#ead7a8','hwl','#efe2c2','major','#fffaf0','ped','#f1e8d6','track',mix(L.paper,L.ink2,.12),'runway',mix(L.paper,L.ink2,.25),'taxiway',mix(L.paper,L.ink2,.15),L.road]);
    P('rd','line-opacity',['case',['has','tn'],.3,1]);
    P('rd','line-width',['interpolate',['exponential',1.6],['zoom'],10,['match',['get','c'],'hw',1.6,'major',1,'runway',2,.25],17,['match',['get','c'],'hw',16,'major',15,'minor',8,'runway',40,'ped',6,5]]);
  }else{
    P('rdcase','line-color',L.roadCase);P('rdcase','line-opacity',['case',['has','tn'],.2,.9]);
    P('rd','line-color',['match',['get','c'],'hw',LOOK==='print'?L.red:mix(L.road,'#d9b878',.35),'ped',mix(L.road,L.paper,.5),'track',mix(L.paper,L.ink2,.12),'runway',mix(L.paper,L.ink2,.25),'taxiway',mix(L.paper,L.ink2,.15),L.road]);
  }
  P('paths','line-color',L.ink2);
  P('rail','line-color',L.ink);P('railx','line-color',L.paper);
  // trams: a thin dashed rubric line, so they don't read as the biggest roads
  P('tram','line-color',L.red);P('tram','line-opacity',['case',['==',['get','tn'],1],.25,.8]);P('tram','line-width',['interpolate',['linear'],['zoom'],11,.8,16,2.4]);P('tram','line-dasharray',[3,1.6]);
  // quartiers: dotted ink borders, no colour fill
  P('qfill','fill-opacity',0);P('qcase','line-opacity',0);
  P('qline','line-color',L.ink2);P('qline','line-width',['interpolate',['linear'],['zoom'],11,.8,16,1.6]);P('qline','line-dasharray',[.6,2.2]);P('qline','line-opacity',.8);
  P('qprog','fill-color','#4f6b3a');P('rprog','line-color','#4f6b3a');
  // highlights in rubric red and ink blue instead of neon
  ['hl','hlql','fbline'].forEach(id=>P(id,'line-color',L.red));P('hlglow','line-color',L.red);P('hlglow','line-opacity',.25);P('hlqf','fill-color',L.red);P('hlqf','fill-opacity',.14);
  P('path','line-color',L.blue);P('contline','line-color',L.blue);P('endpt','circle-stroke-color',L.red);P('endpt','circle-color',L.paper);
  P('lmring','circle-color',L.red+'22');P('lmring','circle-stroke-color',L.red);
  P('stn','circle-color',L.paper);P('stn','circle-stroke-color',L.ink);
  
  // cut-paper diorama: from afar each quartier is a sheet of tinted card, thicker the higher it sits;
  // the sheets fold flat as you zoom in and the buildings rise instead
  // only the quartiers in the book are cut out and tinted; the rest of the city stays plain paper
  const BQ=window.BOOKQ,inb=BQ?['in',['get','id'],['literal',BQ]]:true;
  if(L.diorama&&map.getSource('q')&&!map.getLayer('dio')){
    const th=['+',18,['*',.35,['coalesce',['get','el'],0]]];
    map.addLayer({id:'dio',type:'fill-extrusion',source:'q',maxzoom:13.3,filter:inb,paint:{'fill-extrusion-color':['coalesce',['get','w'],L.paper],'fill-extrusion-opacity':['interpolate',['linear'],['zoom'],12.5,.9,13.2,0],'fill-extrusion-vertical-gradient':true,
      'fill-extrusion-height':['interpolate',['linear'],['zoom'],10,['*',4,th],12.4,['*',2,th],13.2,['*',.5,th]],'fill-extrusion-base':0},layout:{visibility:'none'}},'bld');
  }
  window.__dio=on=>Y('dio','visibility',on?'visible':'none');
  // buildings: paper cards that pop up
  const EX=L.bldEx;
  // quartier wash from afar; at street level (blended by zoom: a 'step' here stops MapLibre drawing the layer) each building's own Niçois colour (landmark buildings keep their dark tone)
  P('bld','fill-extrusion-color',L.sketch?['interpolate',['linear'],['zoom'],15.6,['coalesce',['get','qc'],['get','c']],16.4,['case',['==',['get','lm'],1],['coalesce',['get','qc'],['get','c']],['get','c']]]:(L.bld||['get','c']));
  // roofs: only where the build sampled a real roof colour from the IGN aerial photo ('ro')
  if(L.sketch){if(map.setFilter)map.setFilter('roof',['==',['get','ro'],1])}
  P('bld','fill-extrusion-base',['*',EX,['get','mh']]);
  P('roof','fill-extrusion-color',L.roof||['get','rc']);
  P('roof','fill-extrusion-base',['max',['*',EX,['get','mh']],['-',['*',EX,['get','h']],.8]]);
  if(L.hatch){
    add(map,'hatch',img(16,(g,s)=>{g.fillStyle=L.bld;g.fillRect(0,0,s,s);g.strokeStyle=L.ink2;g.lineWidth=1;g.globalAlpha=.7;for(let x=-s;x<s*2;x+=4){g.beginPath();g.moveTo(x,0);g.lineTo(x+s,s);g.stroke()}}),{pixelRatio:2});
    P('bld','fill-extrusion-pattern','hatch');
  }
  if(L.footprints){
    map.addLayer({id:'bldcut',type:'line',source:'base','source-layer':'buildings',minzoom:15,paint:{'line-color':L.ink2,'line-width':.7,'line-opacity':.55}},'bld');
  }
  let k=1;
  // buildings rise as you zoom in (13 to 13.6) and can be scaled: 1 normal, lower in quizzes so streets show
  const Z=e=>['interpolate',['linear'],['zoom'],13,0,13.6,e],hk=v=>['*',EX*v,['get','h']];
  const setK=v=>{k=v;P('bld','fill-extrusion-height',Z(hk(v)));P('roof','fill-extrusion-height',Z(['+',hk(v),.05]));P('roof','fill-extrusion-base',Z(['max',['*',EX,['get','mh']],['-',hk(v),.8]]))};
  window.__pop=setK;
  let popRun=0;
  window.__popTo=to=>{if(Math.abs(to-k)<.01)return;const from=k,t0=performance.now(),run=++popRun;const f=now=>{if(run!==popRun)return;const t=Math.min(1,(now-t0)/600),e=1-Math.pow(1-t,3);setK(from+(to-from)*e);if(t<1)requestAnimationFrame(f)};requestAnimationFrame(f)};
  window.__look=L.name;
  // pop-up: buildings unfold with a little overshoot when you arrive close enough to see them
  if(LOOK==='popup'){
    const ease=t=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(t-1,3)+c1*Math.pow(t-1,2)};
    let low=true;
    const pop=()=>{const t0=performance.now();const f=now=>{const t=Math.min(1,(now-t0)/900);setK(ease(t));if(t<1)requestAnimationFrame(f)};setK(0);requestAnimationFrame(f)};
    map.on('moveend',()=>{const z=map.getZoom();if(z>=15&&low)pop();low=z<14.5});
  }
  setK(1);
  P('bld','fill-extrusion-opacity',L.bldOp);P('bld','fill-extrusion-vertical-gradient',true);
  if(map.setLight)map.setLight({anchor:'viewport',position:[1.4,200,38],intensity:L.light,color:'#fff4e2'});
  try{map.setSky({'sky-color':mix(L.paper,'#c9d6d6',.25),'horizon-color':L.paper,'fog-color':L.paper,'sky-horizon-blend':.7,'horizon-fog-blend':.7,'fog-ground-blend':.3,'atmosphere-blend':['interpolate',['linear'],['zoom'],10,.8,14,.5,17,.2]})}catch(e){}
  // labels: book type, dark ink, paper halo
  const halo=mix(L.paper,'#ffffff',.25);
  [['rlab',L.font,L.ink],['hllab',L.font,L.red],['contlab',L.fontI,L.blue],['endlab',L.font,L.red],['stnlab',L.fontI,L.ink2],['rivlab',L.fontI,mix(L.sea,L.ink,.6)],['lm1',L.font,L.ink],['lm2',L.font,L.ink],['lm3',L.font,L.ink],['lm9',L.font,L.ink],['lmhot',L.font,L.red]].forEach(([id,f,c])=>{Y(id,'text-font',[f]);P(id,'text-color',c);P(id,'text-halo-color',halo);P(id,'text-halo-width',1.6)});
  Y('qlab','text-font',[L.fontI]);P('qlab','text-color',BQ?['case',inb,L.ink2,L.ink2+'80']:L.ink2);P('qlab','text-halo-color',halo);
  Y('qlab','text-letter-spacing',.18);Y('qlab','text-transform','uppercase');Y('qlab','text-size',['interpolate',['linear'],['zoom'],11,10,15,15]);
  if(L.caps){['rlab','lm1','lm2','lm3','lm9'].forEach(id=>{Y(id,'text-transform','uppercase');Y(id,'text-letter-spacing',.08)})}
  ['rlab','hllab'].forEach(id=>Y(id,'text-size',['interpolate',['linear'],['zoom'],13,13,17,17]));
};
})();
