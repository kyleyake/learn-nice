import sys,os,random; ROOT=__import__('os').environ['MINI']+'/verdi/'; a=sys.argv[sys.argv.index('--')+1:]; KEY,want=a[0],a[1]; q_=float(a[2]); H_=ROOT+f'st/{KEY}/'; sys.path[:0]=[__import__('os').environ['MINI']+'/blend',H_]; from common import *; from ax import *; import json,glob
PLN=json.load(open(H_+'plan.json')); CF=PLN['cfg']; hw=CF['hw']; LN=PLN['L']; XC=[x[0] for x in PLN['X']]
TREE=a[3] if len(a)>3 else 'leaf'
# seen as you see a model on a table: from above, a long lens, and a lens opening that is huge at this scale, so only a slice is sharp
import os as os_,json; ROOT_=__import__('os').environ['MINI']+'/verdi/'
VW=dict(hugo=dict(close=((101,.8,5.6),(113,7.4,2.6),42,(111.5,6.4,1.8),(66,26,46),(118,-2,3),2.1e6,66),eye=((70,-1.5,17),(121,.5,1.5),46,(116,0,2),(66,26,46),(118,-2,3),1.45e6,66),top=((58,30,52),(125,-3,0),44,(116,-1,5),(70,60,90),(122,0,3),2.5e6,42)),
 rivoli=dict(close=((19,-.9,6.),(31,-3.7,1.),46,(29.5,-3.6,1),(6,9,60),(40,-1,4),1.9e6,64),eye=((-3,-.4,11.5),(38,-1.1,3.4),40,(33,-3,3),(6,9,60),(40,-1,4),1.9e6,64),top=((-6,15,50),(52,-1,3),42,(46,1,8),(10,46,82),(50,0,4),2.0e6,46)),
 congres=dict(close=((20.5,-1.6,5.2),(31,3.,.9),44,(29.5,2.8,.7),(8,14,58),(42,-1,4),1.9e6,64),eye=((-4,1.2,12),(40,-1.2,2.),40,(35,-.5,1.5),(8,14,58),(42,-1,4),1.9e6,64),top=((-6,17,50),(54,-2,1),42,(46,-1,6),(10,46,82),(52,0,4),2.0e6,46)))[KEY]; VW.update(json.load(open(ROOT_+'shots.json')).get(KEY,{})); VW=VW[want]
AP=dict(close=.05,eye=.16 if KEY=='hugo' else .12,top=.2).get(want,.05)
eye,to,lens,foc,lf,lt,le,cone=VW; w,h=1300,1000; P=lambda t:tuple(at(*t)); sc=fresh(w,h,int(76*q_)); sc.cycles.denoising_prefilter='ACCURATE'; sc.render.resolution_percentage=int(os_.environ.get('PCT',100*min(1,.5+.5*q_))); sc.render.use_persistent_data=False
def load(fn,filt=None):
    with bpy.data.libraries.load(fn) as (x,y): y.objects=[o for o in x.objects if not filt or filt(o)]
    return [o for o in y.objects if o and o.type not in('LIGHT','CAMERA')]
