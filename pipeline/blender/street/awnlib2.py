H0=2.42
birch=wood('birch'); pale=wood('pale',(.72,.53,.33),(.45,.28,.14)); balsa=wood('balsa',(.62,.45,.28),(.42,.27,.15),fine=.5); brown=wood('brown',stain=(.42,.3,.22)); aspen=wood('aspen',(.74,.56,.35),(.5,.33,.17),fine=1.5)
wallw=wood('wallw',(.6,.46,.31),(.4,.27,.16),fine=.5); frame=wood('frame',(.6,.41,.24),(.3,.16,.07),stain=(.62,.5,.4)); redhead=plain('redhead',(.19,.022,.016),.95,.15,110,.35,.006,.25); glue=plain('glue',(.5,.4,.24),.25,.5,8,.2,.01)
card=kraft('greycard',(.34,.31,.27),crinkle=.1)
def bar(p,q,w,t,m,roll=0,**k): return aim(stick(float(np.linalg.norm(np.subtract(q,p))),w,t,m,**k),p,q,roll)
def shopfront(X,back=True):
    jj=lambda: U(-.012,.012)
    for s in (-1,1): bar((X+s*1.28,.05,0),(X+s*1.28+jj(),.05,3.55+U(-.03,.03)),.5,.1,wallw,rc=.04)
    bar((X-1.03,.06,3.02+jj()),(X+1.03,.06,3.02+jj()),.1,1.06,wallw,rc=.04)                         # panel over the shop
    for s in (-1,1): bar((X+s*1.12+jj(),-.04,0),(X+s*1.12+jj(),-.04,2.5),.275,.065,frame)
    bar((X-1.32,-.05,2.6+jj()),(X+1.32,-.05,2.6+jj()),.07,.3,frame)
    bar((X-1.0,.02,.27),(X+1.0,.02,.27+jj()),.08,.5,frame); bar((X-1.06,-.06,.56),(X+1.06,-.06,.56+jj()),.18,.06,frame)
    m=bar((X+jj(),.03,.55),(X+jj(),.03,2.46),.108,.108,aspen); bar((X-1.0,.04,1.95),(X+1.0,.04,1.95+jj()),.09,.09,aspen)
    k=kraft('back%g'%X,(.16,.09,.045)); grid([[(X-1.4,.75,-.05),(X-1.4,.75,3.5)],[(X+1.4,.75,-.05),(X+1.4,.75,3.5)]],k,[[(0,0),(0,3)],[(3,0),(3,3)]])
# ---- a: striped paper bag, one sheet: glue tab, slope, crease, scalloped valance
def bagst(m,v,base,oc):
    u,w=sepuv(m,v); j=m.math('ADD',u,m.math('MULTIPLY',m.math('SUBTRACT',ns(m,oc,26,3),.5),.012)); f=m.math('FRACT',m.math('MULTIPLY',j,1/.2895),0); on=m.math('MULTIPLY',m.math('GREATER_THAN',f,.25),m.math('LESS_THAN',f,.75)); ink=m.ramp(ns(m,oc,120,3,.6),(.33,g3(.6)),(.45,g3(.9))); base=m.mix(m.math('MULTIPLY',on,ink),base,(.27,.075,.045,1))
    cr=m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',m.math('ADD',w,m.math('MULTIPLY',ns(m,oc,20,3),.012)),1.106),0),.009); return m.mix(m.math('MULTIPLY',cr,m.ramp(ns(m,oc,30,3),(.35,g3(.2)),(.6,g3(.75)))),base,(.62,.45,.29,1))
