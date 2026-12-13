"""IGN (Géoplateforme, Licence Ouverte Etalab 2.0) data for buildings, cached in sources/ign/.

- BD TOPO 'batiment': measured height (hauteur), floors, use, roof and wall materials, for every building, by WFS.
- BD ORTHO aerial photos (WMTS, zoom 17, about 0.9 m a pixel): only tiles that hold a building, for roof colours.
Run once (resumable): python3 pipeline/fetch_ign.py
"""
import json,math,os,sys,time,urllib.request,urllib.parse,urllib.error
from concurrent.futures import ThreadPoolExecutor
OUT='sources/ign';os.makedirs(OUT+'/bati',exist_ok=True);os.makedirs(OUT+'/ortho/17',exist_ok=True)
X0,Y0,X1,Y1=7.159,43.650,7.361,43.801   # bbox of sources/layers/buildings.geojsonseq
WFS='https://data.geopf.fr/wfs/ows'
PROPS='hauteur,nombre_d_etages,nature,usage_1,materiaux_de_la_toiture,materiaux_des_murs,geometrie'

def get(url,tries=6):
  for k in range(tries):
    try:
      with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'learn-nice-build'}),timeout=90) as r:return r.read()
    except urllib.error.HTTPError as e:
      if e.code==404:return None   # no photo there (open sea)
      if k==tries-1:raise
      time.sleep(2*(k+1))
    except Exception as e:
      if k==tries-1:raise
      time.sleep(2*(k+1))

def cell(ix,iy,step=0.02):
  f=f'{OUT}/bati/{ix}_{iy}.json'
  if os.path.exists(f):return 0
  x,y=X0+ix*step,Y0+iy*step;feats=[];start=0
  while True:
    q={'SERVICE':'WFS','VERSION':'2.0.0','REQUEST':'GetFeature','TYPENAMES':'BDTOPO_V3:batiment','OUTPUTFORMAT':'application/json',
       'SRSNAME':'EPSG:4326','BBOX':f'{y},{x},{y+step},{x+step},urn:ogc:def:crs:EPSG::4326','COUNT':'5000','STARTINDEX':str(start),'PROPERTYNAME':PROPS}
    j=json.loads(get(WFS+'?'+urllib.parse.urlencode(q)));fs=j.get('features',[]);feats+=fs
    if len(fs)<5000:break
    start+=5000
  json.dump({'type':'FeatureCollection','features':feats},open(f,'w'),separators=(',',':'))
  return len(feats)

def tile(xy):
  x,y=xy;f=f'{OUT}/ortho/17/{x}_{y}.jpg'
  if os.path.exists(f) or os.path.exists(f+'.none'):return 0
  u=('https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal'
     f'&TILEMATRIXSET=PM&TILEMATRIX=17&TILEROW={y}&TILECOL={x}&FORMAT=image/jpeg')
  b=get(u)
  if b is None:open(f+'.none','w').close();return 0
  open(f,'wb').write(b);return 1

def t17(lon,lat):
  n=2**17;return int((lon+180)/360*n),int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)

if __name__=='__main__':
  nx,ny=math.ceil((X1-X0)/0.02),math.ceil((Y1-Y0)/0.02)
  with ThreadPoolExecutor(4) as ex:n=sum(ex.map(lambda c:cell(*c),[(i,j) for i in range(nx) for j in range(ny)]))
  print('IGN buildings fetched',n)
  tiles=set()
  for l in open('sources/layers/buildings.geojsonseq'):
    g=json.loads(l)['geometry'];c=g['coordinates'][0] if g['type']=='Polygon' else g['coordinates'][0][0]
    for p in c[::max(1,len(c)//4)]:tiles.add(t17(*p[:2]))
  print('ortho tiles needed',len(tiles))
  with ThreadPoolExecutor(8) as ex:n=sum(ex.map(tile,sorted(tiles)))
  print('ortho tiles fetched',n)
