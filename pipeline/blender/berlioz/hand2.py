# workshop: every piece is its own sawn / cut / glued object. 1 unit = 20 mm of real stuff
import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
import random
MIR=int(os.environ.get('MIR',1)); EX=float(os.environ.get('EX',0))
R=np.random.default_rng(11); random.seed(11); A3=lambda *a: np.array(a,float); U=lambda v: v/np.linalg.norm(v)
G=lambda s: float(R.normal()*s); UR=lambda a,b: float(R.uniform(a,b))
SUP='/System/Library/Fonts/Supplemental/'
class Bag:
    def __init__(s): s.v=[];s.f=[];s.sm=[];s.gp=[];s.ti=[];s.wa=[];s.au=[];s.n=0
    def add(s,v,f,gp,ti,wa,au,smooth=False):
        k=len(v); s.v.append(np.asarray(v,float)); s.f+=[tuple(i+s.n for i in q) for q in f]; s.sm+=[smooth]*len(f); s.gp.append(np.asarray(gp,float)); s.ti.append(np.broadcast_to(np.asarray(ti,float),(k,4))); s.wa.append(np.broadcast_to(np.asarray(wa,float),(k,4))); s.au.append(np.broadcast_to(np.asarray(au,float),(k,3))); s.n+=k
BAG={}
def bag(m): return BAG.setdefault(m.name,(m,Bag()))[1]
def lean(v):       # the whole front sags a little, as glued things do
    x,y,z=v.T; f=np.clip(z/1.5,0,1); return np.c_[x+f*(.025*np.sin(z*.45)+.007*z),y+.02*np.sin(x*.6+z*.4)*f,z+f*(.02*np.sin(x*.6+.6)+.004*np.sin(x*2.3+z))]
def flush(ln=True):
    for k,(m,b) in BAG.items():
        if not b.n: continue
        me=bpy.data.meshes.new(k); v=np.concatenate(b.v); me.from_pydata(((lean(v) if ln else v)*A3(MIR,1,1)).tolist(),[],b.f if MIR>0 else [q[::-1] for q in b.f]); me.polygons.foreach_set('use_smooth',b.sm)
        for nm,ty,d,fld in (('gp','FLOAT_VECTOR',b.gp,'vector'),('tint','FLOAT_COLOR',b.ti,'color'),('wash','FLOAT_COLOR',b.wa,'color'),('aux','FLOAT_VECTOR',b.au,'vector')):
            a=me.attributes.new(nm,ty,'POINT'); a.data.foreach_set(fld,np.concatenate(d).astype(np.float32).ravel())
        me.materials.append(m); link(bpy.data.objects.new(k,me))
    BAG.clear()
