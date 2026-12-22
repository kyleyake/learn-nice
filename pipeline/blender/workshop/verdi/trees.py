# big trees: a wired trunk with bark painted in patches, thousands of small cut-paper leaves
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *; studio(900,1000,40)
bk=N('bark'); c0=attr(bk,'gp').outputs['Vector']; v=bk.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=2.6; ad=bk.n('ShaderNodeVectorMath',operation='ADD'); nz=bk.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.; bk.l(c0,nz.inputs['Vector']); bk.l(c0,ad.inputs[0]); bk.l(nz.outputs[1],ad.inputs[1]); bk.l(ad.outputs[0],v.inputs['Vector']); h=bk.n('ShaderNodeSeparateColor'); bk.l(v.outputs['Color'],h.inputs[0])
q=bk.ramp(h.outputs[0],(.0,(.43,.38,.25)),(.33,(.42,.37,.24)),(.36,(.24,.225,.14)),(.62,(.25,.23,.145)),(.65,(.15,.125,.08)),(1.,(.17,.14,.09))); bk.l(bk.mix(1.,q,bk.ramp(grain(bk,(9,9,9),4),(.3,(.75,)*3),(.7,(1.15,)*3)),'MULTIPLY'),bk.b.inputs['Base Color']); bk.set(Roughness=.85); bk.bump(v.outputs[0],.3,.02)
db=flat('darkbark',(.09,.065,.045),.9,.4,use=False)
lf=N('paperleaf'); w_=attr(lf,'wash').outputs['Color']; lf.l(w_,lf.b.inputs['Base Color']); lf.set(Roughness=.62,Specular_IOR_Level=.35); tr=lf.n('ShaderNodeBsdfTranslucent'); lf.l(lf.mix(1.,w_,(1.5,1.6,.7,1),'MULTIPLY'),tr.inputs[0]); mxs=lf.n('ShaderNodeMixShader'); mxs.inputs[0].default_value=.28; out=[n for n in lf.m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; lf.l(lf.b.outputs[0],mxs.inputs[1]); lf.l(tr.outputs[0],mxs.inputs[2]); lf.l(mxs.outputs[0],out.inputs[0])
def limb(m,P,r0,r1,M=14):
    p=np.array(P,float); t=np.linspace(0,1,len(p)); tt=np.linspace(0,1,len(p)*5); p=np.stack([np.interp(tt,t,p[:,i]) for i in range(3)],1); k=np.array([1,2,3,2,1.])/9; e=np.pad(p,((2,2),(0,0)),mode='reflect',reflect_type='odd'); p=np.stack([np.convolve(e[:,i],k,'valid') for i in range(3)],1); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.cross(d,(.31,.13,.05)); n/=np.linalg.norm(n,axis=1)[:,None]; s=np.cross(d,n); th=np.arange(M)*2*math.pi/M; r=(r0+(r1-r0)*tt**.8)[:,None]*(1+.07*np.sin(th*3+tt[:,None]*5)); v=p[:,None]+r[...,None]*(np.cos(th)[None,:,None]*n[:,None]+np.sin(th)[None,:,None]*s[:,None]); K=len(p); f=[(i*M+j,(i+1)*M+j,(i+1)*M+(j+1)%M,i*M+(j+1)%M) for i in range(K-1) for j in range(M)]; bag(m).add(v.reshape(-1,3),f,v.reshape(-1,3),(1,1,1,1),NOW,(.5,.5,0),True); return p
def leaves(P,Nn,size,cols):      # five-pointed, creased down the middle
    n=len(P); S=np.array([(0,0,0),(.42,.1,.10),(.3,.42,.07),(.5,.62,.1),(.16,.66,.03),(0,1.05,0),(-.16,.66,.03),(-.5,.62,.1),(-.3,.42,.07),(-.42,.1,.10)]); d=Nn+R.normal(size=(n,3))*.55+A3(0,0,.35); d/=np.linalg.norm(d,axis=1)[:,None]; t=np.cross(d,R.normal(size=(n,3))); t/=np.linalg.norm(t,axis=1)[:,None]; t=t-A3(0,0,.35); t/=np.linalg.norm(t,axis=1)[:,None]; b=np.cross(d,t); b/=np.linalg.norm(b,axis=1)[:,None]; d=np.cross(t,b); s=size*R.uniform(.7,1.2,n)[:,None,None]; v=P[:,None]+s*(S[None,:,0:1]*b[:,None]+S[None,:,1:2]*t[:,None]+S[None,:,2:3]*d[:,None]); c=np.array(cols)[R.integers(0,len(cols),n)]*R.uniform(.7,1.3,(n,1)); m=10; f=np.arange(n)[:,None]*m; F=np.concatenate([f+np.array([[0,1,2,3,4,5]]),f+np.array([[0,5,6,7,8,9]])]).tolist(); bag(lf.m).add(v.reshape(-1,3),F,v.reshape(-1,3),(1,1,1,1),np.repeat(np.c_[c,np.ones(n)],m,0),(.5,.5,0))
GR=[(.07,.13,.028),(.095,.17,.035),(.13,.2,.045),(.17,.225,.06),(.06,.105,.03)]
def shellpts(c,r,n):
    d=R.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; d[:,2]=np.where(d[:,2]<-.45,-d[:,2],d[:,2]); return A3(*c)+d*A3(*r)*R.uniform(.62,1.04,(n,1)),d
def plane_tree(seed,H=14.):
    global R; import hand2; hand2.R=R=np.random.default_rng(seed); le=(G(.5),G(.5)); trunk_=limb(bk.m,[(0,0,-.05),(0,0,.4),(le[0]*.3,le[1]*.3,2.4),(le[0]*.7,le[1]*.7,4.4)],.44,.3); turned(bk.m,(0,0,-.05),(0,0,.5),[(0,.62),(.3,.5),(1,.4)],M=16); top=trunk_[-1]; tips=[]
    for i in range(6):
        a=i*math.pi/3+G(.25); rr=UR(2.4,3.5); z=UR(8.,11.) if i%2 else UR(6.8,9.); q=limb(bk.m,[top-A3(0,0,.35),top+A3(math.cos(a)*.7,math.sin(a)*.7,.9),top+A3(math.cos(a)*rr*.65,math.sin(a)*rr*.65,(z-4.4)*.6),A3(math.cos(a)*rr,math.sin(a)*rr,z)],.2,.07,10); tips.append(q[-1])
        for k in range(4): b=q[int(len(q)*UR(.5,.9))]; a2=a+G(.9); e=b+A3(math.cos(a2)*UR(1.,2.),math.sin(a2)*UR(1.,2.),UR(.4,2.2)); limb(bk.m,[b,(b+e)/2+A3(0,0,.2),e],.06,.025,7); tips.append(e)
    limb(bk.m,[top,top+A3(.2,.1,3),A3(.3,.2,11.8)],.2,.06,10); tips+=[A3(.3,.2,12.3),A3(-.8,.9,11.6),A3(1.,-.7,11.2)]
    for p in tips: r=UR(.8,1.75); P_,d=shellpts(p,(r,r,r*.72),int(1150*r*r)); leaves(P_,d,.185,GR); P_,d=shellpts(p,(r*.62,r*.62,r*.45),int(160*r*r)); leaves(P_,d,.3,[(.02,.04,.01),(.03,.055,.014)])
def clipped(seed):
    global R; import hand2; hand2.R=R=np.random.default_rng(seed); limb(db,[(0,0,0),(.04,.02,1.2),(0,.05,2.5)],.1,.07,10); [limb(db,[(0,.05,2.3),(x*.5,y*.5,2.8),(x,y,3.6)],.05,.02,7) for x,y in((-.8,.5),(.8,.6),(-.7,-.6),(.8,-.5),(0,0))]
    n=5200; ax_=R.integers(0,3,n); s=R.choice((-1,1),n); u=R.uniform(-1,1,(n,3)); u[np.arange(n),ax_]=s; u[(ax_==2)&(s<0)]*=A3(1,1,1); p=u*A3(1.4,1.05,1.)+A3(0,0,3.55); p+=R.normal(size=(n,3))*.06+(np.sin(p[:,:1]*2.6+1)*np.sin(p[:,1:2]*3.1+p[:,2:]*2.2))*A3(.05,.12,.12); nn=np.zeros((n,3)); nn[np.arange(n),ax_]=s; leaves(p,nn,.17,[(.05,.115,.03),(.07,.15,.035),(.095,.18,.045),(.04,.09,.028)])

# ---- the same wired trunk, three ways of making the leaves ----
def armature(seed):
    global R; import hand2; hand2.R=R=np.random.default_rng(seed); le=(G(.35),G(.35)); t_=limb(bk.m,[(0,0,-.05),(0,0,.4),(le[0]*.3,le[1]*.3,2.2),(le[0]*.7,le[1]*.7,4.)],.4,.27); turned(bk.m,(0,0,-.05),(0,0,.45),[(0,.56),(.3,.46),(1,.38)],M=16); top=t_[-1]; tips=[]
    for i in range(7):
        a=i*2*math.pi/7+G(.2); rr=UR(2.1,3.3); z=UR(8.6,10.6) if i%2 else UR(6.4,7.8); q=limb(bk.m,[top-A3(0,0,.35),top+A3(math.cos(a)*.6,math.sin(a)*.6,.9),top+A3(math.cos(a)*rr*.65,math.sin(a)*rr*.65,(z-4)*.6),A3(math.cos(a)*rr,math.sin(a)*rr,z)],.17,.05,10); tips.append(q[-1])
        for k in range(4): b=q[int(len(q)*UR(.45,.9))]; a2=a+G(.9); e=b+A3(math.cos(a2)*UR(.8,1.7),math.sin(a2)*UR(.8,1.7),UR(.3,1.9)); limb(bk.m,[b,(b+e)/2+A3(0,0,.2),e],.05,.02,7); tips.append(e)
    limb(bk.m,[top,top+A3(.2,.1,3),A3(.2,.1,11.)],.18,.05,10); tips+=[A3(.2,.1,11.6),A3(-.9,.8,10.8),A3(1.,-.8,10.6),A3(.1,1.2,9.6),A3(-.3,-1.3,9.4)]
    return tips
def blobs(tips,r0,r1,sq=.78): return [(p[0],p[1],p[2],UR(r0,r1),sq) for p in tips]
rng_=np.random.default_rng(5)
def core(name,sph,noise,nsc,vox,sub=2):      # spheres fused; built in one go, so thousands are cheap
    import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1); bm.verts.ensure_lookup_table(); bv=np.array([x.co[:] for x in bm.verts]); bf=np.array([[x.index for x in f.verts] for f in bm.faces]); bm.free(); q=np.array(sph); v=(bv[None]*np.stack([q[:,3],q[:,3],q[:,3]*q[:,4]],1)[:,None]+q[:,None,:3]).reshape(-1,3); F=(bf[None]+np.arange(len(q))[:,None,None]*len(bv)).reshape(-1,3)
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],F.tolist()); o=link(bpy.data.objects.new(name,me)); bpy.context.view_layer.objects.active=o; o.select_set(True); m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; t=bpy.data.textures.new('t','CLOUDS'); t.noise_scale=1/nsc; t.noise_depth=3; d=o.modifiers.new('d','DISPLACE'); d.texture=t; d.strength=noise*2; d.mid_level=.5; d.texture_coords='GLOBAL'; [bpy.ops.object.modifier_apply(modifier=z.name) for z in list(o.modifiers)]; o.select_set(False); return o
def setcol(o,c,rough=1.):
    m=N(o.name+'m'); m.set(Base_Color=(*c,1),Roughness=rough); o.data.materials.clear(); o.data.materials.append(m.m)