bag=kraft('bag',(.4,.235,.115),bagst,crinkle=1.3,trans=.22); Wd=2.316
def paper(X):
    nu,nt=261,70; u=np.linspace(0,Wd,nu); nsl=44; P=np.zeros((nu,nt,3)); UVv=np.zeros((nu,nt,2)); ph=.145
    for i,x in enumerate(u):
        q=x/Wd; k=(x/.2895*1.0)%1.; idx=int(x/.2895); bad=idx==5; sc_=(.15 if bad else .2)+(.13 if bad else .1)*math.sqrt(max(0,1-(2*k-1)**2)); lift=.05*(2*q-1)**4+.018*math.sin(q*9+1); 
        for j in range(nt):
            if j<nsl: s=1.1*j/(nsl-1); y=-.07-s*.9; z=H0+.1-s*.42+ lift*(s/1.1)**2 -.035*math.sin(math.pi*s/1.1)*(1+.5*math.sin(q*5)); dy=0
            else:
                t=(j-nsl+1)/(nt-nsl)*sc_; s=1.1+t; a=1.15+.13*math.sin(q*7+.5)+.25*(2*q-1)**2*(1 if q>.5 else .4); y=-.07-1.1*.9-t*math.cos(a+ .9*t)*.55+0; z=H0+.1-1.1*.42+lift-t*math.sin(a)
            rg=mathutils.noise.ridged_multi_fractal(V((x*1.1+3,s*1.3,0)),1.,2.1,3,1.,2.); z+=.013*(rg-1.2)*min(1,s*4); y-=.008*(rg-1.2)*(s>1.1); cn=max(0,x+s-2.95-.0)*1.; z+=.42*cn*cn; y-=.25*cn*cn
            P[i,j]=(X-Wd/2+x+.006*math.sin(s*3+q*3),y,z); UVv[i,j]=(x,s)
    grid(P,bag,UVv,.007)
    for s in (-1,1): bar((X+s*.95,-.1,1.98),(X+s*.97,-.97,2.03),.1,.1,aspen); 
    for s in (-1,1): bar((X+s*.95,-.12,1.62),(X+s*.96,-.62,1.99),.1,.1,aspen)
# ---- b: cotton ticking on two toothpicks
def ticking(X):
    nu,nv=119,60; W_,H_=2.36,1.55; u=np.linspace(0,1,nu); v=np.linspace(0,1,nv); arm=.93; Pn=np.zeros((nu,nv),bool); X0=np.zeros((nu,nv,3)); tip=1.02
    top=np.array([0,-.07,H0+.1]); d=unit((0,-.93,-.36)); nr_=np.array([0,-.36,.93]); ia=[int(round((.5+s*arm/W_)*(nu-1))) for s in (-1,1)]
    for i in range(nu):
        x=(u[i]-.5)*W_
        for j in range(nv):
            s=v[j]*H_
            p=top+d*min(s,tip)+np.array([0,-.05,-.9])*max(0,s-tip); X0[i,j]=(X+x,p[1],p[2])
            dx=abs(abs(x)-arm)
            if s<=tip and dx<.062: X0[i,j]+=nr_*math.sqrt(.064**2-dx**2); Pn[i,j]=True
            elif j==0: Pn[i,j]=True
    P=simcloth(X0,Pn,70,bend=.8,tension=25,shrink=-.05,mass=.22); red=yarnmat('tred',(.42,.05,.04)); crm=yarnmat('tcream',(.74,.66,.5)); 
    def col(q): x=(q*W_)%.236; return red if (.03<x<.105 or .128<x<.142 or .16<x<.174) else crm
    P=P[::-1]; Nn=weave(P,W_,H_,.0115,col,crm,5,(.05,.05,.075,.0),3500)
    th=yarnmat('thread',(.03,.05,.12)); stitches(P,Nn,[(q,1-.17/H_) for q in np.linspace(.03,.97,300)],th)
    for i in ia: stitches(P,Nn,[(1-(i/(nu-1))+k,q) for q in np.linspace(.04,tip/H_-.01,100) for k in (0,)],th,ln=.06,gap=.13)
    for s in (-1,1):
        a=np.array([X+s*arm,0,H0+.1])+np.array([0,-.07,0]); D=d; o=toothpick(aspen); aim(o,a-D*.3,a+D*2); o.scale=(.55,1,1)
        bar((X+s*arm,-.1,1.72),tuple(a+D*.62+(0,0,-.1)),.075,.075,aspen,rc=.95)
