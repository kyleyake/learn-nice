# diecast cars, third go: a thin curved shell with real wheel arches; glass, joints and trim printed on, as on the real toys
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *; from cartypes import T
studio(1500,900,40)
def pmat(k):
    LX,HZ=(7.6,2.8) if k=='bus' else (5.2,2.1)
    m=bpy.data.materials.new('carpaint_'+k); m.use_nodes=True; t=m.node_tree; n=t.nodes; b=n['Principled BSDF']; L=t.links.new; col=n.new('ShaderNodeRGB'); col.name='COL'; co=n.new('ShaderNodeTexCoord'); P=n.new('ShaderNodeSeparateXYZ'); L(co.outputs['Object'],P.inputs[0]); Nn=n.new('ShaderNodeSeparateXYZ'); L(co.outputs['Normal'],Nn.inputs[0])
    def ma(op,a,b_=0,c=0):
        q=n.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b_,c)):
            if hasattr(v,'node'): L(v,q.inputs[i])
            else: q.inputs[i].default_value=v
        return q.outputs[0]
    def tex(f,u,v,su,sv,ou,ov):
        c=n.new('ShaderNodeCombineXYZ'); L(ma('MULTIPLY_ADD',u,1/su,ou/su),c.inputs[0]); L(ma('MULTIPLY_ADD',v,1/sv,ov/sv),c.inputs[1]); q=n.new('ShaderNodeTexImage'); q.image=bpy.data.images.load(H_+f'/masks/{k}_{f}.png'); q.image.pack(); q.image.colorspace_settings.name='Non-Color'; q.extension='CLIP'; q.interpolation='Cubic'; L(c.outputs[0],q.inputs[0]); return q.outputs[0]
    def mix(f,a,b_):
        q=n.new('ShaderNodeMix'); q.data_type='RGBA'; L(f,q.inputs[0]); [L(v,q.inputs[i]) if hasattr(v,'node') else setattr(q.inputs[i],'default_value',(*v,1)) for v,i in((a,6),(b_,7))]; return q.outputs[2]
    X,Y,Z=P.outputs; sd=tex('side',X,Z,LX,HZ,LX/2,0); fr=tex('front',Y,Z,2.4,HZ,1.2,0); re=tex('rear',Y,Z,2.4,HZ,1.2,0); tp=tex('top',X,Y,LX,2.4,LX/2,1.2)
    q=mix(ma('GREATER_THAN',X,0),fr,re); q=mix(ma('GREATER_THAN',Nn.outputs[2],.95),q,tp); q=mix(ma('MULTIPLY',ma('GREATER_THAN',ma('ABSOLUTE',Nn.outputs[1]),.62),ma('GREATER_THAN',ma('ABSOLUTE',Y),.42)),q,sd); q=mix(ma('LESS_THAN',Nn.outputs[2],-.5),q,(0,1,0)); S=n.new('ShaderNodeSeparateColor'); L(q,S.inputs[0]); g,d,c=S.outputs[:3]
    ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.05; a_=n.new('ShaderNodeMapRange'); L(ao.outputs[1],a_.inputs[0]); a_.inputs[1].default_value=.3; a_.inputs[2].default_value=.8; a_.inputs[3].default_value=.5; mu=n.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; L(col.outputs[0],mu.inputs[6]); L(a_.outputs[0],mu.inputs[7])
    o=mix(g,mu.outputs[2],(.03,.037,.041)); o=mix(c,o,(.66,.65,.63)); o=mix(ma('MULTIPLY',d,.93),o,(.012,.012,.012)); L(o,b.inputs['Base Color']); fv=n.new('ShaderNodeValue'); fv.name='FIN'; fin=fv.outputs[0]; pl_=ma('SUBTRACT',1,fin); L(ma('MULTIPLY',ma('MULTIPLY',c,ma('SUBTRACT',1,d)),ma('MULTIPLY_ADD',pl_,.8,.2)),b.inputs['Metallic']); L(ma('ADD',ma('ADD',ma('MULTIPLY_ADD',g,-.2,.36),ma('MULTIPLY',d,.2)),ma('MULTIPLY',fin,.1)),b.inputs['Roughness']); L(ma('MULTIPLY',ma('SUBTRACT',1,ma('MULTIPLY',d,.9)),ma('MULTIPLY_ADD',pl_,.5,.0)),b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value=.12; L(ma('MULTIPLY',fin,.22),b.inputs['Subsurface Weight']); b.inputs['Subsurface Scale'].default_value=.06; L(ma('MULTIPLY_ADD',pl_,.1,.4),b.inputs['Specular IOR Level']); b.inputs['Coat IOR'].default_value=1.6
    out=[q for q in n if q.type=='OUTPUT_MATERIAL'][0]; tr=n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.78,.83,.81,1); gl=n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.06; fz=n.new('ShaderNodeFresnel'); fz.inputs[0].default_value=1.5; ge=n.new('ShaderNodeNewGeometry'); m1=n.new('ShaderNodeMixShader'); L(ma('MULTIPLY',ma('MULTIPLY',fz.outputs[0],1.3),ma('SUBTRACT',1,ge.outputs['Backfacing'])),m1.inputs[0]); L(tr.outputs[0],m1.inputs[1]); L(gl.outputs[0],m1.inputs[2]); m2=n.new('ShaderNodeMixShader'); L(ma('MULTIPLY',ma('GREATER_THAN',g,.5),ma('SUBTRACT',1,d)),m2.inputs[0]); L(b.outputs[0],m2.inputs[1]); L(m1.outputs[0],m2.inputs[2]); L(m2.outputs[0],out.inputs[0])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.008; bp.invert=True; L(ma('ADD',d,ma('MULTIPLY',g,.4)),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); return m
