import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
import bmesh
try: import openvdb
except ImportError: import pyopenvdb as openvdb
OUT=S+'/lab/trees/'; r=np.random.default_rng(11); TAU=2*math.pi
# ---------- helpers
def strands(name,P,rad,mat):     # P n,K,3 : real round strands
    P=np.asarray(P,np.float32); n,K,_=P.shape; h=bpy.data.hair_curves.new(name); h.add_curves([K]*n); h.attributes['position'].data.foreach_set('vector',P.ravel()); a=h.attributes.get('radius') or h.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',np.broadcast_to(np.asarray(rad,np.float32),(n,K)).ravel().astype(np.float32)); h.materials.append(mat); return link(bpy.data.objects.new(name,h))
def mesh(name,v,f,mat,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,x)) for x in v],[],[tuple(map(int,x)) for x in f]); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); return link(bpy.data.objects.new(name,me))
def lathe(name,prof,mat,seg=96,fn=None):   # prof [(r,z)] ; fn(r,z,a)->r,z
    v=[];f=[];M=len(prof)
    for i,(R,z) in enumerate(prof):
        for k in range(seg):
            a=k/seg*TAU; R2,z2=fn(R,z,a) if fn else (R,z); v.append((R2*math.cos(a),R2*math.sin(a),z2))
    for i in range(M-1):
        for k in range(seg): f.append((i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k))
    f.append(tuple(range(seg))[::-1]); f.append(tuple((M-1)*seg+k for k in range(seg))); return mesh(name,v,f,mat)
def path(ctrl,n):    # catmull-rom
    c=np.array(ctrl,float); c=np.vstack([2*c[0]-c[1],c,2*c[-1]-c[-2]]); m=len(c)-3; t=np.linspace(0,m-1e-6,n); i=t.astype(int); u=(t-i)[:,None]; a,b,d,e=c[i],c[i+1],c[i+2],c[i+3]; return .5*(2*b+(d-a)*u+(2*a-5*b+4*d-e)*u**2+(3*b-a-3*d+e)*u**3)
def frame(p):
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True)+1e-9; u=np.zeros_like(p); w=np.cross(t[0],[.31,.9,.2]); w/=np.linalg.norm(w)
    for i in range(len(p)): w=w-t[i]*(w@t[i]); w/=np.linalg.norm(w); u[i]=w
    return t,u,np.cross(t,u)
def sweep(name,p,R,mat,seg=14,rough=0.,smooth=True):
    p=np.asarray(p,float); t,u,w=frame(p); R=np.broadcast_to(R,len(p)); v=[]
    for i in range(len(p)):
        for k in range(seg): a=k/seg*TAU; q=R[i]*(1+rough*r.normal()); v.append(p[i]+(u[i]*math.cos(a)+w[i]*math.sin(a))*q)
    f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(len(p)-1) for k in range(seg)]+[tuple(range(seg))[::-1],tuple((len(p)-1)*seg+k for k in range(seg))]; return mesh(name,v,f,mat,smooth)
def ply(p,R,rad,pitch,n=3,ph=0):    # n plies twisted round a path
    t,u,w=frame(p); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; out=[]
    for k in range(n): a=s/pitch*TAU+k/n*TAU+ph; out.append(p+(u*np.cos(a)[:,None]+w*np.sin(a)[:,None])*R)
    return np.array(out)
def hairmat(name,cols,rough=.8,sheen=.2,spec=.3):
    m=N(name); m.l(m.ramp(m.n('ShaderNodeHairInfo').outputs['Random'],*[(i/max(1,len(cols)-1),c) for i,c in enumerate(cols)]),m.b.inputs['Base Color']); m.set(Roughness=rough,Sheen_Weight=sheen,Specular_IOR_Level=spec); return m.m
def fuzz(o,n,mat,L,rad,lay=.5):    # stray fibres on a surface
    p,nn=scatter(o,n,r); K=6; d=r.normal(size=(n,3)); d-=nn*(d*nn).sum(1,keepdims=True)*(1-0); d/=np.linalg.norm(d,axis=1,keepdims=True); d=d+nn*r.uniform(0,lay,n)[:,None]; l=r.uniform(*L,n); q=np.empty((n,K,3)); c=p.copy()
    for k in range(K): q[:,k]=c; d=d+r.normal(size=(n,3))*.45; d/=np.linalg.norm(d,axis=1,keepdims=True); c=c+d*(l/K)[:,None]
    x=strands(o.name+'_f',q,rad,mat); x.matrix_world=o.matrix_world; return x