FOAM=[(.03,.055,.014),(.065,.115,.024),(.11,.17,.036),(.18,.235,.06)]
def foam(seed):        # torn ground foam glued over the wire
    t=armature(seed); flush(False); o=core('foam',blobs(t,.55,1.2)+[(p[0]*.6+G(.4),p[1]*.6+G(.4),p[2]*.93+G(.4),UR(.6,1.05),.8) for p in t[::2]],.42,1.1,.12); granules(o,190000,FOAM,rng_,(.02,.075),.2)
def flock(seed):       # fine twig, sprinkled with sifted flock: airy
    global R
    t=armature(seed); P=[]
    for p in t:
        for k in range(26):
            d=R.normal(size=3)*A3(1,1,.7); d/=np.linalg.norm(d); l=UR(.6,1.45); e=p+d*l; tube(db,[p,p+d*l*.5+R.normal(size=3)*.09,e],.011,4)
            for f in np.linspace(.35,1,6): P.append(p+d*l*f)
    flush(False); P=np.array(P); n=150000; q=P[R.integers(0,len(P),n)]+R.normal(size=(n,3))*.125; flockmesh(q,n)
def flockmesh(q,n):
    s=np.exp(R.uniform(math.log(.018),math.log(.042),n)); T4=np.array([(1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1)])*.75; w=R.normal(size=(n,4)); w/=np.linalg.norm(w,axis=1)[:,None]; a,x,y,z=w.T
    M_=np.stack([1-2*(y*y+z*z),2*(x*y-z*a),2*(x*z+y*a),2*(x*y+z*a),1-2*(x*x+z*z),2*(y*z-x*a),2*(x*z-y*a),2*(y*z+x*a),1-2*(x*x+y*y)],1).reshape(n,3,3); v=(np.einsum('nij,kj->nki',M_,T4)*s[:,None,None]+q[:,None]).reshape(-1,3); F=(np.arange(n)[:,None,None]*4+np.array([(0,1,2),(0,3,1),(0,2,3),(1,3,2)])[None]).reshape(-1,3)
    me=bpy.data.meshes.new('flock'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(len(F),dtype=np.int32)*3); me.update(calc_edges=True); link(bpy.data.objects.new('flock',me)); m=N('flockm'); C_=[(.05,.085,.02),(.1,.15,.03),(.16,.205,.045),(.25,.26,.075)]; m.l(m.mix(1.,m.ramp(m.n('ShaderNodeNewGeometry').outputs['Random Per Island'],*[(i/3,c) for i,c in enumerate(C_)]),m.ramp(m.noise(.7,2),(.3,(.72,)*3),(.7,(1.2,)*3)),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=1); me.materials.append(m.m)
def mixed(seed):       # torn foam in small uneven tufts, flock dusted over the edges
    global R
    t=armature(seed); flush(False); sph=[]
    for p in t:
        r=UR(.75,1.35)
        for k in range(int(9+r*7)): d=R.normal(size=3); d/=np.linalg.norm(d); q=p+d*A3(1,1,.68)*r*UR(.35,1.05); sph.append((*q,UR(.2,.52),UR(.6,.95)))
    o=core('foam',sph,.2,1.3,.1); granules(o,210000,[(.035,.06,.014),(.07,.12,.025),(.12,.175,.036),(.19,.235,.06)],rng_,(.014,.062),.24)
    P,nn=scatter(o,5200,rng_); n=26*len(P); q=np.repeat(P+nn*rng_.uniform(.03,.3,(len(P),1)),26,0)+R.normal(size=(n,3))*.07; flockmesh(q,n)
def moulded(seed):     # one-piece plastic crown, knobbly, two halves, a coat of green
    t=armature(seed); flush(False); sph=[]
    for p in t:
        r=UR(.8,1.25); sph.append((*p,r*.85,.8))
        for k in range(80): u=1-2*(k+.5)/80; a=k*2.4; q=math.sqrt(1-u*u); sph.append((p[0]+r*.82*q*math.cos(a),p[1]+r*.82*q*math.sin(a),p[2]+r*.66*u,UR(.11,.23),.85))
    o=core('moulded',sph,.06,4.,.065,1); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); m=N('plasticleaf'); ao=m.n('ShaderNodeAmbientOcclusion',samples=12); ao.inputs['Distance'].default_value=.32; m.l(m.ramp(ao.outputs[1],(.25,(.018,.04,.012)),(.6,(.06,.13,.03)),(.95,(.125,.21,.05))),m.b.inputs['Base Color']); m.set(Roughness=.6,Specular_IOR_Level=.35,Subsurface_Weight=.08,Subsurface_Scale=.05); o.data.materials.clear(); o.data.materials.append(m.m)
