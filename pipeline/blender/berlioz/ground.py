import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *; from ax import *
studio(800,800,16); PLN=json.load(open(H_+'/plan.json')); stone=plaster('kerb',(.4,.38,.34)); line=inkmat('line',(.62,.6,.54)); iron=flat('iron2',(.045,.06,.055),.5,.2,use=False); milk=flat('milk',(.6,.57,.5),.4,use=False); wall=plaster('wall',(.5,.42,.32)); rail_=flat('fence',(.06,.12,.08),.55,use=False)
def gm(name,c1,c2,joint=None):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; n=t.nodes; b=n['Principled BSDF']; L=t.links.new; co=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,-.1); mp.vector_type='POINT'; L(co.outputs['Position'],mp.inputs[0])
    def nz(sc,d=6): q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=d; L(mp.outputs[0],q.inputs['Vector']); return q
    a,f=nz(.35),nz(14,8); r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=(*c1,1); r.color_ramp.elements[1].color=(*c2,1); L(a.outputs[0],r.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.55; L(r.outputs[0],mx.inputs[6]); r2=n.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.3; r2.color_ramp.elements[1].position=.62; r2.color_ramp.elements[0].color=(.35,.33,.3,1); L(f.outputs[0],r2.inputs[0]); L(r2.outputs[0],mx.inputs[7]); out=mx.outputs[2]; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.02; L(f.outputs[0],bp.inputs['Height'])
    if joint:
        k=n.new('ShaderNodeTexBrick'); k.inputs['Scale'].default_value=1; k.inputs['Brick Width'].default_value=joint[0]; k.inputs['Row Height'].default_value=joint[1]; k.inputs['Mortar Size'].default_value=.02; k.inputs['Mortar Smooth'].default_value=.5; k.inputs['Color1'].default_value=(1,1,1,1); k.inputs['Color2'].default_value=(.74,.73,.7,1); k.inputs['Mortar'].default_value=(.3,.27,.23,1); wv=n.new('ShaderNodeVectorMath'); wv.operation='MULTIPLY_ADD'; wn=nz(.8,3); L(wn.outputs[1],wv.inputs[0]); wv.inputs[1].default_value=(.16,.16,0); L(mp.outputs[0],wv.inputs[2]); L(wv.outputs[0],k.inputs['Vector']); m2=n.new('ShaderNodeMix'); m2.data_type='RGBA'; m2.blend_type='MULTIPLY'; m2.inputs[0].default_value=.8; L(out,m2.inputs[6]); L(k.outputs[0],m2.inputs[7]); out=m2.outputs[2]
    L(out,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.92; L(bp.outputs[0],b.inputs['Normal']); return m
def poly(name,P,z0,z1,mat):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=(z1-z0)/2
    for q in P:
        for r in q: s=c.splines.new('POLY'); s.points.add(len(r)-1); [setattr(s.points[i],'co',(x,y,0,1)) for i,(x,y) in enumerate(r)]; s.use_cyclic_u=True
    o=link(bpy.data.objects.new(name,c)); o.location=(0,0,(z0+z1)/2); c.materials.append(mat); return o
def asphalt():       # rolled tar: grit in it, wheel tracks polished paler, old cuts filled in darker, cracks run with pitch
    m=N('asphalt'); co=m.n('ShaderNodeNewGeometry').outputs['Position']; no=lambda sc,d=5,r=.6:grain(m,(sc,sc,sc),d,r,co); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=38.; m.l(co,v.inputs['Vector']); hs=m.n('ShaderNodeSeparateColor'); m.l(v.outputs['Color'],hs.inputs[0])
    c=m.mix(1.,m.ramp(no(.16,4),(.32,(.085,.083,.08)),(.68,(.15,.146,.138))),m.ramp(hs.outputs[0],(.0,(.74,)*3),(1.,(1.26,1.25,1.22))),'MULTIPLY'); c=m.mix(1.,c,m.ramp(no(1.3,6,.7),(.3,(.72,)*3),(.7,(1.15,)*3)),'MULTIPLY')
    q=m.n('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=.7; q.inputs['Detail'].default_value=7; m.l(co,q.inputs['Vector']); sc=m.n('ShaderNodeVectorMath',operation='SCALE'); m.l(q.outputs[1],sc.inputs[0]); sc.inputs['Scale'].default_value=2.4; ad=m.n('ShaderNodeVectorMath',operation='ADD'); m.l(co,ad.inputs[0]); m.l(sc.outputs[0],ad.inputs[1]); vo=m.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=.13; m.l(ad.outputs[0],vo.inputs['Vector']); ck=m.math('MULTIPLY',m.ramp(vo.outputs[0],(.0022,(1,1,1)),(.004,(0,0,0))),m.ramp(no(.12,2),(.54,(0,0,0)),(.57,(1,1,1)))); c=m.mix(ck,c,(.022,.02,.018,1))
    m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.86,Specular_IOR_Level=.3); m.bump(v.outputs['Distance'],-.5,.012); return m.m
def paving():     # cast slabs, scored in squares, no two the same grey; gum, damp and dust
    m=N('paving'); pos=m.n('ShaderNodeNewGeometry').outputs['Position']; mp=m.n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,-.1); m.l(pos,mp.inputs[0]); co=mp.outputs[0]; no=lambda sc,d=5,r=.6:grain(m,(sc,sc,sc),d,r,co)
    k=m.n('ShaderNodeTexBrick'); k.offset=0.; [setattr(k.inputs[a],'default_value',b) for a,b in(('Scale',1),('Brick Width',.62),('Row Height',.62),('Mortar Size',.011),('Mortar Smooth',.25),('Color1',(.8,.8,.8,1)),('Color2',(1.12,1.1,1.06,1)),('Mortar',(.4,.37,.33,1)))]; wv=m.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); wn=m.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=.5; m.l(co,wn.inputs['Vector']); m.l(wn.outputs[1],wv.inputs[0]); wv.inputs[1].default_value=(.1,.1,0); m.l(co,wv.inputs[2]); m.l(wv.outputs[0],k.inputs['Vector'])
    c=m.mix(1.,m.ramp(no(.2,4),(.3,(.3,.275,.235)),(.7,(.42,.39,.335))),k.outputs[0],'MULTIPLY'); c=m.mix(1.,c,m.ramp(no(1.6,6,.7),(.3,(.7,.69,.67)),(.65,(1.1,)*3)),'MULTIPLY'); c=m.mix(1.,c,m.ramp(no(45,3),(.3,(.84,)*3),(.7,(1.1,)*3)),'MULTIPLY'); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.7; m.l(co,v.inputs['Vector']); c=m.mix(m.ramp(v.outputs['Distance'],(.05,(.55,)*3),(.075,(0,0,0))),c,(.11,.1,.09,1))
    m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.9,Specular_IOR_Level=.25); m.bump(k.outputs[1],-.5,.012,m.bump(no(40,4),.3,.008)); return m.m
