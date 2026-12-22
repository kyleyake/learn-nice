import sys,os,random; ROOT=__import__('os').environ['MINI']+'/verdi/'; a=sys.argv[sys.argv.index('--')+1:]; KEY,want=a[0],a[1]; q_=float(a[2]); H_=ROOT+f'st/{KEY}/'; sys.path[:0]=[__import__('os').environ['MINI']+'/blend',H_]; from common import *; from ax import *; import json,glob
PLN=json.load(open(H_+'plan.json')); CF=PLN['cfg']; hw=CF['hw']; LN=PLN['L']; XC=[x[0] for x in PLN['X']]
VW=dict(hugo=dict(eye=((93,1.6,3.0),(150,-1.2,7.2),26,(112,0,2),(66,26,40),(122,-2,3),1.75e6,74),top=((60,24,44),(128,-4,2),34,(118,0,4),(70,60,90),(125,0,3),2.6e6,62)),
 rivoli=dict(eye=((16,.9,2.7),(66,-.6,8.6),25,(34,0,2),(22,13,52),(52,-1,4),1.35e6,62),top=((4,14,46),(62,-1,2),33,(52,0,6),(10,46,82),(55,0,4),1.9e6,58)),
 congres=dict(car=((39.6,-.6,1.7),(33.4,1.35,.5),36,(34.,1.6,.8),(42,-8,28),(33,2,0),1.35e5,64),eye=((17,.8,2.9),(66,-1.0,7.),25,(34,0,2),(16,18,50),(52,-1,4),1.35e6,64),top=((4,16,46),(62,-2,2),33,(52,0,6),(10,46,82),(55,0,4),1.9e6,58)))[KEY][want]
eye,to,lens,foc,lf,lt,le,cone=VW; w,h=1300,1000; P=lambda t:tuple(at(*t)); sc=fresh(w,h,int(76*q_)); sc.cycles.denoising_prefilter='ACCURATE'; sc.render.resolution_percentage=int(100*min(1,.5+.5*q_)); sc.render.use_persistent_data=False
def load(fn,filt=None):
    with bpy.data.libraries.load(fn) as (x,y): y.objects=[o for o in x.objects if not filt or filt(o)]
    return [o for o in y.objects if o and o.type not in('LIGHT','CAMERA')]
[link(o) for b in sorted(glob.glob(H_+'b?.blend'))+[H_+'ground.blend'] for o in load(b)]
C=load(ROOT+'cars.blend',lambda n:n.startswith('CAR_')); PC=dict(hugo=[(.012,.012,.013),(.5,.49,.46),(.016,.03,.075),(.3,.3,.3),(.25,.014,.012),(.42,.38,.3)],rivoli=[(.3,.02,.014),(.05,.14,.09),(.52,.45,.32),(.02,.02,.022),(.32,.33,.33),(.55,.3,.02)],congres=[(.05,.2,.34),(.55,.53,.49),(.34,.47,.42),(.36,.37,.38),(.02,.02,.022),(.5,.13,.03)])[KEY]
KIND=dict(hugo=['brk','sal','sal','mini','brk'],rivoli=['old','mini','sal','old','van','mini'],congres=['mini','brk','van','mini','old'])[KEY]; base={o['car']:o.data.materials[0] for o in C if o.get('body')}; PM={}
LEN=dict(mini=3.55,sal=4.25,brk=4.3,old=3.05,van=4.4); rng=random.Random(9)
def carat(k,s,off,rz=0,c=None):
    c=c or rng.choice(PC); m=PM.get((k,c))
    if not m: m=PM[(k,c)]=base[k].copy(); m.node_tree.nodes['COL'].outputs[0].default_value=(*c,1)
    e=link(bpy.data.objects.new('E',None)); e.location=at(s,off,0); e.rotation_euler=(0,0,hd(s)+math.pi+rz+rng.uniform(-.025,.025))
    for o in C:
        if o.get('car')==k:
            q=link(o.copy()); q.parent=e
            if o.get('body'): q.material_slots[0].link='OBJECT'; q.material_slots[0].material=m