sp=lambda v,p: np.sign(v)*np.abs(v)**p
def spline(P):       # smooth curve through the points, no overshoot
    x,y=np.array(P).T; xs=np.linspace(x[0],x[-1],600); ys=np.interp(xs,x,y); k=np.hanning(17); k/=k.sum(); e=np.pad(ys,8,mode='reflect',reflect_type='odd'); return lambda q:np.interp(q,xs,np.convolve(e,k,'valid'))
RC=dict(old=.24,bus=.17,mini=.12,sal=.1,brk=.11,coupe=.12,pick=.1,van=.14); BW=dict(old=.1,coupe=.07)
def hwid(x,L,W): return W*(1-.045*np.abs(x/(L/2))**3)
def nose(y,L,W,rc,bow):       # how far the end of the car reaches at this y
    b=hwid(L/2,L,W); a=np.abs(y); return L/2-bow*(y/W)**2-np.where(a>b-rc,rc-np.sqrt(np.clip(rc**2-(a-(b-rc))**2,0,None)),0)
def fil(P,n=5):       # a folded line whose folds have a small set radius
    P=[A3(*p) for p in P]; o=[]
    for k,(x,y,r) in enumerate(P):
        p=A3(x,y)
        if r<=0 or k in(0,len(P)-1): o.append(p); continue
        a=P[k-1][:2]-p; b=P[k+1][:2]-p; la,lb=np.linalg.norm(a),np.linalg.norm(b); a/=la; b/=lb; h=math.acos(np.clip(a@b,-1,1))/2; t=min(r/math.tan(h),la*.48,lb*.48); r_=t*math.tan(h); c=p+(a+b)/np.linalg.norm(a+b)*(r_/math.sin(h)); u0=p+a*t-c; u1=p+b*t-c; w=math.acos(np.clip(u0@u1/(r_*r_+1e-12),-1,1))
        for f in np.linspace(0,1,n): o.append(c+(u0*math.sin((1-f)*w)+u1*math.sin(f*w))/max(math.sin(w),1e-6))
    return np.array(o)
