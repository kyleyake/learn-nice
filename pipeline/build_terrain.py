"""Terrain for the 3D map, from AWS Terrain Tiles (Mapzen terrarium encoding; SRTM, EU-DEM, GEBCO and others).
Download: python3 pipeline/build_terrain.py fetch   (into sources/dem/{z}/{x}/{y}.png)
Build:    python3 pipeline/build_terrain.py         (writes app/terrain.pmtiles and app/data/depth.geojson)
Land heights are rounded to 1 m and the sea is flattened to 0 so water lies flat; lossless WebP keeps it small.
The sea floor goes into depth bands (polygons) used to colour the sea."""
import sys,os,io,math,glob,json,urllib.request,concurrent.futures as cf
import numpy as np
from PIL import Image
W,S,E,N=7.10,43.60,7.42,43.83
def tx(z,lon,lat):
  n=2**z;return int((lon+180)/360*n),int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
def tiles(z):
  x0,y0=tx(z,W,N);x1,y1=tx(z,E,S)
  return [(z,x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
def elev(p):
  a=np.asarray(Image.open(p).convert('RGB')).astype(np.float64);return a[...,0]*256+a[...,1]+a[...,2]/256-32768
if sys.argv[1:]==['fetch']:
  def get(j):
    z,x,y=j;p=f'sources/dem/{z}/{x}/{y}.png'
    if os.path.exists(p):return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'wb').write(urllib.request.urlopen(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png',timeout=60).read())
  with cf.ThreadPoolExecutor(6) as ex:list(ex.map(get,[t for z in range(8,14) for t in tiles(z)]))
  sys.exit()
from pmtiles.writer import Writer
from pmtiles.tile import zxy_to_tileid,TileType,Compression
out=[]
for z in range(8,14):
  for (z,x,y) in tiles(z):
    e=np.clip(np.round(elev(f'sources/dem/{z}/{x}/{y}.png')),0,None).astype(np.int32)+32768
    im=np.stack([e//256,e%256,np.zeros_like(e)],-1).astype(np.uint8)
    b=io.BytesIO();Image.fromarray(im).save(b,'WEBP',lossless=True,method=6);out.append((zxy_to_tileid(z,x,y),b.getvalue()))
out.sort()
with open('app/terrain.pmtiles','wb') as f:
  w=Writer(f)
  for t,d in out:w.write_tile(t,d)
  w.finalize({'tile_type':TileType.WEBP,'tile_compression':Compression.NONE,'min_zoom':8,'max_zoom':13,
    'min_lon_e7':int(W*1e7),'min_lat_e7':int(S*1e7),'max_lon_e7':int(E*1e7),'max_lat_e7':int(N*1e7),'center_zoom':12,'center_lon_e7':int(7.26*1e7),'center_lat_e7':int(43.70*1e7)},
    {'attribution':'Terrain: AWS Terrain Tiles (SRTM, EU-DEM, GEBCO)'})
print('terrain.pmtiles',os.path.getsize('app/terrain.pmtiles')/1e6,'MB')
# ---- sea depth bands from the z10 mosaic (higher zooms have no bathymetry)
z=10;T=tiles(z);xs=sorted({t[1] for t in T});ys=sorted({t[2] for t in T})
mos=np.zeros((len(ys)*256,len(xs)*256))
for (_,x,y) in T:mos[(y-ys[0])*256:(y-ys[0]+1)*256,(x-xs[0])*256:(x-xs[0]+1)*256]=elev(f'sources/dem/{z}/{x}/{y}.png')
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from shapely.geometry import Polygon,mapping
from shapely.ops import unary_union
n=2**z
lon=lambda px:(xs[0]*256+px)/256/n*360-180
lat=lambda py:math.degrees(math.atan(math.sinh(math.pi*(1-2*(ys[0]*256+py)/256/n))))
from scipy.ndimage import gaussian_filter
sm=gaussian_filter(mos,1.0)
levels=[-3000,-1000,-500,-200,-100,-50,-20,-5]
cs=plt.contourf(np.arange(mos.shape[1]),np.arange(mos.shape[0]),sm,levels=levels+[0.5])
feats=[]
for i,path in enumerate(cs.get_paths()):
  rings=[r for r in path.to_polygons() if len(r)>=4]
  g=None
  for r in rings:
    p=Polygon([(lon(x),lat(y)) for x,y in r]).buffer(0)
    if p.is_empty:continue
    g=p if g is None else g.symmetric_difference(p)
  if g is None or g.is_empty:continue
  g=g.simplify(0.0003)
  feats.append({'type':'Feature','properties':{'d':levels[i]},'geometry':json.loads(json.dumps(mapping(g)),parse_float=lambda v:round(float(v),5))})
json.dump({'type':'FeatureCollection','features':feats},open('sources/depth.geojson','w'))
print('depth bands',len(feats))