def sn(x,ph,fr=1.): return (np.sin(x*fr*1.7+ph)+.6*np.sin(x*fr*3.9+ph*2.3)+.35*np.sin(x*fr*8.3+ph*3.1))/1.95
NOW=(0,0,0,0)
def stick(m,a,b,w,t,nrm=(0,-1,0),tint=None,wash=NOW,ends=('saw','saw'),rough=1.,j=1.,var=.15):
    """a sawn strip from a to b; wide face looks along nrm; a,b on the centre line"""
    a=np.array(a,float); b=np.array(b,float); a=a+R.normal(size=3)*.005*j; b=b+R.normal(size=3)*.005*j; d=b-a; L=np.linalg.norm(d); d/=L; n=np.array(nrm,float); n=U(n-d*(n@d)); s=np.cross(n,d)
    rnd=ends[0]=='round',ends[1]=='round'; nr=max(5,int(L/.28)+2); q=list(np.linspace(.05,1-.05,nr)*L); r=w/2
    q=[0,.012,.035]+(([r*(1-math.cos(x)) for x in np.linspace(.25,1.5,8)]) if rnd[0] else [])+[x for x in q if (x>(r if rnd[0] else .04)) and x<L-(r if rnd[1] else .04)]+(([L-r*(1-math.cos(x)) for x in np.linspace(.25,1.5,8)]) if rnd[1] else [])+[L-.035,L-.012,L]; q=np.array(sorted(q))
    c=min(.3*t,.02,.3*w); hw,ht=w/2,t/2; k=.7*c
    P=[(-hw+c,-ht),(-hw*.5,-ht),(0,-ht),(hw*.5,-ht),(hw-c,-ht),(hw-c+k,-ht+c-k),(hw,-ht+c),(hw,0),(hw,ht-c),(hw-c+k,ht-c+k),(hw-c,ht),(hw*.5,ht),(0,ht),(-hw*.5,ht),(-hw+c,ht),(-hw+c-k,ht-c+k),(-hw,ht-c),(-hw,0),(-hw,-ht+c),(-hw+c-k,-ht+c-k)]; P=np.array(P); M=len(P)
    ph=R.uniform(0,9,6); wv=1+.008*j*sn(q,ph[0],.6)+G(.018*j); wl=np.ones(len(q))
    for e in (0,1):
        dd=q if e==0 else L-q
        if rnd[e]: wl=np.minimum(wl,np.sqrt(np.clip(1-((r-np.minimum(dd,r))/r)**2,.03,1)))
    X=P[None,:,0]*(wv*wl)[:,None]+(np.sign(P[:,0])*np.abs(sn(q[:,None],ph[1]+P[:,0]*9,3))*-.0022*j); Y=P[None,:,1]*(1+.025*j*sn(q,ph[2],1.))[:,None]
    X=X+R.normal(size=X.shape)*.0022*rough*j; Y=Y+R.normal(size=Y.shape)*.0015*rough*j; tw=(q/L-.5)*G(.035*j); X,Y=X-Y*tw[:,None],Y+X*tw[:,None]
    bow=G(.0035*j)*L*(4*(q/L)*(1-q/L)); bw2=G(.0018*j)*L*(4*(q/L)*(1-q/L)); S=np.repeat(q[:,None],M,1)
    for e in (0,1):       # the cut: a little off square, torn fibres, now and then a chipped corner
        if rnd[e]: continue
        dd=q if e==0 else L-q; fo=np.exp(-dd/.03)[:,None]; sg=1 if e==0 else -1; S=S+(1-dd/L)[:,None]*(P[:,0]*math.tan(G(.026*j))+P[:,1]*G(.1*j)); off=np.abs(R.normal(size=M))*.006*rough
        if R.random()<.07*j: cx=random.choice((-1,1))*hw; off=off+np.clip(1-np.hypot(P[:,0]-cx,(P[:,1]+ht)*.8)/UR(.05,.13),0,1)*UR(.03,.09)
        S=S+sg*fo*off
    v=a+S[...,None]*d+(X+bw2[:,None])[...,None]*s+(-Y+bow[:,None])[...,None]*n    # P y=-ht is the seen side
    K=len(q); f=[(i*M+p,i*M+(p+1)%M,(i+1)*M+(p+1)%M,(i+1)*M+p) for i in range(K-1) for p in range(M)]
    o=R.uniform(-40,40,3); gp=np.stack([S,X,Y],-1)+o; ti=1+R.normal()*var+R.normal(size=3)*var*A3(.05,.07,.2); ti=(*(ti*np.array(tint or (1,1,1))),1); rr=R.random()
    ed=np.minimum(S,L-S); edge=np.zeros(M); edge[[0,4,5,6,8,9,10,14,15,16,18,19]]=1; au=np.stack([ed,np.full_like(ed,rr),np.broadcast_to(edge,ed.shape)],-1)
    B=bag(m); B.add(v.reshape(-1,3),f,gp.reshape(-1,3),ti,wash,au.reshape(-1,3))
    for i,sg in ((0,-1),(K-1,1)):      # end grain
        ring=v[i]; ce=ring.mean(0); g=gp[i]; V_=np.vstack([ring,ce[None]]); F=[(M,(p+1)%M,p) if sg<0 else (M,p,(p+1)%M) for p in range(M)]; B.add(V_,F,np.vstack([g,g.mean(0)[None]]),ti,(*wash[:3],wash[3]*.35),(-1,rr,0))
    if rough>=1 and j>0:      # splinters left by the saw
        for e in (0,1):
            if rnd[e] or R.random()>.05: continue
            for _ in range(R.integers(1,4)):
                p=(a if e==0 else b)+s*UR(-hw,hw)*.95+n*(ht-.004); dr=d*(-1 if e==0 else 1); tip=p+dr*UR(.012,.035)+n*G(.008)+s*G(.01); bs=.006; w_=[p-dr*.01+s*bs,p-dr*.01-s*bs,p-dr*.01-n*bs,tip]; B.add(w_,[(0,1,3),(1,2,3),(2,0,3)],[o+A3(0,0,0)]*4,ti,NOW,(0,rr,0))
def turned(m,a,b,prof,tint=None,wash=NOW,M=20,wob=.01,smooth=True,var=.1,caps=True):
    """turned or drawn round things: prof=[(t along 0..1, radius)]"""
    a=np.array(a,float); b=np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; n=U(np.cross(d,(0,1,0) if abs(d[1])<.8 else (1,0,0))); s=np.cross(d,n); K=len(prof); t=np.array([p[0] for p in prof]); r=np.array([p[1] for p in prof]); th=np.arange(M)*2*math.pi/M
    rr=r[:,None]*(1+wob*np.sin(th*2+UR(0,6))+R.normal(size=(K,M))*wob*.4); bw=G(.004)*L*4*t*(1-t); X=rr*np.cos(th); Y=rr*np.sin(th)
    v=a+(t*L)[:,None,None]*d+(X+bw[:,None])[...,None]*n+Y[...,None]*s; o=R.uniform(-40,40,3); gp=np.stack([np.repeat((t*L)[:,None],M,1),X,Y],-1)+o; ti=1+R.normal()*var+R.normal(size=3)*var*.25; ti=(*(ti*np.array(tint or (1,1,1))),1)
    f=[(i*M+p,(i+1)*M+p,(i+1)*M+(p+1)%M,i*M+(p+1)%M) for i in range(K-1) for p in range(M)]; B=bag(m); rn=R.random(); ed=np.minimum(t*L,L-t*L); au=np.stack([np.repeat(ed[:,None],M,1),np.full((K,M),rn),np.zeros((K,M))],-1); B.add(v.reshape(-1,3),f,gp.reshape(-1,3),ti,wash,au.reshape(-1,3),smooth)
    if caps:
        for i,sg in ((0,1),(K-1,-1)): B.add(np.vstack([v[i],v[i].mean(0)[None]]),[(M,(p+1)%M,p)[::sg] for p in range(M)],np.vstack([gp[i],gp[i].mean(0)[None]]),ti,wash,(-1,rn,0))