def shell(name,s):
    L,W,belt=s['L'],s['W'],s['belt']; top=spline(s['top']); zb=.235; rc=RC[name]; bow=BW.get(name,.045); e_=.032 if name!='old' else .07; rs={'old':.13,'bus':.03}.get(name,.036); fr=np.linspace(1,-1,13)
    d=np.unique(np.r_[0,.06,.2,.45,.75,1.]*e_); d=np.unique(np.r_[d,rc*(1-np.cos(np.linspace(0,math.pi/2,9)))]); x0=np.r_[-L/2+d,np.linspace(-L/2+max(rc,e_)+.04,L/2-max(rc,e_)-.04,90),(L/2-d)[::-1]]; V_=[]
    for x in x0:
        q=L/2-abs(x); e=e_-math.sqrt(max(0,e_**2-(e_-min(q,e_))**2)); w=hwid(x,L,W); w=w-(rc-math.sqrt(max(0,rc**2-(rc-min(q,rc))**2))); zt=top(x+L/2)-e; z0=zb+e; zc=min(belt-.2,zt-.12)
        side=fil([(0,z0,0),(w-.07,z0,.03),(w-.018,z0+.09,.03),(w,zc,.012),(w-.028-.1*max(0,zt-zc-.1),zt,rs),(0,zt+.02,0)])[1:-1]; yb,yt=side[0][0],side[-1][0]
        loop=[(-f*yb,z0) for f in fr[::1]][:-1]+[tuple(p) for p in side]+[(f*yt,zt+.02*(1-f*f)) for f in fr[1:-1]]+[(-p[0],p[1]) for p in side[::-1]]
        loop=loop[1:]      # the first point is the last of the left side
        k=max(0,1-q/.8)**1.5
        for y,z in loop: V_.append((x-math.copysign(1,x)*bow*(y/W)**2*k,y,z))
    M=len(loop); N_=len(x0); F=[(i*M+a,i*M+(a+1)%M,(i+1)*M+(a+1)%M,(i+1)*M+a) for i in range(N_-1) for a in range(M)]; ns=len(side); bi=[M-1]+list(range(0,11))+[11]; ti=[11+ns-1+k for k in range(13)]; ti[-1]=11+ns-1+12; ti=ti[::-1]
    cap=[(bi[k],bi[k+1],ti[k+1],ti[k]) for k in range(12)]+[tuple(range(11,11+ns)),tuple(range(ti[0],M))]
    F+=[c[::-1] for c in cap]+[tuple(v+(N_-1)*M for v in c) for c in cap]
    me=bpy.data.meshes.new(name); me.from_pydata(V_,[],F); me.validate(); lo=link(bpy.data.objects.new(name,me))
    import bmesh; bm_=bmesh.new(); bm_.from_mesh(me); bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces); print(name,'open edges',sum(1 for g in bm_.edges if not g.is_manifold)); bm_.to_mesh(me); bm_.free()
    a0,a1,b0,b1,H=s['gh']; V_=[]; rg=.09 if name!='old' else .2; re=.05 if name not in('old',) else .12; hh=H-belt; rows=[(z,0) for z in(-.1,0,.2*hh,.45*hh,.7*hh,hh-re)]+[(hh-re+re*math.sin(a),re*(1-math.cos(a))) for a in np.linspace(.3,math.pi/2,5)]+[(hh+.004+.012*f,re+f*(min((b1-b0)/2,s['rw'])-re)) for f in((.2,.45,.7) if b1-b0>1.15 else (.12,))]
    for z,e in rows:
        t=max(0,min(1,z/hh)); xf=a0+(b0-a0)*t+e; xr=a1+(b1-a1)*t-e; w=s['gw']+(s['rw']-s['gw'])*t-e; w=max(w,.05); r=max(.02,rg-e*.4) if e<.1 else .05; m0=xf-L/2; m1=xr-L/2; ring=[]
        for cx,cy,a_ in((m1-r,w-r,0),(m0+r,w-r,90),(m0+r,-w+r,180),(m1-r,-w+r,270)):
            arc=[(cx+r*math.cos(math.radians(a_+f)),cy+r*math.sin(math.radians(a_+f))) for f in np.linspace(0,90,7)]
            if ring: p,q=ring[-1],arc[0]; ring+=[(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f) for f in np.linspace(0,1,9)[1:-1]]
            ring+=arc
        p,q=ring[-1],ring[0]; ring+=[(p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f) for f in np.linspace(0,1,9)[1:-1]]
        mid=(m0+m1)/2; V_+=[(x+(1 if x<mid else -1)*(.05 if x<mid else .03)*(y/w)**2*max(0,1-abs(x-(m0 if x<mid else m1))/.6),y,belt+z) for x,y in ring]
    M=len(ring); N_=len(rows); F=[(i*M+j_,i*M+(j_+1)%M,(i+1)*M+(j_+1)%M,(i+1)*M+j_) for i in range(N_-1) for j_ in range(M)]+[tuple(range(M))[::-1],tuple((N_-1)*M+j_ for j_ in range(M))]
    me=bpy.data.meshes.new(name+'g'); me.from_pydata(V_,[],F); up=link(bpy.data.objects.new(name+'g',me)); return lo,up
