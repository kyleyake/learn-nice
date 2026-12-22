exec(open('pick.py').read().split('S=[]')[0].split('f=[f for')[0])
from shapely.ops import unary_union,linemerge; from shapely.geometry import LineString; import numpy as np
N={}
for f in json.load(open(R+'roads.json'))['features']: N.setdefault(f['properties']['n'],[]).append(P(shape(f['geometry'])))
B=[(P(shape(f['geometry'])),f['properties']) for f in json.load(open('bati.json'))['features']]; U=unary_union([b for b,_ in B]); print('bati bounds',[round(q) for q in U.bounds])
J=json.load(open('pano.json'))['features']
for n in ('Boulevard Victor Hugo','Rue de Rivoli','Rue du Congrès'):
    g=linemerge(unary_union(N[n])); parts=list(g.geoms) if hasattr(g,'geoms') else [g]
    for i,l in enumerate(parts):
        if l.length<60 or not l.intersects(U.envelope): continue
        X=sorted((round(l.project(l.intersection(unary_union(v)).centroid)),m) for m,v in N.items() if m!=n and l.intersects(unary_union(v)))
        print(n,i,round(l.length),[tuple(round(c) for c in p) for p in (l.coords[0],l.coords[-1])],X)
        for s in range(10,int(l.length),20):
            q=l.interpolate(s); 
            if not U.envelope.contains(q): continue
            a,b=l.interpolate(s-1),l.interpolate(s+1); d=np.array([b.x-a.x,b.y-a.y]); d/=np.linalg.norm(d); w=[]
            for sg in(-1,1):
                r=LineString([(q.x,q.y),(q.x-d[1]*sg*40,q.y+d[0]*sg*40)]).intersection(U); w.append(round(q.distance(r),1) if not r.is_empty else None)
            print('  s',s,'R/L',w,end='')
        print()
