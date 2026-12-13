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
# ---- IGN (fetch_ign.py): measured heights from BD TOPO, roof colours from the BD ORTHO aerial photo
import glob,os
from PIL import ImageDraw
if glob.glob('sources/ign/bati/*.json'):
  IG=[];IP=[]
  for fn in glob.glob('sources/ign/bati/*.json'):
    for f in json.load(open(fn))['features']:
      if not f.get('geometry'):continue
      try:g=shape({'type':f['geometry']['type'],'coordinates':f['geometry']['coordinates']}).buffer(0)
      except Exception:continue
      if g.is_empty:continue
      IG.append(g);IP.append(f['properties'])
  itree=STRtree(IG);nh=nw=0
  for i,f in enumerate(F):
    p=f['properties'];hit=[int(j) for j in itree.query(C[i],predicate='intersects')]
    if not hit:
      cand=[int(j) for j in itree.query(G[i])]
      cand=[(IG[j].intersection(G[i]).area,j) for j in cand if IG[j].intersects(G[i])]
      cand=[c for c in cand if c[0]>0.3*G[i].area]
      hit=[max(cand)[1]] if cand else []
    if not hit:continue
    q=IP[hit[0]];h=q.get('hauteur')
    if h and h>1.5 and not p.get('mh'):p['h']=round(min(float(h),120),1);p.pop('e',None);nh+=1  # building parts (mh) keep their own
    nat=q.get('nature') or ''
    if nat in('Eglise','Chapelle') and not p.get('k'):p['k']='w';nw+=1
  print('IGN heights',nh,'of',len(F),'churches',nw)
_ortho={}
def otile(x,y):
  if (x,y) not in _ortho:
    fn=f'sources/ign/ortho/17/{x}_{y}.jpg'
    try:_ortho[x,y]=np.asarray(Image.open(fn).convert('RGB')) if os.path.exists(fn) else None
    except Exception:_ortho[x,y]=None
    if len(_ortho)>600:_ortho.pop(next(iter(_ortho)))
  return _ortho[x,y]
def gpx(lon,lat,n=256*2**17):return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
def roof(g):
  ring=list((g.geoms[0] if g.geom_type=='MultiPolygon' else g).exterior.coords)
  pts=[gpx(*c[:2]) for c in ring];xs=[q[0] for q in pts];ys=[q[1] for q in pts]
  x0,y0,x1,y1=int(min(xs)),int(min(ys)),int(max(xs))+1,int(max(ys))+1
  if (x1-x0)*(y1-y0)<6 or x1-x0>400 or y1-y0>400:return None
  img=np.zeros((y1-y0,x1-x0,3),np.uint8);ok=True
  for ty in range(y0//256,(y1-1)//256+1):
    for tx in range(x0//256,(x1-1)//256+1):
      t=otile(tx,ty)
      if t is None:ok=False;continue
      ax,ay=max(x0,tx*256),max(y0,ty*256);bx,by=min(x1,tx*256+256),min(y1,ty*256+256)
      img[ay-y0:by-y0,ax-x0:bx-x0]=t[ay-ty*256:by-ty*256,ax-tx*256:bx-tx*256]
  if not ok:return None
  m=Image.new('L',(x1-x0,y1-y0),0);ImageDraw.Draw(m).polygon([(q[0]-x0,q[1]-y0) for q in pts],fill=1)
  if (x1-x0)*(y1-y0)>60:
    from PIL import ImageFilter;m=m.filter(ImageFilter.MinFilter(3))
  px=img[np.asarray(m)>0]
  if len(px)<4:return None
  lum=px.sum(1);px=px[lum>=np.median(lum)]  # the sunlit half: shadows and dark gaps out
  r,g_,b=np.median(px,0)/255
  h,l,s_=colorsys.rgb_to_hls(r,g_,b)
  l=0.30+0.60*l;s_=min(1,s_*1.25)  # lift toward the sketchbook paper, keep the hue
  return '#'+''.join(f'{round(v*255):02x}' for v in colorsys.hls_to_rgb(h,l,s_))
if glob.glob('sources/ign/ortho/17/*.jpg'):
  nr=0
  for i,f in enumerate(F):
    c=roof(G[i])
    if c:f['properties']['rc']=c;f['properties']['ro']=1;nr+=1
  print('roof colours from the aerial photo',nr)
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
