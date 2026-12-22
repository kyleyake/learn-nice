import json,math,warnings; warnings.filterwarnings('ignore'); import numpy as np
from shapely.geometry import shape,Point,LineString
from shapely.geometry.polygon import orient
exec(open('pick.py').read().split('S=[]')[0])
B=[]
for f in json.load(open('bati.json'))['features']:
    g=P(shape(f['geometry'])); g=max(g.geoms,key=lambda q:q.area) if g.geom_type.startswith('Multi') else g
    p=f['properties']; h=p.get('hauteur') or 0
    if g.distance(L)<16 and g.area>25: B.append((orient(g.simplify(.35)),h,p.get('nombre_d_etages'),p.get('usage_1'),p['cleabs'][-6:]))
cr=lambda a,b: a[0]*b[1]-a[1]*b[0]
def frame(s): a=L.interpolate(max(0,s-1)); b=L.interpolate(min(L.length,s+1)); d=np.array([b.x-a.x,b.y-a.y]); d/=np.linalg.norm(d); return np.array(L.interpolate(s).coords[0][:2]),d
out=[]
for g,h,fl,u,i in B:
    c=list(g.exterior.coords); W=[]
    for a,b in zip(c,c[1:]):
        a=np.array(a[:2]);b=np.array(b[:2]); l=np.linalg.norm(b-a)
        if l<.5: continue
        t=(b-a)/l; n=np.array([t[1],-t[0]]); m=(a+b)/2; s=L.project(Point(m)); q,d=frame(s); side=1 if cr(d,m-q)>0 else -1; inw=np.array([d[1],-d[0]])*side     # towards the axis
        dist=abs(cr(d,m-q)); W.append((float(n@inw),dist,L.project(Point(a)),L.project(Point(b)),l,side))
    F=[w for w in W if w[0]>.6 and w[1]<15]
    if not F: continue
    side=F[0][5]; s0=min(min(w[2],w[3]) for w in F); s1=max(max(w[2],w[3]) for w in F)
    if s1-s0<3: continue
    out.append(dict(id=i,side='E' if side>0 else 'W',s0=round(s0,1),s1=round(s1,1),d=round(min(w[1] for w in F),1),h=h,fl=fl,use=u,poly=[[round(float(x),2),round(float(y),2)] for x,y,*_ in g.exterior.coords[:-1]]))
out.sort(key=lambda o:(o['side'],o['s0'])); json.dump(out,open('front.json','w'))
for o in out: print(o['side'],o['id'],o['s0'],o['s1'],'d',o['d'],'h',o['h'],'fl',o['fl'],o['use'],len(o['poly']))
