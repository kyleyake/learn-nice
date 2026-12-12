"""Find who streets are named after when Wikidata has no street item: match the person part of the name
("Avenue Jean Médecin" -> "Jean Médecin") to a human on Wikidata with that exact French or English label.
Only names of 2+ words, humans with 3+ sitelinks; the best-known match wins. Writes sources/wd_people.json."""
import json,re,time,urllib.request,urllib.parse,os
TYPES=r"^(Rue|Avenue|Boulevard|Place|Quai|Promenade|Route|Voie|Chemin|Impasse|Allée|Montée|Esplanade|Cours|Corniche|Traverse|Passage|Descente|Square|Ruelle|Petite Avenue|Vieux Chemin|Ancien Chemin|Jardin|Parc|Pont|Rond-Point|Escalier|Escaliers|Sentier|Montée|Mail|Parvis|Tunnel|Voie Rapide)\s+"
TITLES=r"^(du |de la |de l'|des |de |d')?(Docteur|Général|Maréchal|Président|Commandant|Colonel|Capitaine|Lieutenant|Amiral|Professeur|Abbé|Chanoine|Comte|Baron|Monseigneur|Pasteur|Père|Frère|Sergent|Aviateur|Poète|Peintre|Ingénieur|Commissaire|Préfet|Maire|Sénateur|Député|Docteur)?\s*"
m=json.load(open('app/data/meta.json'))
names={}
for k,v in m['items'].items():
  if v['t']!='s' or v.get('h'):continue
  n=re.sub(TYPES,'',v['n'])
  if n==v['n']:continue
  n=re.sub(TITLES,'',n).strip()
  if re.match(r"^(de|du|des|la|le|les|l'|d')\b",n,re.I) or len(n.split())<2 or n.startswith('Saint'):continue
  names[v['n']]=n
print('candidates',len(names))
out=json.load(open('sources/wd_people.json')) if os.path.exists('sources/wd_people.json') else {}
todo=sorted({n for n in names.values() if n not in out})
def q(sp):
  for a in range(6):
    try:
      r=urllib.request.Request('https://query.wikidata.org/sparql?'+urllib.parse.urlencode({'query':sp,'format':'json'}),headers={'User-Agent':'learn-nice-build/1.0 (educational map)'})
      return json.load(urllib.request.urlopen(r,timeout=180))['results']['bindings']
    except Exception as e:print('retry',e);time.sleep(65)
  return None
for i in range(0,len(todo),250):
  ch=todo[i:i+250]
  vals=' '.join('"%s"@fr "%s"@en'%(x.replace('"',''),x.replace('"','')) for x in ch)
  res=q('''SELECT ?l ?p ?en ?desc ?born ?died ?links WHERE { VALUES ?l {%s} ?p rdfs:label ?l; wdt:P31 wd:Q5; wikibase:sitelinks ?links. FILTER(?links>=3)
   OPTIONAL{?p rdfs:label ?en FILTER(lang(?en)="en")} OPTIONAL{?p schema:description ?desc FILTER(lang(?desc)="en")}
   OPTIONAL{?p wdt:P569 ?born} OPTIONAL{?p wdt:P570 ?died} }'''%vals)
  if res is None:continue
  for x in ch:out.setdefault(x,None)
  for b in res:
    l=b['l']['value'];links=int(b['links']['value'])
    y=lambda k:(lambda mm:int(mm.group(1)) if mm else None)(re.match(r'^\+?(-?\d{1,4})-',b.get(k,{}).get('value','')))
    cur=out.get(l)
    if cur is None or links>cur['links']:out[l]={'wd':b['p']['value'].rsplit('/',1)[1],'en':b.get('en',{}).get('value',l),'desc':b.get('desc',{}).get('value',''),'born':y('born'),'died':y('died'),'links':links}
  json.dump(out,open('sources/wd_people.json','w'),ensure_ascii=False,indent=0);print('done',i+len(ch),'of',len(todo));time.sleep(62)
json.dump({'streets':names},open('sources/wd_people_map.json','w'),ensure_ascii=False)
print('matched',sum(1 for v in out.values() if v))