def pick(m,a,b,r=.05,points=(0,1),**k):   # toothpick: a straight round stick, sharpened
    L=np.linalg.norm(np.array(b,float)-np.array(a,float)); q=.42/L; pr=[(0,r*.18),(q*.4,r*.55),(q,r)] if points[0] else [(0,r)]
    pr+=[(x,r*(1+G(.03))) for x in np.linspace(.2,.8,5) if q<x<1-q]; pr+=[(1-q,r),(1-q*.4,r*.55),(1,r*.18)] if points[1] else [(1,r)]; turned(m,a,b,pr,M=10,**k)
def blob(m,p,rad,tint=None,wash=NOW,n=.12,M=14,K=9):   # drops, beads of glue, match heads
    p=np.array(p,float); rad=np.array(rad if hasattr(rad,'__len__') else (rad,)*3,float); th=np.linspace(0,2*math.pi,M,endpoint=False); la=np.linspace(-math.pi/2+.12,math.pi/2-.12,K); v=np.stack([np.cos(la)[:,None]*np.cos(th),np.cos(la)[:,None]*np.sin(th),np.repeat(np.sin(la)[:,None],M,1)],-1); ph=R.uniform(0,6,3); v=v*(1+n*(np.sin(v@A3(3,1.5,2)+ph[0])*.7+np.sin(v@A3(-2,5,3)+ph[1])*.5))[...,None]; v=v*rad+p
    f=[(i*M+q,i*M+(q+1)%M,(i+1)*M+(q+1)%M,(i+1)*M+q) for i in range(K-1) for q in range(M)]+[tuple(range(M))[::-1],tuple((K-1)*M+q for q in range(M))]; bag(m).add(v.reshape(-1,3),f,(v+R.uniform(-9,9,3)).reshape(-1,3),(*(tint or (1,1,1)),1),wash,(.5,R.random(),0),True)
def tube(m,pts,r,M=8,tint=None,twist=0,wash=None):    # wire, thread
    p=np.array(pts,float); K=len(p); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]+1e-9; up=A3(.13,.31,.94); n=np.cross(d,up); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; s=np.cross(d,n)
    if twist:     # two plies laid round each other
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; 
        for k in (0,math.pi): tube(m,p+(n*np.cos(L*twist+k)[:,None]+s*np.sin(L*twist+k)[:,None])*r*.55,r*.62,6,tint)
        return
    th=np.arange(M)*2*math.pi/M; v=p[:,None]+r*(np.cos(th)[None,:,None]*n[:,None]+np.sin(th)[None,:,None]*s[:,None]); f=[(i*M+q,(i+1)*M+q,(i+1)*M+(q+1)%M,i*M+(q+1)%M) for i in range(K-1) for q in range(M)]+[tuple(range(M)),tuple((K-1)*M+q for q in range(M))[::-1]]; bag(m).add(v.reshape(-1,3),f,v.reshape(-1,3),(*(tint or (1,1,1)),1),(wash or NOW),(.5,.5,0),True)
def dense(pts,step=.03):
    p=np.array(pts,float); o=[p[0]]
    for a,b in zip(p[:-1],p[1:]): k=max(1,int(np.linalg.norm(b-a)/step)); o+=[a+(b-a)*(i+1)/k for i in range(k)]
    return np.array(o)
def match(m,hd,a,b,w=.105,head=(.33,.045,.03),**k):   # a match with its head left on at b
    stick(m,a,b,w,w,**k); a=np.array(a,float); b=np.array(b,float); d=U(b-a); blob(hd,b+d*.02,np.abs(d)*.055+.072,tint=head,n=.1)
def glue(m,a,b,r=.022,dens=1.):   # squeezed-out bead along a joint: broken, uneven
    a=np.array(a,float); b=np.array(b,float); L=np.linalg.norm(b-a); d=np.abs(U(b-a)); x=0
    while x<L:
        l=UR(.04,.2)
        if R.random()<.4*dens: blob(m,a+(b-a)*min(1,(x+l/2)/L)+R.normal(size=3)*.004,np.maximum(d*l*.6,r*UR(.5,1.2)),n=.16,M=10,K=7)
        x+=l*.9