[link(o) for b in sorted(glob.glob(H_+'b?.blend'))+[H_+'ground.blend'] for o in load(b)]
C=load(ROOT+'cars.blend',lambda n:n.startswith('CAR_')); C+=load(ROOT+'twos.blend',lambda n:n.startswith('CAR_')); PC=dict(hugo=[(.55,.52,.45),(.04,.12,.26),(.42,.03,.02),(.3,.4,.38),(.62,.4,.06),(.05,.05,.055)],rivoli=[(.45,.03,.02),(.05,.2,.11),(.58,.5,.33),(.06,.16,.3),(.62,.33,.02),(.36,.5,.42)],congres=[(.05,.2,.36),(.6,.57,.5),(.36,.5,.42),(.62,.36,.03),(.45,.04,.025),(.3,.3,.3)])[KEY]
KIND=dict(hugo=['brk','sal','coupe','mini','brk','old'],rivoli=['old','mini','pick','old','van','sal'],congres=['mini','coupe','van','mini','old','pick'])[KEY]; base={o['car']:o.data.materials[0] for o in C if o.get('body')}; PM={}
LEN=dict(bike=1.8,scoot=1.7,moto=2.1,coupe=3.95,pick=4.2,bus=7.2,mini=3.55,sal=4.25,brk=4.3,old=3.05,van=4.4); rng=random.Random(9)
def carat(k,s,off,rz=0,c=None,fin=None):
    c=c or rng.choice(PC); fin=rng.choice((1.7,1.7,1.7,1.,1.,1.,1.,.4,.4,0.)) if fin is None else fin; m=PM.get((k,c,fin))
    if not m: m=PM[(k,c,fin)]=base[k].copy(); m.node_tree.nodes['FIN'].outputs[0].default_value=fin; m.node_tree.nodes['COL'].outputs[0].default_value=(*c,1)
    e=link(bpy.data.objects.new('E',None)); e.location=at(s,off,0); e.rotation_euler=(0,0,hd(s)+math.pi+rz+rng.uniform(-.025,.025))
    for o in C:
        if o.get('car')==k:
            q=link(o.copy()); q.parent=e
            if o.get('body'): q.material_slots[0].link='OBJECT'; q.material_slots[0].material=m
TW=[(.3,.5,.42),(.6,.55,.42),(.42,.04,.025),(.05,.16,.3),(.5,.27,.03),(.06,.17,.1),(.62,.6,.55)]
ROW=dict(hugo=[(110.2,1,('scoot','scoot','moto','scoot')),(139,-1,('moto','scoot'))],rivoli=[(26.9,-1,('scoot','scoot','moto')),(53.5,1,('scoot','moto','scoot'))],congres=[(29,1,('moto','scoot'))])[KEY]
KEEP=dict(hugo=[(88.5,1,'brk',(.6,.38,.05)),(105.5,-1,'old',(.34,.5,.42)),(119.5,1,'mini',(.42,.03,.02)),(131,-1,'sal',(.55,.52,.45)),(150,1,'coupe',(.05,.14,.28)),(172,-1,'brk',(.3,.4,.38))],
 rivoli=[(23.,1,'sal',(.55,.48,.33)),(39.1,-1,'old',(.06,.2,.12)),(44.5,1,'pick',(.05,.17,.3)),(66.1,-1,'mini',(.45,.03,.02))],
 congres=[(21,1,'mini',(.6,.57,.5)),(43,1,'old',(.36,.5,.42)),(66,1,'van',(.55,.32,.04))])[KEY]
FI=dict(brk=1.7,old=1.,mini=1.7,sal=.4,coupe=0.,pick=1.7,van=1.)
for s,sd,k,c in KEEP: carat(k,s,sd*(hw-.93),0 if sd<0 or KEY!='hugo' else math.pi,c,FI[k])
n_=0
for s,sd,ks in ROW:
    for i,k in enumerate(ks): carat(k,s+i*.95+rng.uniform(-.08,.08),sd*(hw-1.02),-sd*math.pi/2+.42+rng.uniform(-.07,.07),TW[n_%7],rng.choice((0.,1.,1.7))); n_+=1
for s,o,rz,c in dict(hugo=[(107.4,7.9,1.35,(.4,.05,.03)),(126,-8.4,.2,(.05,.17,.1))],rivoli=[(30.2,-5.3,.05,(.05,.17,.3)),(41,4.9,3.1,(.4,.05,.03))],congres=[(33.5,-5.4,.1,(.4,.05,.03)),(24.5,5.6,3.05,(.3,.5,.42))])[KEY]: carat('bike',s,o,rz,c,1.)
if KEY=='hugo': carat('bus',150,-2.1,0,(.5,.045,.03),1.)      # one bus, stopped, nobody in it
SRC={}; CYP=bpy.data.materials.new('cypress'); CYP.use_nodes=True; CYP.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.12,.19,.06,1); CYP.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9
def put(k,s,off,sc_,rz,z=.12):
    if k not in SRC: SRC[k]=load(ROOT+f'tree_{TREE+k[-1] if k[:5]=="plane" else k}.blend' if k in('planea','planeb','clipped') else S+f'/lab/street/parts/{k}.blend')
    if k[:5]=='plane' and want=='eye' and s<eye[0]+27 : return
    e=link(bpy.data.objects.new('E',None)); e.location=at(s,off,z); e.rotation_euler=(0,0,hd(s)+rz); e.scale=(sc_,)*3; mp={o:link(o.copy()) for o in SRC[k]}
    if k=='brush':
        for c in mp.values():
            for q in c.material_slots:
                if q.material: q.link='OBJECT'; q.material=CYP
    for o,c in mp.items(): c.parent=mp.get(o.parent,e); c.matrix_parent_inverse=o.matrix_parent_inverse.copy() if o.parent in mp else mathutils.Matrix()