def wood(name,c1,c2,sc=9,stretch=.06,tex=False):
    m=N(name); co=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,stretch); m.l(co.outputs['Object'],mp.inputs[0]); q=m.n('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc*4; q.inputs['Detail'].default_value=5; q.inputs['Roughness'].default_value=.65; m.l(mp.outputs[0],q.inputs['Vector']); m.l(m.ramp(q.outputs[0],(.33,c1),(.62,c2)),m.b.inputs['Base Color']); m.set(Roughness=.75,Specular_IOR_Level=.25); m.bump(q.outputs[0],.5,.012); return m.m
def plain(name,c,rough=.6,metal=0,nz=.12,sc=8,b=.006):
    m=N(name); m.l(m.mix(m.noise(sc,4),(*[x*(1-nz*2) for x in c],1),(*[min(1,x*(1+nz*2)) for x in c],1)),m.b.inputs['Base Color']); m.set(Roughness=rough,Metallic=metal); m.bump(m.noise(sc*6,3),.25,b); return m.m
def fromsdf(name,F,org,vox,mat,adapt=.0):
    g=openvdb.FloatGrid(1.0); g.copyFromArray(F.astype(np.float32)); pts,tri,quad=g.convertToPolygons(isovalue=0.,adaptivity=adapt); v=pts*vox+np.array(org); f=[tuple(q)[::-1] for q in quad]+[tuple(q)[::-1] for q in tri]; return mesh(name,v,f,mat),v
def fbm(X,Y,Z,s,seed,o=3):    # cheap smooth noise by sums of sines
    g=np.random.default_rng(seed); out=0.
    for k in range(o*4): d=g.normal(size=3); d/=np.linalg.norm(d); fr=s*2**(k//4); out=out+np.sin((X*d[0]+Y*d[1]+Z*d[2])*fr+g.random()*TAU)/2**(k//4)
    return out/4
def pores(F,org,vox,n,med,sig,lo,hi):    # bubbles in the foam, bored right through the surface
    nx,ny,nz=F.shape; I=np.argwhere((F<.03)&(F>-.3)); I=I[r.integers(0,len(I),n)]; R=np.clip(np.exp(r.normal(math.log(med),sig,n)),lo,hi)
    for (i,j,k),q in zip(I,R):
        e=q/vox; m=int(e*1.35)+2; a0,b0,c0=max(0,i-m),max(0,j-m),max(0,k-m); a1,b1,c1=min(nx,i+m+1),min(ny,j+m+1),min(nz,k+m+1); x,y,z=np.ogrid[a0-i:a1-i,b0-j:b1-j,c0-k:c1-k]; s=r.uniform(.78,1.25,3); d=(np.sqrt((x/s[0])**2+(y/s[1])**2+(z/s[2])**2)-e)*vox; F[a0:a1,b0:b1,c0:c1]=np.maximum(F[a0:a1,b0:b1,c0:c1],-d)
def pores2(F,J,vox):   # the finest bubbles, only where the surface is
    for i,j,k in J:
        m=3; e=r.uniform(1.1,2.3); a=[slice(max(0,q-m),q+m+1) for q in (i,j,k)]; g=np.ogrid[a[0].start-i:min(F.shape[0],i+m+1)-i,a[1].start-j:min(F.shape[1],j+m+1)-j,a[2].start-k:min(F.shape[2],k+m+1)-k]; d=(np.sqrt(g[0]**2+g[1]**2+g[2]**2)-e)*vox; F[tuple(a)]=np.maximum(F[tuple(a)],-d)
def grid(lo,hi,vox):
    a=[np.arange(l,h,vox,dtype=np.float32) for l,h in zip(lo,hi)]; return np.meshgrid(*a,indexing='ij')
def paint(o,val,name='mix'): a=o.data.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',val.astype(np.float32))
# ---------- shared materials
PICK=wood('pick',(.5,.33,.17),(.78,.6,.38)); BEECH=wood('beech',(.36,.2,.09),(.52,.32,.16),5); WIRE=plain('wire',(.5,.49,.46),.35,1,.1); BRASS=plain('brass',(.62,.45,.2),.3,1,.1); JUTE=hairmat('jute',[(.33,.22,.11),(.5,.36,.2),(.62,.48,.29)],.9)
def corkmat():
    m=N('cork'); g=m.n('ShaderNodeTexVoronoi'); g.inputs['Scale'].default_value=11; c=m.n('ShaderNodeTexCoord'); m.l(c.outputs['Object'],g.inputs['Vector']); base=m.mix(m.noise(20,4),(.42,.25,.12,1),(.68,.46,.26,1)); base=m.mix(.35,base,m.ramp(g.outputs['Color'],(.2,(.36,.2,.09)),(.8,(.72,.5,.3))))
    pit=m.ramp(m.noise(9,5,.72),(.31,(1,1,1)),(.38,(0,0,0))); m.l(m.mix(pit,base,(.1,.05,.025,1)),m.b.inputs['Base Color']); m.t.links.new(m.mix(1.,m.b.inputs['Base Color'].links[0].from_socket,(.62,.54,.45,1),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=.9,Specular_IOR_Level=.2); m.bump(m.math('MULTIPLY',pit,-1.),1,.05,m.bump(m.noise(45,4),.5,.015)); return m.m
CORK=corkmat(); BEAD=plain('bead',(.42,.1,.035),.32,0,.12,3,.002)
def cork(h,R=.6,name='cork'): return lathe(name,[(R*.93,0),(R*.985,.03),(R,.08)]+[(R,z) for z in np.linspace(.12,h-.1,12)]+[(R*.99,h-.05),(R*.94,h),(R*.5,h),(.02,h)],CORK,96,lambda q,z,a:(q*(1+.012*math.sin(3*a+z*2)+.006*r.normal()),z))
def pick(x,y,z0,L,lean=(0,0),R=.05,name='pick'):    # toothpick, both ends sharpened
    z=np.array([0,.02,.2,.45]+list(np.linspace(.6,L-.6,8))+[L-.45,L-.2,L-.02,L]); q=np.array([.18,.3,.72,1]+[1]*8+[1,.72,.3,.12])*R; return sweep(name,np.c_[x+lean[0]*z/L,y+lean[1]*z/L,z0+z],q,PICK,12,.02)
def twig(name,ctrl,R0,R1,n=60,seed=0):    # a real twig: knuckles, buds, wrinkled bark
    p=path(ctrl,n); g=np.random.default_rng(seed); s=np.linspace(0,1,n); p=p+np.c_[np.sin(s*17+seed),np.cos(s*13+seed*2),0*s]*.018; R=R0+(R1-R0)*s; 
    for c in g.uniform(.12,.95,5): R=R*(1+.28*np.exp(-((s-c)/.012)**2))
    return sweep(name,p,R,BARK,18,.05)
def barkmat():
    m=N('bark'); co=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.3); m.l(co.outputs['Object'],mp.inputs[0]); q=m.n('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=22; q.inputs['Detail'].default_value=6; q.inputs['Roughness'].default_value=.7; m.l(mp.outputs[0],q.inputs['Vector']); m.l(m.ramp(q.outputs[0],(.3,(.06,.04,.028)),(.52,(.2,.145,.1)),(.72,(.4,.33,.25))),m.b.inputs['Base Color']); m.set(Roughness=.88,Specular_IOR_Level=.2); m.bump(q.outputs[0],1,.05); return m.m
BARK=barkmat()
# ---------- 1 kitchen sponge torn into a crown, on a forked twig
def sponge():
    vox=.0135; lo,hi=(-1.75,-1.1,1.55),(1.75,1.1,4.1); X,Y,Z=grid(lo,hi,vox); F=np.full(X.shape,9.,np.float32)
    CL=[(-1.05,-.1,2.35,.42),(-.62,.12,2.95,.46),(-.45,-.45,2.45,.33),(.0,-.1,3.4,.5),(.12,-.35,2.72,.36),(.62,.1,3.05,.45),(1.1,-.1,2.4,.44),(.62,-.4,2.38,.3),(-.05,.5,2.8,.42),(-.95,.4,2.6,.33),(.95,.45,2.7,.34)]     # torn-off lumps, daylight between them
    for i,(x,y,z,q) in enumerate(CL):
        g=np.random.default_rng(i+40); sq=g.uniform(.8,1.2,3)*[1,1,.85]; I=[slice(max(0,int((c-1.6*q-l)/vox)),int((c+1.6*q-l)/vox)+1) for c,l in zip((x,y,z),lo)]; x_,y_,z_=(A[tuple(I)] for A in (X,Y,Z)); f=(np.sqrt(((x_-x)/sq[0])**2+((y_-y)/sq[1])**2+((z_-z)/sq[2])**2)-q)+fbm(x_,y_,z_,5.5,i,2)*.16+fbm(x_,y_,z_,17,i+60,2)*.06
        if i%3!=1: d=g.normal(size=3)*[1,1,.5]-[0,.6,-.4]; d/=np.linalg.norm(d); f=np.maximum(f,(x_-x)*d[0]+(y_-y)*d[1]+(z_-z)*d[2]-q*.72)     # a face the scissors left
        F[tuple(I)]=np.minimum(F[tuple(I)],f)
    env=F.copy(); pores(F,lo,vox,240,.06,.3,.045,.11); pores(F,lo,vox,6000,.033,.3,.02,.055); J=np.argwhere(abs(F)<.012); r.shuffle(J); pores2(F,J[:42000],vox)
    m=N('sponge'); at=m.n('ShaderNodeAttribute',attribute_name='mix').outputs['Fac']; ed=m.math('ADD',at,m.math('MULTIPLY',m.math('SUBTRACT',m.noise(1.9,4,.6),.40),2.6)); c=m.ramp(ed,(0,(.5,.36,.09)),(.42,(.46,.36,.09)),(.62,(.2,.24,.05)),(1,(.105,.155,.035))); m.l(m.mix(m.noise(14,3),c,m.mix(1.,c,(.7,.72,.65,1),'MULTIPLY')),m.b.inputs['Base Color']); m.set(Roughness=.95,Specular_IOR_Level=.15); m.bump(m.ramp(m.noise(34,3,.6),(.36,(0,0,0)),(.5,(1,1,1))),1.,.03)
    o,v=fromsdf('sponge',F,lo,vox,m.m); i=np.clip(((v-np.array(lo))/vox).astype(int),0,np.array(F.shape)-1); e=env[i[:,0],i[:,1],i[:,2]]; paint(o,np.clip((e+.1)/.1,0,1)*.85)
    M_=[(0,0,.0),(.07,.02,.7),(-.04,0,1.4),(.02,0,2.1),(.0,-.05,3.3)]; twig('tw',M_,.125,.055,80,1); f=[(-.02,0,1.05),(0,0,1.5),(.02,0,1.95),(.03,.02,.95)]
    for i,(x,y,z,q) in enumerate(CL):
        if i in (3,): continue
        s0=np.array(f[(i*3)%4]); e=np.array([x,y,z]); m_=s0*.5+e*.5+[(x*.12),y*.1,-.1]; twig(f'tw{i}',[s0,m_,e],.06 if i in (0,1,5,6) else .042,.026,36,i+2)
    twig('stub',[(.03,0,.55),(-.18,-.12,.72),(-.27,-.18,.86)],.04,.028,16,4)
    cork(.42,.6)
# ---------- 2 bottle brush
def brush():
    H=4.6; z0=.8; z=np.linspace(.3,H+.12,420); p=np.c_[.03*np.sin(z*.9),0*z,z]; strands('core',ply(p,.026,0,.2,2),.026,WIRE)
    a=np.linspace(0,math.pi*1.75,30)[None]; q=np.stack([.03*math.sin(H*.9)+.075*np.sin(a)*1.,0*a,H+.2-.09*np.cos(a)],-1); strands('loop',q,.024,WIRE)
    n=21000; s=r.random(n)**.95; zz=z0+s*(H-z0-.08); R=.47*np.minimum(1,(s/.1)**.6*.45+.55)*np.clip((1-s)/.8,0,1)**.62+.07; an=zz/.2*TAU+r.integers(0,2,n)*math.pi+r.normal(size=n)*.34; ti=r.normal(size=n)*.1+.13; t=np.linspace(0,1,5); d=np.c_[np.cos(an),np.sin(an),ti]; L=R*r.uniform(.93,1.03,n); c0=np.c_[.03*np.sin(zz*.9),0*zz,zz]; w=r.normal(size=(n,3))*.035
    strands('br',c0[:,None]+d[:,None]*(L[:,None]*t)[...,None]+w[:,None]*(t**2)[None,:,None],.0062,hairmat('nylon',[(.025,.075,.035),(.045,.13,.055),(.08,.19,.08)],.35,0,.5))
    def hexa(q,z,a):     # a steel nut
        if q<.4: return q,z
        h=.5/math.cos((a%(TAU/6))-TAU/12); return min(q,h) ,z
    NUT=plain('nut',(.5,.49,.47),.38,1,.15,6,.003); o=lathe('nut',[(.27,.02),(.47,.0),(.6,.07),(.6,.43),(.47,.5),(.31,.5),(.27,.46),(.27,.2)],NUT,240,hexa); [setattr(f,'use_smooth',False) for f in o.data.polygons]
    lathe('fill',[(.27,.1),(.27,.41),(.2,.43),(.01,.46)],plain('wax',(.33,.2,.09),.5,0,.1,14,.01),48)
# ---------- 3 palm: toothpicks bound with string, fronds cut from painted paper
def palm():
    for i in range(5): a=i*TAU/5+.3; pick(math.cos(a)*.07,math.sin(a)*.07,.12+r.uniform(-.05,.12),3.3,(.05+r.normal()*.03,r.normal()*.03))
    z=np.linspace(.72,3.02,3400); tr=z/.063*TAU; w=.145+.006*np.sin(z*11); p=np.c_[.025*(z/3)+w*np.cos(tr),w*np.sin(tr),z+.012*np.sin(z*5)]
    tail=path([p[0],(p[0]+np.array([.05,-.12,-.05])),(.2,-.35,.58),(.42,-.42,.47),(.5,-.5,.44)],80); p=np.vstack([tail[::-1][:-1],p]); strands('string',ply(p,.0165,0,.12,3),.018,JUTE); c=ply(p,.02,0,.13,1)[0]; k=r.integers(0,len(c)-1,2600); d=r.normal(size=(2600,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); t=np.linspace(0,1,4); strands('sfz',c[k][:,None]+d[:,None]*(r.uniform(.02,.075,2600)[:,None]*t)[...,None],.0015,JUTE)
    front=N('pfront'); front.l(front.mix(front.noise(7,5,.65),(.06,.115,.03,1),(.13,.2,.055,1)),front.b.inputs['Base Color']); front.set(Roughness=.85); front.bump(front.noise(70,4),.35,.008); back=plain('pback',(.68,.62,.48),.9,0,.05,30,.006); V_=[];F_=[]
    top=np.array([.05,0,3.12]); nf=13
    for i in range(nf):
        a=i*2.4+r.normal()*.12; up=1.05-i*.075; L=1.95+.25*r.random(); K=36; p=top+np.array([math.cos(a),math.sin(a),0])*.05+np.array([0,0,.1-.012*i]); d=np.array([math.cos(a)*math.cos(up),math.sin(a)*math.cos(up),math.sin(up)]); side=np.array([-math.sin(a),math.cos(a),0.]); P=[];D=[]
        for k in range(K*4+1): P.append(p.copy()); D.append(d.copy()); p=p+d*L/(K*4); d=d+np.array([0,0,-.0185]); d/=np.linalg.norm(d)
        P=np.array(P);D=np.array(D); up_=np.cross(D,side); up_*=np.sign(up_[:,2:3]+1e-6)
        for k in range(K):     # each strip between two snips of the scissors
            j0,j1=k*4,k*4+4; t=(k+.5)/K; W=.42*math.sin(math.pi*min(1,.12+t*.88))**.7+.03
            for s in (-1,1):
                b=len(V_); cu=r.normal()*.05; wl=W*r.uniform(.9,1.07); gap=.17*L/K; sw=.28 if t>.1 else .1
                for q in range(5):
                    e=q/4; o=side*s*e*wl*.93+up_[j0]*(.42*e-.62*e*e+cu*e*e)*wl; fw=D[j0]*sw*e*wl; g=gap*(.35+.65*q/4)*(q>0); V_+=[P[j0]+o+fw+D[j0]*g,P[j1]+o+fw-D[j1]*g*(1 if q<4 else r.uniform(1,2.5))]
                for q in range(4): m=b+q*2; F_.append((m,m+1,m+3,m+2) if s>0 else (m+2,m+3,m+1,m))
    o=mesh('fronds',V_,F_,front.m,False); o.data.materials.append(back); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.011; m.material_offset=1; m.material_offset_rim=1; m.offset=-1; cork(.55,.6)
# ---------- 4 pom-pom of yarn on matchsticks in a cotton reel
def pompom():
    c=np.array([.03,0,3.42]); n=2700; d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); K=46; t=np.linspace(0,1,K); R=.98*(1+.05*np.sin(d[:,0]*5+1)+.05*np.sin(d[:,2]*6))*r.uniform(.93,1.03,n); d2=d+r.normal(size=(n,3))*.18; P=[];cz=[]
    for i in range(n):
        b=np.cross(d[i],r.normal(size=3))*.13; p=c+d[i]*(R[i]*(.3+.7*t))[:,None]+(d2[i]-d[i])*(t**2*R[i])[:,None]*.6+b*np.sin(t*2.6)[:,None]-np.array([0,0,.07])*(t**3)[:,None]; q=ply(p,.0165,0,.17,3,r.random()*TAU); P.append(q)
    P=np.concatenate(P); Y=hairmat('yarn',[(.07,.13,.025),(.12,.19,.04),(.17,.25,.06)],.9,.5); strands('yarn',P,.0165,Y); Yf=hairmat('yarnf',[(.13,.2,.05),(.22,.3,.1)],.9,.5); m=14000; i=r.integers(0,len(P),m); k=r.integers(24,K,m); q0=P[i,k]; e=r.normal(size=(m,3))+(q0-c)*.9; e/=np.linalg.norm(e,axis=1,keepdims=True); s=np.linspace(0,1,5); strands('yfz',q0[:,None]+e[:,None]*(r.uniform(.03,.1,m)[:,None]*s)[...,None]+r.normal(size=(m,3))[:,None]*(s**2)[None,:,None]*.03,.0011,Yf)
    MW=wood('match',(.46,.3,.15),(.66,.48,.28)); red=plain('head',(.45,.05,.03),.85,0,.15,30,.02)
    for x,y,z0,tl in ((-.06,0,1.0,.02),(.07,.03,.9,-.02),(.0,-.15,.12,.12)):     # three matches; the short one still shows its head
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x+tl*.5,y,z0+1.05)); o=bpy.context.object; o.scale=(.11,.11,2.1); o.rotation_euler=(0,tl*.5,r.random()*.6); bpy.ops.object.transform_apply(location=False,rotation=False); b=o.modifiers.new('b','BEVEL'); b.width=.012; o.data.materials.append(MW)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=(.118,-.15,2.22),segments=24,ring_count=16); o=bpy.context.object; o.scale=(.092,.092,.15); o.data.materials.append(red); [setattr(f,'use_smooth',True) for f in o.data.polygons]
    lathe('reel',[(.2,0),(.56,0),(.6,.03),(.6,.1),(.56,.14),(.36,.26),(.33,.28),(.33,.92),(.36,.94),(.56,1.06),(.6,1.1),(.6,1.17),(.56,1.2),(.19,1.2),(.17,1.16),(.17,.5)],BEECH,72)
    z=np.linspace(0,1,9000); saw=.29+.62*np.abs((z*6)%2-1); a=z*TAU*190; q=np.c_[(.36+.07*z+.012*np.sin(z*60))*np.cos(a),(.36+.07*z+.012*np.sin(z*60))*np.sin(a),saw]; q=np.vstack([q,path([q[-1],q[-1]+[.1,-.1,0],(.55,-.5,.3),(.75,-.62,.02),(1.0,-.5,.015)],60)]); strands('thr',q[None],.0085,hairmat('cotton',[(.36,.09,.035),(.43,.11,.045)],.6,.3))