def layer(m,O,A,F,Nn,la,lf,nf,th,holes,wash,ga,gf,seed,tint=(1,1,1),edgewob=.011,backwash=NOW):
    """one sheet of card with holes cut by knife; nf(a,f)->offset along the normal"""
    A,F,Nn,O=[np.array(q,float) for q in (A,F,Nn,O)]; a_=sorted(set(np.round(np.r_[np.linspace(0,la,max(2,int(la/ga)+1)),[x for h in holes for x in h[:2]]],4))); f_=sorted(set(np.round(np.r_[np.linspace(0,lf,max(2,int(lf/gf)+1)),[x for h in holes for x in h[2:]]],4))); a_=np.array([x for x in a_ if -1e-4<=x<=la+1e-4]); f_=np.array([x for x in f_ if -1e-4<=x<=lf+1e-4]); a,f=np.meshgrid(a_,f_,indexing='ij'); na,nf_=a.shape
    da=edgewob*sn(f,seed,1.6)+edgewob*.8*sn(a*.8+f*2.2,seed+2,2); df=edgewob*sn(a,seed+4,1.5)+edgewob*.8*sn(f*.8+a*2.1,seed+5,2); h=nf(a,f)
    def P(k): return O+(a+da)[...,None]*A+(f+df)[...,None]*F+(h+k)[...,None]*Nn
    ca=(a_[:-1]+a_[1:])/2; cf=(f_[:-1]+f_[1:])/2; keep=np.ones((na-1,nf_-1),bool)
    for (x0,x1,z0,z1) in holes: keep[np.ix_((ca>x0)&(ca<x1),(cf>z0)&(cf<z1))]=False
    I=lambda i,j:i*nf_+j; hand=np.cross(A,F)@Nn>0; top=[];rim=[]; kk=np.argwhere(keep)
    for i,j in kk: top.append((I(i,j),I(i+1,j),I(i+1,j+1),I(i,j+1)))
    fp=top if hand else [q[::-1] for q in top]; bk=[q[::-1] for q in fp]; gp=np.stack([f,a,h],-1).reshape(-1,3)+seed*3.7; B=bag(m); ti=(*tint,1); T,Bo=P(0).reshape(-1,3),P(-th).reshape(-1,3); r=R.random(); mg=np.minimum(np.minimum(a,la-a),np.minimum(f,lf-f)).reshape(-1)
    for (x0,x1,z0,z1) in holes: mg=np.minimum(mg,np.maximum(np.maximum(x0-a,a-x1),np.maximum(z0-f,f-z1)).clip(0).reshape(-1))
    au=np.c_[mg,np.full_like(mg,r),np.zeros_like(mg)]; B.add(T,fp,gp,ti,wash,au,True); B.add(Bo,bk,gp,ti,backwash,au,True); n=len(T)
    pk=np.pad(keep,1)
    for i,j in kk:
        for di,dj,e in ((-1,0,(I(i,j+1),I(i,j))),(1,0,(I(i+1,j),I(i+1,j+1))),(0,-1,(I(i,j),I(i+1,j))),(0,1,(I(i+1,j+1),I(i,j+1)))):
            if not pk[i+1+di,j+1+dj]: q=(e[0],e[1],e[1]+n,e[0]+n); rim.append(q[::-1] if hand else q)
    B.add(np.vstack([T,Bo]),rim,np.vstack([gp,gp+A3(0,0,th)]),ti,NOW,(-1,r,0))
def corr(m,O,A,F,Nn,la,lf,th=.15,per=.35,holes=(),wash=NOW,face=True,back=True,rib=.007,dent=.012,tint=(1,1,1),fwash=NOW,backwash=NOW,gf=.2):
    """corrugated board: liner, fluted medium, liner. waves run along A, flutes along F, O = front corner"""
    s=UR(0,30); li=.017; w=2*math.pi/per; ph=UR(0,6); dn=lambda a,f:dent*sn(a*.5+f*.3,s,1.1)*sn(f*.6-a*.2,s+1,1.); O=np.array(O,float); Nn=np.array(Nn,float); g=max(.03,per/10); amp=th/2-li*1.4
    if face: layer(m,O,A,F,Nn,la,lf,lambda a,f:dn(a,f)+rib*np.cos(a*w+ph),li,holes,wash,g,gf,s,tint)
    layer(m,O,A,F,Nn,la,lf,lambda a,f:dn(a,f)-th/2+amp*np.sign(np.cos(a*w+ph))*np.abs(np.cos(a*w+ph))**.8+.006*sn(a,s+3,2)*(1 if face else 2),.015,holes,fwash,g*.7,gf,s,tuple(x*.93 for x in tint),backwash=backwash)
    if back: layer(m,O-Nn*(th-li),A,F,Nn,la,lf,dn,li,holes,backwash,g,gf,s,tint)
