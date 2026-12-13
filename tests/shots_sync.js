// Progress screen with sync switched on against a fake Supabase: signed out, code sent, signed in.
const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});const errs=[];p.on('pageerror',e=>errs.push(e.message));
 await p.route('**/sync-config.js',r=>r.fulfill({contentType:'text/javascript',body:"window.NBH_SUPABASE={url:'https://p.supabase.co',key:'pk'}"}));
 const tok='h.'+Buffer.from('{"sub":"u1"}').toString('base64url')+'.s';
 await p.route('https://p.supabase.co/**',r=>{const u=r.request().url();const j=u.includes('/verify')?{access_token:tok,refresh_token:'r',expires_in:3600,user:{id:'u1',email:'me@example.com'}}:u.includes('/rest/')&&r.request().method()==='GET'?[]:{};
   r.fulfill({status:200,contentType:'application/json',headers:{'access-control-allow-origin':'*','access-control-allow-headers':'*'},body:JSON.stringify(j)})});
 await p.goto('http://localhost:8765/');await p.waitForTimeout(6000);
 await p.evaluate(()=>document.querySelectorAll('details.grp').forEach(d=>d.open=true));await p.click('[data-free="progress"]');await p.waitForTimeout(1500);
 await p.evaluate(()=>document.querySelector('#sync').scrollIntoView());await p.screenshot({path:'/tmp/claude-0/s/053639045171/scratchpad/sync1.png'});
 await p.fill('#syem','me@example.com');await p.click('#sysend');await p.waitForTimeout(500);
 await p.evaluate(()=>document.querySelector('#sync').scrollIntoView());await p.screenshot({path:'/tmp/claude-0/s/053639045171/scratchpad/sync2.png'});
 await p.fill('#sycode','123456');await p.click('#syok');await p.waitForTimeout(1500);
 await p.evaluate(()=>document.querySelector('#sync').scrollIntoView());await p.screenshot({path:'/tmp/claude-0/s/053639045171/scratchpad/sync3.png'});
 console.log('errors',errs,await p.textContent('#sync'));await b.close()})();
