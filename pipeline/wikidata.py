"""Fetch Wikidata facts for every wikidata / name:etymology:wikidata tag in sources/nice.geojsonseq.
Caches to sources/wd.json: label (en, fr), description (en), sitelinks count, birth/death years, named after (P138)."""
import json,os,time,urllib.request,urllib.parse
SRC='sources';P=SRC+'/wd.json'
WD=json.load(open(P)) if os.path.exists(P) else {}
want=set()
for line in open(SRC+'/nice.geojsonseq'):
  line=line.strip().lstrip('\x1e')
  if not line:continue
  t=json.loads(line)['properties']
  for k in('wikidata','name:etymology:wikidata'):
    for v in (t.get(k) or '').split(';'):
      v=v.strip()
      if v.startswith('Q') and v[1:].isdigit():want.add(v)
def year(claims,p):
  try:
    t=claims[p][0]['mainsnak']['datavalue']['value']['time'];y=int(t[:5]) if t[0] in'+-' else int(t[:4])
    return y
  except Exception:return None
def fetch(ids):
  ids=[i for i in ids if i not in WD]
  for k in range(0,len(ids),50):
    chunk=ids[k:k+50]
    u='https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode({'action':'wbgetentities','ids':'|'.join(chunk),'props':'labels|descriptions|sitelinks|claims','languages':'en|fr','format':'json'})
    for a in range(5):
      try:
        d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'learn-nice-build/1.0 (study map)'}),timeout=60));break
      except Exception as e:print('retry',e);time.sleep(10*(a+1))
    else:continue
    for q,e in d.get('entities',{}).items():
      if 'missing' in e:WD[q]={};continue
      c=e.get('claims',{})
      WD[q]={'label':{l:v['value'] for l,v in e.get('labels',{}).items()},'desc':{l:v['value'] for l,v in e.get('descriptions',{}).items()},
        'sitelinks':len(e.get('sitelinks',{})),'born':year(c,'P569'),'died':year(c,'P570'),
        'named_after':[s['mainsnak']['datavalue']['value']['id'] for s in c.get('P138',[]) if s['mainsnak'].get('datavalue')]}
    json.dump(WD,open(P,'w'),ensure_ascii=False);time.sleep(1)
fetch(sorted(want))
second=sorted({x for q in want for x in (WD.get(q) or {}).get('named_after',[])})
fetch(second)
print('entities',len(WD))