def attr(m,n): q=m.n('ShaderNodeAttribute'); q.attribute_name=n; return q
def grain(m,sc,detail=5,rough=.6,src=None):
    mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; m.l(src or attr(m,'gp').outputs['Vector'],mp.inputs[0]); q=m.n('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=1; q.inputs['Detail'].default_value=detail; q.inputs['Roughness'].default_value=rough; m.l(mp.outputs[0],q.inputs['Vector']); return q.outputs[0]
def woodmat(name,dark=(.36,.2,.085),light=(.72,.52,.31),strength=1.,rough=.62):
    m=N(name); a=attr(m,'aux'); sx=m.n('ShaderNodeSeparateXYZ'); m.l(a.outputs['Vector'],sx.inputs[0]); ends=m.math('LESS_THAN',sx.outputs[0],-.5)
    fig=grain(m,(.11,3.4,3.4),2,.4); band=m.n('ShaderNodeMath',operation='SINE'); m.l(m.math('MULTIPLY',fig,62),band.inputs[0]); band=m.math('ADD',m.math('MULTIPLY',band.outputs[0],.5),.5)     # growth rings cut through: cathedral figure
    fi=grain(m,(.3,60,60),7,.68); po=grain(m,(2.4,120,120),2); blot=grain(m,(.9,3,3),3)
    g=m.math('ADD',m.math('MULTIPLY',band,.27*strength),m.math('MULTIPLY',fi,.95)); c=m.ramp(g,(.3,light),(.95,dark)); c=m.mix(m.ramp(po,(.575,(0,0,0)),(.66,(.85,)*3)),c,(*[x*.45 for x in dark],1)); c=m.mix(1.,c,m.ramp(blot,(.3,(.84,.81,.77)),(.7,(1.1,1.1,1.1))),'MULTIPLY'); c=m.mix(1.,c,attr(m,'tint').outputs['Color'],'MULTIPLY')
    wa=attr(m,'wash'); st=grain(m,(1.3,9,9),5,.7); cov=m.math('MULTIPLY',wa.outputs['Alpha'],m.ramp(st,(.3,(.45,)*3),(.55,(1,1,1)))); cov=m.math('MULTIPLY',cov,m.ramp(fi,(.45,(1,1,1)),(.72,(.62,)*3))); rub=m.math('MULTIPLY',sx.outputs[2],m.ramp(grain(m,(3,3,3),4,.7),(.42,(0,0,0)),(.6,(.8,)*3))); cov=m.math('MULTIPLY',cov,m.math('SUBTRACT',1,rub))
    pc=m.mix(1.,wa.outputs['Color'],m.ramp(st,(.3,(.8,)*3),(.7,(1.12,)*3)),'MULTIPLY'); c=m.mix(cov,c,pc); c=m.mix(m.math('MULTIPLY',ends,.55),c,m.mix(1.,c,(.45,.36,.27,1),'MULTIPLY'))
    ao=m.n('ShaderNodeAmbientOcclusion',samples=10); ao.inputs['Distance'].default_value=.07; c=m.mix(m.ramp(ao.outputs[1],(.3,(.55,)*3),(.8,(0,0,0))),c,m.mix(1.,c,(.35,.27,.2,1),'MULTIPLY'))
    m.l(c,m.b.inputs['Base Color']); m.set(Roughness=rough,Specular_IOR_Level=.3); x=m.bump(fi,.7,.012); m.bump(po,.35,-.006,x); return m.m
def cardmat(name,kraft=(.47,.29,.145),dark=(.3,.17,.08)):
    m=N(name); a=attr(m,'aux'); sx=m.n('ShaderNodeSeparateXYZ'); m.l(a.outputs['Vector'],sx.inputs[0]); ends=m.math('LESS_THAN',sx.outputs[0],-.5)
    fb=grain(m,(14,34,34),4,.7); bl=grain(m,(1.1,1.3,1),4); sp=grain(m,(42,48,40),1); c=m.mix(m.ramp(fb,(.35,(0,0,0)),(.7,(.6,)*3)),(*kraft,1),(*dark,1)); c=m.mix(1.,c,m.ramp(bl,(.3,(.86,)*3),(.7,(1.12,)*3)),'MULTIPLY'); c=m.mix(m.ramp(sp,(.7,(0,0,0)),(.74,(.6,)*3)),c,(.12,.07,.035,1)); c=m.mix(1.,c,attr(m,'tint').outputs['Color'],'MULTIPLY')
    wa=attr(m,'wash'); d=m.n('ShaderNodeVectorMath',operation='ADD'); wob=m.n('ShaderNodeTexNoise'); wob.inputs['Scale'].default_value=.9; m.l(attr(m,'gp').outputs['Vector'],wob.inputs['Vector']); mm=m.n('ShaderNodeVectorMath',operation='SCALE'); m.l(wob.outputs[1],mm.inputs[0]); mm.inputs['Scale'].default_value=.22; m.l(attr(m,'gp').outputs['Vector'],d.inputs[0]); m.l(mm.outputs[0],d.inputs[1])
    b1=grain(m,(2.6,30,1),5,.65,d.outputs[0]); b2=grain(m,(28,3,1),5,.65,d.outputs[0]); pt=grain(m,(.8,.9,1),2); br=m.mix(m.ramp(pt,(.45,(0,0,0)),(.55,(1,1,1))),b1,b2)       # brush strokes, two directions
    cov=m.math('MULTIPLY',wa.outputs['Alpha'],m.ramp(br,(.27,(.25,)*3),(.44,(1,1,1)))); eg=m.ramp(m.math('ADD',sx.outputs[0],m.math('MULTIPLY',fb,.05)),(.03,(.25,)*3),(.05,(1,1,1))); cov=m.math('MULTIPLY',cov,eg)
    pc=m.mix(1.,wa.outputs['Color'],m.ramp(br,(.3,(.78,.77,.75)),(.7,(1.16,1.16,1.14))),'MULTIPLY'); pc=m.mix(1.,pc,m.ramp(bl,(.3,(.88,)*3),(.7,(1.1,)*3)),'MULTIPLY'); c=m.mix(cov,c,pc)
    ao=m.n('ShaderNodeAmbientOcclusion',samples=10); ao.inputs['Distance'].default_value=.08; c=m.mix(m.ramp(ao.outputs[1],(.3,(.5,)*3),(.8,(0,0,0))),c,m.mix(1.,c,(.35,.27,.2,1),'MULTIPLY'))
    m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.9,Specular_IOR_Level=.18); x=m.bump(fb,.35,.007); m.bump(br,.45,.008,x); return m.m