far=lambda s,o,d=9.5: np.linalg.norm(at(s,o)[:2]-at(*eye)[:2])>d or want=='top'
for sd in((-1,1) if KEY!='congres' else (1,)):
    s=4.
    while s<LN-4:
        k=rng.choice(KIND); l=LEN[k]; o=sd*(hw-1.0)
        if want=='car' and s<38: rng.random(); c_=[(.3,.02,.014),(.05,.2,.34),(.55,.53,.49)][min(2,max(0,int((s-20)//5.5)))]; k=['mini','sal','brk'][min(2,int((s-20)//5.5))] if s>20 else k; l=LEN[k]
        if all(abs(s+l/2-x)>14.5 for x in XC) and far(s+l/2,o) and rng.random()>.16: carat(k,s+l/2,o,0 if sd<0 or KEY!='hugo' else math.pi,c_ if want=='car' and 20<s<38 else None)
        s+=l+rng.uniform(.7,1.3)
dict(hugo=lambda:(carat('sal',133,-2.0),carat('old',121,1.8,math.pi)),rivoli=lambda:carat('old',52,.0,0,(.05,.14,.09)),congres=lambda:(carat('van',57,.6,0,(.55,.53,.49)),want=='car' and carat('old',33.2,-.75,0,(.34,.47,.42)))[0])[KEY]()
SRC={}
def put(k,s,off,sc_,rz,z=.12):
    if k not in SRC: SRC[k]=load(ROOT+f'tree_{k}.blend' if k in('planea','planeb','clipped') else S+f'/lab/street/parts/{k}.blend')
    if k[:5]=='plane' and np.linalg.norm(at(s,off)[:2]-at(*eye)[:2])<9 : return
    e=link(bpy.data.objects.new('E',None)); e.location=at(s,off,z); e.rotation_euler=(0,0,hd(s)+rz); e.scale=(sc_,)*3; mp={o:link(o.copy()) for o in SRC[k]}
    for o,c in mp.items(): c.parent=mp.get(o.parent,e); c.matrix_parent_inverse=o.matrix_parent_inverse.copy() if o.parent in mp else mathutils.Matrix()
for k,s,o,z,r in json.load(open(H_+'plants.json')): put(k,s,o,z,r)
e_=enamel(); FG=['n_waiter','n_dress','n_coat','n_sailor','n_dress2','n_worker','n_suit']; r2=random.Random(4); e0=eye[0]; pw=dict(hugo=(6.2,10.6),rivoli=(4.4,5.2),congres=(5.1,5.9))[KEY]
for i,s in enumerate(np.arange(5,LN-4,6.5)):
    s+=r2.uniform(-2,2)
    if abs(s-e0-18)<9 and want=='eye': continue
    o=r2.choice((-1,1))*r2.uniform(*pw); figure(FG[i%7],at(s,o,.13),r2.uniform(0,360),e_)
for n_,ds,o,rz in(('n_dress',17,pw[0]+.4,100),('n_suit',22,-pw[0]-.3,20),('n_coat',14,-pw[0]-.6,170)): figure(n_,at(e0+ds if want=='eye' else 50,o,.13),rz+math.degrees(hd(e0))+90,e_)
src=open(ROOT+'scene.py').read(); exec(src[src.index("bk=N('dark')"):src.index("l=bpy.data.lights.new('s'")].replace('(-75,-30,-1.25)','(*at(LN/2)[:2],-1.25)'))
l=bpy.data.lights.new('s','SPOT'); l.energy=le; l.color=(1,.9,.77); l.shadow_soft_size=.04*np.linalg.norm(at(*lf)-at(*lt)); l.spot_size=math.radians(cone); l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=P(lf); o.rotation_euler=(V(P(lt))-V(P(lf))).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('soft','AREA'); l.size=60; l.energy=le*.014; l.color=(.9,.95,1); o=link(bpy.data.objects.new('soft',l)); o.location=(*at(lt[0])[:2],80); sc.view_settings.exposure=-.1; cam(P(eye),P(to),lens,2.4,P(foc)); shot(ROOT+f'st/{KEY}_{want}.jpg')
