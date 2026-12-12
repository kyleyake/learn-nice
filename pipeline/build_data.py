import gzip,json,glob,math,re,sys,collections
from shapely.geometry import shape,Point,MultiLineString,LineString,Polygon,MultiPolygon,mapping
from shapely.ops import unary_union
from shapely import STRtree
SRC=sys.argv[1] if len(sys.argv)>1 else 'sources';OUT=sys.argv[2] if len(sys.argv)>2 else 'app/data'
kx=111320*math.cos(math.radians(43.7));ky=110540
def m(d):return d*kx
# ---- quartiers
t=open(SRC+'/mo/frontend/src/district-boundaries.generated.ts').read()
t=t[t.index('export const DISTRICT_BOUNDARIES'):];t=t[t.index('{'):]
js=re.sub(r'(\w+):',r'"\1":',t);js=js.replace("'",'"');js=re.sub(r',(\s*[\]}])',r'\1',js)
fc,_=json.JSONDecoder().raw_decode(js)
lab={m_.group(1):m_.group(2) for m_ in re.finditer(r"slug: '([^']+)',\s*label: \"?'?([^'\"]+)",open(SRC+'/mo/packages/shared/src/districts.ts').read())}
lab['vieux-nice']='Vieux-Nice'
Q=[]
for i,f in enumerate(fc['features']):
  s=f['properties']['slug'];g=shape(f['geometry']).buffer(0)
  Q.append(dict(id=1000+i,slug=s,n=lab.get(s,s.replace('-',' ').title()),g=g))
city=unary_union([q['g'] for q in Q])
for q in Q:
  q['nb']=[o['id'] for o in Q if o is not q and q['g'].buffer(0.0002).intersects(o['g'])]
  q['lp']=q['g'].representative_point() if q['g'].geom_type=='Polygon' else max(q['g'].geoms,key=lambda p:p.area).representative_point()
  # polylabel better
  from shapely.ops import polylabel
  big=q['g'] if q['g'].geom_type=='Polygon' else max(q['g'].geoms,key=lambda p:p.area)
  q['lp']=polylabel(big,tolerance=0.0003)
# ---- roads
d=json.load(gzip.open(SRC+'/sb/data/NCE/roads.geojson.gz'))
W,S,E,N=7.17,43.635,7.345,43.785
rank={'highway':3,'major':2,'minor':1}
named=collections.OrderedDict();unnamed=[]
for f in d['features']:
  c=f['geometry']['coordinates']
  if not any(W<=x<=E and S<=y<=N for x,y in c):continue
  c=[[round(x,5),round(y,5)] for x,y in c]
  n=f['properties'].get('name');cl=f['properties']['roadClass']
  if n:
    e=named.setdefault(n,{'parts':[],'cl':cl});e['parts'].append(c)
    if rank[cl]>rank[e['cl']]:e['cl']=cl
  else: unnamed.append((c,cl))
# add pedestrian/missing from OSM extracts
extra={}
for f in glob.glob(SRC+'/fv/topstreets/06 - Alpes-Maritimes/*.geojson'):
  for ft in json.load(open(f))['features']:
    n=ft['properties']['name'];g=ft['geometry'];parts=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
    if n!='Avenue Borriglione': extra.setdefault(n,[]).extend(parts)
import csv
for r in csv.DictReader(open(SRC+'/citygraph/Nice_street_network.csv')):
  n=r['name']
  if n and not n.startswith('['):
    extra.setdefault(n,[]).append([tuple(map(float,p.split())) for p in r['geometry'][12:-1].split(', ')])
for n,parts in extra.items():
  P=[[[round(x,5),round(y,5)] for x,y,*_ in p] for p in parts]
  if n in named:
    have=MultiLineString(named[n]['parts']).buffer(0.00012)
    named[n]['parts']+= [p for p in P if not have.contains(LineString(p))]
  else: named[n]={'parts':P,'cl':'major' if n in('Avenue Jean Médecin',) else 'minor'}
