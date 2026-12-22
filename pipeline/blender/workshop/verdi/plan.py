exec(open('pick.py').read().split('S=[]')[0])
from shapely.ops import unary_union,substring; from shapely.geometry import LineString,MultiLineString
DR={}; RD=[L.buffer(3.9,cap_style=2)]; X=[]
for f in json.load(open(R+'roads.json'))['features']:
    n=f['properties']['n']
    if n=='Rue Berlioz': continue
    g=P(shape(f['geometry']))
    if g.distance(L)<2: 
        g=g.intersection(L.buffer(60)); c=g.intersection(L)
        if c.is_empty: c=L.interpolate(L.project(g.centroid))
        c=c.centroid; q0=g.intersection(c.buffer(24).exterior); q0=[(round(z.x-c.x,2),round(z.y-c.y,2)) for z in (q0.geoms if hasattr(q0,'geoms') else [q0]) if z.geom_type=='Point']; DR[n]=q0; X.append((round(L.project(c),1),n)); RD.append(g.buffer(3.9,cap_style=2))
print(sorted(X)); road=unary_union(RD); road=road.buffer(3.2,join_style=1).buffer(-3.2,join_style=1)
base=L.buffer(27,cap_style=2); B=[]
import json as J; 
for o in J.load(open('front.json')): 
    from shapely.geometry import Polygon; B.append(Polygon(o['poly']))
base=unary_union([base]+[b.buffer(1.) for b in B]).buffer(24,join_style=2).buffer(-22,join_style=2); base=unary_union([base]+[r.intersection(L.buffer(42)) .buffer(4.5) for r in RD[1:]]); road=road.difference(unary_union([b.buffer(.9) for b in B])).buffer(-.3).buffer(.3)
pave=base.difference(road)
pg=lambda g:[[ [[round(a,3),round(b,3)] for a,b,*_ in r.coords[:-1]] for r in [q.exterior,*q.interiors]] for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.area>1]
rb=road.intersection(base); J.dump(dict(pave=pg(pave),road=pg(rb),base=pg(base),X=sorted(X),DR=DR),open('plan.json','w')); print(len(pg(pave)),round(pave.area),round(rb.area))
