"""Every geotagged Wikipedia article in Nice (the same source Localpedia uses: the geosearch API), French and English,
with intro extracts. Cached in sources/geo_{lang}.json; re-running only fetches what is missing.
  python3 pipeline/fetch_geo.py
"""
import json,os,time,urllib.request,urllib.parse
W,S,E,N=7.18,43.645,7.335,43.765
UA={'User-Agent':'LearnNice/1.0 (study map build script)'}
def api(lang,**q):
  q.update(format='json',formatversion=2)
  url=f'https://{lang}.wikipedia.org/w/api.php?'+urllib.parse.urlencode(q)
  for k in range(6):
    try:
      with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=60) as r:d=json.load(r)
      if 'query' in d or 'batchcomplete' in d:return d
      print('api said',str(d)[:200]);time.sleep(20);continue
    except urllib.error.HTTPError as e:
      if e.code in(429,503):time.sleep(int(e.headers.get('Retry-After') or 20));continue
      raise
  raise SystemExit('gave up on '+url)
for lang in('fr','en'):
  path=f'sources/geo_{lang}.json'
  D=json.load(open(path)) if os.path.exists(path) else {'pages':{},'cells':[]}
  y=S
  while y<N:
    x=W
    while x<E:
      key=f'{x:.4f},{y:.4f}'
      if key not in D['cells']:
        r=api(lang,action='query',list='geosearch',gscoord=f'{y}|{x}',gsradius=1100,gslimit=500)
        for g in r.get('query',{}).get('geosearch',[]):
          D['pages'].setdefault(str(g['pageid']),{'t':g['title'],'p':[round(g['lon'],5),round(g['lat'],5)]})
        D['cells'].append(key);time.sleep(.6)
      x+=0.016
    y+=0.012
  json.dump(D,open(path,'w'),ensure_ascii=False)
  todo=[k for k,v in D['pages'].items() if 'x' not in v]
  print(lang,'articles',len(D['pages']),'extracts to fetch',len(todo))
  for i in range(0,len(todo),20):
    ids=todo[i:i+20]
    r=api(lang,action='query',prop='extracts|description',exintro=1,explaintext=1,exlimit=20,pageids='|'.join(ids))
    for pg in r.get('query',{}).get('pages',[]):
      v=D['pages'][str(pg['pageid'])];v['x']=(pg.get('extract') or '')[:1500];v['d']=pg.get('description','')
    if i%200==0:json.dump(D,open(path,'w'),ensure_ascii=False)
    time.sleep(.6)
  json.dump(D,open(path,'w'),ensure_ascii=False)
  print(lang,'done',len(D['pages']))