blk=flat('tyre',(.018,.017,.016),.75,use=False); arch_=flat('arch',(.008,.008,.008),.9,use=False); chrome=flat('tin',(.6,.59,.57),.3,use=False,Metallic=1.); alloy=flat('alloy',(.5,.5,.49),.4,use=False,Metallic=1.); lens=flat('lens',(.55,.56,.55),.05,use=False,Coat_Weight=1.); refl=flat('refl',(.85,.85,.82),.1,use=False,Metallic=.9); plate=flat('plate',(.66,.65,.6),.35,use=False); red=flat('lampred',(.36,.012,.01),.1,use=False,Coat_Weight=1.); amb=flat('lampamber',(.55,.17,.01),.1,use=False,Coat_Weight=1.); trim=flat('trim',(.03,.03,.031),.5,use=False)
inn=[flat('seat%d'%i,c,.7,use=False) for i,c in enumerate([(.16,.16,.155),(.42,.29,.16),(.45,.09,.06)])]
def rod(m,a,b,pr,M=28,caps=True): turned(m,a,b,pr,M=M,wob=0,caps=caps)
def pad(m,c,r,n=2.6,K=11,M=20,yaw=0):       # a smooth cushion, squarish: lamps, mirrors
    la=np.linspace(-math.pi/2,math.pi/2,K); th=np.linspace(0,2*math.pi,M,endpoint=False); p=2/n; X=sp(np.cos(la),p)[:,None]*sp(np.cos(th),p); Y=sp(np.cos(la),p)[:,None]*sp(np.sin(th),p); Z=np.repeat(sp(np.sin(la),p)[:,None],M,1); v=np.stack([X*r[0],Y*r[1],Z*r[2]],-1).reshape(-1,3); q=np.array([[math.cos(yaw),-math.sin(yaw),0],[math.sin(yaw),math.cos(yaw),0],[0,0,1]]); v=v@q.T+A3(*c); bag(m).add(v,[(i*M+j,i*M+(j+1)%M,(i+1)*M+(j+1)%M,(i+1)*M+j) for i in range(K-1) for j in range(M)],v,(1,1,1,1),NOW,(.5,.5,0),True)
def band(m,L,W,sg,z,hz,ex,out,xin):       # a bumper: a slim blade that follows the nose round
    rc,bow=ex; b=float(hwid(L/2,L,W)); y=np.r_[[-b]*2,-(b-rc)-rc*np.cos(np.linspace(0,math.pi/2,9)),np.linspace(-(b-rc),b-rc,15)[1:-1],(b-rc)+rc*np.sin(np.linspace(0,math.pi/2,9)),[b]*2]; xx=nose(y,L,W,rc,bow); xx[:2]=[L/2-xin,L/2-bow-rc-.02]; xx[-2:]=[L/2-bow-rc-.02,L/2-xin]; p=np.c_[sg*xx,y]; d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nn=np.c_[d[:,1],-d[:,0]]*sg; q=np.linspace(0,2*math.pi,14,endpoint=False); V_=[]
    for a_,n_ in zip(p,nn): V_+=[(a_[0]+n_[0]*(out*sp(math.cos(t),.6)-.01),a_[1]+n_[1]*(out*sp(math.cos(t),.6)-.01),z+hz*sp(math.sin(t),.5)) for t in q]
    k=len(q); N_=len(p); V_=np.array(V_); f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(N_-1) for j in range(k)]+[tuple(range(k)),tuple((N_-1)*k+j for j in range(k))]; bag(m).add(V_,f,V_,(1,1,1,1),NOW,(.5,.5,0),True)
def wheel(x,sy,W,r,kind):
    o=sy*(W-.012); i=sy*(W-.2); y=lambda t:o+sy*t; R_=r
    rod(blk,(x,i,r),(x,o,r),[(0,R_*.9),(.08,R_*.975),(.2,R_),(.8,R_),(.92,R_*.975),(1,R_*.92),(1.0,R_*.64)],40,False); rod(arch_,(x,y(-.05),r),(x,y(-.045),r),[(0,R_*.7),(1,R_*.7)])
    if kind=='alloy':
        rod(alloy,(x,y(-.03),r),(x,y(.0),r),[(0,R_*.68),(.6,R_*.7),(1,R_*.66),(1,R_*.61),(0,R_*.59)],40)
        for k in range(5):
            for e in(-.13,.13): a=k*2*math.pi/5+.3; stick(alloy,(x+math.cos(a)*R_*.08,y(-.014),r+math.sin(a)*R_*.08),(x+math.cos(a+e)*R_*.62,y(-.014),r+math.sin(a+e)*R_*.62),.03,.016,(0,sy,0),rough=0,j=0)
        rod(alloy,(x,y(-.03),r),(x,y(.002),r),[(0,R_*.17),(.8,R_*.16),(1,R_*.1)])
    else:
        rod(chrome,(x,y(-.03),r),(x,y(.0),r),[(0,R_*.68),(.6,R_*.7),(1,R_*.66),(1.,R_*.6),(.55,R_*.55),(.5,R_*.42),(.95,R_*.34),(1.25,R_*.2),(1.3,.004)],40)
