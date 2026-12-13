// Home-screen icon (Kyle's choice C): the Baie des Anges with the Promenade inked in red. node make_icon.js
const {chromium}=require('playwright'),path=require('path');
const svg='<svg viewBox="0 0 100 100" width="100%" height="100%"><rect width="100" height="100" fill="#f3ead8"/><path d="M0,58 C20,52 35,62 52,66 C66,69 74,60 84,54 C90,51 95,52 100,50 V100 H0 Z" fill="#7fa9c2"/><path d="M0,58 C20,52 35,62 52,66 C66,69 74,60 84,54 C90,51 95,52 100,50" fill="none" stroke="#b33a12" stroke-width="3.5"/><circle cx="84" cy="54" r="5" fill="#b33a12"/><text x="50" y="36" text-anchor="middle" font-family="F" font-size="24" fill="#3b2f25">Nice</text></svg>';
(async()=>{const b=await chromium.launch();
for(const [n,sz] of [['icon-180.png',180],['icon-512.png',512]]){const p=await b.newPage({viewport:{width:sz,height:sz}});const f=path.resolve('../app/_icon.html');
  require('fs').writeFileSync(f,'<style>@font-face{font-family:F;src:url(fonts/web/im-fell-english-latin-400-normal.woff2)}body{margin:0}</style>'+svg);
  await p.goto('file://'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);require('fs').unlinkSync(f);
  await p.screenshot({path:'../app/'+n});await p.close()}
await b.close()})();