def plaster(name,under=(.55,.4,.24)):     # a thin skim of filler, trowelled on and painted; it wears thin at the edges
    m=N(name); a=attr(m,'aux'); sx=m.n('ShaderNodeSeparateXYZ'); m.l(a.outputs['Vector'],sx.inputs[0]); wa=attr(m,'wash').outputs['Color']; big=grain(m,(.9,.8,1),5,.6); tr=grain(m,(2.5,2.8,2.5),4,.6); sand=grain(m,(48,48,48),4,.75); pit=grain(m,(13,13,13),2)
    c=m.mix(1.,wa,m.ramp(big,(.28,(.66,.65,.62)),(.72,(1.24,1.22,1.18))),'MULTIPLY'); c=m.mix(1.,c,m.ramp(tr,(.3,(.8,.79,.77)),(.68,(1.12,)*3)),'MULTIPLY'); c=m.mix(1.,c,m.ramp(sand,(.3,(.86,)*3),(.7,(1.1,)*3)),'MULTIPLY'); c=m.mix(m.ramp(pit,(.72,(0,0,0)),(.75,(.5,)*3)),c,m.mix(1.,c,(.45,.4,.35,1),'MULTIPLY'))
    if name=='plaster':
        gp=attr(m,'gp').outputs['Vector']; nz=m.n('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.4; nz.inputs['Detail'].default_value=6; m.l(gp,nz.inputs['Vector']); mm=m.n('ShaderNodeVectorMath',operation='SCALE'); m.l(nz.outputs[1],mm.inputs[0]); mm.inputs['Scale'].default_value=1.1; ad=m.n('ShaderNodeVectorMath',operation='ADD'); m.l(gp,ad.inputs[0]); m.l(mm.outputs[0],ad.inputs[1]); vo=m.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=.3; m.l(ad.outputs[0],vo.inputs['Vector'])
        ck=m.math('MULTIPLY',m.ramp(vo.outputs[0],(.0,(1,1,1)),(.004,(0,0,0))),m.ramp(grain(m,(.22,.22,.22),2),(.55,(0,0,0)),(.63,(1,1,1)))); rp=m.ramp(grain(m,(.55,.42,.5),1,.3),(.665,(0,0,0)),(.675,(.75,)*3)); c=m.mix(rp,c,m.mix(1.,wa,(1.1,1.09,1.06,1),'MULTIPLY')); c=m.mix(ck,c,m.mix(1.,c,(.3,.26,.22,1),'MULTIPLY'))
    e=m.math('ADD',sx.outputs[0],m.math('MULTIPLY',m.math('SUBTRACT',tr,.5),.3)); c=m.mix(m.ramp(e,(.0,(.8,)*3),(.022,(0,0,0))),c,(*under,1)); ao=m.n('ShaderNodeAmbientOcclusion',samples=10); ao.inputs['Distance'].default_value=.1; c=m.mix(m.ramp(ao.outputs[1],(.3,(.5,)*3),(.8,(0,0,0))),c,m.mix(1.,c,(.4,.32,.25,1),'MULTIPLY'))
    m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.93,Specular_IOR_Level=.2); x=m.bump(tr,.5,.05); x=m.bump(sand,.45,.01,x); m.bump(pit,.3,-.012,x); return m.m
def painted(name,rough=.5,coat=0.):      # two full coats of enamel over primer: solid colour, a little orange peel, rubbed only at the arrises
    m=N(name); wa=attr(m,'wash').outputs['Color']; bl=grain(m,(.7,.7,.7),3); c=m.mix(1.,wa,m.ramp(bl,(.3,(.88,)*3),(.7,(1.07,)*3)),'MULTIPLY'); fine=grain(m,(9,9,9),4,.6); c=m.mix(1.,c,m.ramp(fine,(.3,(.95,)*3),(.7,(1.03,)*3)),'MULTIPLY')
    ao=m.n('ShaderNodeAmbientOcclusion',samples=10); ao.inputs['Distance'].default_value=.08; c=m.mix(m.ramp(ao.outputs[1],(.3,(.5,)*3),(.8,(0,0,0))),c,m.mix(1.,c,(.35,.29,.24,1),'MULTIPLY')); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=rough,Specular_IOR_Level=.4,Coat_Weight=coat,Coat_Roughness=.12); m.bump(grain(m,(22,22,22),3),.1,.006); return m.m
def clay(name):       # matt fired earth
    m=N(name); wa=attr(m,'wash').outputs['Color']; c=m.mix(1.,wa,m.ramp(grain(m,(3,3,3),5,.65),(.28,(.6,.58,.56)),(.7,(1.22,1.2,1.15))),'MULTIPLY'); sp=grain(m,(16,16,16),3); c=m.mix(m.ramp(sp,(.6,(0,0,0)),(.7,(.45,)*3)),c,(.13,.115,.085,1)); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.95,Specular_IOR_Level=.15); m.bump(grain(m,(30,30,30),4),.4,.01); return m.m
