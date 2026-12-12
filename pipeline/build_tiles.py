"""Cut the Nice basemap out of NCE.pmtiles (github.com/pierreggt/subway-builder-nice)
into one base64 .txt file per tile, z10-z14, dropping buildings below z13.
The artifact host refused binary .pbf files, hence base64 text. On GitHub Pages
this can be replaced by serving a single .pmtiles file (range requests work there)."""
import math,gzip,os,sys,base64
from pmtiles.reader import Reader,MmapSource
import mapbox_vector_tile as mvt
src,out=sys.argv[1],sys.argv[2]
r=Reader(MmapSource(open(src,'rb')))
W,S,E,N=7.17,43.635,7.345,43.785
def tx(z,lon,lat):
  n=2**z;return int((lon+180)/360*n),int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
for z in range(10,15):
  x0,y0=tx(z,W,N);x1,y1=tx(z,E,S)
  for x in range(x0,x1+1):
    for y in range(y0,y1+1):
      b=r.get(z,x,y)
      if not b: continue
      raw=gzip.decompress(b)
      if z<=12:
        d=mvt.decode(raw);d.pop('buildings',None)
        raw=mvt.encode([{'name':k,'features':v['features']} for k,v in d.items()],default_options={'extents':4096})
      p=f'{out}/{z}/{x}';os.makedirs(p,exist_ok=True)
      open(f'{p}/{y}.txt','w').write(base64.b64encode(raw).decode())