print('extra',sorted(extra))
qtree=[(q,q['g']) for q in Q]
R=[]
for i,(n,e) in enumerate(named.items()):
  g=MultiLineString(e['parts'])
  L=sum(LineString(p).length for p in e['parts'])
  qs=[]
  for q,qg in qtree:
    if qg.intersects(g):
      inter=qg.intersection(g).length
      if inter>0: qs.append((inter,q['id']))
  qs.sort(reverse=True)
  incity=sum(a for a,_ in qs)/L if L else 0
  R.append(dict(id=i+1,n=n,cl=e['cl'],parts=e['parts'],len=round(m(L)),q=[b for a,b in qs if a/L>0.08] or [b for a,b in qs[:1]],inc=incity,g=g))
# adjacency among named roads: share a vertex (rounded 1e-4 ~ 10m grid with neighbors)
cell=collections.defaultdict(set)
for r in R:
  for p in r['parts']:
    for x,y in p: cell[(round(x*9000),round(y*9000))].add(r['id'])
adj=collections.defaultdict(set)
for (a,b),ids in cell.items():
  near=set()
  for dx in(-1,0,1):
    for dy in(-1,0,1):near|=cell.get((a+dx,b+dy),set())
  for i in ids:
    adj[i]|=near-{i}
byname={r['n']:r for r in R}
# ---- landmarks
LM=[("Hôtel Negresco","hotel",43.69455,7.25815,"Belle Époque palace hotel on the Promenade, pink dome."),
("Jardin Albert Ier","park",43.6959,7.2692,"Oldest park in Nice, between Place Masséna and the sea."),
("Opéra de Nice","culture",43.6955,7.2729,"Opera house, its back faces the Quai des États-Unis."),
("Cours Saleya","market",43.6955,7.2753,"Flower and produce market at the foot of Vieux-Nice."),
("Cathédrale Sainte-Réparate","church",43.6974,7.2758,"Baroque cathedral on Place Rossetti."),
("Colline du Château","view",43.6950,7.2812,"Castle hill with the waterfall and the best view of the Baie des Anges."),
("Port Lympia","port",43.6967,7.2855,"The old harbour, ferries to Corsica."),
("MAMAC","museum",43.7013,7.2784,"Modern and contemporary art museum, rooftop terraces."),
("Acropolis","culture",43.7058,7.2793,"Convention centre built over the Paillon."),
("Gare Nice-Ville","station",43.7046,7.2617,"Main train station, Avenue Thiers."),
("Basilique Notre-Dame","church",43.7031,7.2660,"Neo-gothic basilica on Avenue Jean Médecin."),
("Nice Étoile","shop",43.7015,7.2687,"Shopping centre on Avenue Jean Médecin."),
("Cathédrale Saint-Nicolas","church",43.7038,7.2531,"Russian Orthodox cathedral with onion domes."),
("Musée Chagall","museum",43.7092,7.2695,"National Marc Chagall museum, foot of Cimiez."),
("Musée Matisse","museum",43.7194,7.2760,"Red Genoese villa among the olive trees of Cimiez."),
("Monastère de Cimiez","church",43.7207,7.2788,"Franciscan monastery and gardens, Matisse is buried nearby."),
("Allianz Riviera","stadium",43.7052,7.1926,"OGC Nice stadium in the Var plain."),
("Observatoire de Nice","view",43.7255,7.3003,"Observatory on Mont Gros, dome by Gustave Eiffel."),
("Aéroport Nice Côte d'Azur","airport",43.6653,7.2153,"Airport on reclaimed land at the west end of the Promenade.")]
L=[]
for i,(n,k,la,lo,fact) in enumerate(LM):
  p=Point(lo,la);qq=[q['id'] for q in Q if q['g'].contains(p)]
  # nearest named road
  best=min(R,key=lambda r:r['g'].distance(p))
  L.append(dict(id=2000+i,n=n,k=k,p=[lo,la],q=qq[0] if qq else None,near=best['id'],fact=fact))
# ---- lessons
def ids(names):
  out=[]
  for n in names:
    if n in byname: out.append(byname[n]['id'])
    elif any(l['n']==n for l in L): out.append(next(l['id'] for l in L if l['n']==n))
    elif any(q['n']==n for q in Q): out.append(next(q['id'] for q in Q if q['n']==n))
    else: print('LESSON MISSING',n)
  return out