# ---- c: corrugated cardboard, flutes running down the slope, open ends to the street
def corr(X):
    W_,L=2.42,1.12; p=.35; T=.15; tl=.014; A=.15/2-tl; nx=420; x=np.linspace(0,W_,nx); s=np.r_[0,.012,.03,np.linspace(.07,L-.07,26),L-.03,L-.012,L]
    def pst(m,v,base,oc):
        u,w=sepuv(m,v); wob=m.math('ADD',u,m.math('MULTIPLY',m.math('SUBTRACT',ns(m,ocoord(m,(1,1,1)),2.4,4,.6),.5),.11)); f=m.math('FRACT',m.math('MULTIPLY',wob,1/.484),0); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(48,2.4,1); m.l(v,mp.inputs[0]); br=ns(m,mp.outputs[0],1.,4,.65); cov=m.ramp(br,(.3,g3(.25)),(.43,g3(.95))); r_=m.math('MULTIPLY',m.math('GREATER_THAN',f,.5),cov); wh=m.math('MULTIPLY',m.math('LESS_THAN',f,.47),cov); pr=m.mix(1.,(.05,.17,.14,1),m.ramp(br,(.3,g3(.75)),(.7,g3(1.2))),'MULTIPLY'); pw=m.mix(1.,(.7,.63,.5,1),m.ramp(br,(.3,g3(.8)),(.7,g3(1.06))),'MULTIPLY'); return m.mix(r_,m.mix(wh,base,pw),pr)
    pm=kraft('cpaint',(.4,.25,.13),pst,crinkle=.35); km=kraft('ckraft',(.4,.25,.13),crinkle=.3); objs=[]
    ej=lambda k: .012*np.sin(x*3.1+k)+.007*np.sin(x*17+k*2)+rng.normal(size=nx)*.0025
    e0,e1=ej(0),ej(2); crush=.022*np.exp(-((x-1.9)/.14)**2)+.014*np.exp(-((x-.33)/.1)**2)
    for kind in ('top','mid','bot'):
        P=np.zeros((nx,len(s),3)); uv=np.zeros((nx,len(s),2)); wv=np.sin(2*math.pi*x/p+.6); wv=np.sign(wv)*np.abs(wv)**.8
        for j,q in enumerate(s):
            k=np.clip(1-(L-q)/.1,0,1); y=q+np.where(q<L/2,e0,e1)*(1 if q in(s[0],s[-1]) else max(0,1-min(q,L-q)/.05)); z=dict(top=T/2-.012*(.5-.5*np.sin(2*math.pi*x/p+.6)),mid=A*wv,bot=-T/2+0*x)[kind]-crush*k*(1 if kind!='bot' else .1); z=z+.02*np.sin(x*1.3)*q-.03*np.sin(q*2.6)
            P[:,j]=np.stack([x-W_/2,y+(0,.006,-.008)[('top','mid','bot').index(kind)]*(q==s[-1]),z],1); uv[:,j]=np.stack([x,0*x+q],1)
        o=grid(P[::-1],pm if kind=='top' else km,uv[::-1],tl if kind!='mid' else .012); objs.append(o)
    for o in objs: o.location=(X,-.06,H0+.13); o.rotation_euler=(-(math.pi-math.radians(22)),0,0); o.rotation_euler=(math.radians(-22),0,math.pi)
    for s_ in (-1,1): bar((X+s_*.82,-.06,1.66),(X+s_*.86,-.86,2.09),.108,.108,aspen)