road_=poly('road',PLN['base'],-1.2,0,asphalt()); poly('pave',PLN['pave'],-.1,.13,paving())
bd=poly('board',PLN['base'],-1.24,-.16,flat('board',(.05,.032,.022),.6,use=False)); bd.data.offset=.15
from mathutils import geometry
def inp(P,x,y):
    c=False
    for q in P:
        for r in q:
            for i in range(len(r)): (a,b),(d,e)=r[i],r[(i+1)%len(r)]; c^=((b>y)!=(e>y)) and x<(d-a)*(y-b)/((e-b) or 1e-9)+a
    return c
def kerb(o,e,n,w,c):      # one block of granite, front edge eased, bedded a hair off its neighbour
    t=.15+G(.004); k=.022; q=G(.004); P=[(.006,-.02),(w-.006,-.02)]; V_=[]
    for z,i in((-.02,0.),(t-.03,0.),(t,.03),(t,.3),(-.02,.3)): V_+=[o+e*.007+n*(i+q)+A3(0,0,z),o+e*(w-.007)+n*(i+q)+A3(0,0,z)]
    bag(stone).add(V_,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(4)]+[(0,2,4,6,8),(1,9,7,5,3)],np.array(V_),(1,1,1,1),(*c,1),(.5,.5,0))