# ---------- 5 dried yarrow head in a wine cork
def yarrow():
    ST=N('stem'); ST.l(ST.ramp(ST.noise(12,4),(.35,(.2,.15,.07)),(.65,(.38,.31,.16))),ST.b.inputs['Base Color']); ST.set(Roughness=.85); ST.bump(ST.noise(60,4,.7),1,.02); main=path([(0,0,.75),(.05,0,1.4),(-.03,0,2.1),(.02,0,2.65)],40)
    def ridged(nm,p,R,rr=.18): 
        o=sweep(nm,p,R,ST.m,18); return o
    ridged('ms',main,np.linspace(.07,.05,40)*(1+.1*r.random(40))); C=[]
    for i in range(17):
        a=i*2.4; q=math.sqrt((i+.4)/17)*1.12; z0=2.05+.5*r.random()+.05; s=main[np.argmin(abs(main[:,2]-z0))]; e=np.array([math.cos(a)*q,math.sin(a)*q*.9,3.3-.16*q*q+r.normal()*.05]); mid=s*.5+e*.5+np.array([math.cos(a)*.1*q,math.sin(a)*.1*q,-.12]); ridged(f'b{i}',path([s,mid,e],16),np.linspace(.034,.022,16))
        for j in range(10): b=j*2.4+i; w=math.sqrt((j+.3)/10)*.29; f=e+np.array([math.cos(b)*w,math.sin(b)*w,.2-.35*w*w+r.normal()*.02]); ridged(f'c{i}_{j}',path([e-(e-mid)*.12,e*.45+f*.55+np.array([math.cos(b)*w*.2,math.sin(b)*w*.2,-.03]),f],7),.0115); C.append(f)
    # florets: little dry cups, each with a few shrivelled petals
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.verts.ensure_lookup_table(); bv=np.array([x.co[:] for x in bm.verts]); bf=np.array([[x.index for x in f.verts] for f in bm.faces]); bm.free(); V_=[];F_=[];n=0
    for f in C:
        for k in range(26):
            a=k*2.4+r.random()*.5; q=math.sqrt(k/26)*.13; h=r.uniform(.017,.029); p=f+np.array([math.cos(a)*q,math.sin(a)*q,.03-q*q*2+r.normal()*.012]); V_.append(bv*[h*.8,h*.8,h*1.25]*(1+r.normal(size=(len(bv),1))*.16)+p); F_.append(bf+n); n+=len(bv)
            for u in range(4): b=u*TAU/4+r.random(); d=np.array([math.cos(b),math.sin(b),0]); s=np.array([-d[1],d[0],0]); o=p+[0,0,h*.8]; l=r.uniform(.016,.032); V_.append(np.array([o,o+d*l+s*l*.55+[0,0,.012],o+d*l*1.25+[0,0,r.uniform(-.015,.02)],o+d*l-s*l*.55+[0,0,.012]])); F_.append(np.array([[n,n+1,n+2],[n,n+2,n+3]])); n+=4
    m=N('flor'); m.l(m.mix(1.,m.ramp(m.n('ShaderNodeNewGeometry').outputs['Random Per Island'],(0,(.17,.14,.045)),(.45,(.34,.29,.09)),(.8,(.46,.4,.16)),(1,(.6,.53,.3))),m.ramp(m.noise(2.2,2),(.35,(.7,.78,.65)),(.65,(1.1,1.05,1))),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=.95); mesh('flor',np.vstack(V_),np.vstack(F_),m.m,False)
    LF=hairmat('leaf',[(.22,.21,.1),(.33,.3,.15)],.9)     # one withered feathery leaf left on the stem
    for a,z,l in ((-.5,1.35,.75),(2.7,1.75,.6)):
        s=main[np.argmin(abs(main[:,2]-z))]; d=np.array([math.cos(a),math.sin(a)*.5,0]); p=path([s,s+d*l*.4+[0,0,.22],s+d*l*.8+[0,0,.12],s+d*l+[0,0,-.12]],26); strands('lr',p[None],.011,LF); q=[]
        for k in range(4,26):
            for sd in (-1,1): w=.14*math.sin(math.pi*k/27)+.02; e=np.cross(d,[0,0,1])*sd*w+d*w*.5+r.normal(size=3)*.03; q.append(path([p[k],p[k]+e*.5+[0,0,.02],p[k]+e],5))
        strands('lf',np.array(q),.0075,LF)
    cork(1.0,.6)
# ---------- 6 hedge: a strip of washing-up sponge, scourer side out
def scourer():
    W,D,H=2.5,.4,1.05; n=15000; K=22; p=np.c_[r.uniform(-W/2-.1,W/2+.1,n),r.uniform(-D/2,D/2,n),r.uniform(-.08,H+.08,n)]; a=r.random(n)*TAU; d=np.c_[np.cos(a),r.normal(size=n)*.22,np.sin(a)]; q=np.empty((n,K,3)); cv=r.normal(size=n)*.3
    for k in range(K): q[:,k]=p; cv=cv*.92+r.normal(size=n)*.13; c,s=np.cos(cv),np.sin(cv); d=np.c_[d[:,0]*c-d[:,2]*s,d[:,1]*.8+r.normal(size=n)*.12,d[:,0]*s+d[:,2]*c]; p=p+d*.042
    q[...,0]=np.clip(q[...,0],-W/2,W/2)
    wob=.018*np.sin(q[...,0]*7)+.012*np.sin(q[...,0]*17+1); q[...,0]=np.clip(q[...,0],-W/2+.012*np.sin(q[...,2]*13),W/2+.02*np.sin(q[...,2]*9)); q[...,2]=np.clip(q[...,2],0.005,H+wob); q[...,1]=np.clip(q[...,1],-D/2,D/2)+.02*np.sin(q[...,0]*2.3+q[...,2]*2)-.25
    q[...,2]+= .0; m=hairmat('scour',[(.008,.035,.012),(.014,.06,.018),(.028,.095,.03),(.085,.17,.06)],.55,0,.5); strands('scour',q,.0088,m)
    vox=.0125; lo,hi=(-W/2-.05,-.1,-.05),(W/2+.05,.72,H+.08); X,Y,Z=grid(lo,hi,vox); F=np.maximum.reduce([abs(X)-W/2+.02+.012*np.sin(Z*8),abs(Y-.3)-.36,abs(Z-H/2+.01)-H/2+.02-.012*np.sin(X*7)])+fbm(X,Y,Z,14,8,2)*.008; pores(F,lo,vox,5200,.026,.35,.018,.05); pores(F,lo,vox,110,.07,.25,.05,.11); y=N('yfoam'); y.l(y.mix(y.noise(5,3),(.55,.36,.06,1),(.66,.46,.1,1)),y.b.inputs['Base Color']); y.set(Roughness=.95,Subsurface_Weight=.15,Subsurface_Scale=.05); fromsdf('yfoam',F,lo,vox,y.m)
# ---------- 7 bougainvillea: scraps of tissue paper on wire, in a thimble
def tissue():
    TH=1.0
    def dim(q,z,a):
        if .14<z<.82 and q>.3:
            row=(z-.14)/.062; i=int(row); u=(a/TAU*30+.5*(i%2))%1-.5; v=row%1-.5; e=math.sqrt(u*u+v*v); q-=.022*max(0,1-(e/.42)**2)
        return q,z
    lathe('thimble',[(.02,0),(.24,.0),(.31,.02),(.345,.07)]+[(.35+.09*(z-.1),z) for z in np.linspace(.1,.88,140)]+[(.45,.9),(.475,.93),(.475,.98),(.45,1.0),(.415,.98),(.4,.9),(.38,.8),(.02,.8)],plain('silver',(.6,.57,.52),.4,.85,.12,5,.004),360,dim)
    d=lathe('soil',[(.4,.9),(.3,.93),(.01,.94)],plain('sl',(.07,.045,.03),1),40); granules(d,2500,[(.05,.03,.02),(.1,.065,.04),(.16,.11,.07)],r,(.012,.03),.03)
    W=[]; ctr=[[(0,0,.8),(.05,0,1.5),(-.12,0,2.2),(-.6,-.1,2.75),(-1.05,-.15,2.6)],[(.05,0,.8),(.1,.02,1.6),(.3,0,2.4),(.75,-.1,2.85),(1.05,-.2,2.45),(1.1,-.25,2.0)],[(-.04,.03,.8),(0,.05,1.7),(.1,.1,2.6),(-.05,.05,3.2)],[(0,-.05,.8),(-.15,-.1,1.5),(-.5,-.2,2.0),(-.75,-.25,1.8)]]
    for c in ctr: p=path(c,120); W.append(p); strands('gw',ply(p,.018,0,.16,2),.018,plain('green_wire',(.09,.13,.06),.5))
    MG=[(.62,.03,.2),(.74,.06,.28),(.5,.02,.24),(.8,.16,.34)]; GR=[(.14,.24,.06),(.2,.3,.08)]
    def tm(nm,c):
        m=N(nm); m.set(Base_Color=(*c,1),Roughness=.7,Specular_IOR_Level=.25); m.bump(m.noise(26,4,.6),.35,.012); t=m.n('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=(*c,1); x=m.n('ShaderNodeMixShader'); x.inputs[0].default_value=.42; m.l(m.b.outputs[0],x.inputs[1]); m.l(t.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.out.inputs[0]); return m.m
    M=[tm(f't{i}',c) for i,c in enumerate(MG+GR)]; G=17; gx,gy=np.meshgrid(np.linspace(-1,1,G),np.linspace(-1,1,G),indexing='ij'); pcs=[([],[]) for _ in M]
    for i in range(150):
        p=W[r.choice(4,p=[.3,.32,.22,.16])]; c=p[int(r.uniform(.42,1)*119)]+r.normal(size=3)*[.13,.13,.1]; g=i%8==0; k=(4+r.integers(2)) if g else r.integers(4); s=r.uniform(.16,.27); rr=np.hypot(gx,gy); h=.75*rr**.8     # pinched in the middle
        for _ in range(16): a=r.random()*TAU; o=r.uniform(-.7,.7); h=h+.27*r.normal()*np.abs(gx*math.cos(a)+gy*math.sin(a)-o)     # sharp creases
        x=gx*(1-.28*rr*r.random())+r.normal(size=gx.shape)*.03; y=gy*(1-.28*rr*r.random())+r.normal(size=gx.shape)*.03; e=(abs(gx)==1)|(abs(gy)==1); x=x+e*r.normal(size=gx.shape)*.05; q=np.stack([x,y,h*.8-.4],-1).reshape(-1,3)*s; nrm=V(tuple(r.normal(size=3)*.6+np.array([c[0]*.3,-.75,.55]))).to_track_quat('Z','Y').to_matrix(); rz=mathutils.Matrix.Rotation(r.random()*TAU,3,'Z'); q=q@np.array(nrm@rz).T+c
        v,f=pcs[k]; b=len(v)*G*G; v.append(q); f+= [(b+i_*G+j,b+i_*G+j+1,b+(i_+1)*G+j+1,b+(i_+1)*G+j) for i_ in range(G-1) for j in range(G-1)]
    for k,(v,f) in enumerate(pcs):
        if v: mesh(f'tis{k}',np.vstack(v),f,M[k],False)
# ---------- 8 felt discs on a toothpick, in a coat button
def felt():
    cols=[((.06,.13,.045),(.12,.2,.07)),((.1,.17,.045),(.18,.26,.08)),((.045,.1,.05),(.09,.16,.08))]; ms=[]
    for i,(a,b) in enumerate(cols): m=N(f'felt{i}'); m.l(m.mix(m.noise(38,5,.75),(*a,1),(*b,1)),m.b.inputs['Base Color']); m.set(Roughness=1,Sheen_Weight=.4,Specular_IOR_Level=.1); m.bump(m.noise(55,5,.8),.9,.03); ms.append((m.m,hairmat(f'ff{i}',[a,b,tuple(x*1.5 for x in b)],.95,.3)))
    pick(0,0,.06,3.35,(.05,0)); R=[.5,.72,.86,.92,.9,.82,.7,.55,.38,.2]; z=1.02
    for i,q in enumerate(R):
        T=.095; seg=120; ph=r.random(4)*TAU; tx,ty=r.normal(size=2)*.045; cx,cy=r.normal(size=2)*.035; ang=np.arange(seg)/seg*TAU; nfl=r.integers(7,11)     # scissors cut in short straights
        ro=q*(1+.035*np.sin(2*ang+ph[0])+.03*np.sin(3*ang+ph[1])); c=np.round((ang+ph[2])/TAU*nfl)*TAU/nfl-ph[2]; ro=ro*(math.cos(math.pi/nfl)**.5/np.cos(ang-c)); rings=[(.02,1),(.3,1),(.6,1),(.85,1),(.97,1),(1.,.85),(1.01,.5),(1.,.12),(.97,0),(.6,0),(.3,0),(.02,0)]; v=[];f=[]
        for a,b in rings:
            rad=ro*a+(r.normal(size=seg)*.006 if a>.9 else 0); x=rad*np.cos(ang);y=rad*np.sin(ang); v.append(np.c_[x+cx+.015*z,y+cy,z+b*T+x*tx+y*ty-.12*(rad**2)*(.6+.5*np.sin(2*ang+ph[3]))+.01*np.sin(5*ang+ph[1])*a])
        for k in range(len(rings)-1): f+=[(k*seg+j,(k+1)*seg+j,(k+1)*seg+(j+1)%seg,k*seg+(j+1)%seg) for j in range(seg)]
        mi=[0,1,2,1,0,2,1,0,1,2][i]; o=mesh(f'fd{i}',np.vstack(v),f,ms[mi][0]); fuzz(o,int(9000*q*q)+900,ms[mi][1],(.02,.075),.0011,.3); z+=.2+r.normal()*.012
    b=lathe('button',[(.02,.05),(.42,.05),(.45,.0),(.62,.0),(.68,.05),(.69,.11),(.66,.17),(.6,.19),(.53,.17),(.47,.12),(.02,.11)],plain('horn',(.1,.04,.02),.22,0,.3,3,.0004),140)
    for k in range(4):
        a=k*TAU/4+.5; bpy.ops.mesh.primitive_cylinder_add(radius=.08,depth=.6,location=(math.cos(a)*.21,math.sin(a)*.21,.1),vertices=24); h=bpy.context.object; bo=b.modifiers.new('b','BOOLEAN'); bo.object=h; bo.solver='EXACT'; h.hide_render=True
# ---------- 9 pipe-cleaner agave in a bottle cap
def chenille():
    P=[]; 
    def leg(b,m,e): return path([b,(b+m)/2+[0,0,.03],m,e],100)
    for i,(x,h,sz,sg) in enumerate(((-.12,2.3,.27,-1),(.3,1.75,.24,1),(-.5,1.45,.2,-1),(.1,2.75,.22,1),(.62,1.05,.17,1))):     # curled round a pencil
        b=np.array([x*.45,.1-.1*(i%3),.2]); top=np.array([x*1.6,.1-.16*(i%3),h-sz]); th=np.linspace(0,TAU*1.6,170); q=sz*(1-.62*th/th[-1]); c=top+[sg*sz,0,0]; cu=np.c_[c[0]-sg*q*np.cos(th),c[1]-.10*th/TAU,c[2]+q*np.sin(th)]; P.append(np.vstack([leg(b,(b*.6+top*.4)+[-sg*.05,0,0],top)[:-1],cu]))
    for a,up,L,w in ((-2.5,.95,1.35,.3),(-.75,.85,1.4,.3),(-1.55,.75,1.0,.27)):     # folded over into leaves
        d=np.array([math.cos(a),math.sin(a),0]); e=np.array([-d[1],d[0],0]); ax=d*math.cos(up)+np.array([0,0,math.sin(up)]); b=np.array([0,0,.2])+d*.2; P.append(path([b-e*.04,b+ax*L*.35-e*w*.7,b+ax*L*.75-e*w,b+ax*L*.98-e*w*.45,b+ax*L*1.03,b+ax*L*.98+e*w*.45,b+ax*L*.75+e*w,b+ax*L*.35+e*w*.7,b+e*.04],260))
    for a,up,L in ((2.7,.9,1.5),(.45,.8,1.55)): d=np.array([math.cos(a)*math.cos(up),math.sin(a)*math.cos(up),math.sin(up)]); b=np.array([0,0,.2]); P.append(path([b,b+d*L*.5+[0,0,.08],b+d*L],130))
    for p in P: p+=np.cumsum(r.normal(size=p.shape)*.0012,0)
    fz=[]; 
    for p in P:
        strands('pw',ply(p,.016,0,.11,2),.0165,WIRE); t,u,w=frame(p); n=260*len(p); s=r.random(n)*(.88 if len(p)==130 else .95 if len(p)==269 else 1)*(len(p)-1.01); k=s.astype(int); f=(s-k)[:,None]; k1=np.minimum(k+1,len(p)-1); c=p[k]*(1-f)+p[k1]*f; a=s*TAU/6.5+r.integers(0,2,n)*math.pi+r.normal(size=n)*.75; d=u[k]*np.cos(a)[:,None]+w[k]*np.sin(a)[:,None]+t[k]*(r.normal(size=n)*.28)[:,None]; T=np.linspace(0,1,4); l=r.uniform(.1,.13,n); fz.append(c[:,None]+d[:,None]*(l[:,None]*T)[...,None]+r.normal(size=(n,3))[:,None]*(T**2)[None,:,None]*.018)
    strands('ch',np.concatenate(fz),.0019,hairmat('chen',[(.12,.24,.04),(.19,.34,.06),(.28,.44,.1)],.6,.5))
    def crimp(q,z,a): k=max(0,(z-.06)/.27); return q+(.06*(abs(math.cos(10.5*a))-.6)*k if q>.55 else 0),z
    m=N('cap'); chip=m.ramp(m.noise(13,5,.7),(.66,(0,0,0)),(.68,(1,1,1))); m.l(m.mix(chip,(.3,.025,.015,1),(.55,.53,.5,1)),m.b.inputs['Base Color']); m.l(chip,m.b.inputs['Metallic']); m.set(Roughness=.35)
    lathe('cap',[(.02,0),(.5,0),(.57,.02),(.615,.07),(.635,.14),(.655,.22),(.69,.3),(.705,.33),(.685,.335),(.64,.25),(.6,.16),(.02,.15)],m.m,252,crimp); d=lathe('soil2',[(.62,.22),(.4,.25),(.01,.27)],plain('sl2',(.07,.045,.03),1),40); granules(d,5000,[(.05,.03,.02),(.1,.065,.04),(.18,.12,.075)],r,(.012,.035),.03)
# ---------- 10 button lemon tree on twisted wire
def buttons():
    W=plain('tie',(.12,.085,.06),.5,.6,.15,20,.003); T=[]
    for h2 in (0,1):
        o=lathe(f'bt{h2}',[(.01,.02),(.17,.02),(.22,.0),(.26,.01),(.275,.04),(.272,.075),(.25,.095),(.215,.085),(.18,.06),(.01,.055)],W,64)
        for k in range(4-2*h2): a=k*TAU/(4-2*h2)+.78; bpy.ops.mesh.primitive_cylinder_add(radius=.033,depth=.4,location=(math.cos(a)*.075,math.sin(a)*.075,0),vertices=20); c=bpy.context.object; bo=o.modifiers.new('b','BOOLEAN'); bo.object=c; bo.solver='EXACT'; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); bpy.data.objects.remove(c)
        T.append(o)
    C=[plain(f'b{i}',c,.3,0,.06,6,.001) for i,c in enumerate([(.09,.17,.035),(.14,.23,.05),(.05,.12,.04),(.2,.25,.09),(.72,.5,.05)])]; n=34; Q=[]
    for i in range(n):
        u=1-2*(i+.5)/n; a=i*2.4; q=math.sqrt(1-u*u); e=np.array([1.12*q*math.cos(a),.85*q*math.sin(a),2.95+.95*u])*[1,1,1]+r.normal(size=3)*.06; o0=TAU*i/n; z0=1.25+.5*r.random(); st=np.array([.06*math.cos(o0),.06*math.sin(o0),z0]); mid=st*.45+e*.55+[0,0,-.12]
        z=np.linspace(.05,z0,60); an=o0+(z-z0)*2.6; low=np.c_[.105*np.cos(an)*(1-.25*z/z0),.105*np.sin(an)*(1-.25*z/z0),z]; f=path([[.62*math.cos(o0-3.2),.55*math.sin(o0-3.2),.02],[.3*math.cos(o0-3.2),.3*math.sin(o0-3.2),.03],low[0]],14) if i%4==0 else low[:1]
        Q.append((np.vstack([f[:-1],low[:-1],path([low[-1],mid,e],40)]),e))
    for p,e in Q: idx=np.linspace(0,len(p)-1,110); p=np.stack([np.interp(idx,np.arange(len(p)),p[:,k]) for k in range(3)],-1); strands('bw',p[None],.02,W)
    for i,(p,e) in enumerate(Q):
        o=link(T[i%5==2].copy()); o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(C[4 if i%6==3 else r.integers(4)]); d=(e-[0,0,2.8])*[.6,.5,.5]+np.array([-.1,-.95,.25])+r.normal(size=3)*.28; o.rotation_euler=V(d).to_track_quat('Z','Y').to_euler(); o.location=V(e); o.scale=(r.uniform(.8,1.1),)*3; o.scale=(o.scale[0],)*3
    for o in T: bpy.data.objects.remove(o)
ALL=[('buttons',buttons,0),('brush',brush,0),('palm',palm,0),('scourer',scourer,-20),('sponge',sponge,8),('tissue',tissue,0),('yarrow',yarrow,0),('pompom',pompom,0),('chenille',chenille,0),('felt',felt,0)]
def place(fn,x,y,rz):
    col=bpy.context.scene.collection; k=set(o.name for o in bpy.data.objects); fn(); M=mathutils.Matrix.Translation((x,y,0))@mathutils.Matrix.Rotation(math.radians(rz),4,'Z'); bpy.context.view_layer.update()
    for o in [o for o in bpy.data.objects if o.name not in k]: o.matrix_world=M@o.matrix_world
def stage(x0,x1,d=2.0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,0,-.2)); o=bpy.context.object; o.scale=(x1-x0,2*d,.4); bpy.ops.object.transform_apply(scale=True); b=o.modifiers.new('b','BEVEL'); b.width=.04; b.segments=3
    m=N('board'); q=m.n('ShaderNodeTexImage'); q.image=bpy.data.images.load(MAT+'fine_grained_wood/col.jpg'); co=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.11,.11,.11); q.projection='BOX'; q.projection_blend=.1; m.l(co.outputs['Object'],mp.inputs[0]); m.l(mp.outputs[0],q.inputs[0]); m.l(m.mix(1.,q.outputs[0],(1.1,1.0,.9,1),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=.8,Specular_IOR_Level=.2); m.bump(q.outputs[0],.4,.02); o.data.materials.append(m.m)
    bk=N('dark'); bk.set(Base_Color=(.014,.012,.01,1),Roughness=1,Specular_IOR_Level=0); plane(70,60,bk.m,(0,20,0),(math.pi/2,0,0)); plane(70,60,bk.m,(0,0,-.42))
_src=open(S+'/blend/kitlib.py').read(); exec(_src[_src.index('def lamp('):])
_lamp=lamp
def lamp(*a,**k):
    _lamp(*a,**k); [setattr(o,'visible_glossy',True) for o in bpy.data.objects if o.type=='LIGHT']
