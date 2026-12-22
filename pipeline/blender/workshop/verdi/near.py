exec(open('pick.py').read().split('S=[]')[0].split('f=[f for')[0])
J=json.load(open('pano.json'))['features']; print(len(J)); G=[(P(Point(p['geometry']['coordinates'])),p) for p in J]
xs=[g.x for g,_ in G]; ys=[g.y for g,_ in G]; print(min(xs),max(xs),min(ys),max(ys))
import collections; N=collections.defaultdict(list)
for f in json.load(open(R+'roads.json'))['features']:
    n=f['properties']['n']; g=P(shape(f['geometry'])); N[n].append(g)
from shapely.ops import unary_union
out=[]
for n,g in N.items():
    g=unary_union(g); k=[p for q,p in G if q.distance(g)<5]
    if len(k)>5: out.append((len(k),n,round(g.length)))
for o in sorted(out,reverse=True)[:40]: print(o)
f=J[0]; print(f['assets'].keys(), f['properties'].get('license'))