for q in PLN['road']:       # kerbs: single stones
    for r in q:
        for i in range(len(r)):
            a,b=A3(*r[i],0),A3(*r[(i+1)%len(r)],0); l=np.linalg.norm(b-a)
            if l<.05: continue
            e=(b-a)/l; m=(a+b)/2; nn=A3(-e[1],e[0],0); sd=1 if inp(PLN['pave'],*(m+nn*.2)[:2]) else -1
            if not inp(PLN['pave'],*(m+nn*.2*sd)[:2]): continue
            u=0
            while u<l-.02: w=min(UR(.75,1.05),l-u); w=l-u if l-u-w<.3 else w; g=UR(.85,1.15); kerb(a+e*u,e,nn*sd,w,(.5*g,.475*g,.42*g)); u+=w
def paint(s,off,w,l,rz=None):
    c=at(s,off,.006); h=hd(s) if rz is None else rz; u=A3(math.cos(h),math.sin(h),0); v=A3(-u[1],u[0],0); K=5; V_=[c+u*(l*(i/K-.5)+(G(.03) if i in(0,K) else 0))+v*(w*(j-.5)+G(.012)) for i in range(K+1) for j in(0,1)]; bag(line).add(V_,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(K)],np.array(V_)+UR(0,30),(1,1,1,1),NOW,(.5,.5,0))
from mathutils import geometry
patchm=flat('patch',(.052,.05,.048),.9,.5,use=False); green=plaster('greenp',(.1,.1,.1)); castiron=flat('castiron',(.085,.08,.075),.5,.4,use=False,Metallic=.5); granite=plaster('granite',(.4,.38,.34)); white=plaster('ribbed',(.5,.48,.44))
fl=lambda c,h,u,v,z=.006:A3(c[0],c[1],0)+A3(math.cos(h),math.sin(h),0)*u+A3(-math.sin(h),math.cos(h),0)*v+A3(0,0,z)
def quad(m,c,h,P,col=(1,1,1),z=.006): V_=[fl(c,h,u,v,z) for u,v in P]; bag(m).add(V_,[tuple(range(len(P)))],np.array(V_)+7.,(1,1,1,1),(*col,1),(.5,.5,0))
NB=[0]
def bar(m,c,h,p,q,w,col=(1,1,1),z=.007): p,q=np.array(p,float),np.array(q,float); e=(q-p)/np.linalg.norm(q-p); (w<.075) and (p:=p-e*w*.35,q:=q+e*w*.35); n_=np.array([-e[1],e[0]])*w/2; NB[0]+=1; quad(m,c,h,[p-n_,q-n_,q+n_,p+n_],col,z+(NB[0]%40)*.00012*(w<.075))
def arrow(c,h,s=1.): bar(line,c,h,(-1.5*s,0),(.5*s,0),.16*s); quad(line,c,h,[(.45*s,-.42*s),(1.5*s,0),(.45*s,.42*s)],z=.007)
def bike(c,h,s=1.):      # the painted bicycle, seen from the saddle
    th=np.linspace(0,2*math.pi,15)
    for y in(-.55,.55): [bar(line,c,h,(.32*math.cos(a)*s,(y+.32*math.sin(a))*s),(.32*math.cos(b)*s,(y+.32*math.sin(b))*s),.07*s) for a,b in zip(th,th[1:])]
    for p,q in(((0,-.55),(.45,-.3)),((.45,-.3),(.45,.3)),((0,0),(.45,.3)),((0,0),(.45,-.3)),((0,-.55),(0,0)),((0,.55),(.68,.3)),((.68,.3),(.7,.12)),((.45,-.3),(.6,-.34)),((.6,-.48),(.6,-.2))): bar(line,c,h,(p[0]*s,p[1]*s),(q[0]*s,q[1]*s),.065*s)