def smooth_(o):
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update(); bpy.context.view_layer.objects.active=o; [z.select_set(False) for z in bpy.data.objects]; o.select_set(True); bpy.ops.object.shade_auto_smooth(angle=math.radians(35)); q=o.modifiers.new('w','WEIGHTED_NORMAL'); q.keep_sharp=True; q.weight=100; [bpy.ops.object.modifier_apply(modifier=q.name) for q in list(o.modifiers)]
for nm,s in T.items():
    BAG.clear(); before=set(bpy.data.objects); L,W,r=s['L'],s['W'],s['r']; lo,up=shell(nm,s); paint=pmat(nm); ex=(RC[nm],BW.get(nm,.045))
    for o in(lo,up): o.data.materials.append(paint); o.data.materials.append(arch_)
    for o in(lo,up): smooth_(o)
    ref=link(lo.copy()); ref.data=lo.data.copy()
    for x in s['wx']:       # cut the arches
        for sy in(-1,1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r+.045,depth=.5,location=(x-L/2,sy*(W+.02),r+.01),rotation=(math.pi/2,0,0)); c=bpy.context.object; c.data.materials.append(arch_); md=lo.modifiers.new('b','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'; bpy.context.view_layer.objects.active=lo; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c); a=np.linspace((aa:=math.asin((.262-r)/(r+.043))),math.pi-aa,44); wy=float(hwid(x-L/2,L,W))-.004
            tube(chrome if nm in('sal',) else trim if nm in('mini','brk') else arch_,[((x-L/2)+math.cos(q)*(r+.043),sy*(wy-.03*max(0,(.42-r-math.sin(q)*(r+.043))/.2)),r+.01+math.sin(q)*(r+.043)) for q in a],.011 if nm in('sal','old') else .017,8); wheel(x-L/2,sy,W-.035,r,'alloy' if nm in('mini','brk','coupe') else 'cap')
    if nm=='pick':
        bpy.ops.mesh.primitive_cube_add(size=1,location=(3.33-L/2,0,1.1),scale=(1.5,1.36,.72)); c=bpy.context.object; c.data.materials.append(trim); md=lo.modifiers.new('b','BOOLEAN'); md.object=c; md.solver='EXACT'; bpy.context.view_layer.objects.active=lo; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
    a0_,a1_,b0_,b1_,H_t=s['gh']; bl=s['belt']; sm=inn[{'mini':0,'sal':1,'brk':0,'old':2,'coupe':1,'pick':0,'bus':1,'van':0}[nm]]; gx=s['gw']; pad(inn[0],((a0_+a1_)/2-L/2,0,bl+.02),((a1_-a0_)/2-.16,gx-.07,.03),9.); pad(inn[0],(a0_+.3-L/2,0,bl+.05),(.16,gx-.12,.06),6.)
    rowsx=[s['b'][0]-.12] if nm in('pick','van') else [s['b'][0]-.15,s['q']-.12] if nm!='bus' else list(np.arange(1.2,6.6,.82)); ht=H_t-bl
    for X0 in rowsx:
        for sy in(-1,1): pad(sm,(X0-L/2,sy*gx*.5,bl+.09*ht/.5),(.055,gx*.36,.17*ht/.5),6.,yaw=0); pad(sm,(X0+.02-L/2,sy*gx*.5,bl+.315*ht/.5),(.03,gx*.16,.045),5.)
    xs=a0_+(.62 if nm not in('van','bus') else .5)-L/2; tube(trim,[(xs-.03*math.sin(t),-gx*.5+.15*math.cos(t),bl+.13+.13*math.sin(t)) for t in np.linspace(0,2*math.pi,25)],.013,6)
    if nm in('van','bus'): [pad(paint,(x_-L/2,0,H_t+.016),(.022,s['rw']-.12,.014),8.) for x_ in np.arange(b0_+.35,b1_-.2,.42)]
    top=lambda x:float(np.interp(x,*zip(*s['top']))); nz=top(0); old=nm in('sal','old','pick'); bm=chrome if old else trim
    for sg in(-1,1): band(bm,L,W,sg,.43 if nm!='van' else .47,.026 if old else .075,ex,.032 if old else .035,.34); rod(arch_,(-L/2+.4,0,.24),(L/2-.4,0,.24),[(0,.2),(1,.2)],8) if sg>0 else None
    fx=lambda y:-float(nose(y,L,W,*ex))
    for sy in(-1,1):
        if nm=='old': y,z=sy*.44,.6; X_=fx(y)-.02; rod(chrome,(X_+.16,y,z),(X_-.012,y,z),[(0,.07),(.5,.105),(.95,.108),(1,.1)],32); pad(refl,(X_-.004,y,z),(.022,.09,.09),2.); y2=.5
        elif nm=='sal':
            for y,rr in((sy*.6,.078),): X_=fx(y); rod(chrome,(X_+.12,y,.65),(X_-.004,y,.65),[(0,.092),(.95,.092),(1,.085)],32); pad(refl,(X_+.0,y,.65),(.016,.08,.08),2.)
        else: y=sy*(W-.21); ya=math.atan2(1,1)*0; X_=fx(y); pad(arch_,(X_+.046,y,nz-.085),(.045,.19,.088),9.,yaw=-sy*.08); pad(refl,(X_+.04,y,nz-.085),(.047,.166,.068),8.,yaw=-sy*.08); pad(lens,(X_+.036,y+sy*.05,nz-.085),(.048,.055,.055),2.4,yaw=-sy*.08); pad(lens,(X_+.037,y,nz-.09),(.058,.142,.068),3.2,yaw=sy*.42) if 0 else None; pad(amb,(fx(sy*(W-.055))+.05,sy*(W-.055),nz-.08),(.045,.03,.062),6.,yaw=-sy*.7)
        y=sy*(W-.13 if nm!='old' else W-.2); X_=-fx(y); hz={'mini':.13,'sal':.055,'brk':.15,'old':.06,'van':.16,'coupe':.05,'pick':.1,'bus':.16}[nm]; zc={'mini':.74,'sal':.68,'brk':.76,'old':.56,'van':.85,'coupe':.62,'pick':.7,'bus':.85}[nm]; pad(red,(X_-.05,y,zc),(.052,.075 if nm!='sal' else .13,hz),8.,yaw=-sy*.08); nm!='old' and pad(amb,(X_-.0475,y,zc-hz*.45),(.052,.07 if nm!='sal' else .125,.026),8.,yaw=-sy*.08)
        a0=s['gh'][0]; b=s['belt']; x=a0+.36-L/2; yb=sy*(s['gw']+.03); tube(bm,[(x,yb-sy*.04,b+.05),(x-.02,yb+sy*.03,b+.09)],.014,6); pad(bm if old else paint and trim,(x-.02,yb+sy*.085,b+.12),(.035,.075,.05),5.,yaw=sy*.15)
    for sg in(-1,1):       # plates
        X_=sg*(L/2+.046) if old or sg<0 else L/2+.0; z=.43 if sg<0 or old else .60; pad(plate,(X_ if sg<0 or old else L/2-.0,0,z),(.012,.25,.052),9.,K=9,M=24); [tube(arch_,[(X_+sg*.014,y,z-.027),(X_+sg*.014,y,z+.027)],.011,4) for y in(-.17,-.13,-.05,0,.05,.13,.17)]
    flush(False)
    for o in [o for o in bpy.data.objects if o not in before and o.type=='MESH' and o.data.materials[0]==paint]: o['body']=1
    bpy.context.view_layer.objects.active=lo; vg=lo.vertex_groups.new(name='flank'); vg.add([v.index for v in lo.data.vertices if v.co.z<9 and (nm!='pick' or abs(v.co.y)>.72)],1,'REPLACE'); q=lo.modifiers.new('t','DATA_TRANSFER'); q.object=ref; q.use_loop_data=True; q.data_types_loops={'CUSTOM_NORMAL'}; q.loop_mapping='POLYINTERP_NEAREST'; q.vertex_group='flank'; bpy.ops.object.modifier_apply(modifier='t'); bpy.data.objects.remove(ref)
    for o in [o for o in bpy.data.objects if o not in before and o.type=='MESH']: o['car']=nm; o.name='CAR_'+nm+'_'+o.name
    [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o not in before and o.type!='MESH']]
bpy.ops.wm.save_as_mainfile(filepath=H_+'/cars.blend'); print('SHOT cars',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'))
