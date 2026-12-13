"""Fetch French Wikipedia intro extracts for quartiers, landmarks and core-lesson streets (source material for
pipeline/stories.tsv, which is written by hand in English). Landmarks use their Wikidata frwiki sitelink;
streets and quartiers use a title search with 'Nice'. Writes sources/wiki.json {item id: {title, extract}}. Resumable."""
import json,time,urllib.request,urllib.parse,urllib.error,os,re,unicodedata
UA={'User-Agent':'LearnNiceBuild/1.0 (https://github.com/kyleyake/learn-nice; educational map)'}
def get(host,**kw):
  kw['format']='json'
  for a in range(8):
    try:return json.load(urllib.request.urlopen(urllib.request.Request(f'https://{host}/w/api.php?'+urllib.parse.urlencode(kw),headers=UA),timeout=60))
    except urllib.error.HTTPError as e:w=int(e.headers.get('Retry-After') or 10);print('wait',w);time.sleep(w+1)
    except Exception as e:print('err',e);time.sleep(5)
  return None
def fold(s):return re.sub(r'[^a-z0-9 ]','',unicodedata.normalize('NFKD',s.lower().replace('-',' ')).encode('ascii','ignore').decode())
m=json.load(open('app/data/meta.json'));it=m['items']
core={i for L in m['lessons'] if not L.get('auto') and not L.get('lm') for i in L['items']}
want=[k for k,v in it.items() if v['t'] in('q','l')]+[str(i) for i in core if it[str(i)]['t']=='s']
P='sources/wiki.json';out=json.load(open(P)) if os.path.exists(P) else {}
titles={}
# landmarks: frwiki sitelinks from Wikidata, 50 at a time
lms=[k for k in want if it[k]['t']=='l' and it[k].get('wd') and k not in out]
for i in range(0,len(lms),50):
  r=get('www.wikidata.org',action='wbgetentities',ids='|'.join(it[k]['wd'] for k in lms[i:i+50]),props='sitelinks',sitefilter='frwiki')
  for k in lms[i:i+50]:
    t=((r or {}).get('entities',{}).get(it[k]['wd'],{}).get('sitelinks',{}).get('frwiki') or {}).get('title')
    if t:titles[k]=t
for k in want:
  if k in out or k in titles or it[k]['t']=='l':continue
  n=it[k]['n'];q=n+' Nice'
  r=get('fr.wikipedia.org',action='query',list='search',srsearch=q,srlimit=5,srprop='')
  hits=[h['title'] for h in (r or {}).get('query',{}).get('search',[])]
  fn=fold(n)
  ok=[h for h in hits if fold(re.sub(r'\s*\(.*\)','',h))==fn or fold(h)==fn+' nice' or fold(h) in(fn+' nice',fn+' quartier de nice')]
  if ok:titles[k]=ok[0]
  else:out[k]=None
  time.sleep(0.5)
print('titles',len(titles))
ks=list(titles)
for i in range(0,len(ks),20):
  ch=ks[i:i+20]
  r=get('fr.wikipedia.org',action='query',prop='extracts',exintro=1,explaintext=1,exlimit=20,redirects=1,titles='|'.join(titles[k] for k in ch))
  q=(r or {}).get('query',{});red={x['from']:x['to'] for x in q.get('redirects',[])+q.get('normalized',[])}
  byt={p['title']:p.get('extract','') for p in q.get('pages',{}).values()}
  for k in ch:
    t=titles[k];t=red.get(t,t);t=red.get(t,t)
    out[k]={'title':t,'extract':byt.get(t,'')[:1500]}
  json.dump(out,open(P,'w'),ensure_ascii=False,indent=0);time.sleep(1)
json.dump(out,open(P,'w'),ensure_ascii=False,indent=0)
print('with text',sum(1 for v in out.values() if v and v['extract']),'of',len(want))
