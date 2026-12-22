# real street -> footprints, crossings, kerbs, for the builder.  prep.py <key>
import sys,os; K=sys.argv[1]
CFG=dict(hugo=dict(n='Boulevard Victor Hugo',s=(520,790),rev=0,hw=4.4,face=17,far=36),
 rivoli=dict(n='Rue de Rivoli',s=(0,200),rev=0,hw=3.7,face=6,far=15),
 congres=dict(n='Rue du Congrès',s=(0,200),rev=0,hw=4.5,face=6.3,far=18))[K]
exec(open('pick.py').read().split('S=[]')[0].split('f=[f for')[0]); import numpy as np,random
from shapely.ops import unary_union,linemerge,substring; from shapely.geometry import LineString,Polygon; from shapely.geometry.polygon import orient
N={}
for f in json.load(open(R+'roads.json'))['features']: N.setdefault(f['properties']['n'],[]).append(P(shape(f['geometry'])))
g=linemerge(unary_union(N[CFG['n']])); g=max(g.geoms,key=lambda q:q.length) if hasattr(g,'geoms') else g; L=substring(g,*CFG['s']).simplify(.4); L=LineString([c[:2] for c in L.coords])
D='st/'+K+'/'; os.makedirs(D,exist_ok=True); json.dump([list(c) for c in L.coords],open(D+'axis.json','w'))
B=[]; ALL=[]
for f in json.load(open('bati.json'))['features']:
    q=P(shape(f['geometry'])); q=max(q.geoms,key=lambda z:z.area) if q.geom_type.startswith('Multi') else q; q=orient(Polygon([c[:2] for c in q.simplify(1.).exterior.coords])); h=f['properties'].get('hauteur') or 9; i=f['properties']['cleabs'][-6:]
    if q.distance(L)<CFG['far'] and q.area>25: ALL.append((i,q,h))
pt=lambda q:[[round(x,2),round(y,2)] for x,y,*_ in q.exterior.coords[:-1]]; ring=lambda q,d:pt(orient((lambda z:max(z.geoms,key=lambda t:t.area) if hasattr(z,'geoms') else z)(q.buffer(d,join_style=2,mitre_limit=2))))
json.dump([dict(id=i,p=pt(q),h=h) for i,q,h in ALL],open(D+'polys.json','w'))
def side(q): c=q.centroid; u=L.project(c); a,b=L.interpolate(max(0,u-1)),L.interpolate(min(L.length,u+1)); return u,(1 if (b.x-a.x)*(c.y-a.y)-(b.y-a.y)*(c.x-a.x)>0 else -1)
F=[dict(id=i,poly=pt(q),e1=ring(q,.62),e2=ring(q,1.3),h=h,cor=[],s=side(q)[0],sd=side(q)[1],a=q.area) for i,q,h in ALL if q.distance(L)<CFG['face']+(5 if K!='hugo' else 7) and h>5]
r=random.Random(7); TH=dict(
 hugo=[dict(t='belle',c='white',sh='cream',top='corn',g='rust',lines=1,bow=1),dict(t='belle',c='white',sh='grey',top='mans',g='rust',lines=1),dict(t='mod',c='white',aw='orange',top='flat',g='hedge',terr=1),dict(t='belle',c='cream',sh='grey',top='corn',g='stone',arch=1),dict(t='art',c='rosegrey',sh='cream',top='flat',g='stone',lines=1,terr=1)],
 rivoli=[dict(t='stone',c='gold',sh='straw',top='tile',g='rust',arch=1),dict(t='belle',c='gold',sh='straw',top='mans',g='rust',lines=1,bow=1),dict(t='stone',c='yellow',sh='green',top='eave',g='stone',bow=1),dict(t='belle',c='yellow',sh='straw',top='tile',g='shop',shop='green',lines=1,awn='orange')],
 congres=[dict(t='mod',c='grey',aw='none',top='flat',g='plain',green=1),dict(t='art',c='white',sh='green',top='flat',g='plain'),dict(t='pop',c='rose',sh='sky',top='tile',g='shop',shop='sky',awn='navy'),dict(t='belle',c='rose',sh='sky',top='corn',g='rust',lines=1)])[K]
SP={}; last={1:-1,-1:-2}
F.sort(key=lambda o:o['s'])
for o in F:
    j=(last[o['sd']]+1)%len(TH); last[o['sd']]=j; SP[o['id']]=dict(TH[j]); 
    if o['h']<9: SP[o['id']].update(t='low',arch=1,top='corn',bal=1); SP[o['id']].pop('bow',0)
sg={'hugo':['HÔTEL','PHARMACIE'],'rivoli':['LIBRAIRIE','FLEURS','CAFÉ'],'congres':['POISSONNERIE','TABAC','PRESSING']}[K]
for o in F:
    s=SP[o['id']]
    if s.get('g')=='shop' and sg: s['sign']=sg.pop(0)
json.dump(F,open(D+'front.json','w')); json.dump(SP,open(D+'spec.json','w')); json.dump({i:dict(red=.6,c=[173,128,108]) for i in SP},open(D+'roofc.json','w'))
X=[];DR={}; RD=[L.buffer(CFG['hw'],cap_style=2)]
for n,v in N.items():
    if n==CFG['n'] or n.startswith('Voie'): continue
    v=unary_union(v)
    if v.distance(L)<1.5:
        c=v.intersection(L).centroid if v.intersects(L) else L.interpolate(L.project(v.interpolate(v.project(L.interpolate(L.length/2)))))
        c=L.interpolate(L.project(Point(min([p for q in (v.geoms if hasattr(v,'geoms') else [v]) for p in q.coords],key=lambda p:Point(p).distance(L))))) if c.is_empty else c
        X.append((round(L.project(c),1),n)); w=v.intersection(c.buffer(70)); RD.append(w.buffer(3.8 if 'Hugo' not in n else 5.6,cap_style=2))
bu=unary_union([q for _,q,_ in ALL]); road=unary_union(RD).buffer(3,join_style=1).buffer(-3,join_style=1).difference(bu.buffer(1.0)).buffer(-.4).buffer(.4)
base=unary_union([L.buffer(CFG['face']+12,cap_style=2)]+[b.buffer(1) for i,b,_ in ALL if i in SP]).buffer(14,join_style=2).buffer(-13,join_style=2); road=road.intersection(base); pave=base.difference(road)
pg=lambda g:[[[[round(a,3),round(b,3)] for a,b,*_ in r.coords[:-1]] for r in [q.exterior,*q.interiors]] for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1]
json.dump(dict(pave=pg(pave),road=pg(road),base=pg(base),X=sorted(X),bu=pg(bu),cfg=CFG,L=L.length),open(D+'plan.json','w')); print(K,round(L.length),sorted(X)); print([(o['id'],round(o['s']),o['sd'],round(o['h']),SP[o['id']]['t'],round(o['a'])) for o in F])