def cover(c,h,r=.36,z=.0):
    turned(castiron,A3(c[0],c[1],z-.02),A3(c[0],c[1],z+.012),[(0,r*1.12),(1,r*1.12)],M=22); turned(iron,A3(c[0],c[1],z),A3(c[0],c[1],z+.016),[(0,r*1.02),(1,r*1.02)],M=22); turned(castiron,A3(c[0],c[1],z),A3(c[0],c[1],z+.021),[(0,r*.96),(1,r*.96)],M=22); [bar(iron,c,h,(x,-math.sqrt(max(.001,(r*.86)**2-x*x))),(x,math.sqrt(max(.001,(r*.86)**2-x*x))),.028,z=z+.024) for x in np.linspace(-r*.75,r*.75,7)]
XD={n_:(s0,PLN['DR'].get(n_,[])) for s0,n_ in PLN['X']}
for n_,(s0,dr) in XD.items():
    if not 20<s0<540: continue
    for d in(-9.2,9.2): [paint(s0+d,o,.5,2.7) for o in np.arange(-3.3,3.4,1.)]
    for sd in(-1,1):      # ribbed paving and posts where people cross
        for d in(-9.2,9.2):
            c=at(s0+d,sd*4.45,.135); h=hd(s0); [quad(white,c,h,[(x-.27,-.27),(x+.27,-.27),(x+.27,.27),(x-.27,.27)],(.6,.58,.53),.004+.13*0) for x in np.arange(-1.2,1.3,.58)]
            V=[fl(c,h,x,y,.137) for x in np.arange(-1.4,1.45,.12) for y in(-.18,0,.18)]; [turned(white,p,p+A3(0,0,.022),[(0,.035),(1,.026)],wash=(.6,.58,.53,1),M=6) for p in V]
            for e in(-1.75,1.75): p=at(s0+d+e,sd*4.2,.12); turned(iron,p,p+A3(0,0,1.),[(0,.05),(.86,.05),(.87,.062),(.96,.062),(1,.03)],M=9)
    for dx,dy in dr:
        L_=math.hypot(dx,dy); h=math.atan2(dy,dx); c=at(s0); [quad(line,c,h,[(9.2-1.35,k-.25),(9.2+1.35,k-.25),(9.2+1.35,k+.25),(9.2-1.35,k+.25)]) for k in np.arange(-3.3,3.4,1.)]
        if n_ in('Rue Verdi','Rue Rossini'):      # the cycle lane runs against the one-way traffic
            w=float(dx)<0; sd=(-1 if w else 1)*1; y0=sd*1.05
            for u in np.arange(11.3,40,1.5): [bar(line,c,h,(u,y0+e),(u+.75,y0+e),.1) for e in(-.75,.75)]
            for u in(11.2,24.): quad(green,c,h,[(u,y0-.68),(u+4.6,y0-.68),(u+4.6,y0+.68),(u,y0+.68)],(.075,.17,.1),.004)
            cc=fl(c,h,14.6,y0); bike(cc,h+(math.pi/2 if w else -math.pi/2)+math.pi*0,.85); arrow(fl(c,h,12.6,y0),h+(math.pi if w else 0),.62); arrow(fl(c,h,17.5,y0),h+(math.pi if w else 0),.62); bike(fl(c,h,27.,y0),h+(math.pi/2 if w else -math.pi/2),.85)
XS=[x[0] for x in PLN['X']]; free=lambda s,m: 18<s<540 and all(abs(s-x)>m for x in XS)
for s in np.arange(16,542,.62):       # parking bays: a dotted line, a tick between cars
    if free(s,13): [bar(line,at(s,sd*1.95+G(.01)),hd(s),(-.15+G(.01),0),(.15+G(.01),0),.1) for sd in(-1,1)]
for s in np.arange(20,540,5.3):
    if free(s,13): [bar(line,at(s,sd*2.5),hd(s),(0,-.55),(0,.55),.1) for sd in(-1,1)]
