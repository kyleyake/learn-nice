import sys,os; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
fresh(1700,900,44); MODE='mixed'; src=open(S+'/blend/kitlib.py').read(); exec(src[src.index('def lamp('):]); e=enamel(); C=bpy.context.scene.collection
def mt(n,c1,c2,sc=14,rough=.85,b=.03):
    m=N(n); m.l(m.ramp(m.noise(sc,4),(.35,c1),(.65,c2)),m.b.inputs['Base Color']); m.set(Roughness=rough); m.bump(m.noise(sc*2,5,.7),1.,b); return m.m
bark=mt('bark',(.06,.042,.028),(.2,.155,.105)); pale=mt('pale',(.2,.17,.12),(.42,.38,.29),4); G=lambda *a:[a[0],a[1],a[2],a[3]]
PINE=G((.03,.05,.02),(.06,.09,.03),(.1,.13,.045),(.16,.18,.07)); CYP=G((.02,.035,.018),(.035,.055,.026),(.055,.08,.035),(.09,.11,.05)); OLV=G((.12,.13,.09),(.2,.21,.15),(.29,.3,.22),(.4,.4,.31)); PLN=G((.06,.08,.025),(.11,.135,.045),(.18,.2,.07),(.27,.27,.1)); BOX=G((.03,.05,.02),(.055,.085,.03),(.09,.125,.045),(.14,.17,.07)); BOU=G((.24,.03,.09),(.36,.05,.14),(.1,.13,.045),(.46,.1,.2)); LICH=G((.17,.16,.08),(.26,.24,.13),(.33,.31,.18),(.4,.38,.24))
def tube(pts,mat,x=0):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=4; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=3
    for q,p in zip(sp.points,pts): q.co=(p[0]+x,p[1],p[2],1); q.radius=p[3]
    cu.materials.append(mat); return link(bpy.data.objects.new('t',cu))
r=np.random.default_rng(9); X=[-7.6,-5.0,-2.55,-.1,2.55,4.75,6.9]
# 1 palm: string-wrapped wire, fronds snipped from painted paper
x=X[0]; tube([(0,0,-.02,.17),(.05,0,.6,.13),(.12,0,1.9,.115),(.1,0,3.1,.13),(.1,0,3.3,.1)],bark,x)
for i in range(44): z=.12+i*.07; bpy.ops.mesh.primitive_torus_add(major_radius=.125,minor_radius=.022,location=(x+.04+.07*min(1,z/1.9),0,z),rotation=(r.normal()*.08,r.normal()*.08,0),major_segments=24,minor_segments=6); bpy.context.object.data.materials.append(bark)
fm=N('frond'); fm.l(fm.ramp(fm.n('ShaderNodeNewGeometry').outputs['Random Per Island'],(0,(.06,.09,.035)),(1,(.16,.19,.075))),fm.b.inputs['Base Color']); fm.set(Roughness=.9); V_=[];F_=[]
for i in range(26):
    a=i*2.4; up=1.15-i*.062; L=1.35+.2*r.random(); p=np.array([x+.1,0,3.28]); d=np.array([math.cos(a)*math.cos(up),math.sin(a)*math.cos(up),math.sin(up)]); side=np.array([-math.sin(a),math.cos(a),0.])
    for k in range(34):
        p=p+d*L/34; d=d+np.array([0,0,-.05]); d/=np.linalg.norm(d); t=k/33
        if k<3: continue
        for s in (-1,1): l=.46*math.sin(math.pi*min(1,.18+t*.86))+.03; q=side*s*.75+d*.7+np.array([0,0,-.22]); q=q/np.linalg.norm(q)*l*r.uniform(.85,1.1); j=len(V_); V_+=[tuple(p-d*.016),tuple(p+d*.016),tuple(p+q)]; F_.append((j,j+1,j+2))
    
