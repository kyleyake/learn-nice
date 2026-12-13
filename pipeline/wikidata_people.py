"""Find who streets are named after when Wikidata has no street item: take the person part of the name
("Avenue Jean Médecin" -> "Jean Médecin"), search Wikidata labels (wbsearchentities, exact label match),
keep humans (P31=Q5) with 3+ sitelinks; the best-known wins. Writes sources/wd_people.json and
sources/wd_people_map.json (street name -> person part). Resumable."""
import json,re,time,urllib.request,urllib.error,urllib.parse,os
TYPES=r"^(Rue|Avenue|Boulevard|Place|Quai|Promenade|Route|Voie|Chemin|Impasse|Allée|Montée|Esplanade|Cours|Corniche|Traverse|Passage|Descente|Square|Ruelle|Petite Avenue|Vieux Chemin|Ancien Chemin|Jardin|Parc|Pont|Rond-Point|Escalier|Escaliers|Sentier|Mail|Parvis|Tunnel|Voie Rapide)\s+"
TITLES=r"^(du |de la |de l'|des |de |d')?(Docteur|Général|Maréchal|Président|Commandant|Colonel|Capitaine|Lieutenant|Amiral|Professeur|Abbé|Chanoine|Comte|Baron|Monseigneur|Pasteur|Père|Frère|Sergent|Aviateur|Poète|Peintre|Ingénieur|Commissaire|Préfet|Maire|Sénateur|Député)?\s*"
UA={'User-Agent':'learn-nice-build/1.0 (educational map)'}
m=json.load(open('app/data/meta.json'))
names={}
for k,v in m['items'].items():
  if v['t']!='s' or v.get('h'):continue
  n=re.sub(TYPES,'',v['n'])
  if n==v['n']:continue
  n=re.sub(TITLES,'',n).strip()
  if re.match(r"^(de|du|des|la|le|les|l'|d')\b",n,re.I) or len(n.split())<2 or n.startswith('Saint'):continue
  names[v['n']]=n
json.dump({'streets':names},open('sources/wd_people_map.json','w'),ensure_ascii=False)
print('candidates',len(names))
P='sources/wd_people.json'
out=json.load(open(P)) if os.path.exists(P) else {}
def api(**kw):
  kw['format']='json'
  for a in range(5):
    try:return json.load(urllib.request.urlopen(urllib.request.Request('https://www.wikidata.org/w/api.php?'+urllib.parse.urlencode(kw),headers=UA),timeout=60))
    except urllib.error.HTTPError as e:
      w=int(e.headers.get('Retry-After') or 30);print('retry',e.code,'wait',w);time.sleep(min(w,120))
    except Exception as e:print('retry',e);time.sleep(5*(a+1))
  return None
def yr(c,p):
  try:t=c[p][0]['mainsnak']['datavalue']['value']['time'];mm=re.match(r'^[+-]?(\d{1,4})-',t);return int(mm.group(1)) if mm else None
  except Exception:return None
todo=sorted({n for n in names.values() if n not in out})
CP='sources/wd_people_cands.json'
cands=json.load(open(CP)) if os.path.exists(CP) else {}
for i,x in enumerate(todo):
  if x in cands:continue
  r=api(action='wbsearchentities',search=x,language='fr',uselang='en',limit=7,type='item')
  ids=[s['id'] for s in (r or {}).get('search',[]) if s.get('match',{}).get('type') in('label','alias') and s['match']['text'].lower()==x.lower()]
  if r is None:continue
  cands[x]=ids;time.sleep(1.0)
  if i%50==0:print('search',i,len(todo));json.dump(cands,open(CP,'w'))
json.dump(cands,open(CP,'w'))
allids=sorted({q for v in cands.values() for q in v});info={}
for i in range(0,len(allids),50):
  r=api(action='wbgetentities',ids='|'.join(allids[i:i+50]),props='claims|sitelinks|labels|descriptions',languages='en|fr')
  for q,e in (r or {}).get('entities',{}).items():
    c=e.get('claims',{})
    if not any(s['mainsnak'].get('datavalue',{}).get('value',{}).get('id')=='Q5' for s in c.get('P31',[])):continue
    sl=len(e.get('sitelinks',{}))
    if sl<3:continue
    L=e.get('labels',{});D=e.get('descriptions',{})
    info[q]={'wd':q,'en':(L.get('en') or L.get('fr') or {}).get('value',''),'desc':(D.get('en') or {}).get('value',''),'born':yr(c,'P569'),'died':yr(c,'P570'),'links':sl}
  time.sleep(0.3)
for x,ids in cands.items():
  best=max((info[q] for q in ids if q in info),key=lambda d:d['links'],default=None)
  out[x]=best
json.dump(out,open(P,'w'),ensure_ascii=False,indent=0)
print('matched',sum(1 for v in out.values() if v),'of',len(out))
