# household objects, true to size (1 unit = 20 mm)
import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
import random, bmesh
P_=S+'/lab/props/'; TX=P_+'tex/'; rng=np.random.default_rng(7); random.seed(7); MODE='mixed'
_s=open(S+'/blend/kitlib.py').read(); exec(_s[_s.index('def lamp('):])
def U(a,b): return float(rng.uniform(a,b))
def unit(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
# ---------- meshes
def grid(P,mat,uv=None,thick=0,smooth=True,name='g',closed=False,flip=False):
    P=np.asarray(P,float); m,n=P.shape[:2]; F=[]
    for i in range(m-1):
        for j in range(n if closed else n-1): a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; F.append((a,b,c,d) if not flip else (d,c,b,a))
    me=bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F); me.polygons.foreach_set('use_smooth',[smooth]*len(F))
    if uv is not None:
        uv=np.asarray(uv,float).reshape(-1,2); L=me.uv_layers.new(name='UVMap'); idx=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',idx); L.data.foreach_set('uv',uv[idx].astype(np.float32).ravel())
    me.materials.append(mat); o=link(bpy.data.objects.new(name,me))
    if thick: q=o.modifiers.new('s','SOLIDIFY'); q.thickness=thick; q.offset=0
    return o
def lathe(prof,mat,seg=64,name='l',wob=0):
    pr=np.array(prof,float); a=np.linspace(0,2*math.pi,seg,endpoint=False); r=pr[:,0][:,None]*(1+wob*np.sin(a*2+1)+wob*.6*np.sin(a*3)); P=np.stack([r*np.cos(a),r*np.sin(a),np.repeat(pr[:,1][:,None],seg,1)],-1); o=grid(P,mat,None,0,True,name,True); o.data.set_sharp_from_angle(angle=math.radians(38)); return o
def stick(L,w,t,mat,rnd=False,rc=.18,bow=.006,rough=.002,taper=0,nx=None,skew=.0,both=True):   # cut wood: along local x from 0 to L, hand-cut ends, soft uneven arrises
    K=28; a=np.linspace(0,2*math.pi,K,endpoint=False)+.11; e=2/ (2+6*(1-rc)); cy=np.sign(np.cos(a))*np.abs(np.cos(a))**e; cz=np.sign(np.sin(a))*np.abs(np.sin(a))**e
    eps=min(w,t)*.1; h=w/2; ends=[0,eps*.3,eps]+([h*(1-math.cos(q)) for q in np.linspace(.25,math.pi/2,9)] if rnd else []); n=nx or max(4,int(L/.12)); s=np.array(sorted(set([round(x,5) for x in ends+[L-x for x in ends]+list(np.linspace(max(ends)+.02,L-max(ends)-.02,n))])))
    f1,f2,f3=rng.uniform(0,6,3); P=[]; sk0,sk1=rng.normal(size=2)*skew
    for x in s:
        d=min(x,L-x) if both else (L-x); k=1.; 
        if rnd and d<h: k=max(.05,math.sqrt(max(0,h*h-(h-d)**2))/h)
        dd=min(x,L-x); q=1-.13*max(0,1-dd/eps)**2
        Y=cy*h*k*q*(1+min(.03,.008/w)*math.sin(x*1.7+f1)); Z=cz*t/2*q*(1+min(.04,.008/t)*math.sin(x*2.3+f2)); xs=x+Y/w*(sk0 if x<L/2 else sk1)*max(0,1-dd/.3)
        P.append(np.stack([xs+0*Y,Y+bow*math.sin(x*3/L+f3),Z+bow*math.sin(x*3.3/L+f1)*.7],1))
    P=np.array(P); P[:,:,1:]+=rng.normal(size=P[:,:,1:].shape)*rough
    o=grid(P,mat,name='stick',closed=True,flip=False); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); m_=len(s); bm.faces.new([bm.verts[i] for i in range(K)]); bm.faces.new([bm.verts[(m_-1)*K+i] for i in range(K-1,-1,-1)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(40)); return o
def aim(o,p,q,roll=0):     # local x runs from p towards q; local z as upright as it can be
    d=unit(np.subtract(q,p)); up=np.array([0,0,1.]) if abs(d[2])<.98 else np.array([0,1.,0]); y=unit(np.cross(up,d)); z=np.cross(d,y); M=mathutils.Matrix(np.stack([d,y,z],1).tolist())@mathutils.Matrix.Rotation(roll,3,'X'); o.matrix_world=mathutils.Matrix.Translation(V([float(v) for v in p]))@M.to_4x4(); return o
def put(o,loc,rz=0,rx=0,ry=0,s=1): o.location=loc; o.rotation_euler=(rx,ry,rz); o.scale=(s,)*3; return o
def wire(pts,rad,mat,closed=False,order=4,nurbs=True):
    cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=5; cu.use_fill_caps=True; sp=cu.splines.new('NURBS' if nurbs else 'POLY'); sp.points.add(len(pts)-1)
    if nurbs: sp.use_endpoint_u=not closed; sp.order_u=order
    sp.use_cyclic_u=closed; cu.resolution_u=8
    for i,(q,p) in enumerate(zip(sp.points,pts)): q.co=(*[float(v) for v in p[:3]],1); q.radius=p[3] if len(p)>3 else rad
    cu.materials.append(mat); sp.use_smooth=True; return link(bpy.data.objects.new('w',cu))
def group(objs,loc,rz=0,s=1):
    e=link(bpy.data.objects.new('e',None)); 
    for o in objs:
        if o is not None and o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,rz); e.scale=(s,)*3; return e