me=bpy.data.meshes.new('fr'); me.from_pydata(V_,[],F_); me.materials.append(fm.m); link(bpy.data.objects.new('fr',me))
def put(kind,name,sph,n,cols,noise=.1,vox=.04): o=lump(name,sph,noise,3.,vox); foliage(kind,o,n,cols,r); return o
# 2 parasol pine: foam pads on bent wire
x=X[1]; tube([(0,0,-.02,.13),(.12,0,1.1,.1),(-.05,0,2.3,.085),(.05,0,2.9,.05)],bark,x)
for i in range(7): a=i*.9; tube([(-.03,0,2.05+i*.07,.045),(math.cos(a)*.45,math.sin(a)*.4,2.6,.03),(math.cos(a)*.85,math.sin(a)*.7,2.95,.015)],bark,x)
put('foam','pine',[(x+math.cos(i*2.4)*1.0*math.sqrt(i/15),math.sin(i*2.4)*.8*math.sqrt(i/15),3.08+.12*r.random()-.012*i,.34+.08*r.random(),.55) for i in range(16)],.6,PINE)
# 3 cypress: a bottle brush, trimmed and flocked
x=X[2]; tube([(0,0,-.02,.07),(0,0,.5,.06)],bark,x); put('flock','cyp',[(x+r.normal()*.02,r.normal()*.02,.45+i*.2,.36*math.sin(math.pi*(.16+.8*i/16))**.8+.05,1.3) for i in range(17)],.55,CYP,.08)
# 4 plane tree: open crown, leaves on fine twigs
x=X[3]; tr=trunk(x,0,3.1,pale,3); put('flock','pln',clumps(x,0,2.75,1.0,r,17),.75,PLN,.12)
# 5 olive: teased wool with a dusting of leaf
x=X[4]; tube([(0,0,-.02,.17),(-.1,0,.5,.12),(.08,0,1.0,.1),(-.05,0,1.5,.06)],bark,x); tube([(0,0,.55,.08),(.3,0,1.1,.06),(.45,.1,1.7,.02)],bark,x); o=lump('olv',clumps(x+.05,0,1.75,.8,r,13),.12,3.,.04); wool(o,150000,OLV,r,(.1,.26),.0008,.05,1.1,True); granules(o,45000,OLV,r,(.009,.017),.1,True)
# 6 clipped hedge: a block of foam, sawn by hand  7 bougainvillea over lichen
x=X[5]; bpy.ops.mesh.primitive_cube_add(size=1,location=(x,.1,.48)); o=bpy.context.object; o.scale=(1.35,.55,.92); o.rotation_euler=(0,.02,.03); bpy.ops.object.transform_apply(); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.035; t=bpy.data.textures.new('q','CLOUDS'); t.noise_scale=.4; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=.1; [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]; granules(o,60000,BOX,r,(.006,.02),.04)
x=X[6]; put('flock','bou',bushy(x,.1,1.6,.95,r,10),.4,BOU,.15); o=lump('lic',bushy(x-1.0,-.75,.8,.33,r,6)+bushy(x+.65,-.8,.6,.28,r,5),.1,4,.025); wool(o,60000,LICH,r,(.06,.16),.003,.3,1.6)
g=N('soil'); g.l(g.ramp(g.noise(50,5,.7),(.3,(.1,.075,.05)),(.7,(.3,.24,.165))),g.b.inputs['Base Color']); g.set(Roughness=1); g.bump(g.noise(70,5,.75),1.,.05); gd=plane(9.4,1.7,g.m); granules(gd,45000,[(.12,.09,.06),(.24,.19,.13),(.38,.32,.23)],r,(.004,.018),.01); grass(-9.2,9.2,-1.6,1.6,75000,r,0,[(.13,.14,.06),(.22,.21,.09),(.35,.3,.16)])
for n,px in (('suit2',-6.4),('kana3',1.3)): figure(n,(px,-.9,0),2,e)
bk=N('dark'); bk.set(Base_Color=(.014,.012,.01,1),Roughness=1,Specular_IOR_Level=0); plane(70,60,bk.m,(0,20,0),(math.pi/2,0,0)); plane(70,60,bk.m,(0,0,-.3))
lamp((0,-1,1.5),30000); bpy.context.scene.view_settings.exposure=-.25; cam((0,-21,3.3),(-.3,0,1.95),44,.6,(0,-.4,1.5)); shot(S+'/blend/e_plants.jpg')