def fabric(name):     # cotton, dyed right through; gp = metres across, metres down
    m=N(name); wa=attr(m,'wash').outputs['Color']; w1=grain(m,(70,9,1),2); w2=grain(m,(9,70,1),2); c=m.mix(1.,wa,m.ramp(grain(m,(.9,.9,1),3),(.3,(.86,)*3),(.7,(1.08,)*3)),'MULTIPLY'); c=m.mix(1.,c,m.ramp(m.math('ADD',m.math('MULTIPLY',w1,.5),m.math('MULTIPLY',w2,.5)),(.35,(.9,)*3),(.65,(1.05,)*3)),'MULTIPLY'); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.95,Specular_IOR_Level=.1); m.bump(w2,.25,.004,m.bump(w1,.25,.004)); return m.m
def gravel(name):
    m=N(name); wa=attr(m,'wash').outputs['Color']; v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=30.; m.l(attr(m,'gp').outputs['Vector'],v.inputs['Vector']); hs=m.n('ShaderNodeSeparateColor'); m.l(v.outputs['Color'],hs.inputs[0]); c=m.mix(1.,wa,m.ramp(hs.outputs[0],(.0,(.78,.77,.75)),(1.,(1.2,1.19,1.16))),'MULTIPLY'); c=m.mix(1.,c,m.ramp(grain(m,(.35,.35,.35),5,.6),(.32,(.62,.6,.56)),(.66,(1.12,)*3)),'MULTIPLY'); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.95,Specular_IOR_Level=.15); m.bump(v.outputs['Distance'],-.5,.012); return m.m
def staining(name):     # what the rain leaves: soot let down with water, strongest at the top
    m=N(name); a=attr(m,'wash'); m.set(Base_Color=(.1,.085,.065,1),Roughness=1); m.l(m.math('MULTIPLY',a.outputs['Alpha'],m.ramp(grain(m,(3.2,1.1,1),5,.65),(.36,(0,0,0)),(.72,(1,1,1)))),m.b.inputs['Alpha']); return m.m
def skim(m,x0,x1,z0,z1,y,holes,c,th=.05,seed=5.):
    layer(m,(x0,y,z0),(1,0,0),(0,0,1),(0,-1,0),x1-x0,z1-z0,lambda a,f:.02*sn(a*.9+f*.4,seed)+.017*sn(f*1.3-a*.3,seed+1),th,[(a-x0,b-x0,p-z0,q-z0) for a,b,p,q in holes],(*c,1),.1,.1,seed,edgewob=.012)
def slab(m,c,sx,sy,sz,col,seed):      # a plastered block, corners knocked round
    n=9; import bmesh; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=9,use_grid_fill=True); v=np.array([q.co[:] for q in bm.verts]); f=[tuple(x.index for x in q.verts) for q in bm.faces]; bm.free(); k=np.sort(np.abs(v),1); e=((k[:,1]>.49)*.02)[:,None]; w=v*A3(sx,sy,sz); w=w-np.sign(v)*(np.abs(v)>.49)*e; w+=np.c_[sn(w[:,2]*2+w[:,1],seed),sn(w[:,2]*2+w[:,0],seed+1),sn(w[:,0]*2+w[:,1],seed+2)]*.012; bag(m).add(w+A3(*c),f,w+seed*3,(1,1,1,1),(*col,1),(.5,.5,0),True)
def flat(name,c,rough=.6,bump=0,use=True,**k):
    m=N(name); q=m.mix(1.,(*c,1),m.ramp(m.noise(6,4,.6),(.3,(.8,)*3),(.7,(1.15,)*3)),'MULTIPLY'); q=m.mix(1.,q,attr(m,'tint').outputs['Color'],'MULTIPLY') if use else q; m.l(q,m.b.inputs['Base Color']); m.set(Roughness=rough,**k)
    if bump: m.bump(m.noise(70,4,.7),bump,.01)
    return m.m
def gluemat():
    m=N('glue'); m.set(Base_Color=(.8,.58,.27,1),Roughness=.16,Transmission_Weight=.55,IOR=1.45); return m.m