LS=[
("The seafront and the spine","Seven roads every Niçois uses to find their way.",["Promenade des Anglais","Quai des États-Unis","Avenue Jean Médecin","Boulevard Victor Hugo","Boulevard Gambetta","Voie Pierre Mathis","Boulevard Jean Jaurès"]),
("Squares and landmarks of the centre","Anchors you can see from far away.",["Place Masséna","Place Garibaldi","Promenade du Paillon","Colline du Château","Cours Saleya","Opéra de Nice","Cathédrale Sainte-Réparate","Port Lympia","Hôtel Negresco","Jardin Albert Ier","MAMAC","Acropolis","Gare Nice-Ville"]),
("Quartiers of the centre","Where one neighbourhood ends and the next begins.",["Vieux-Nice","Le Port","Jean Médecin","Thiers","Rue de France","Gambetta","Carabacel","Libération","Saint-Roch","Riquier","Cimiez","Mont Boron","Baumettes","Saint-Philippe"]),
("Carré d'Or and the Musiciens","The grid between the Promenade and the station.",["Rue de France","Rue de la Buffa","Avenue de Verdun","Avenue de Suède","Rue de la Liberté","Rue Alphonse Karr","Rue du Maréchal Joffre","Rue Pastorelli","Rue de Rivoli","Rue Meyerbeer","Rue Rossini","Rue Dalpozzo","Rue Verdi"]),
("Around Jean Médecin and Thiers","Shopping streets and the station district.",["Avenue Thiers","Avenue Durante","Avenue Georges Clemenceau","Avenue du Maréchal Foch","Avenue Notre-Dame","Rue Pertinax","Rue Gioffredo","Rue de l'Hôtel des Postes","Boulevard Dubouchage","Rue Biscarra","Rue de Belgique","Rue d'Italie","Rue Lamartine","Rue de Russie","Rue Hancy","Basilique Notre-Dame","Nice Étoile"]),
("Vieux-Nice to the Port","Old town edges, Garibaldi and the harbour.",["Rue de la Préfecture","Rue Rossetti","Rue Cassini","Rue Bonaparte","Quai Lunel","Quai Papacino","Boulevard Stalingrad","Boulevard Franck Pilatte","Boulevard Carnot","Rue Barla","Rue Arson","Boulevard Risso","Rue Smolett","Rue Fodéré","Place de l'Ile de Beauté"]),
("North: Libération to Cimiez","Up the hill to the museums.",["Avenue Malausséna","Boulevard Gorbella","Boulevard de Cimiez","Boulevard Carabacel","Avenue Alfred Borriglione","Avenue Saint-Lambert","Boulevard Raimbaldi","Boulevard Joseph Garnier","Avenue Cyrille Besset","Avenue des Arènes de Cimiez","Boulevard Saint-Roch","Musée Chagall","Musée Matisse","Monastère de Cimiez"]),
("West: Fabron to the airport","The long boulevards of the west.",["Avenue de la Californie","Boulevard René Cassin","Boulevard de la Madeleine","Boulevard François Grosso","Avenue d'Estienne d'Orves","Avenue de Fabron","Boulevard Paul Montel","Route de Grenoble","Boulevard Impératrice Eugénie","Cathédrale Saint-Nicolas","Allianz Riviera","Aéroport Nice Côte d'Azur"]),
("East: the Port to Mont Boron","Corniches and the eastern hills.",["Boulevard du Mont Boron","Boulevard Princesse Grâce de Monaco","Route de Turin","Boulevard Pasteur","Boulevard de l'Observatoire","Observatoire de Nice"]),
]
lessons=[dict(t=t_,d=d_,items=ids(ns)) for t_,d_,ns in LS]
outerQ=[q['n'] for q in Q if q['id'] not in lessons[2]['items']]
lessons.append(dict(t="Quartiers beyond the centre",d="The hills and valleys that complete the city.",items=ids(outerQ)))
used=set(i for l in lessons for i in l['items'])
# auto lessons per quartier: named streets mostly in city, not used, sorted by length
byq=collections.defaultdict(list)
for r in R:
  if r['id'] in used or r['inc']<0.6 or r['len']<60: continue
  byq[r['q'][0]].append(r)
