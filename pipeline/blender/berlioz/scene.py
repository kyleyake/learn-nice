import sys,os,random; sys.path[:0]=['/private/tmp/claude-502/s/977834780994/scratchpad/blend','/private/tmp/claude-502/s/977834780994/scratchpad/verdi']; from common import *; from ax import *; import json
H_=S+'/verdi/'; a=sys.argv[sys.argv.index('--')+1:]; want=a[0]; q_=float(a[1]); OUT=a[2] if len(a)>2 else H_+want+'.jpg'
#  eye(s,off,z)  target(s,off,z)  lens  f  focus(s,off,z)  size  lamp from(s,off,z) at(s,off,z)  energy cone  groups
VW=dict(
 bike=((384,1.5,6.2),(394.5,-16,0),30,2.2,(391,-9,0),(1300,1000),(372,20,40),(392,-12,0),6.5e5,64,'345'),
 roof=((372,-30,48),(402,-6,18),46,2.2,(402,-7,22),(1400,1000),(352,-62,82),(400,-6,14),1.25e6,50,'345'),
 car=((385.6,-9.6,3.1),(392.6,-22.,.4),36,2.2,(391,-18.5,.8),(1300,900),(374,14,36),(391,-20,0),7.5e5,64,'345'),
 long=((690,60,205),(300,3,0),60,5.,(330,0,8),(1000,1500),(420,200,260),(300,0,4),1.9e7,100,'012345'),
 verdi=((362,1.3,2.6),(412,-3.8,9.3),27,2.2,(396,-4,3),(1200,1100),(340,9,44),(408,-3,5),1.15e6,66,'345'),
 boul=((417.5,5.2,3.2),(424.2,-5,3.4),30,1.4,(423,-3.5,2),(1300,1000),(417,30,23),(424,-5,3.2),2.1e5,58,'45'),
 low=((66.5,3.0,3.3),(50.5,-6,6.0),28,1.6,(54,-5,3),(1300,1000),(84,15,34),(50,-3,4),2.5e5,62,'01'),
 top=((452,13,50),(385,-1,2),36,2.4,(396,-3,6),(1500,1100),(440,50,80),(390,-1,4),1.45e6,58,'345'))
eye,to,lens,f,foc,(w,h),lf,lt,le,cone,grp=VW[want]; P=lambda t:tuple(at(*t)); sc=fresh(w,h,int(72*q_)); sc.cycles.denoising_prefilter='ACCURATE'; sc.render.resolution_percentage=int(100*min(1,.5+.5*q_)); sc.render.use_persistent_data=False
def load(fn,filt=None):
    with bpy.data.libraries.load(fn) as (x,y): y.objects=[o for o in x.objects if not filt or filt(o)]
    return [o for o in y.objects if o and o.type not in('LIGHT','CAMERA')]
for g in grp: [link(o) for o in load(H_+f'b{g}.blend')]
[link(o) for o in load(H_+'ground.blend')]
near=lambda s,pad=60: min(eye[0],to[0])-pad<s<max(eye[0],to[0])+pad if want!='long' else True
# cars, parked nose to tail with gaps
C=load(H_+'cars.blend',lambda n:n.startswith('CAR_')); PC=[(.33,.014,.01),(.55,.47,.32),(.045,.17,.3),(.05,.15,.08),(.02,.02,.022),(.6,.33,.02),(.42,.405,.36),(.012,.03,.1),(.16,.3,.29),(.3,.02,.015)]; PM=[]
base=next(o for o in C if o.get('body')).data.materials[0]
for c in PC: m=base.copy(); m.node_tree.nodes['COL'].outputs[0].default_value=(*c,1); PM.append(m)
rng=random.Random(5); XS=[123.6,277,390.6]
for sd in(-1,1):
    s=22.
    while s<538:
        k=rng.choice(['mini','mini','sal','van','mini','sal']); s+=rng.uniform(4.6,5.6)
        if rng.random()<.5: s+=rng.choice((4,8,11,15))
        if any(abs(s-x)<14.5 for x in XS) or not near(s): continue
        if want in('verdi','boul') and np.linalg.norm(at(s,sd*2.9)[:2]-at(*eye)[:2])<11: continue
        if want=='boul' and sd<0 and 419<s<428: continue
        e=link(bpy.data.objects.new('E',None)); e.location=at(s,sd*2.88+rng.uniform(-.08,.08),0); e.rotation_euler=(0,0,hd(s)+math.pi+rng.uniform(-.03,.03)); m=rng.choice(PM)
        for o in C:
            if o.get('car')==k:
                c=link(o.copy()); c.parent=e; 
                if o.get('body'): c.material_slots[0].link='OBJECT'; c.material_slots[0].material=m
DR=json.load(open(H_+'plan.json')); SX=dict((n,s) for s,n in DR['X'])
for n_ in('Avenue Georges Clemenceau','Rue Rossini','Rue Verdi'):      # and round the corners
    s0=SX[n_]; 
    if not near(s0): continue
    for dx,dy in DR['DR'][n_]:
        h=math.atan2(dy,dx); c0=at(s0)
        for sd in(-1,1):
            u=16.5
            while u<40:
                k=rng.choice(['mini','sal','van']); e=link(bpy.data.objects.new('E',None)); e.location=(c0[0]+math.cos(h)*u-math.sin(h)*sd*2.95,c0[1]+math.sin(h)*u+math.cos(h)*sd*2.95,0); e.rotation_euler=(0,0,(h if dx<0 else h+math.pi)+rng.uniform(-.02,.02)); m=rng.choice(PM); u+=rng.uniform(4.7,5.6)+(5 if rng.random()<.25 else 0)
                for o in C:
                    if o.get('car')==k:
                        c=link(o.copy()); c.parent=e
                        if o.get('body'): c.material_slots[0].link='OBJECT'; c.material_slots[0].material=m