def new(fn):     # everything made inside fn
    a=set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in a]
# ---------- materials
def ocoord(m,sc,rot=None):
    c=m.n('ShaderNodeTexCoord'); r=m.n('ShaderNodeObjectInfo'); ad=m.n('ShaderNodeVectorMath',operation='ADD'); cb=m.n('ShaderNodeCombineXYZ'); [m.l(m.math('MULTIPLY',r.outputs['Random'],k),cb.inputs[i]) for i,k in enumerate((37.,11.,17.))]; m.l(c.outputs['Object'],ad.inputs[0]); m.l(cb.outputs[0],ad.inputs[1]); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; m.l(ad.outputs[0],mp.inputs[0]); return mp.outputs[0]
def ns(m,vec,scale,det=4,ro=.55,dist=0):
    q=m.n('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=ro; q.inputs['Distortion'].default_value=dist; m.l(vec,q.inputs['Vector']); return q.outputs[0]
def g3(a): return (a,a,a)
def wood(name,c=(.66,.46,.27),dark=(.36,.2,.09),paint=None,fine=1.,cover=.88,stain=None,start=None,stop=None,axis=0,chipat=.67):
    # grain runs along local x at true size: broad growth bands, fine streaks, short dark pores; darker, rougher end grain
    m=N(name); f=fine; sw=lambda a,b,c_: (a,b,c_) if axis==0 else ((b,a,c_) if axis==1 else (b,c_,a))
    band=ns(m,ocoord(m,sw(.35,5*f,5*f)),1.,3,.5,.6); streak=ns(m,ocoord(m,sw(.8,34*f,34*f)),1.,4,.65); pore=ns(m,ocoord(m,sw(3.2,75*f,75*f)),1.,2,.5)
    col=m.mix(m.ramp(band,(.36,g3(0)),(.66,g3(.62))),(*c,1),(*dark,1)); col=m.mix(1.,col,m.ramp(streak,(.3,(.62,.57,.5)),(.66,(1.12,1.1,1.07))),'MULTIPLY'); po=m.ramp(pore,(.67,g3(0)),(.74,g3(1))); col=m.mix(m.math('MULTIPLY',po,.6),col,(*[v*.35 for v in dark],1))
    col=m.mix(m.ramp(ns(m,ocoord(m,(1.1,1.1,1.1)),1.,4,.6),(.35,g3(0)),(.75,g3(.28))),col,(*[v*.55 for v in c],1)) # handling, damp
    col=m.mix(1.,col,m.ramp(m.n('ShaderNodeObjectInfo').outputs['Random'],(0,(.68,.64,.6)),(.5,(.92,.9,.86)),(1,(1.1,1.1,1.12))),'MULTIPLY')
    if stain: col=m.mix(1.,col,(*stain,1),'MULTIPLY')
    nx=m.n('ShaderNodeTexCoord').outputs['Normal']; se=m.n('ShaderNodeSeparateXYZ'); m.l(nx,se.inputs[0]); endg=m.math('GREATER_THAN',m.math('ABSOLUTE',se.outputs[axis],0),.75)
    rough=.72; h=m.math('SUBTRACT',streak,m.math('MULTIPLY',po,.55))
    if paint:
        br=ns(m,ocoord(m,sw(1.4,26,26)),1.,4,.7); thin=m.math('ADD',m.math('MULTIPLY',br,.55),m.math('MULTIPLY',streak,.45)); cov=m.ramp(thin,(.33,g3(.35)),(.45,g3(cover)))   # brushed on once: grain rides through
        chip=m.ramp(ns(m,ocoord(m,sw(2.2,9,9)),1.,6,.72),(chipat,g3(1)),(chipat+.02,g3(0))); cov=m.math('MULTIPLY',cov,chip)
        if stop is not None:
            c0=m.n('ShaderNodeTexCoord'); s0=m.n('ShaderNodeSeparateXYZ'); m.l(c0.outputs['Object'],s0.inputs[0]); w=m.math('ADD',s0.outputs[axis],m.math('MULTIPLY',m.math('SUBTRACT',ns(m,ocoord(m,sw(2,14,14)),1.,3),.5),.22)); cov=m.math('MULTIPLY',cov,m.math('LESS_THAN',w,stop))
        pc=m.mix(1.,(*paint,1),m.ramp(br,(.3,g3(.78)),(.7,g3(1.12))),'MULTIPLY'); col=m.mix(cov,col,pc)
    col=m.mix(m.math('MULTIPLY',endg,.5 if not paint else .3),col,(*[v*.45 for v in dark],1)); m.l(col,m.b.inputs['Base Color']); m.set(Roughness=rough,Specular_IOR_Level=.3); x=m.bump(h,.55 if not paint else .4,.012); m.bump(ns(m,ocoord(m,(60,60,60)),1.,3),.25,.004,x); return m.m
def plain(name,c,rough=.6,spec=.4,bumpsc=60,bump=.1,bd=.004,var=.12,sss=0,coat=0,vs=2.):
    m=N(name); n1=ns(m,ocoord(m,(1,1,1)),vs,4,.6); m.l(m.mix(1.,(*c,1),m.ramp(n1,(.3,g3(1-var)),(.7,g3(1+var))),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=rough,Specular_IOR_Level=spec,Coat_Weight=coat,Coat_Roughness=.15)
    if sss: m.set(Subsurface_Weight=sss,Subsurface_Scale=.05)
    if bump: m.bump(ns(m,ocoord(m,(1,1,1)),bumpsc,4,.65),bump,bd)
    return m.m
def metal(name,c,rough=.3,scr=.3):
    m=N(name); n1=ns(m,ocoord(m,(1,1,1)),7,5,.7); m.l(m.mix(m.ramp(n1,(.4,g3(0)),(.75,g3(.55))),(*c,1),(*[v*.35 for v in c],1)),m.b.inputs['Base Color']); m.set(Metallic=1.); rr=m.ramp(n1,(.3,g3(rough)),(.75,g3(rough+.25))); m.l(rr,m.b.inputs['Roughness']); m.bump(ns(m,ocoord(m,(30,30,4)),1.,4),scr*.4,.003); return m.m
def fibres(m,vec,dens=1.):     # flecks and short fibres lying in paper stock
    a=ns(m,vec,38*dens,2,.5,3.5); return m.ramp(a,(.68,g3(0)),(.73,g3(1)))
def kraft(name,c=(.43,.265,.135),stripes=None,uvtex=None,rough=.9,crinkle=.5,board=False,trans=0,ink=.9,xf=None):
    # brown wrapping paper: ribbed calendering lines, darker fibres, soft crumple; colour printed or painted by UV (true units)
    m=N(name); uv=m.n('ShaderNodeUVMap'); uv.uv_map='UVMap'; v=uv.outputs[0]; oc=ocoord(m,(1,1,1)); base=m.mix(1.,(*c,1),m.ramp(ns(m,oc,3.2,5,.65),(.3,g3(.84)),(.7,g3(1.12))),'MULTIPLY'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(42,1.1,1); m.l(v,mp.inputs[0]); rib=ns(m,mp.outputs[0],1.,2)
    base=m.mix(1.,base,m.ramp(rib,(.35,g3(.86)),(.65,g3(1.06))),'MULTIPLY'); fb=fibres(m,oc); base=m.mix(m.math('MULTIPLY',fb,.8 if abs(c[0]-c[2])<.1 else .45),base,(*[k*.4 for k in c],1)); fb2=fibres(m,ocoord(m,(1.13,1.07,1.1)),.8); base=m.mix(m.math('MULTIPLY',fb2,.35),base,(*[min(1,k*1.9) for k in c],1))
    if stripes: base=stripes(m,v,base,oc)
    if uvtex:
        t=m.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(uvtex); m.l(v,t.inputs[0]); base=m.mix(m.ramp(ns(m,oc,45,3),(.25,g3(.7)),(.4,g3(ink))),base,t.outputs[0])
    m.l(base,m.b.inputs['Base Color']); m.set(Roughness=rough,Specular_IOR_Level=.25); x=m.bump(ns(m,oc,2.6,3,.5,.8),crinkle*.35,.05); x=m.bump(ns(m,oc,70,4,.7),.25,.004,x)
    if trans: m.set(Transmission_Weight=0); tr=m.n('ShaderNodeBsdfTranslucent'); m.l(base,tr.inputs[0]); mx=m.n('ShaderNodeMixShader'); mx.inputs[0].default_value=trans; m.l(m.b.outputs[0],mx.inputs[1]); m.l(tr.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.out.inputs['Surface'])
    return m.m
def sepuv(m,v): s=m.n('ShaderNodeSeparateXYZ'); m.l(v,s.inputs[0]); return s.outputs[0],s.outputs[1]
# ---------- cloth: every yarn is there
def bil(P,u,v):
    m,n=P.shape[:2]; a=np.clip(u*(m-1),0,m-1.0001); b=np.clip(v*(n-1),0,n-1.0001); i=a.astype(int); j=b.astype(int); a=(a-i)[...,None]; b=(b-j)[...,None]; return P[i,j]*(1-a)*(1-b)+P[i+1,j]*a*(1-b)+P[i,j+1]*(1-a)*b+P[i+1,j+1]*a*b
def curves(Q,rad,mat,name='c'):
    n,K=Q.shape[:2]; h=bpy.data.hair_curves.new(name); h.add_curves([K]*n); h.attributes['position'].data.foreach_set('vector',Q.astype(np.float32).ravel()); a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.broadcast_to(np.asarray(rad,np.float32).reshape(-1,1) if np.ndim(rad) else np.float32(rad),(n,K)).astype(np.float32).ravel().copy()); h.materials.append(mat); return link(bpy.data.objects.new(name,h))
def yarnmat(name,c):
    m=N(name); m.l(m.mix(1.,(*c,1),m.ramp(m.n('ShaderNodeHairInfo').outputs['Random'],(0,g3(.86)),(1,g3(1.1))),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=.95,Specular_IOR_Level=.1,Sheen_Weight=.25); m.bump(m.noise(190,2),.5,.004); return m.m
def weave(P,W_,H_,pitch,colour,weft,twill=4,fray=(.0,.0,.05,.0),fuzz=2500):
    # P: grid of points [across u][down v]; W_,H_ its cloth size; colour(i/n)->material for each warp; fray: left,right,bottom,top in units
    Gu=np.gradient(P,axis=0); Gv=np.gradient(P,axis=1); Nn=np.cross(Gu,Gv); Nn/=np.linalg.norm(Nn,axis=2,keepdims=True)+1e-9
    nu=int(W_/pitch); nv=int(H_/(pitch*1.15)); I,J=np.meshgrid(np.arange(nu),np.arange(nv),indexing='ij'); up=np.where((I+J)%twill==0,-1.,1.) if twill>2 else np.where((I+J)%2==0,-1.,1.); r=pitch*.5; tw=twill>2
    uu=(I+.5)/nu+rng.normal(size=(nu,1))*.0006; vv=(J+.5)/nv+rng.normal(size=(1,nv))*.0008; B0=bil(P,uu,vv); NN=bil(Nn,uu,vv)
    warp=B0+NN*(np.where(up>0,r*.55,-r*(.25 if tw else .55)))[...,None]; wf=B0-NN*(up*r*(.7 if tw else .55))[...,None]; jl,jr=int(fray[0]/pitch),int(fray[1]/pitch); jb=int(fray[2]/(pitch*1.15)); jt=int(fray[3]/(pitch*1.15))
    warp[:,nv-jb:]+=(np.cumsum(rng.normal(size=(nu,jb,3))*.0035,1) if jb else 0); by={}
    for i in range(jl,nu-jr): by.setdefault(colour((i+.5)/nu),[]).append(i)
    for mt,ix in by.items(): curves(warp[ix][:,:],r*(1.12 if tw else 1)*rng.uniform(.9,1.06,len(ix)),mt,'warp')
    w2=wf[:,jt:nv-jb].transpose(1,0,2).copy()
    for a,b in ((slice(0,jl),jl),(slice(nu-jr,nu),jr)):
        if b: w2[:,a]+=rng.normal(size=(w2.shape[0],1,3))*.006
    curves(w2,r*(.6 if tw else 1)*rng.uniform(.9,1.08,len(w2)),weft,'weft')
    n=fuzz; u=rng.random((n,1)); v=rng.random((n,1)); p=bil(P,u[:,0],v[:,0]); q=bil(Nn,u[:,0],v[:,0]); d=rng.normal(size=(n,3)); K=5; t=np.linspace(0,1,K)[None,:,None]; ln=rng.uniform(.02,.07,(n,1,1)); sg=np.sign(rng.normal(size=(n,1,1))); Q=p[:,None]+q[:,None]*sg*(pitch*.6+np.sin(t*math.pi)*.018*rng.random((n,1,1)))+d[:,None]*ln*t*.5+rng.normal(size=(n,K,3))*.003; curves(Q,.0009,weft,'fuzz'); return Nn
def stitches(P,Nn,path,mat,off=.012,ln=.075,gap=.05,rad=.008):    # running stitch: a dash of thread, then under
    path=np.array(path,float); pts=bil(P,path[:,0],path[:,1]); nn=bil(Nn,path[:,0],path[:,1]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; L=s[-1]; a=.02; Q=[]
    at=lambda x,A: np.stack([np.interp(x,s,A[:,k]) for k in range(3)],-1)
    while a<L-ln:
        l=ln*U(.75,1.25); t=np.linspace(a,a+l,7); h=np.sin(np.linspace(0,math.pi,7))**.5; Q.append(at(t,pts)+at(t,nn)*(off*(h*1.6-.6))[:,None]+rng.normal(size=3)*.002); a+=l+gap*U(.7,1.3)
    curves(np.array(Q),rad,mat,'st')
def simcloth(X0,pins,frames=60,bend=6.,shrink=0.,tension=30,mass=.25,damp=5,wind=None):   # let it fall: X0 grid of start points, pins mask
    m,n=X0.shape[:2]; dm=N('tmp').m; o=grid(X0,dm,name='sim'); g=o.vertex_groups.new(name='pin'); g.add([int(i) for i in np.flatnonzero(pins.ravel())],1,'REPLACE'); c=o.modifiers.new('c','CLOTH'); s=c.settings; s.quality=12; s.mass=mass; s.vertex_group_mass='pin'; s.bending_stiffness=bend; s.tension_stiffness=tension; s.compression_stiffness=tension; s.shear_stiffness=tension*.6; s.air_damping=damp; s.shrink_min=shrink; c.collision_settings.use_collision=False; c.point_cache.frame_end=frames; sc=bpy.context.scene; sc.frame_start=1; sc.frame_end=frames
    if wind: e=bpy.data.objects.new('wind',None); link(e); bpy.context.view_layer.objects.active=e; bpy.ops.object.select_all(action='DESELECT'); e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type='WIND'; e.field.strength=wind[0]; e.rotation_euler=wind[1]; e.field.noise=wind[2]
    for f in range(1,frames+1): sc.frame_set(f)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); q=np.empty(m*n*3,np.float32); ev.data.vertices.foreach_get('co',q); bpy.data.objects.remove(o); 
    if wind: bpy.data.objects.remove(e)
    return q.reshape(m,n,3).astype(float)
# ---------- the stuff in the drawer
def match(mat,head,L=2.25,burnt=False):     # square aspen splint, dipped head: a bulb with an uneven lower edge
    a=stick(L,.108,.108,mat,rc=.12,bow=.012,rough=.0015)
    if not head: return [a]
    S_=22; K=28; t=np.linspace(0,1,S_); pr=np.where(t<.18,.058+.021*np.sin(t/.18*math.pi/2),.079*np.sqrt(np.clip(1-((t-.45)/.555)**2,0,1))); pr[(t>=.18)&(t<.45)]=.079; pr=np.maximum(pr,.003); A=np.linspace(0,2*math.pi,K,endpoint=False); lo=L-.2+.018*np.sin(A*2+U(0,6))+.012*np.sin(A*3); X=lo[None]+(L+.05-lo[None])*t[:,None]; R=pr[:,None]*(1+.05*np.sin(A*2+t[:,None]*4+U(0,6))+rng.normal(size=(S_,K))*.012)
    b=grid(np.stack([X,R*np.cos(A)*1.0,R*np.sin(A)],-1),head,name='head',closed=True); b.parent=a; return [a,b]
def toothpick(mat,L=3.25,r=.05,point=.42):
    s=np.r_[np.linspace(0,point,10),np.linspace(point+.1,L-point-.1,16),np.linspace(L-point,L,10)]; d=np.minimum(s,L-s); R=r*np.clip(.12+.88*(d/point)**.8,0,1); A=np.linspace(0,2*math.pi,20,endpoint=False); f=U(0,6); P=np.stack([np.repeat(s[:,None],20,1),R[:,None]*np.cos(A)+.012*np.sin(s/L*3+f)[:,None],R[:,None]*np.sin(A)],-1); P[:,:,1:]+=rng.normal(size=P[:,:,1:].shape)*.0012; return grid(P,mat,name='tp',closed=True)
def button(D,t,mat,hole=.06,sp=.095,rim=.1):   # sewn-through button: raised rim, dished middle, four real holes
    R=D/2; o=lathe([(.0005,0),(R*.8,0),(R*.95,t*.15),(R,t*.45),(R*.985,t*.8),(R*.93,t*.98),(R*.86,t),(R*(.86-rim),t*.8),(R*(.78-rim),t*.66),(R*.3,t*.6),(.0005,t*.6)],mat,96,'btn'); bpy.context.view_layer.objects.active=o
    for sx in(-1,1):
        for sy in(-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=hole,depth=t*4,location=(sx*sp,sy*sp,t/2)); c=bpy.context.object; q=o.modifiers.new('b','BOOLEAN'); q.object=c; q.solver='EXACT'; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
    b=o.modifiers.new('bv','BEVEL'); b.width=.008; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); return o
def thimble(mat,D=.85,H=1.12,inner=None):      # open end up: rows of punched dimples, rolled rim
    nz,na=230,360; z=np.linspace(0,H,nz); r=D/2*(.76+.24*(z/H)**.9); r=np.where(z<.1,r*np.sqrt(np.clip(1-((.1-z)/.1)**2*.35,0,1)),r); A=np.linspace(0,2*math.pi,na,endpoint=False); dep=np.zeros((nz,na)); rows=9; z0,z1=.1,H*.74
    for k in range(rows):
        zc=z0+(z1-z0)*k/(rows-1); cnt=30; ph=(k%2)*math.pi/cnt; da=(A-ph+math.pi/cnt)%(2*math.pi/cnt)-math.pi/cnt; rr=np.interp(zc,z,r); d=np.sqrt((da*rr)[None]**2+(z-zc)[:,None]**2); dep=np.maximum(dep,np.clip(1-(d/.031)**2,0,1)**.7)
    R=r[:,None]-dep*.02; R+=(.012*np.exp(-((z-H*.8)/.012)**2)+.008*np.exp(-((z-H*.84)/.01)**2))[:,None]
    P=np.stack([R*np.cos(A),R*np.sin(A),np.repeat(z[:,None],na,1)],-1); a=grid(P,mat,name='thim',closed=True); bpy.ops.mesh.primitive_torus_add(major_radius=D/2+.004,minor_radius=.028,major_segments=96,minor_segments=12,location=(0,0,H)); b=bpy.context.object; b.data.materials.append(mat); b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons)); c=lathe([(D/2*.95,H),(D/2*.8,.1)],mat,64); d=lathe([(.001,.0),(D/2*.62,.0)],mat,64); return [a,b,c,d]