qname={q['id']:q['n'] for q in Q}
# order quartiers by distance to Masséna
mass=Point(7.2703,43.6975)
qorder=sorted(byq,key=lambda i:next(q for q in Q if q['id']==i)['g'].centroid.distance(mass))
for qi in qorder:
  rs=sorted(byq[qi],key=lambda r:-r['len'])
  for k in range(0,len(rs),12):
    chunk=rs[k:k+12];part=f" ({k//12+1})" if len(rs)>12 else ""
    lessons.append(dict(t=f"{qname[qi]}{part}",d=f"Every remaining street of {qname[qi]}.",items=[r['id'] for r in chunk],auto=1))
quiz=set(i for l in lessons for i in l['items'])
print('lessons',len(lessons),'quiz items',len(quiz),'roads',len(R))
# ---- write
def rnd(c):return [[round(x,5),round(y,5)] for x,y in c]
roads={'type':'FeatureCollection','features':[]}
for r in R:
  roads['features'].append({'type':'Feature','id':r['id'],'properties':{'id':r['id'],'n':r['n'],'c':r['cl'],'z':1 if r['id'] in quiz else 0},'geometry':{'type':'MultiLineString','coordinates':r['parts']}})
for c,cl in unnamed:
  roads['features'].append({'type':'Feature','properties':{'c':cl,'z':0},'geometry':{'type':'LineString','coordinates':c}})
qfc={'type':'FeatureCollection','features':[{'type':'Feature','id':q['id'],'properties':{'id':q['id'],'n':q['n'],'ci':i%8},'geometry':json.loads(json.dumps(mapping(q['g'].simplify(0.00004))))} for i,q in enumerate(Q)]}
# round coords in quartiers
def rr(o):
  if isinstance(o,(list,tuple)):
    if o and isinstance(o[0],(int,float)):return [round(o[0],5),round(o[1],5)]
    return [rr(x) for x in o]
  return o
for f in qfc['features']:f['geometry']['coordinates']=rr(f['geometry']['coordinates'])
qlab={'type':'FeatureCollection','features':[{'type':'Feature','properties':{'id':q['id'],'n':q['n']},'geometry':{'type':'Point','coordinates':[round(q['lp'].x,5),round(q['lp'].y,5)]}} for q in Q]}
meta={'items':{},'lessons':lessons}
for r in R:
  if r['id'] in quiz or True:
    b=r['g'].bounds
    meta['items'][r['id']]={'t':'s','n':r['n'],'c':r['cl'],'q':r['q'],'len':r['len'],'b':[round(x,5) for x in b],'a':sorted(adj[r['id']]) if r['id'] in quiz else []}
for q in Q:
  b=q['g'].bounds;meta['items'][q['id']]={'t':'q','n':q['n'],'nb':q['nb'],'b':[round(x,5) for x in b],'p':[round(q['lp'].x,5),round(q['lp'].y,5)]}
for l in L:
  meta['items'][l['id']]={'t':'l','n':l['n'],'k':l['k'],'p':l['p'],'q':l['q'],'near':l['near'],'fact':l['fact']}
# only keep meta for quiz items + all quartiers/landmarks + names for roads (needed for explore)
json.dump(roads,open(OUT+'/roads.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(qfc,open(OUT+'/quartiers.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(qlab,open(OUT+'/qlabels.json','w'),ensure_ascii=False,separators=(',',':'))
json.dump(meta,open(OUT+'/meta.json','w'),ensure_ascii=False,separators=(',',':'))
# city outline for mask
json.dump({'type':'Feature','properties':{},'geometry':rr(mapping(city.simplify(0.00005))['coordinates']) and {'type':city.geom_type,'coordinates':rr(mapping(city.simplify(0.00005))['coordinates'])}},open(OUT+'/city.json','w'),separators=(',',':'))