def glassmat():     # a cut of clear acetate from packaging
    gl=N('acetate'); t=gl.n('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.86,.88,.86,1); g=gl.n('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.09; b=gl.n('ShaderNodeBump'); b.inputs['Strength'].default_value=.25; b.inputs['Distance'].default_value=.03; gl.l(gl.noise(1.3,2),b.inputs['Height']); gl.l(b.outputs[0],g.inputs['Normal']); f=gl.n('ShaderNodeFresnel'); f.inputs[0].default_value=1.55; x=gl.n('ShaderNodeMixShader'); gl.l(f.outputs[0],x.inputs[0]); gl.l(t.outputs[0],x.inputs[1]); gl.l(g.outputs[0],x.inputs[2]); gl.l(x.outputs[0],gl.out.inputs['Surface']); return gl.m
def inkmat(name,c):      # sign paint: dries thin along the stroke
    m=N(name); m.set(Base_Color=(*c,1),Roughness=.6); m.l(m.ramp(m.noise(23,4,.7),(.33,(.55,)*3),(.5,(1,1,1))),m.b.inputs['Alpha']); return m.m
def text(t,x,y,z,s,mat,font='/System/Library/Fonts/MarkerFelt.ttc',jit=1.,cx=True):   # brushed on letter by letter, straight onto the piece
    f=bpy.data.fonts.load(font if font[0]=='/' else SUP+font); L=[]; w=0
    for ch in t:
        c=bpy.data.curves.new('L','FONT'); c.font=f; c.body=ch; c.size=s*UR(1-.05*jit,1+.05*jit); c.resolution_u=4; o=link(bpy.data.objects.new('L',c)); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v=np.array([q.co[:2] for q in me.vertices]).reshape(-1,2)
        if len(v): v-=[v[:,0].min(),0]; d=v[:,0].max(); L.append((me,v,w)); w+=d+s*.13
        else: w+=s*.3
    for me,v,k in L:
        a=G(.035*jit); dz=G(.01*jit); v=v+.012*s/.3*np.c_[sn(v[:,1]*9+k,1.),sn(v[:,0]*9+k,2.)]*.5; X=MIR*x+k-(w/2 if cx else 0)+v[:,0]*math.cos(a)-v[:,1]*math.sin(a); Z=z+dz+v[:,0]*math.sin(a)+v[:,1]*math.cos(a); p=lean(np.c_[X,np.full(len(X),y),Z]); me.vertices.foreach_set('co',p.astype(np.float32).ravel()); me.materials.clear(); me.materials.append(mat); me.update(); link(bpy.data.objects.new('L',me))
def pencil(m,pts): tube(m,[(p[0]+G(.004),p[1],p[2]+G(.003)) for p in dense(pts,.12)],.0055,5)
def bench():     # the workbench it stands on: plain planks
    w=woodmat('bench',(.07,.035,.016),(.21,.115,.055),1.2,.5)
    for i in range(6): y=-6.6+i*2.05; stick(w,(-16,y,-.62),(16,y+G(.02),-.62),2.0,.5,(0,0,1),j=.3,var=.06)
def studio(w,h,spp=48): fresh(w,h,spp); c=bpy.context.scene.cycles; c.denoising_prefilter='ACCURATE'
def lamp(at=(0,-1,3.2),e=27000):
    W_=bpy.context.scene.world.node_tree.nodes['Background']; W_.inputs[0].default_value=(.95,.95,.97,1); W_.inputs[1].default_value=.10; t_=bpy.context.scene.world.node_tree; mx=t_.nodes.new('ShaderNodeMixShader'); lp=t_.nodes.new('ShaderNodeLightPath'); bk=t_.nodes.new('ShaderNodeBackground'); bk.inputs[0].default_value=(.006,.005,.005,1); t_.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t_.links.new(W_.outputs[0],mx.inputs[1]); t_.links.new(bk.outputs[0],mx.inputs[2]); t_.links.new(mx.outputs[0],next(n for n in t_.nodes if n.type=='OUTPUT_WORLD').inputs[0]); area((1.2,.22,2.5),(1.2,.4,0),.5,13,(1,.8,.55))
    l=bpy.data.lights.new('lamp','SPOT'); l.energy=e; l.color=(1,.94,.85); l.shadow_soft_size=.6; l.spot_size=math.radians(80); l.spot_blend=.95; o=link(bpy.data.objects.new('lamp',l)); o.visible_glossy=False; o.location=(at[0]-9,at[1]-9,at[2]+7.5); o.rotation_euler=(V(at)-V(o.location)).to_track_quat('-Z','Y').to_euler()
    area((7,6,12),(0,0,4),3,700,(.82,.9,1)); area((12,-9,4),at,6,850,(1,.93,.84)); bpy.context.scene.view_settings.exposure=-.35
def shots(which,name,W=1200,H=1440):
    here=os.path.dirname(os.path.abspath(__file__)); sc=bpy.context.scene
    if 'wide' in which: sc.render.resolution_x=W; sc.render.resolution_y=H; sc.cycles.samples=72; cam((4.2,-25,6.6),(.1,0,5.35),62,.9,(0,-.3,4)); shot(f'{here}/{name}_wide.jpg')
    if 'close' in which: sc.render.resolution_x=1400; sc.render.resolution_y=1120; sc.cycles.samples=88; cam((3.0,-8.2,4.5),(.75,0,4.0),50,.75,(.8,-.4,4.1)); shot(f'{here}/{name}_close.jpg')
    if 'top' in which: sc.render.resolution_x=1400; sc.render.resolution_y=1000; cam((3.6,-8.5,9.6),(1.1,0,8.9),50,.8,(1.2,-.3,9)); shot(f'{here}/{name}_top.jpg')
    if 'door' in which: sc.render.resolution_x=1400; sc.render.resolution_y=1000; cam((-.6,-8,2.2),(-1.2,0,2.0),50,.75,(-1.2,-.3,2)); shot(f'{here}/{name}_door.jpg')
WIN=[(b,3.98,6.0) for b in(-2.2,0,2.2)]+[(b,7.2,8.85) for b in(-2.2,0,2.2)]+([(b,9.72,11.25) for b in(-2.2,0,2.2)] if EX else []); OW=.94; DOOR=(-2.8,-1.6,.0,2.95); SHOP=(-.15,2.55,.75,2.6)
def minus(x0,x1,z,h,holes):    # what is left of a strip once the openings are cut
    sp=[(x0,x1)]
    for a,b,c,d in holes:
        if z+h*.35>d or z-h*.35<c: continue
        sp=[q for s in sp for q in ((s[0],min(s[1],a)),(max(s[0],b),s[1])) if q[1]-q[0]>.03]
    return sp