# ---- d: lolly sticks, every other one painted
def lolly(X):
    rp=wood('lred',(.7,.5,.3),(.42,.25,.12),paint=(.36,.045,.03),stop=1.6); n=5; d=unit((0,-.93,-.4)); nr=np.array([0,-.4,.93]); t0=np.array([X,-.07,H0+.12])
    for i in range(n):
        x=(i-(n-1)/2)*.512+U(-.006,.006); L=1.28+U(-.05,.05); o=stick(L,.5,.1,rp if i%2==0 else birch,rnd=True,both=False,rc=.25,bow=.008); a=t0+(x,0,0)+nr*U(-.006,.006); aim(o,a,a+d+(U(-.018,.018),0,0),U(-.03,.03))
    for q in (.3,.93): m=match(aspen,redhead,2.25); a=t0+d*q-nr*.105; aim(m[0],a+(-.86+.1*q,0,.01),a+(1.3,0,0),.2)
    for s_ in (-1,1): bar((X+s_*.86,-.09,1.62),tuple(t0+d*.82-nr*.17+(s_*.88,0,0)),.108,.108,aspen)

# ---- e: one thin cotton sheet, stripes painted by hand, glued over a frame with three bent strips; open underneath
def cottonmat(name,edges,c1,c2,creasev,cols=None,wob=.011):
    m=N(name); uv=m.n('ShaderNodeUVMap'); uv.uv_map='UVMap'; v=uv.outputs[0]; u,w=sepuv(m,v); oc=ocoord(m,(1,1,1)); wb=m.math('ADD',u,m.math('MULTIPLY',m.math('SUBTRACT',ns(m,oc,4.5,4,.6),.5),wob)); q=m.n('ShaderNodeValToRGB'); q.color_ramp.interpolation='CONSTANT'; e=q.color_ramp.elements
    while len(e)<len(edges): e.new(.5)
    for i,x in enumerate(edges): e[i].position=x; e[i].color=(*(cols[i] if cols else g3(i%2)),1)
    m.l(wb,q.inputs[0]); wx=[]
    for ax,k in ((0,2.4*85),(1,85)):   # the weave itself: warp and weft ridges
        mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(k,0,0) if ax==0 else (0,k,0); m.l(v,mp.inputs[0]); s=m.n('ShaderNodeSeparateXYZ'); m.l(mp.outputs[0],s.inputs[0]); wx.append(m.math('SINE',m.math('MULTIPLY',s.outputs[ax],6.283),0))
    wv=m.math('MULTIPLY',wx[0],wx[1]); br=ns(m,oc,16,4,.65); thin=m.ramp(m.math('ADD',m.math('MULTIPLY',wv,.09),br),(.28,g3(.86)),(.48,g3(.97)))
    base=m.mix(1.,(*c1,1),m.ramp(ns(m,oc,2.5,4),(.3,g3(.9)),(.7,g3(1.05))),'MULTIPLY'); col=m.mix(m.math('MULTIPLY',q.outputs[0],thin),base,m.mix(1.,(*c2,1),m.ramp(br,(.3,g3(.78)),(.7,g3(1.18))),'MULTIPLY')); col=m.mix(1.,q.outputs[0],m.ramp(br,(.3,g3(.85)),(.7,g3(1.1))),'MULTIPLY') if cols else col; col=m.mix(1.,col,m.ramp(wv,(0,g3(.9)),(1,g3(1.04))),'MULTIPLY')
    gl=m.math('LESS_THAN',m.math('ABSOLUTE',m.math('SUBTRACT',m.math('ADD',w,m.math('MULTIPLY',m.math('SUBTRACT',ns(m,oc,9,3),.5),.05)),creasev),0),.022); gl=m.math('MULTIPLY',gl,m.ramp(ns(m,oc,3.5,2),(.5,g3(0)),(.62,g3(.38)))); col=m.mix(gl,col,(.3,.24,.15,1)); m.l(col,m.b.inputs['Base Color']); m.set(Specular_IOR_Level=.2); rr=m.ramp(gl,(0,g3(.95)),(.5,g3(.4))); m.l(rr,m.b.inputs['Roughness']); m.bump(wv,.5,.006)
    tr=m.n('ShaderNodeBsdfTranslucent'); m.l(col,tr.inputs[0]); mx=m.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.45; m.l(m.b.outputs[0],mx.inputs[1]); m.l(tr.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.out.inputs['Surface']); return m.m