# greenery, from the garden pieces
SRC={}
def put(k,s,off,rz=0,sc_=1,z=.1):
    if not near(s): return
    if k not in SRC: SRC[k]=load(S+f'/lab/street/parts/{k}.blend')
    e=link(bpy.data.objects.new('E',None)); e.location=at(s,off,z); e.rotation_euler=(0,0,hd(s)+rz); e.scale=(sc_,)*3; mp={o:link(o.copy()) for o in SRC[k]}
    for o,c in mp.items():
        c.parent=mp.get(o.parent,e); c.matrix_parent_inverse=o.matrix_parent_inverse.copy() if o.parent in mp else mathutils.Matrix()
for s in range(133,190,3):
    if not 143<s<150: put('hedge',s,7.4,rng.uniform(-.1,.1),1.15)
for s in range(288,308,3): put('hedge',s,-7.4,rng.uniform(-.1,.1),1.1)
put('palm',472.5,9.,.5,1.5); put('palm',482.,-8.,2,1.4); put('brush',470,7.6,1,1.1); put('brush',484.6,-7.3,2,1.1); put('sponge',331,7.6,0,1.5); put('palm',117.5,9.2,1,1.0) if 0 else None
# people: still, going about nothing in particular
e_=enamel(); FG=['n_waiter','n_dress','n_coat','n_sailor','n_dress2','n_worker','n_suit']; r2=random.Random(11)
PPL=[('n_dress',421.2,-4.35,100),('n_coat',426.4,-4.5,-60),('n_worker',400.6,-4.7,170),('n_suit',399.2,-4.3,20),('n_dress2',382.4,-1.6,90),('n_sailor',381.6,.4,200),('n_waiter',423.9,-4.5,95),('n_dress',52.2,-4.5,160),('n_suit',46.6,-4.3,20),('n_sailor',58.4,-4.6,75),('n_coat',397.6,4.7,10)]+[(r2.choice(FG),r2.uniform(20,540),r2.choice((-1,1))*r2.uniform(4.3,5.1),r2.uniform(0,360)) for _ in range(46)]
for n_,s,o,rz in PPL:
    if near(s,45) and not any(abs(s-x)<4 for x in XS if (n_,s) not in(('n_dress2',382.4),)): figure(n_,at(s,o,.0 if abs(o)<3.9 else .13),rz+math.degrees(hd(s))+90,e_)
bk=N('dark'); bk.set(Base_Color=(.014,.011,.009,1),Roughness=1,Specular_IOR_Level=0); plane(1500,1500,bk.m,(-75,-30,-1.25))
W_=sc.world.node_tree.nodes['Background']; nt=sc.world.node_tree; lp=nt.nodes.new('ShaderNodeLightPath'); mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.95,.95,.97,1); mx.inputs[7].default_value=(.02,.017,.015,1); nt.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); # a softbox over the table that only reflections see
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0])
def mr(o,a,b): r=nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=a; r.inputs[2].default_value=b; nt.links.new(o,r.inputs[0]); return r.outputs[0]
def mu(a,b):
    r=nt.nodes.new('ShaderNodeMath'); r.operation='MULTIPLY'; nt.links.new(a,r.inputs[0])
    if isinstance(b,(int,float)): r.inputs[1].default_value=b
    else: nt.links.new(b,r.inputs[1])
    return r.outputs[0]
bx_=mu(mr(sx.outputs[2],.34,.4),mr(sx.outputs[2],.8,.72)); cb=nt.nodes.new('ShaderNodeCombineColor'); v_=nt.nodes.new('ShaderNodeMath'); v_.operation='ADD'; nt.links.new(mu(bx_,15.),v_.inputs[0]); v_.inputs[1].default_value=.25; [nt.links.new(v_.outputs[0],cb.inputs[i]) for i in range(3)]
gm=nt.nodes.new('ShaderNodeMix'); gm.data_type='RGBA'; gm.clamp_result=False; nt.links.new(lp.outputs['Is Glossy Ray'],gm.inputs[0]); nt.links.new(mx.outputs[2],gm.inputs[6]); nt.links.new(cb.outputs[0],gm.inputs[7]); nt.links.new(gm.outputs[2],W_.inputs[0]); W_.inputs[1].default_value=.3
l=bpy.data.lights.new('s','SPOT'); l.energy=le; l.color=(1,.9,.77); l.shadow_soft_size=.045*np.linalg.norm(at(*lf)-at(*lt)); l.spot_size=math.radians(cone); l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=P(lf); o.rotation_euler=(V(P(lt))-V(P(lf))).to_track_quat('-Z','Y').to_euler()
l=bpy.data.lights.new('soft','AREA'); l.size=60; l.energy=le*.012; l.color=(.9,.95,1); o=link(bpy.data.objects.new('soft',l)); o.location=P(lt)[0]+10,P(lt)[1]-20,75; sc.view_settings.exposure=-.1; cam(P(eye),P(to),lens,f,P(foc)); shot(os.path.abspath(OUT))
