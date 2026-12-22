import bpy,math,numpy as np,mathutils,os,json,base64
S=__import__('os').environ['MINI']+''; MAT=S+'/mat/'; V=mathutils.Vector
def fresh(w=1500,h=950,spp=96):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=6
    p=bpy.context.preferences.addons['cycles'].preferences; sc.cycles.device='CPU'
    for T in ('METAL','OPTIX','CUDA','HIP','ONEAPI'):      # whichever graphics card this computer has, else the processor
        try: p.compute_device_type=T; p.get_devices()
        except TypeError: continue
        if any(d.type==T for d in p.devices): [setattr(d,'use',d.type==T) for d in p.devices]; sc.cycles.device='GPU'; break
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=92; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; b=W.node_tree.nodes['Background']; b.inputs[0].default_value=(.75,.8,.9,1); b.inputs[1].default_value=.28; return sc
def link(o): bpy.context.scene.collection.objects.link(o); return o
def area(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=link(bpy.data.objects.new('a',l)); o.visible_glossy=False; o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,to,lens=85,f=None,focus=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=link(bpy.data.objects.new('c',c)); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; c.clip_start=.01
    if f: c.dof.use_dof=True; c.dof.aperture_fstop=f; c.dof.focus_distance=(V(focus or to)-V(loc)).length
    return o
class N:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); s.out=next(n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL')
    def n(s,ty,**k):
        q=s.t.nodes.new(ty)
        for a,b in k.items(): setattr(q,a,b)
        return q
    def l(s,a,b): s.t.links.new(a,b)
    def set(s,**k):
        for a,b in k.items(): s.b.inputs[a.replace('_',' ')].default_value=b
        return s
    def math(s,op,a,b):
        q=s.n('ShaderNodeMath',operation=op)
        for i,x in enumerate((a,b)):
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: s.l(x,q.inputs[i])
        return q.outputs[0]
    def mix(s,fac,a,b,mode='MIX'):
        q=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); 
        for i,x in ((0,fac),(6,a),(7,b)):
            if hasattr(x,'is_output'): s.l(x,q.inputs[i])
            else: q.inputs[i].default_value=x
        return q.outputs[2]
    def noise(s,scale,detail=3,rough=.5):
        q=s.n('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=detail; q.inputs['Roughness'].default_value=rough; c=s.n('ShaderNodeTexCoord'); s.l(c.outputs['Object'],q.inputs['Vector']); return q.outputs[0]
    def ramp(s,f,*st):
        q=s.n('ShaderNodeValToRGB'); s.l(f,q.inputs[0]); e=q.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for i,(p,c) in enumerate(st): e[i].position=p; e[i].color=(*c,1) if len(c)==3 else c
        return q.outputs[0]
    def tex(s,path,scale,srgb=True):
        q=s.n('ShaderNodeTexImage',projection='BOX',projection_blend=.25); q.image=bpy.data.images.load(path); q.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=(scale,)*3; c=s.n('ShaderNodeTexCoord'); s.l(c.outputs['Object'],m.inputs[0]); s.l(m.outputs[0],q.inputs[0]); return q.outputs[0]
    def bump(s,h,strength=.3,dist=.01,prev=None):
        q=s.n('ShaderNodeBump'); q.inputs['Strength'].default_value=strength; q.inputs['Distance'].default_value=dist; s.l(h,q.inputs['Height']); 
        if prev: s.l(prev,q.inputs['Normal'])
        s.l(q.outputs[0],s.b.inputs['Normal']); return q.outputs[0]
def enamel():   # thin matte acrylic on cast resin: brushed on, a weak wash in the creases, a dry-brushed edge; no gloss, no glow
    m=N('enamel'); vc=m.n('ShaderNodeVertexColor',layer_name='paint'); a=vc.outputs[0]; ao=m.n('ShaderNodeAmbientOcclusion',samples=8); ao.inputs['Distance'].default_value=.05; g=m.n('ShaderNodeNewGeometry').outputs['Pointiness']
    co=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(26,26,14); m.l(co.outputs['Object'],mp.inputs[0]); br=m.n('ShaderNodeTexNoise'); br.inputs['Scale'].default_value=1.6; br.inputs['Detail'].default_value=5; m.l(mp.outputs[0],br.inputs['Vector'])
    c=m.mix(1.,a,m.ramp(br.outputs[0],(.3,(.83,.83,.83)),(.7,(1.1,1.1,1.1))),'MULTIPLY'); w=m.math('MULTIPLY',m.ramp(ao.outputs[1],(.3,(.8,)*3),(.88,(0,0,0))),vc.outputs[1]); c=m.mix(w,c,m.mix(1.,c,(.35,.3,.26,1),'MULTIPLY'))
    c=m.mix(m.math('MULTIPLY',m.ramp(g,(.515,(0,0,0)),(.56,(.5,)*3)),vc.outputs[1]),c,m.mix(.35,c,(1,.96,.88,1))); c=m.mix(m.ramp(m.noise(17,4,.6),(.79,(0,0,0)),(.8,(.9,)*3)),c,(.6,.57,.5,1))
    m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.78,Specular_IOR_Level=.3); x=m.bump(br.outputs[0],.3,.005); m.bump(m.noise(220,2),.1,.0015,x); return m.m