for s0 in XS: 13<s0<520 and arrow(at(s0+13.5),hd(s0+13.5),1.05)
rg=random.Random(4)
for s in np.arange(24,536,17): cover(at(s+rg.uniform(-4,4),rg.choice((-.9,.6,1.2))),hd(s))
for _ in range(34):      # trenches dug and filled
    s=rg.uniform(20,535); o=rg.uniform(-1.6,1.6); a_,b_=rg.uniform(1.,6.),rg.uniform(.5,1.3); quad(patchm,at(s,o),hd(s)+rg.uniform(-.03,.03),[(-a_/2,-b_/2),(a_/2,-b_/2+rg.uniform(-.1,.1)),(a_/2,b_/2),(-a_/2,b_/2)],z=.0035)
for s in np.arange(22,538,9.5):       # gully grates by the kerb, covers in the pavement
    if not free(s,11): continue
    sd=rg.choice((-1,1)); c=at(s,sd*3.6); h=hd(s); quad(castiron,c,h,[(-.36,-.2),(.36,-.2),(.36,.2),(-.36,.2)],z=.01); [bar(iron,c,h,(x,-.16),(x,.16),.035,z=.014) for x in np.linspace(-.3,.3,8)]
    c=at(s+rg.uniform(-3,3),-sd*4.75); w=rg.choice((.3,.42)); quad(castiron,c,h,[(-w,-.25),(w,-.25),(w,.25),(-w,.25)],z=.136); quad(granite,c,h,[(-w+.04,-.21),(w-.04,-.21),(w-.04,.21),(-w+.04,.21)],(.3,.285,.25),z=.139)
for s0,sd,k in((112,1,5),(404,-1,0),(262,-1,3),(500,-1,3)):      # hoops for bicycles
    for i in range(k): c=at(s0-i*1.1,sd*3.2); h=hd(s0); tube(chr_:=bpy.data.materials.get('fence') or iron,[c+A3(math.cos(h+1.57),math.sin(h+1.57),0)*y+A3(0,0,z) for y,z in((-.4,0),(-.4,.62),(-.32,.76),(-.2,.8),(.2,.8),(.32,.76),(.4,.62),(.4,0))],.028,7)
# street lamps: bent wire masts
for i,s in enumerate(np.arange(30,540,27)):
    if not free(s,10): continue
    sd=1 if i%2 else -1; b=at(s,sd*4.35,.12); n_=(at(s,0)-at(s,sd*1.))[:3]; q=[b+A3(0,0,z)+n_*o for z,o in((0,0),(3,.02),(6,.05),(7.2,.2),(7.8,.7),(8.0,1.3))]; tube(iron,dense(q,.3),.055,7); turned(iron,b,b+A3(0,0,1.),[(0,.13),(.1,.12),(.9,.08),(1,.06)],M=10); turned(iron,q[-1]+A3(0,0,.02),q[-1]+A3(0,0,-.2),[(0,.1),(.3,.25),(1,.27)],M=12); blob(milk,q[-1]+A3(0,0,-.22),.18)
# front gardens: low wall, railing
def fence(s0,s1,off,gap):
    s=s0
    while s<s1:
        e=min(s+2.4,s1)
        if not gap[0]<(s+e)/2<gap[1]:
            a,b=at(s,off),at(e,off); [stick(wall,a+A3(0,0,z),b+A3(0,0,z),.3,h,(0,0,1),wash=(.5,.4,.26,1)) for z,h in((.45,.72),(.85,.1))]
            for t in np.arange(0,1,.07): p=a+(b-a)*t; tube(rail_,[p+A3(0,0,.85),p+A3(0,0,1.75+G(.01))],.016,5)
            for z in(1.0,1.65): tube(rail_,[a+A3(0,0,z),b+A3(0,0,z)],.022,5)
        s=e
fence(131.5,190,6.3,(145,148)); fence(286,308,-6.5,(296,299)); fence(468,479,6.3,(477,480)); fence(478,487.5,-5.9,(0,1))
for s,o in((417,-5),(116,4.9),(265,-5),(377,-5),(531,-5),(505,5)): c=at(s,o*.93,.12); turned(iron,c,c+A3(0,0,.9),[(0,.2),(.1,.22),(.9,.25),(1,.25)],M=14)
flush(False); bpy.ops.wm.save_as_mainfile(filepath=H_+'/ground.blend'); print('SHOT ground')