for k,s,o,z,r in json.load(open(H_+'plants.json')): put(k,s,o,z,r)
e_=enamel(); FG=['n_waiter','n_dress','n_coat','n_sailor','n_dress2','n_worker','n_suit']; r2=random.Random(4); e0=eye[0]; pw=dict(hugo=(6.2,10.6),rivoli=(4.4,5.2),congres=(5.1,5.9))[KEY]
MODE=os_.environ.get('MODE','more'); TH=load(ROOT+'things.blend',lambda n:n.startswith('TH_'))
def thing(k,s,o,rz=0,z=.13):
    e=link(bpy.data.objects.new('E',None)); e.location=at(s,o,z); e.rotation_euler=(0,0,hd(s)+rz)
    for q in TH:
        if q.get('thing')==k: c=link(q.copy()); c.parent=e
PEO=dict(hugo=[('n_dress',114.,9.2,150),('n_suit',98,-8.6,10),('n_worker',137,8.,200),('n_sailor',165,-7.8,30),('n_waiter',104.5,8.8,60),('n_coat',121,-7.4,350),('n_dress2',122.2,-7.1,170),('n_suit',128,9.6,100),('n_dress2',149,-9,80),('n_coat',154,8.4,280),('n_worker',91,8.3,20)],
 rivoli=[('n_coat',33.6,-5.,100),('n_dress2',47,4.8,250),('n_suit',70,-4.8,20),('n_waiter',37.6,-5.4,95),('n_dress',24.6,-6.6,60),('n_sailor',26.,-7.,240),('n_worker',44.5,-4.9,350),('n_suit',29,4.7,200),('n_dress',57,-5.1,170),('n_worker',61,4.7,30),('n_coat',18.6,4.8,130)],
 congres=[('n_dress',40.,-5.5,80),('n_suit',56,5.5,220),('n_worker',18.,-5.4,20),('n_waiter',62.6,5.6,180),('n_coat',26,-5.3,190),('n_sailor',36,5.7,10),('n_dress2',49,-5.4,260)])[KEY]
THG=dict(hugo=[('column',118.6,-6.9,.4),('cafe',131,9.2,.3),('cafe',133.4,9.7,1.4),('pram',123.4,-7.9,2.6),('suitcase',99,-8.1,.7),('planter',109.6,10.6,0),('planter',116.,10.6,0),('post',103,10.4,1.6)],
 rivoli=[('crates',35.6,-5.75,.05),('cafe',38.9,-5.0,.4),('cafe',41.2,-5.05,2.),('planter',30.,-5.75,0),('column',21.6,-8.2,.4),('suitcase',25.3,-6.2,.6),('pram',58.2,-4.8,.3),('ladder',50.4,5.55,1.6),('post',45.8,-5.5,0),('planter',24.,5.2,0),('crates',27.6,5.2,.2)],
 congres=[('crates',57.8,5.8,.1),('crates',60.2,5.8,-.1),('planter',22,-5.9,0),('post',30.5,-5.8,0),('suitcase',37.2,5.6,.5),('pram',50.2,-5.2,.4),('cafe',66,5.4,.4)])[KEY]