def figure(name,loc,rz,mat,s=1):
    with bpy.data.libraries.load(f'{S}/blend/fig/{name}.blend') as (a,b): b.objects=[name]
    o=link(b.objects[0]); o.location=loc; o.rotation_euler=(0,0,math.radians(rz)); o.scale=(s,)*3; o.data.materials.clear(); o.data.materials.append(mat); return o
def plane(sx,sy,mat,loc=(0,0,0),rot=(0,0,0)):
    me=bpy.data.meshes.new('p'); me.from_pydata([(-sx,-sy,0),(sx,-sy,0),(sx,sy,0),(-sx,sy,0)],[],[(0,1,2,3)]); o=link(bpy.data.objects.new('p',me)); o.location=loc; o.rotation_euler=rot; me.materials.append(mat); return o
def foliage(kind,o,n,c,rng,air=1):   # n = relative area
    if kind=='wool': wool(o,int(260000*n),[tuple(x*1.25+.012 for x in q) for q in c],rng,(.1,.28),.0007,.03,1.1,True)
    elif kind=='foam': granules(o,int(150000*n),c,rng,(.0055,.026),.07)
    else: granules(o,int(230000*n),c,rng,(.009,.017),.13,True); wool(o,int(16000*n),[(.06,.05,.03),(.12,.1,.06)],rng,(.1,.25),.0012,.5)
def shot(f): bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True); print('SHOT',f)

def lump(name,sph,noise=.12,nsc=3.,vox=.035,seed=0):   # a lumpy ball of stuffing: spheres fused and pushed about
    import bmesh; me=bpy.data.meshes.new(name); bm=bmesh.new()
    for (x,y,z,r,sq) in sph: bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r,matrix=mathutils.Matrix.Translation((x,y,z))@mathutils.Matrix.Diagonal((1,1,sq,1)))
    bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); bpy.context.view_layer.objects.active=o; o.select_set(True)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; t=bpy.data.textures.new('t','CLOUDS'); t.noise_scale=1/nsc; t.noise_depth=3; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=noise*2; d.mid_level=.5; d.texture_coords='GLOBAL'
    for q in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=q.name)
    o.select_set(False); return o
def scatter(o,n,rng):
    me=o.data; me.calc_loop_triangles(); v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); t=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); N_=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); A=np.linalg.norm(N_,axis=1); i=rng.choice(len(t),n,p=A/A.sum()); r=rng.random((n,2)); f=r.sum(1)>1; r[f]=1-r[f]; return v[t[i,0]]*(1-r.sum(1))[:,None]+v[t[i,1]]*r[:,:1]+v[t[i,2]]*r[:,1:], N_[i]/A[i,None]
