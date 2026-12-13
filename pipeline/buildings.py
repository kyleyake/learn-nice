"""Make buildings readable: run after build_osm.py, before build_tiles.sh. Rewrites sources/layers/buildings.geojsonseq.

- Heights: about half the buildings have no height or levels in the data and got a flat default. Those take the
  median height of measured buildings within 70 m (Vieux-Nice tall, villa hills low), so blocks read as blocks.
  Sheds and kiosks under 30 m2 stay low.
- 'qc': a watercolour wash per quartier (neighbouring quartiers get different washes), a little lighter or darker per
  building, so you can see where a quartier ends. Churches, public buildings and industry get their own tones.
- 'lm': 1 for the building a landmark stands in (drawn darker and picked out on the map).
"""
import json,hashlib,statistics,colorsys
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
L='sources/layers/buildings.geojsonseq'
WASH=['#e3c9a3','#d8b5a5','#c6cba8','#c3cfd0','#e6d6a6','#d2bca9','#cdc1d3','#bccfbb','#dfc0b9','#cfd2b8']
KIND={'w':'#b79079','p':'#a9b2b5','s':'#c8c0a8','h':'#c2c6c8','t':'#b3aca0','i':'#cdc8bd'}
LMC='#9a5a44'
def hsh(s):return int(hashlib.md5(s.encode()).hexdigest()[:8],16)
def shade(hexc,f):
  r,g,b=(int(hexc[i:i+2],16)/255 for i in(1,3,5));h,l,s=colorsys.rgb_to_hls(r,g,b);l=max(0,min(1,l*f))
  return '#'+''.join(f'{round(v*255):02x}' for v in colorsys.hls_to_rgb(h,l,s))

Q=json.load(open('app/data/quartiers.json'))['features'];QG=[shape(q['geometry']) for q in Q]
# greedy colouring so touching quartiers differ
col={}
for i in sorted(range(len(Q)),key=lambda i:-QG[i].area):
  near={col[j] for j in col if QG[i].buffer(0.0005).intersects(QG[j])}
  col[i]=next(k for k in range(len(WASH)) if k not in near) if len(near)<len(WASH) else i%len(WASH)
qtree=STRtree(QG)
# quartiers.json gets its wash 'w' and median ground height 'el' (for the cut-paper diorama)
import math,random
import numpy as np
from PIL import Image
_dem={}
def ground(lon,lat,z=12):
  n=2**z;fx=(lon+180)/360*n;fy=(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n;x,y=int(fx),int(fy)
  if (x,y) not in _dem:
    a=np.asarray(Image.open(f'sources/dem/{z}/{x}/{y}.png').convert('RGB')).astype(np.float64);_dem[x,y]=a[...,0]*256+a[...,1]+a[...,2]/256-32768
  return float(_dem[x,y][int((fy-y)*255.99),int((fx-x)*255.99)])
rnd=random.Random(4)
for i,q in enumerate(Q):
  g=QG[i];x0,y0,x1,y1=g.bounds;hs=[]
  while len(hs)<60:
    pt=Point(rnd.uniform(x0,x1),rnd.uniform(y0,y1))
    if g.contains(pt):hs.append(max(0,ground(pt.x,pt.y)))
  q['properties']['w']=WASH[col[i]];q['properties']['el']=round(statistics.median(hs))
QF=json.load(open('app/data/quartiers.json'));QF['features']=Q
json.dump(QF,open('app/data/quartiers.json','w'),ensure_ascii=False,separators=(',',':'))
print('quartier heights',sorted((q['properties']['el'],q['properties']['n']) for q in Q)[::6])
LM=[Point(f['geometry']['coordinates']) for f in json.load(open('app/data/landmarks.json'))['features']]

F=[json.loads(l.strip().lstrip('\x1e')) for l in open(L) if l.strip()]
G=[shape(f['geometry']) for f in F];C=[g.representative_point() for g in G]
meas=[i for i,f in enumerate(F) if not f['properties'].get('e')]
mtree=STRtree([C[i] for i in meas])
D=0.00085  # about 70 m
ninf=0
for i,f in enumerate(F):
  p=f['properties']
  if p.get('e'):
    hs=[F[meas[j]]['properties']['h'] for j in mtree.query(C[i].buffer(D))]
    area=G[i].area*(111320*80600)
    if len(hs)>=3:p['h']=round(max(3.0,min(statistics.median(hs),45)),1);ninf+=1
    if area<30:p['h']=min(p['h'],4.0)
  qi=qtree.query(C[i],predicate='within')
  base=KIND.get(p.get('k')) or (WASH[col[int(qi[0])]] if len(qi) else '#ddd3c0')
  p['qc']=shade(base,0.94+(hsh(str(C[i].coords[0]))%13)/100)
lt=STRtree(G);nlm=0
for pt in LM:
  hit=[int(j) for j in lt.query(pt,predicate='intersects')]
  if not hit:hit=[int(j) for j in lt.query(pt.buffer(0.00015))][:1]
  for j in hit:F[j]['properties']['lm']=1;F[j]['properties']['qc']=LMC;nlm+=1
with open(L,'w') as o:
  for f in F:o.write(json.dumps(f,separators=(',',':'))+'\n')
print('buildings',len(F),'heights inferred',ninf,'landmark buildings',nlm)