def cotton_awning(X,c2=(.075,.115,.16),flip=1,cv=1.15,rise=.56):
    W_=2.36; ns_=13; wd=1+rng.normal(size=ns_)*.08; ed=np.r_[0,np.cumsum(wd)]/wd.sum(); drop=1.13; mt=cottonmat('cot%g'%X,[float(x) for x in ed[:-1]],(.72,.66,.53),c2,drop); arm=(-1.12,0,1.12)
    def prof(t): a=t*cv; return np.array([-.09-.92*math.sin(a)/math.sin(cv), H0+.1-rise*(.12*t+.88*(1-math.cos(a))/(1-math.cos(cv))) if cv>.5 else H0+.1-rise*(t-.0*t)])      # quarter-round strip
    def nrm(t): d=prof(min(1,t+.01))-prof(max(0,t-.01)); d/=np.linalg.norm(d); return np.array([d[1],-d[0]])
    nu,n1,n2=241,34,22; nsc=9; P=np.zeros((nu,n1+n2,3)); UVv=np.zeros((nu,n1+n2,2))
    for i in range(nu):
        q=i/(nu-1); x=(q-.5)*W_; k=(q*nsc)%1.; idx=min(nsc-1,int(q*nsc)); bad=idx==(6 if flip>0 else 2); sag=min(1,(1-abs(math.cos(math.pi*(abs(x)/1.12)))**1.6)) if abs(x)<1.12 else 0; dp=.19+(.05 if bad else .095)*math.sqrt(max(0,1-(2*k-1)**2))+(.03*(k-.5) if bad else 0)
        for j in range(n1+n2):
            if j<n1: t=j/(n1-1); p=prof(t)-nrm(t)*(-.022+.15*sag*math.sin(math.pi*t)**.7); s=drop*t
            else: t=(j-n1+1)/n2*dp; e_=prof(1); wv=.035*math.sin(q*17+1)*t/.25+.02*math.sin(q*31)*t/.25; p=np.array([e_[0]-.03-wv-.05*t,e_[1]+.0-t]); s=drop+t
            P[i,j]=(X+x,p[0],p[1]); UVv[i,j]=(q,s)
    P[:,:n1,2]+=.012*np.sin(np.linspace(0,47,nu))[:,None]*np.sin(np.linspace(0,math.pi,n1))[None]+.008*np.sin(np.linspace(0,113,nu)[:,None]+np.linspace(0,5,n1)[None])*np.linspace(0,1,n1)[None]; grid(P,mt,UVv,.005)
    for a in arm:      # the bent strips
        xs=np.linspace(0,1,24); R=[]
        for t in xs: p=prof(t)-nrm(t)*.012; n_=nrm(t); R.append([(X+a+dx*.03,p[0]-n_[0]*dz,p[1]-n_[1]*dz) for dx,dz in ((-1,0),(1,0),(1,.035),(-1,.035))])
        g_=grid(R,aspen,closed=True,smooth=False,name='strip')
    e_=prof(1); bar((X-1.17,e_[0]+.02,e_[1]-.05),(X+1.17,e_[0]+.02,e_[1]-.05),.04,.09,aspen); bar((X-1.17,-.09,H0+.02),(X+1.17,-.09,H0+.02),.04,.12,aspen)
    for a in (-1.12,1.12): bar((X+a,-.09,e_[1]-.05),(X+a,e_[0]+.02,e_[1]-.05),.04,.08,aspen)
    b=lump('blob',[(X+arm[2]*flip-.02,e_[0]-.0,e_[1]-.1,.034,.8),(X+arm[2]*flip+.02,e_[0]+.02,e_[1]-.14,.022,1.4)],.01,3,.008); b.data.materials.append(glue)      # one glue blob that got away
