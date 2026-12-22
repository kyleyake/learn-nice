import json,math,warnings; warnings.filterwarnings('ignore')
from shapely.geometry import shape,Point
from shapely.ops import transform,linemerge
import urllib.request,concurrent.futures as cf
R=__import__('os').environ['MINI']+'/../../../app/data/'; lon0,lat0=7.2603,43.7009; KX=111320*math.cos(math.radians(lat0)); KY=110540
P=lambda g: transform(lambda x,y,z=None:((x-lon0)*KX,(y-lat0)*KY),g)
f=[f for f in json.load(open(R+'roads.json'))['features'] if f['properties']['n']=='Rue Berlioz'][0]; L=P(shape(f['geometry'])); L=linemerge(L) if L.geom_type!='LineString' else L; print(L.geom_type,L.length,[tuple(round(c) for c in p) for p in (L.coords if L.geom_type=='LineString' else L.geoms[0].coords)])
S=[]
for p in json.load(open('pano.json'))['features']:
    g=P(Point(p['geometry']['coordinates']))
    if g.distance(L)<6: S.append((L.project(g),p,g))
S.sort(key=lambda t:t[0]); print(len(S)); pr=S[0][1]['properties']; print({k:v for k,v in pr.items() if k!='exif'}); print({p['properties'].get('license') for _,p,_ in S},{tuple(q['name'] for q in p.get('providers',[])) for _,p,_ in S})
pick=[]; last=-99
for s,p,g in S:
    if s-last>=22: pick.append((s,p,g)); last=s
print(len(pick),[round(s) for s,_,_ in pick])
def dl(t):
    s,p,g=t; u=p['assets']['sd']['href']; o=f'pano/{int(s):03d}.jpg'; urllib.request.urlretrieve(u,o); return o
with cf.ThreadPoolExecutor(5) as ex: print(len(list(ex.map(dl,pick))))
json.dump([dict(s=s,x=g.x,y=g.y,az=p['properties'].get('view:azimuth'),id=p['id'],hd=p['assets']['hd']['href'],date=p['properties'].get('datetime'),lic=p['properties'].get('license')) for s,p,g in pick],open('pick.json','w'))
