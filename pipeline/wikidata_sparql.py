"""Landmarks and street namesakes for Nice from the Wikidata Query Service (CC0).
Writes sources/wd_places.json (things located in Nice with coordinates, types and sitelink counts)
and sources/wd_streets.json (Nice streets with 'named after' P138, namesake label, description, dates)."""
import json,urllib.request,urllib.parse,time,os,re
EP='https://query.wikidata.org/sparql'
def q(sparql):
  for a in range(4):
    try:
      r=urllib.request.Request(EP+'?'+urllib.parse.urlencode({'query':sparql,'format':'json'}),headers={'User-Agent':'learn-nice-build/1.0 (educational map)','Accept':'application/sparql-results+json'})
      return json.load(urllib.request.urlopen(r,timeout=120))['results']['bindings']
    except Exception as e:print('retry',e);time.sleep(15*(a+1))
  raise SystemExit('wikidata failed')
v=lambda b,k:b[k]['value'] if k in b else None
# everything located (transitively) in Nice, with coordinates
P=[] if os.path.exists('sources/wd_places.json') else q('''SELECT ?it ?itLabel ?frLabel ?desc ?coord ?links (GROUP_CONCAT(DISTINCT ?type;separator=" ") AS ?types) (GROUP_CONCAT(DISTINCT ?typeLabel;separator="|") AS ?tl) WHERE {
  ?it wdt:P131+ wd:Q33959; wdt:P625 ?coord; wikibase:sitelinks ?links. ?it wdt:P31 ?type.
  OPTIONAL{?type rdfs:label ?typeLabel FILTER(lang(?typeLabel)="en")}
  OPTIONAL{?it rdfs:label ?itLabel FILTER(lang(?itLabel)="en")} OPTIONAL{?it rdfs:label ?frLabel FILTER(lang(?frLabel)="fr")}
  OPTIONAL{?it schema:description ?desc FILTER(lang(?desc)="en")}
} GROUP BY ?it ?itLabel ?frLabel ?desc ?coord ?links''')
places=json.load(open('sources/wd_places.json')) if not P else []
for b in P:
  c=v(b,'coord');lon,lat=map(float,c[c.index('(')+1:-1].split())
  places.append({'wd':v(b,'it').rsplit('/',1)[1],'en':v(b,'itLabel'),'fr':v(b,'frLabel'),'desc':v(b,'desc'),'p':[round(lon,5),round(lat,5)],'links':int(v(b,'links')),
    'types':[t.rsplit('/',1)[1] for t in (v(b,'types') or '').split()],'tl':(v(b,'tl') or '').split('|')})
if P:json.dump(places,open('sources/wd_places.json','w'),ensure_ascii=False,indent=0)
print('places',len(places))
S=q('''SELECT ?st ?stLabel ?ns ?nsLabel ?nsDesc ?born ?died WHERE {
  ?st wdt:P131 wd:Q33959; wdt:P138 ?ns. ?st wdt:P31/wdt:P279* wd:Q83620.
  OPTIONAL{?st rdfs:label ?stLabel FILTER(lang(?stLabel)="fr")}
  OPTIONAL{?ns rdfs:label ?nsLabel FILTER(lang(?nsLabel)="en")}
  OPTIONAL{?ns schema:description ?nsDesc FILTER(lang(?nsDesc)="en")}
  OPTIONAL{?ns wdt:P569 ?born} OPTIONAL{?ns wdt:P570 ?died}
}''')
streets={}
for b in S:
  n=v(b,'stLabel')
  if not n:continue
  y=lambda k:(lambda m:int(m.group(1)) if m else None)(re.match(r'^\+?(-?\d{1,4})-',v(b,k) or ''))
  e=streets.setdefault(n,{'wd':v(b,'st').rsplit('/',1)[1],'ns':[]})
  ns={'wd':v(b,'ns').rsplit('/',1)[1],'en':v(b,'nsLabel'),'desc':v(b,'nsDesc'),'born':y('born'),'died':y('died')}
  if ns['wd'] not in [x['wd'] for x in e['ns']]:e['ns'].append(ns)
json.dump(streets,open('sources/wd_streets.json','w'),ensure_ascii=False,indent=0)
print('streets with namesakes',len(streets))