def stare(n_,s,o,s0,o0,z=.0,wob=0): a=at(s,o); b=at(s0,o0); figure(n_,at(s,o,z),math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))+90+wob,e_)
[thing(k,s,o,rz) for k,s,o,rz in THG]
if MODE[:3]!='cat': [figure(n_,at(s,o,.13),rz+math.degrees(hd(s))+90,e_) for n_,s,o,rz in PEO]
else:       # grandmother's footsteps: nobody is ever seen to move
    CR=[('n_coat',-1.),('n_dress',1.1),('n_suit',-2.6),('n_dress2',2.5),('n_waiter',.1),('n_worker',-4.9),('n_sailor',4.8),('n_suit',5.1),('n_coat',-5.2)]; r7=random.Random(3)
    for i,(n_,o) in enumerate(CR):
        if MODE=='cat1': s_=34+r7.uniform(0,5)+i*2.3; figure(n_,at(s_,(-1 if o<0 else 1)*4.9,.13),r7.uniform(0,360),e_)
        if MODE=='cat2': stare(n_,33+r7.uniform(-3,8),o*1.,eye[0],eye[1],.13 if abs(o)>4 else 0,r7.uniform(-6,6))
        if MODE=='cat3': stare(n_,eye[0]+(8.2+abs(o)*.55+r7.uniform(-.5,.9)),o*.8,eye[0],eye[1],.13 if abs(o*.8)>3.7 else 0)
if MODE=='hand':     # the shadow of whoever built the town
    c0=at(39,-11.5,0); ZR=20.; L0=np.array(P(lf)); u=np.array([math.cos(hd(30)),math.sin(hd(30))]); n2=np.array([-u[1],u[0]]); z_=26.; m0=bpy.data.materials.new('hand')
    def cap(a,b,ra,rb):
        a,b=np.array(a,float),np.array(b,float); d=b-a; g=math.atan2(d[1],d[0]); pts=[a+ra*np.array([math.cos(t),math.sin(t)]) for t in np.linspace(g+math.pi/2,g+3*math.pi/2,14)]+[b+rb*np.array([math.cos(t),math.sin(t)]) for t in np.linspace(g-math.pi/2,g+math.pi/2,14)]
        z_=36.; V_=[]
        for p in pts: gnd=np.array(c0[:2])+u*p[0]+n2*p[1]; w_=np.array([*gnd,ZR]); V_.append(tuple(w_+(L0-w_)*(z_-ZR)/(L0[2]-ZR)))
        me=bpy.data.meshes.new('cap'); me.from_pydata(V_,[],[tuple(range(len(V_)))]); me.materials.append(m0); q=link(bpy.data.objects.new('cap',me)); q.visible_camera=False; q.visible_glossy=False; q.visible_diffuse=False
    K=.92; [cap((a[0]*K,a[1]*K),(b[0]*K,b[1]*K),ra*K,rb*K) for a,b,ra,rb in(((-6,0),(3,.4),6.2,5.4),((-30,-3),(-7,0),4.4,4.6),((4,4.2),(15,7.2),1.7,1.15),((5,1.4),(18.5,2.2),1.75,1.2),((5,-1.6),(17.5,-2.8),1.7,1.15),((3.4,-4.2),(13,-7),1.45,1.),((-3,5),(5.5,12.5),2.,1.35))]
src=open(ROOT+'scene.py').read(); exec(src[src.index("bk=N('dark')"):src.index("l=bpy.data.lights.new('s'")].replace('(-75,-30,-1.25)','(*at(LN/2)[:2],-1.25)'))
l=bpy.data.lights.new('s','SPOT'); l.energy=le; l.color=(1,.9,.77); l.shadow_soft_size=(.008 if MODE=='hand' else .04)*np.linalg.norm(at(*lf)-at(*lt)); l.spot_size=math.radians(cone); l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=P(lf); o.rotation_euler=(V(P(lt))-V(P(lf))).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('soft','AREA'); l.size=60; l.energy=le*.009; l.color=(.9,.95,1); o=link(bpy.data.objects.new('soft',l)); o.location=(*at(lt[0])[:2],80); sc.view_settings.exposure=float(os_.environ.get('EXP',-.55)); sc.view_settings.look='AgX - Punchy'; cam(P(eye),P(to),lens,lens/1000/AP,P(foc)); shot(ROOT+f'mini/{KEY}_{want}{"_"+TREE if len(a)>3 else ""}{"_"+MODE if MODE!="more" else ""}.jpg')