def pompom(R,cols,n=9000):     # knitting-wool pompom, trimmed by eye
    d=rng.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); K=5; t=np.linspace(.25,1,K)[None,:,None]; L=R*(1+.07*np.sin(d[:,0]*5)+.05*np.sin(d[:,2]*7+1))*rng.uniform(.9,1.05,n); Q=d[:,None]*t*L[:,None,None]+np.cumsum(rng.normal(size=(n,K,3))*.012*R/.5,1); Q[...,2]*=.92; out=[]
    for i,c in enumerate(cols): out.append(curves(Q[i::len(cols)],.0085,yarnmat('pom%d'%i,c),'pom'))
    return out
def cork(D,H,mat,holes=60):
    na,nz=140,120; A=np.linspace(0,2*math.pi,na,endpoint=False); z=np.linspace(0,H,nz); d=np.zeros((nz,na))
    for _ in range(holes): a0,zc,rw,rh=U(0,6.28),U(0,H),U(.012,.05),U(.015,.11); da=(A-a0+math.pi)%(2*math.pi)-math.pi; d=np.maximum(d,np.clip(1.3-((da*D/2/rw)**2)[None]-((z-zc)/rh)[:,None]**2,0,1)*U(.015,.05))
    R=D/2-d+rng.normal(size=(nz,na))*.0015; e=np.minimum(z,H-z); R*=(1-.04*np.clip(1-e/.05,0,1)**2)[:,None]; o=grid(np.stack([R*np.cos(A),R*np.sin(A),np.repeat(z[:,None],na,1)],-1),mat,name='cork',closed=True); c=lathe([(D/2*.97,H-.001),(.001,H)],mat,60); return [o,c]