def wool(o,n,cols,rng,L=(.12,.34),rad=.0016,loose=.12,curl=.55,flat=False):   # needle felt: thousands of crimped fibres lying matted over each other, a halo of loose ends
    p,nn=scatter(o,n,rng); K=9; d=rng.normal(size=(n,3)); d-=nn*(d*nn).sum(1,keepdims=True); d/=np.linalg.norm(d,axis=1,keepdims=True); ln=rng.uniform(*L,n); fly=rng.random(n)<loose; q=np.empty((n,K,3)); c=p+nn*rng.uniform(-.012,.012,(n,1)); lift=np.where(fly,rng.uniform(.25,.95,n)*(.6 if flat else 1),rng.uniform(-.06,.1,n)*(0 if flat else 1)-(.02 if flat else 0))[:,None]; ph=rng.normal(size=(n,3))
    for k in range(K): q[:,k]=c; ph=ph*.6+rng.normal(size=(n,3))*.8; st=d+ph*curl+nn*lift; st/=np.linalg.norm(st,axis=1,keepdims=True); c=c+st*(ln/K)[:,None]; d=d*.75+st*.25; lift=lift*.8-np.where(fly,0,.03)[:,None]
    h=bpy.data.hair_curves.new(o.name+'_w'); h.add_curves([K]*n); h.attributes['position'].data.foreach_set('vector',q.astype(np.float32).ravel()); a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.repeat(rng.uniform(.6,1.3,n)*rad,K).astype(np.float32)); w=link(bpy.data.objects.new(o.name+'_w',h))
    m=N('wool'); r=m.n('ShaderNodeHairInfo').outputs['Random']; cc=m.ramp(r,*[(i/(len(cols)-1),c) for i,c in enumerate(cols)]); m.l(m.mix(1.,cc,m.ramp(m.noise(5,4,.7),(.3,(.66,.74,.7)),(.7,(1.25,1.16,1.0))),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=.85,Sheen_Weight=.35,Sheen_Roughness=.5); h.materials.append(m.m)
    b=N('core'); b.set(Base_Color=(*[x*.95 for x in cols[1]],1),Roughness=1); o.data.materials.append(b.m); return w
def granules(o,n,cols,rng,size=(.016,.04),depth=.05,flake=False):   # ground foam: torn crumbs of dyed foam rubber, glued on in layers
    p,nn=scatter(o,n,rng); import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.verts.ensure_lookup_table(); bv=np.array([x.co[:] for x in bm.verts]); bf=np.array([[x.index for x in f.verts] for f in bm.faces]); bm.free(); m_=len(bv); s=np.exp(rng.uniform(np.log(size[0]),np.log(size[1]),n)); sh=1+rng.normal(size=(n,m_,1))*(.4 if not flake else .15); q=rng.normal(size=(n,4)); q/=np.linalg.norm(q,axis=1,keepdims=True); w,x,y,z=q.T
    R=np.stack([1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w),2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w),2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)],1).reshape(n,3,3); st=np.array((1,1,.05 if flake else .8)); vv=np.einsum('nij,nkj->nki',R,bv[None]*sh*st)*s[:,None,None]+(p+nn*rng.uniform(-.3,1,(n,1))*depth)[:,None]
    me=bpy.data.meshes.new(o.name+'_g'); F=(bf[None]+np.arange(n)[:,None,None]*m_).reshape(-1,3); me.vertices.add(n*m_); me.vertices.foreach_set('co',vv.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3); me.update(calc_edges=True)
    g=link(bpy.data.objects.new(o.name+'_g',me)); m=N('foam'); r=m.n('ShaderNodeNewGeometry').outputs['Random Per Island']; m.l(m.mix(1.,m.ramp(r,*[(i/(len(cols)-1),c) for i,c in enumerate(cols)]),m.ramp(m.noise(3,2),(.3,(.7,)*3),(.7,(1.15,)*3)),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=1,Subsurface_Weight=.15,Subsurface_Scale=.01); me.materials.append(m.m); b=N('core2'); b.set(Base_Color=(*[x*.4 for x in cols[0]],1),Roughness=1); o.data.materials.append(b.m); return g
def trunk(x,y,h,mat,seed=0):   # twisted wire, coated and painted
    rng=np.random.default_rng(seed); cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=3
    for i in range(9):
        a=i*.7; top=h*(.72+.25*rng.random()); r=(.25+.6*rng.random()); sp=cu.splines.new('NURBS'); pts=[(math.cos(a)*.09,math.sin(a)*.09,-.02,.05),(math.cos(a+2)*.045,math.sin(a+2)*.045,h*.2,.05),(math.cos(a+4.2)*.04,math.sin(a+4.2)*.04,h*.4,.045),(math.cos(a)*r*.4,math.sin(a)*r*.4,h*.58,.03),(math.cos(a)*r,math.sin(a)*r,top,.012)]; sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=4
        for q,(X,Y,Z,R) in zip(sp.points,pts): q.co=(X,Y,Z,1); q.radius=R
    o=link(bpy.data.objects.new('t',cu)); o.location=(x,y,0); cu.materials.append(mat); return o
GREEN=[(.05,.085,.022),(.1,.155,.035),(.17,.22,.055),(.27,.29,.09)]; OLIVE=[(.07,.075,.025),(.15,.15,.045),(.25,.23,.08),(.36,.32,.13)]; DEEP=[(.022,.055,.025),(.045,.095,.04),(.08,.14,.055),(.13,.19,.075)]
def clumps(cx,cy,z,r,rng,n=24):   # a crown of separate tufts with daylight between them
    out=[]
    for i in range(n): u=1-2*(i+.5)/n; a=i*2.4; q=r*(.78 if i%4 else .35); k=r*(.24+.13*rng.random()); out.append([(cx+q*math.cos(a)*math.sqrt(1-u*u)+rng.normal()*k*.5,cy+q*math.sin(a)*math.sqrt(1-u*u)+rng.normal()*k*.5,z+q*.72*u+rng.normal()*k*.3,k*(.7+.3*rng.random()),.8) for _ in range(3)])
    return [s for t in out for s in t]
def grass(x0,x1,y0,y1,n,rng,z=0,cols=None):   # static grass: electrostatically planted nylon
    K=4; p=np.c_[rng.uniform(x0,x1,n),rng.uniform(y0,y1,n)]; keep=(np.sin(p[:,0]*2.1+1)+np.sin(p[:,1]*2.7)+np.sin(p[:,0]*5.3+p[:,1]*3.9)*.7+rng.normal(size=n)*.5)>-.3; p=p[keep]; n=len(p); h=rng.uniform(.07,.17,n); le=rng.normal(size=(n,2))*.045; t=np.linspace(0,1,K); q=np.stack([p[:,None,0]+le[:,None,0]*t**1.6,p[:,None,1]+le[:,None,1]*t**1.6,z+h[:,None]*t],-1)
    c=bpy.data.hair_curves.new('gr'); c.add_curves([K]*n); c.attributes['position'].data.foreach_set('vector',q.astype(np.float32).ravel()); a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.full(n*K,.0022,np.float32)); link(bpy.data.objects.new('gr',c)); m=N('gr'); cs=cols or [(.12,.17,.04),(.22,.26,.07),(.4,.36,.14)]; m.l(m.ramp(m.n('ShaderNodeHairInfo').outputs['Random'],*[(i/2,k) for i,k in enumerate(cs)]),m.b.inputs['Base Color']); m.set(Roughness=.55); c.materials.append(m.m)
def crown(cx,cy,z,r,rng,n=13): return [(cx+r*.62*math.cos(i*2.4)*math.sqrt(1-(1-2*(i+.5)/n)**2),cy+r*.62*math.sin(i*2.4)*math.sqrt(1-(1-2*(i+.5)/n)**2),z+r*.55*(1-2*(i+.5)/n),r*(.36+.14*rng.random()),.85) for i in range(n)]+[(cx,cy,z,r*.6,.85)]
def bushy(cx,cy,w,h,rng,n=7): return [(cx+math.cos(i*2.4)*w*.32*math.sqrt(i/n),cy+math.sin(i*2.4)*w*.28*math.sqrt(i/n),h*(.4+.12*rng.random()),h*(.4+.12*rng.random()),.95) for i in range(n)]