def clipfoam(seed):
    global R; import hand2; hand2.R=R=np.random.default_rng(seed); limb(db,[(0,0,0),(.04,.02,1.2),(0,.05,2.6)],.1,.07,10); flush(False)
    sph=[(x,y,z,.52,1.) for x in np.linspace(-1.05,1.05,5) for y in(-.62,0,.62) for z in(3.0,3.55,4.1)]; o=core('hedge',sph,.06,1.6,.1); granules(o,42000,FOAM[:3],rng_,(.02,.06),.08)
# ---- after real model trees: the branches come first, the leaf sits on them in thin ragged layers ----
def crook(m,p,d,L,r0,r1,n,j,up,M=8):       # a wire branch, bent by hand
    P=[np.array(p,float)]; d=np.array(d,float); d/=np.linalg.norm(d)
    for i in range(n): d=d+R.normal(size=3)*j+A3(0,0,up); d/=np.linalg.norm(d); P.append(P[-1]+d*L/n)
    return limb(m,P,r0,r1,M)
def skeleton(seed):
    global R; import hand2; hand2.R=R=np.random.default_rng(seed); t_=limb(bk.m,[(0,0,-.05),(0,0,.5),(G(.05),G(.05),1.6),(G(.09),G(.09),2.8),(G(.12),G(.12),3.8)],.42,.3,18); turned(bk.m,(0,0,-.05),(0,0,.5),[(0,.6),(.25,.49),(1,.4)],M=18); top=t_[-1]; tw=[]
    for i in range(8):
        lead=i==7; a=i*2*math.pi/7+G(.22); el=UR(.45,.95) if i%2 else UR(.95,1.25); el=1.5 if lead else el; d=A3(math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)); q=crook(bk.m,top-A3(0,0,UR(.1,.6)),d,UR(5.2,6.2) if lead or i%2==0 else UR(4.,5.),.2,.045,8,.2,.02,11)
        for k in range(8):
            f=.26+.74*k/7+G(.03); b=q[min(len(q)-1,int(len(q)*min(f,.99)))]; a2=a+(1 if k%2 else -1)*UR(.5,1.3) if not lead else UR(0,6.3); e2=UR(-.05,.6); d2=A3(math.cos(a2)*math.cos(e2),math.sin(a2)*math.cos(e2),math.sin(e2)); q2=crook(bk.m,b,d2,UR(1.3,2.3)*(1.15-.35*f),.062,.02,6,.26,.03,7)
            for h in range(7):
                g=.28+.72*h/6; b2=q2[min(len(q2)-1,int(len(q2)*g))]; a3=a2+(1 if h%2 else -1)*UR(.4,1.25); e3=UR(-.25,.45); tw.append(crook(db,b2,(math.cos(a3)*math.cos(e3),math.sin(a3)*math.cos(e3),math.sin(e3)),UR(.45,.95),.017,.007,4,.3,.0,5))
    return tw