def corkmat():
    m=N('cork'); oc=ocoord(m,(1,1,1)); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=17; m.l(oc,v.inputs['Vector']); sv=m.n('ShaderNodeSeparateColor'); m.l(v.outputs['Color'],sv.inputs[0]); c=m.ramp(sv.outputs[0],(0,(.43,.25,.125)),(.6,(.5,.3,.15)),(1,(.55,.345,.18))); c=m.mix(m.ramp(ns(m,ocoord(m,(1,1,.5)),9,5,.7),(.55,g3(0)),(.64,g3(.85))),c,(.13,.06,.03,1)); ao=m.n('ShaderNodeAmbientOcclusion',samples=6); ao.inputs['Distance'].default_value=.05; c=m.mix(m.ramp(ao.outputs[1],(.5,g3(.8)),(.95,g3(0))),c,(.09,.04,.02,1)); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.88,Specular_IOR_Level=.25); m.bump(ns(m,oc,40,4),.3,.008); return m.m
def crimpcap(mat,liner,D=1.3,H=.28):       # crown cap: 21 crimped teeth
    na=21*12; A=np.linspace(0,2*math.pi,na,endpoint=False); pr=[(0.001,H),(.3,H),(.46,H-.004),(.545,H-.02),(.575,H-.05),(.585,H-.09),(.6,H-.14),(.625,H-.2),(.645,H-.255),(.65,H-.28)]; R=[];Z=[]
    for r,z in pr: k=np.clip((H-.05-z)/.2,0,1); R.append(r*(D/1.3)*(1+0*A)+k*.026*np.cos(21*A)); Z.append(z+k*.012*np.cos(21*A)+0*A)
    R=np.array(R);Z=np.array(Z); o=grid(np.stack([R*np.cos(A),R*np.sin(A),Z],-1),mat,name='cap',closed=True,thick=.012); return [o]
def paperscrap(w,h,mat,curl=.02,jag=.004,full=True,n=14,uvsize=None):     # snipped with scissors, lifting at the corners; lies in local xz facing -y
    a=np.linspace(0,1,n); X,Z=np.meshgrid(a,a,indexing='ij'); c=rng.uniform(-1,1,4); Y=-(curl*((X-.5)**2*4*(.5+.5*c[0])+ (Z-.5)**2*4*(.5+.5*c[1]))+curl*.6*(X-.5)*(Z-.5)*4*c[2]); sk=rng.normal(size=4)*jag*3
    PX=(X-.5)*w+sk[0]*Z+sk[1]*(X-.5)*Z+np.where((X==0)|(X==1),rng.normal(size=X.shape)*jag*.4,0); PZ=(Z-.5)*h+sk[2]*X+sk[3]*X*Z; uv=np.stack([X,Z],-1) if full else np.stack([X*uvsize[0]+rng.random()*.6,Z*uvsize[1]+rng.random()*.6],-1); return grid(np.stack([PX,Y,PZ],-1),mat,uv,.006)
