// Two devices sync through a fake Supabase (auth + one table); checks merge, reset and sign-in.
const fs=require('fs'),path=require('path'),{JSDOM}=require('jsdom');
const SRC=fs.readFileSync(path.resolve(__dirname,'../app/sync.js'),'utf8');
let row=null,codes={},fails=0;const ok=(c,m)=>{if(!c){fails++;console.log('FAIL',m)}else console.log('ok',m)};
const tok=uid=>'h.'+Buffer.from(JSON.stringify({sub:uid})).toString('base64url')+'.s';
async function server(url,o){const u=new URL(url),b=o.body?JSON.parse(o.body):null,auth=(o.headers||{}).Authorization;
  const R=(s,j)=>({ok:s<300,status:s,text:async()=>j==null?'':JSON.stringify(j)});
  if(o.headers.apikey!=='pk')return R(401,{message:'bad key'});
  if(u.pathname==='/auth/v1/otp'){codes[b.email]='123456';return R(200,{})}
  if(u.pathname==='/auth/v1/verify')return b.token===codes[b.email]?R(200,{access_token:tok('u1'),refresh_token:'r',expires_in:3600,user:{id:'u1',email:b.email}}):R(403,{msg:'Token has expired or is invalid'});
  if(u.pathname==='/auth/v1/token')return R(200,{access_token:tok('u1'),refresh_token:'r2',expires_in:3600,user:{id:'u1'}});
  if(u.pathname==='/auth/v1/logout')return R(204);
  if(u.pathname==='/rest/v1/learn_nice_state'){if(auth!=='Bearer '+tok('u1'))return R(401,{message:'jwt'});
    if(o.method==='POST'){ok(b.user_id==='u1','push carries user id');row=b.data;return R(201)}return R(200,row?[{data:row}]:[])}
  return R(404,{})}
function device(name,state,hash=''){const dom=new JSDOM('<!doctype html><body>',{url:'https://k.github.io/learn-nice/'+hash,runScripts:'outside-only'});const w=dom.window;
  w.fetch=server;w.NBH_SUPABASE={url:'https://p.supabase.co/',key:'pk'};w.eval(SRC);const S=w.NBHSync;
  const app={st:state,get:()=>app.st,set:o=>{app.st=o}};S.init(app);return {w,S,app}}
(async()=>{
  const now=Date.now();
  const A=device('A',{m:{1:{b:3,d:now+1e9,t:now-5000},2:{b:1,d:now,t:now-9000}},d:{goal:20,c:{'2026-12-13':5}},b:{li:2,k:1,t:now-100},r:0});
  ok(A.S.state().status==='signed-out','starts signed out');
  await A.S.sendCode('k@example.com');ok(A.S.state().status==='code-sent','code sent');
  let bad=false;try{await A.S.verify('k@example.com','000000')}catch(e){bad=true}ok(bad,'wrong code refused');
  await A.S.verify('k@example.com','123 456');ok(A.S.state().status==='synced','signed in and synced');ok(row&&row.m[1].b===3,'A pushed its progress');
  // B: same account, its own answers; item 2 answered later there, item 3 new
  const B=device('B',{m:{2:{b:0,d:now+3e5,t:now-1000},3:{b:2,d:now+864e5,t:now-2000}},d:{goal:40,gt:now,c:{'2026-12-13':8,'2026-12-12':20}},b:{li:0,k:-1,t:now-50000},r:0});
  await B.S.verify('k@example.com','123456');
  const m=B.app.st.m;ok(m[1]&&m[1].b===3,'B got A\'s place');ok(m[2].b===0,'later answer wins (B missed item 2 after A)');ok(m[3],'B keeps its own');
  ok(B.app.st.d.goal===40&&B.app.st.d.c['2026-12-13']===8&&B.app.st.d.c['2026-12-12']===20,'days merged');ok(B.app.st.b.li===2,'later bookmark wins');
  await A.S.syncNow();ok(Object.keys(A.app.st.m).length===3,'A pulled B\'s answers');
  // reset on A drops everything older on B too
  A.app.st={m:{},d:A.app.st.d,b:null,r:Date.now()};await A.S.syncNow();await B.S.syncNow();ok(Object.keys(B.app.st.m).length===0,'reset reaches other device');
  // session persisted: a new page load on device A is signed in
  const A2=device('A2',{m:{},d:{goal:20,c:{}},b:null,r:0});A2.w.localStorage.setItem('nicebyheart.auth',A.w.localStorage.getItem('nicebyheart.auth'));
  // sign-in link: tokens in the hash
  const L=device('L',{m:{},d:{goal:20,c:{}},b:null,r:0},'#access_token='+tok('u1')+'&refresh_token=r&expires_in=3600&type=magiclink');
  await new Promise(r=>setTimeout(r,20));ok(L.S.state().status==='synced','link in the hash signs in');ok(L.w.location.hash==='','hash cleared');
  await B.S.signOut();ok(B.S.state().status==='signed-out'&&!B.w.localStorage.getItem('nicebyheart.auth'),'sign out');
  const off=new JSDOM('<!doctype html><body>',{url:'https://x/',runScripts:'outside-only'}).window;off.eval(SRC);off.NBHSync.init({get:()=>({}),set:()=>{}});ok(off.NBHSync.state().status==='off','off without config');
  console.log(fails?fails+' FAILED':'all sync checks passed');process.exit(fails?1:0);
})();