def flakes(P,up,size,cols,dark):       # chopped leaf: small flat scraps, no two cut alike
    n=len(P); d=R.normal(size=(n,3))*.5+A3(0,0,1)*up; d/=np.linalg.norm(d,axis=1)[:,None]; t=np.cross(d,R.normal(size=(n,3))); t/=np.linalg.norm(t,axis=1)[:,None]; b=np.cross(d,t); a=np.linspace(0,2*math.pi,6)[:-1]+R.uniform(-.35,.35,(n,5)); r=size*R.uniform(.55,1.15,(n,1))*R.uniform(.6,1.1,(n,5)); v=P[:,None]+(r*np.cos(a))[...,None]*t[:,None]*1.15+(r*np.sin(a))[...,None]*b[:,None]*.85+(R.normal(size=(n,5))*size*.14)[...,None]*d[:,None]; c=np.array(cols)[R.integers(0,len(cols),n)]*R.uniform(.8,1.2,(n,1))*dark[:,None]; F=(np.arange(n)[:,None]*5+np.arange(5)[None]).tolist(); bag(lf.m).add(v.reshape(-1,3),F,v.reshape(-1,3),(1,1,1,1),np.repeat(np.c_[c,np.ones(n)],5,0),(.5,.5,0))
LEAF=[(.05,.085,.02),(.075,.12,.026),(.105,.155,.034),(.145,.185,.045),(.2,.215,.06)]
def spread(tw,per,side,thick,keep=1.):
    P=[]; k_=[]
    for q in tw:
        if R.random()>keep: continue
        n=int(per*UR(.6,1.3)); f=R.beta(1.6,1.1,n); p=q[np.minimum((f*len(q)).astype(int),len(q)-1)]; o=R.normal(size=(n,3))*A3(side,side,thick); P.append(p+o+A3(0,0,thick*.5)); k_.append(np.clip(.78+o[:,2]/thick*.2,.4,1.25))
    return np.concatenate(P),np.concatenate(k_)
def leafy(seed):
    tw=skeleton(seed); lf.set(Roughness=.8,Specular_IOR_Level=.2); mxs.inputs[0].default_value=.14; P,k=spread(tw,150,.17,.055,.93); flakes(P,1.2,.062,LEAF,k)
def crumb(seed):       # the same branches with sifted foam crumb instead of leaf
    tw=skeleton(seed); P,k=spread(tw,330,.15,.06,.93); flush(False); flockmesh(P,len(P))
if __name__=='__main__':
    want=sys.argv[sys.argv.index('--')+1:]; nm=want[0]; fn,sd=dict(leafa=(leafy,4),leafb=(leafy,9),leafc=(leafy,15),crumba=(crumb,4),crumbb=(crumb,9),mixa=(mixed,3),mixb=(mixed,8),foama=(foam,3),foamb=(foam,8),flocka=(flock,3),flockb=(flock,8),moulda=(moulded,3),mouldb=(moulded,8),clipped=(clipfoam,2))[nm]
    BAG.clear(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; fn(sd); flush(False); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in('LIGHT','CAMERA')]; bpy.ops.wm.save_as_mainfile(filepath=H_+f'/tree_{nm}.blend'); print('SHOT',nm)
