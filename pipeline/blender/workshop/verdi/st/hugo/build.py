import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *; import hand2
studio(800,800,16); FR=json.load(open(H_+'/front.json')); SP=json.load(open(H_+'/spec.json')); ALL=json.load(open(H_+'/polys.json')); ONLY=[a for a in sys.argv[sys.argv.index('--')+1].split(',') if a]; OUTN=sys.argv[-1]
NM=('BOULEVARD', 'VICTOR HUGO'); CFA=17
C=dict(cream=(.6,.52,.37),yellow=(.62,.45,.185),ochre=(.56,.33,.1),gold=(.6,.35,.075),peach=(.6,.36,.2),sand=(.52,.41,.26),straw=(.55,.46,.27),rose=(.6,.35,.245),rosegrey=(.45,.34,.27),terra=(.55,.27,.15),white=(.64,.6,.52),grey=(.36,.32,.28),brick=(.3,.075,.035))
C.update(white=(.7,.66,.57),rosegrey=(.6,.5,.42))
SH=dict(green=(.09,.2,.125),grey=(.3,.31,.29),brown=(.15,.075,.04),cream=(.5,.44,.33),straw=(.5,.38,.17),sky=(.3,.42,.45),none=(.3,.3,.3)); AW=dict(yellow=(.62,.36,.04),red=(.45,.07,.04),orange=(.23,.02,.012),navy=(.022,.05,.15),pink=(.5,.09,.13)); SC=dict(green=(.05,.16,.08),rose=(.42,.2,.14),navy=(.04,.07,.16),sky=(.1,.27,.42))
pl=plaster('plaster',(.5,.42,.32)); st_=plaster('stone',(.36,.31,.24)); grey=cardmat('greyboard',(.4,.37,.32),(.25,.23,.2)); cardw=painted('cardstrip',.55); gloss=painted('signpaint',.32,.35); wood=woodmat('rafter',(.42,.37,.3),(.55,.5,.42),.05,.85); tile=clay('tile'); grv=gravel('gravel'); stainm=staining('stain'); tin_=flat('roller',(.5,.47,.4),.45,use=False); zinc=flat('zinc',(.36,.36,.34),.45,.1,use=False,Metallic=.6); letter=flat('letter',(.74,.66,.47),.35,use=False); letterd=flat('letterd',(.1,.03,.025),.35,use=False); dark=flat('dark',(.05,.035,.025),1,use=False); iron=flat('iron',(.035,.04,.042),.5,.2,use=False); ac=glassmat(); cloth=fabric('cloth'); ink=inkmat('ink',(.72,.64,.48)); inkd=inkmat('inkd',(.1,.03,.025)); leaf=flat('leaf',(1,1,1),.9,.6)
Zv=A3(0,0,1); F6=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,9,8),(5,6,10,9),(6,7,11,10),(7,4,8,11),(8,9,10,11),(3,2,1,0)]
class Fr:      # a wall: u along it, v up, n out of it
    def __init__(s,a,b): s.a=A3(*a,0); d=A3(*b,0)-s.a; s.L=float(np.linalg.norm(d)); s.A=d/s.L; s.N=A3(s.A[1],-s.A[0],0)
    def p(s,u,v,n=0): return s.a+s.A*u+Zv*v+s.N*n
def bx(f,m,u0,u1,v0,v1,n0,n1,c,al=.96,j=.012,rake=0,c_=None):   # one cut piece of card or wood, its front arrises softened by hand
    k=min(.3*min(u1-u0,v1-v0),.025); d=min(k,(n1-n0)*.5); q=R.normal(size=(4,2))*j; P=[]
    for (i,(u,v,su,sv)) in enumerate(((u0,v0,1,1),(u1,v0,-1,1),(u1,v1,-1,-1),(u0,v1,1,-1))): P.append((u+q[i,0],v+q[i,1],su,sv))
    V_=[(u,v,n0+rake*(v-v0)) for u,v,_,_ in P]+[(u,v,n1-d+rake*(v-v0)) for u,v,_,_ in P]+[(u+su*k,v+sv*k,n1+rake*(v-v0)) for u,v,su,sv in P]; V_=np.array(V_); w=f.a+V_[:,:1]*f.A+V_[:,1:2]*Zv+V_[:,2:]*f.N
    g=V_[:,[0,1,2]] if u1-u0>v1-v0 else V_[:,[1,0,2]]; s=UR(.92,1.08); bag(m).add(w,F6,g+R.uniform(-30,30,3),(1,1,1,1),(c[0]*s,c[1]*s,c[2]*s,al),(c_ if c_ is not None else .5,.5,0))
def tb(a,b,r=.016):      # a length of wire
    a=np.asarray(a,float);b=np.asarray(b,float); d=U(b-a); n=U(np.cross(d,(.3,.5,.81))); s=np.cross(d,n); th=np.arange(5)*2*math.pi/5; o=r*(np.cos(th)[:,None]*n+np.sin(th)[:,None]*s); bag(iron).add(np.vstack([a+o,b+o]),[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],np.zeros((10,3)),(1,1,1,1),NOW,(.5,.5,0),True)
def rail(f,u0,u1,v,n,h=.95,ret=0,bow=0,sp=.13,curl=False):
    k=max(2,int((u1-u0)/sp)); N_=lambda t:n+bow*math.sin(math.pi*t)**.7 if bow else n; X=[(u0+(u1-u0)*i/k,N_(i/k)) for i in range(k+1)]
    for (ua,na),(ub,nb) in zip(X,X[1:]): tb(f.p(ua,v+h,na),f.p(ub,v+h,nb),.024); tb(f.p(ua,v+.09,na),f.p(ub,v+.09,nb),.014)
    for i,(u,m_) in enumerate(X):
        j=G(.008); 
        if curl: tb(f.p(u,v,m_),f.p(u+j,v+h*.3,m_+.07),.013); tb(f.p(u+j,v+h*.3,m_+.07),f.p(u,v+h,m_),.013)
        else: tb(f.p(u,v,m_),f.p(u+j,v+h,m_),.012)
        if curl and i%2==0 and i<k: tb(f.p(u,v+h*.62,m_),f.p(u+sp,v+h*.86,m_),.011); tb(f.p(u+sp,v+h*.62,m_),f.p(u,v+h*.86,m_),.011)
    if ret:
        for u in (u0,u1): tb(f.p(u,v+h,n),f.p(u,v+h,0),.022); [tb(f.p(u,v,n*q),f.p(u,v+h,n*q),.012) for q in np.linspace(.15,.9,max(2,int(n/.16)))]
def balus(f,u0,u1,v,n,tc,h=.9):      # turned balusters under a rail
    bx(f,st_,u0,u1,v,v+.1,n-.2,n,tc); bx(f,st_,u0-.03,u1+.03,v+h-.13,v+h,n-.23,n+.04,tc)
    for x in np.arange(u0+.14,u1-.05,.26): turned(st_,f.p(x,v+.1,n-.1),f.p(x,v+h-.13,n-.1),[(0,.05),(.1,.05),(.32,.088),(.62,.045),(.85,.06),(1,.05)],wash=(*tc,1),M=8)
    for x in(u0+.03,u1-.03): bx(f,st_,x-.09,x+.09,v,v+h,0,n+.02,tc)
def slab_(f,u0,u1,v,n,c,bow=0,t=.13):
    if not bow: bx(f,st_,u0,u1,v-t,v,0,n,c); bx(f,st_,u0+.05,u1-.05,v-t-.07,v-t,0,n-.07,c); return
    K=12; P=[(u0+(u1-u0)*i/K,n+bow*math.sin(math.pi*i/K)**.7) for i in range(K+1)]; V_=[f.p(u,z,m_) for z in (v-t,v) for u,m_ in P]+[f.p(u,z,0) for z in (v-t,v) for u,_ in P]; k=K+1; F=[]
    for i in range(K): F+=[(i,i+1,k+i+1,k+i),(k+i,k+i+1,3*k+i+1,3*k+i),(2*k+i,2*k+i+1,i+1,i)]
    bag(st_).add(V_,F,np.array(V_),(1,1,1,1),(*c,1),(.5,.5,0))
def glass(f,u0,u1,v0,v1,n,room=-.75,curt=True):
    bag(dark).add([f.p(u0-.1,v0-.1,room),f.p(u1+.1,v0-.1,room),f.p(u1+.1,v1+.1,room),f.p(u0-.1,v1+.1,room)],[(0,1,2,3)],np.zeros((4,3)),(1,1,1,1),NOW,(.5,.5,0)); bag(ac).add([f.p(u0,v0,n+G(.01)),f.p(u1,v0,n+G(.01)),f.p(u1,v1,n),f.p(u0,v1,n)],[(0,1,2,3)],np.zeros((4,3)),(1,1,1,1),NOW,(.5,.5,0))
    if curt:
        w=(u1-u0)*UR(.16,.36)
        for a,b in((u0,u0+w),(u1-w,u1)):
            k=9; V_=[f.p(a+(b-a)*i/k,z,n-.12+.03*(-1)**i) for z in(v0,v1) for i in range(k+1)]; bag(cloth).add(V_,[(i,i+1,k+2+i,k+1+i) for i in range(k)],np.array(V_),(1,1,1,1),(.55,.51,.42,.8),(.5,.5,0))
def slats(f,u0,u1,v0,v1,n,c,rake=0):
    bx(f,cardw,u0,u0+.055,v0,v1,n,n+.045,c); bx(f,cardw,u1-.055,u1,v0,v1,n,n+.045,c); m_=(v0+v1)/2
    for z in(v0,m_-.03,v1-.06): bx(f,cardw,u0,u1,z,z+.06,n,n+.043,c)
    z=v0+.09
    while z<v1-.1:
        if abs(z-m_)>.05: bx(f,cardw,u0+.05,u1-.05,z,z+.062,n+.004,n+.012,c,j=.004,rake=.32)
        z+=.088
def window(f,uc,v0,w,h,s,style,tc,out=True,arch=False,state=None,trim=True):
    sc=SH[s.get('sh','grey')]; u0,u1=uc-w/2,uc+w/2; v1=v0+h; glass(f,u0,u1,v0,v1,-.2); fc=(.62,.58,.48)
    for a,b,c_,d in((u0,u0+.07,v0,v1),(u1-.07,u1,v0,v1),(u0,u1,v0,v0+.09),(u0,u1,v1-.08,v1),(uc-.035,uc+.035,v0,v1)): bx(f,cardw,a,b,c_,d,-.21,-.15,fc,j=.006)
    if w>1.6: [bx(f,cardw,uc+q-.03,uc+q+.03,v0,v1,-.21,-.15,fc,j=.006) for q in(-w/4,w/4)]
    for t in((.36,.7) if h>1.8 else (.5,)): bx(f,cardw,u0,u1,v0+h*t-.022,v0+h*t+.022,-.2,-.155,fc,j=.006)
    if arch:       # the head of the opening filled to a curve
        K=12; r=w/2; hh=min(r,.5); P=[(uc-r*math.cos(math.pi*i/K),v1-hh+hh*math.sin(math.pi*i/K)) for i in range(K+1)]; V_=[f.p(u,z,.012) for u,z in P]+[f.p(u,v1+.02,.012) for u,_ in P]+[f.p(u,z,-.2) for u,z in P]; k=K+1; bag(pl).add(V_,[(i,i+1,k+i+1,k+i) for i in range(K)]+[(2*k+i,2*k+i+1,i+1,i) for i in range(K)],np.array(V_),(1,1,1,1),(*s['cc'],1),(.5,.5,0))
        for i in range(K): a,b=P[i],P[i+1]; q=lambda p,e:(uc+(p[0]-uc)*(1+e/r),v1-hh+(p[1]-v1+hh)*(1+e/hh)); V_=[f.p(*z,n) for n in(.0,.055) for z in(a,b,q(b,.13),q(a,.13))]; bag(st_).add(V_,[(4,5,6,7),(3,2,6,7)[::-1],(0,1,5,4),(1,2,6,5),(3,0,4,7)],np.array(V_),(1,1,1,1),(*[x*UR(.95,1.05) for x in tc],1),(.5,.5,0))
    if trim:
        e=.12
        for a in(u0-e,u1): bx(f,st_,a,a+e,v0-.02,v1-(min(w/2,.5) if arch else 0),0,.055,tc)
        if not arch: bx(f,st_,u0-e-.03,u1+e+.03,v1,v1+.17,0,.07,tc); 
        if style=='belle' and not arch: bx(f,st_,u0-e-.1,u1+e+.1,v1+.17,v1+.24,0,.17,tc); R.random()<.5 and bx(f,st_,uc-.09,uc+.09,v1-.02,v1+.2,.05,.13,tc)
        bx(f,st_,u0-e-.05,u1+e+.05,v0-.1,v0-.01,0,.13,tc)
    if s.get('sh')=='none': return
    q=R.random(); state=state or ('open' if out and q<.62 else 'shut' if q<.84 else 'half' if out else 'bare')
    if out and state in('open','half'):
        for sd in(-1,1):
            if state=='half' and sd>0: slats(f,uc,u1,v0+.03,v1-.03,-.07,sc); continue
            a=u0-.1-w/2 if sd<0 else u1+.1; slats(f,a,a+w/2,v0-.01+G(.012),v1+.01,.06+abs(G(.02)),sc)
    elif state in('shut','half'): slats(f,u0+.01,uc-.005,v0+.02,v1-.02,-.13,sc); slats(f,uc+.005,u1-.01,v0+.02,v1-.02,-.13,sc)
def blind(f,uc,v0,w,h,c):     # roller blind part way down
    d=h*random.choice((0,.25,.45,.7,1.)); z=v0+h-d
    while z<v0+h-.02: bx(f,cardw,uc-w/2,uc+w/2,z,z+.075,-.12,-.1,c,j=.004); z+=.082
def rubble(f,u0,u1,v0,v1,holes,c=(.43,.385,.3),bh=.3):     # rough stone, laid piece by piece
    z=v0
    while z<v1-.08:
        h=min(UR(.8,1.15)*bh,v1-z)
        for a,b in minus(u0,u1,z+h/2,h,holes):
            u=a
            while u<b-.05:
                w=min(UR(.9,2.1)*bh,b-u); w=b-u if b-u-w<.12 else w; g=UR(.82,1.16); bx(f,st_,u+.012,u+w-.012,z+.012,z+h-.012,0,UR(.022,.05),(c[0]*g,c[1]*g,c[2]*g*UR(.92,1.05)),j=.018); u+=w
        z+=h
def rust(f,u0,u1,v0,v1,holes,c,step=.44,seg=False,dp=.075):
    z=v0
    while z<v1-.1:
        h=min(step,v1-z)
        for a,b in minus(u0,u1,z+h/2,h,holes):
            u=a
            while u<b-.05: w=UR(1.6,3.) if not seg else UR(.8,1.2); w=b-u if b-u-w<.5 else w; bx(f,st_,u+.01,u+w-.01,z+.02*(dp>.05)+.008,z+h-.02*(dp>.05)-.008,0,dp,c); u+=w
        z+=h
def awn(f,u0,u1,v,d,c,drop=.55,stripe=False,val=None,txt=None,ext=1.,sw=.3):   # canvas on a roller: striped, sun-faded, stained where the rain runs off
    cr=(.62,.56,.43); c=A3(*c); W=u1-u0; turned(tin_,f.p(u0-.03,v+.03,.1),f.p(u1+.03,v+.03,.1),[(0,.085),(.01,.1),(.99,.1),(1,.085)],M=14,wob=0)
    d0,dr=d,drop; d=max(.16,d*ext); drop=max(.1,drop*ext); m=bag(cloth); J=12; nb=max(1,round(W/2.2)); ph=UR(0,6); ns=max(2,round(W/sw)); ns+=1-ns%2; sub=max(2,int(W/ns/.05)); sl=math.hypot(d,drop); st_u=[(UR(u0,u1),UR(.05,.16),UR(.1,.32)) for _ in range(int(W*2.2))]; hv=.34 if txt else .24
    def sag(t,q): return math.sin(math.pi*q)*(.03+.06*abs(math.sin(math.pi*nb*t)))*ext
    def shade(u,q,b): k=1-sum(a*math.exp(-((u-x)/w)**2) for x,w,a in st_u)*(q**1.5)*.8-.16*math.exp(-q/.07); g=.3*q*(1-.4*math.sin(u*2.1+ph)**2); return tuple((b*(1-g)+A3(.62,.56,.46)*g)*k)+(1,)
    for s in range(ns):
        b=A3(*cr) if stripe and s%2 else c; V_=[];gp=[];wa=[]
        for i in range(sub+1):
            t=(s+i/sub)/ns; u=u0+W*t
            for j in range(J+1): q=j/J; V_.append(f.p(u,v-drop*q-sag(t,q)-q*.02*math.sin(u*7.3+ph),.06+(d-.06)*q)); gp.append((u,sl*q,0)); wa.append(shade(u,q,b))
        m.add(V_,[(i*(J+1)+j,(i+1)*(J+1)+j,(i+1)*(J+1)+j+1,i*(J+1)+j+1) for i in range(sub) for j in range(J)],np.array(gp),(1,1,1,1),np.array(wa),(.5,.5,0),True)
        if s: tube(cloth,[np.array(p)+Zv*.003 for p in V_[:J+1]],.005,4,wash=(*(b*.75),1))
        V_=[];gp=[];wa=[]; vb=A3(*val) if val else (c if txt else b)       # the hanging edge, one scallop to a stripe
        for i in range(9):
            u=u0+W*(s+i/8)/ns; z=v-drop-hv-.075*math.sin(math.pi*i/8)
            for j in range(5): q=j/4; V_.append(f.p(u,(v-drop+.01)*(1-q)+z*q,d+.012+.02*q*math.sin(u*4.3+ph)+.012*q)); gp.append((u,.3*q,0)); wa.append(tuple(vb*(.93-.14*q*(1+math.sin(u*9))/2))+(1,))
        m.add(V_,[(i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1) for i in range(8) for j in range(4)],np.array(gp),(1,1,1,1),np.array(wa),(.5,.5,0),True); tube(cloth,[V_[i*5+4] for i in range(9)],.011,5,wash=(*(cr if (not stripe or txt or not s%2) else c),1))
    tb(f.p(u0,v-drop,d),f.p(u1,v-drop,d),.028)
    for u in(u0+.12,u1-.12):      # folding arms
        s_=1 if u<(u0+u1)/2 else -1; e=f.p(u+s_*.34*(1.3-ext),v-drop*.5-.2,.05+(d-.05)*.45); tb(f.p(u,v-.18,.04),e,.02); tb(e,f.p(u,v-drop-.03,d-.03),.02); blob(iron,e,.03)
    txt and sign(f,txt,(u0+u1)/2,v-drop-hv*.62,min(.2,W/len(txt)*1.25),d+.04,letter,'Supplemental/Didot.ttc')
FN=dict(BOULANGERIE='Supplemental/Didot.ttc',BRASSERIE='Supplemental/Didot.ttc',ANTIQUITÉS='Supplemental/Didot.ttc')
def sign(f,t,uc,v,s,n,m=None,font=None):       # letters cut from sheet, painted, pinned to the board
    text(t,0,0,0,s,m or letter,font='/System/Library/Fonts/'+(font or FN.get(t,'Supplemental/Futura.ttc')),jit=.12)
    for o in [o for o in bpy.data.objects if o.name.startswith('L')]:
        if o.get('d'): continue
        o['d']=1; o.matrix_world=mathutils.Matrix(((f.A[0],-f.N[0],0,f.p(uc,v,n)[0]),(f.A[1],-f.N[1],0,f.p(uc,v,n)[1]),(0,0,1,v+f.a[2]),(0,0,0,1))); q=o.modifiers.new('t','SOLIDIFY'); q.thickness=.022; q.offset=0
def plaque(f,uc,v):
    uc=max(uc,1.15); bx(f,gloss,uc-1.,uc+1.,v-.12,v+.6,.03,.07,(.66,.64,.58),j=.002); [bx(f,gloss,a,b,c,d,.07,.077,(.05,.09,.2),j=.001) for a,b,c,d in((uc-.96,uc+.96,v-.08,v-.05),(uc-.96,uc+.96,v+.53,v+.56),(uc-.96,uc-.93,v-.08,v+.56),(uc+.93,uc+.96,v-.08,v+.56))]; sign(f,NM[0],uc,v+.3,.15,.09,navyl,'Supplemental/Futura.ttc'); sign(f,NM[1],uc,v+.02,.225 if len(NM[1])<9 else .19,.09,navyl,'Supplemental/Futura.ttc')
    bx(f,gloss,uc-.62,uc+.62,v,v+.44,.03,.06,(.62,.6,.54),j=.002); [bx(f,gloss,a,b,c,d,.06,.066,(.05,.09,.2),j=.001) for a,b,c,d in((uc-.6,uc+.6,v+.02,v+.04),(uc-.6,uc+.6,v+.4,v+.42),(uc-.6,uc-.58,v+.02,v+.42),(uc+.58,uc+.6,v+.02,v+.42))]; sign(f,NM[0],uc,v+.27,.1,.08,navyl,'Supplemental/Futura.ttc'); sign(f,NM[1],uc,v+.1,.15,.08,navyl,'Supplemental/Futura.ttc')
navyl=flat('navyl',(.03,.055,.14),.35,use=False)
def drip(f,u0,u1,v,l,a=.5,up=False): bag(stainm).add([f.p(u0,v,.034),f.p(u1,v,.034),f.p(u1,v-l,.034),f.p(u0,v-l,.034)],[(0,1,2,3)],np.array([(u0,0,0),(u1,0,0),(u1,l,0),(u0,l,0)])+UR(0,30)*A3(1,1,0),(1,1,1,1),np.array([(1,1,1,a),(1,1,1,a),(1,1,1,0),(1,1,1,0)][::-1 if up else 1]),(.5,.5,0))
def ground(f,s,G_,tc,main,hol):
    """street level: returns the openings, then dresses them"""
    g=s['g']; L=f.L; O=[]
    if L<1.6: return [],lambda:(rust(f,0,L,.35,G_-.35,[],tc) if g in('rust','stone') else None)
    if g=='shop' and main:
        n=max(1,round(L/4.6)); W=(L-.5)/n; di=int(R.integers(n)) if n>1 and L>9 else -1; O=[(.25+W*i+.28,.25+W*(i+1)-.28,.55,G_-1.0) if i!=di else (.25+W*i+W/2-.65,.25+W*i+W/2+.65,.08,3.0) for i in range(n)]
        cs=[SC[s['shop']]]*n if 'shop' in s else [random.choice([(.05,.1,.07),(.18,.045,.03),(.05,.08,.13),(.12,.07,.04),(.4,.36,.28),(.09,.09,.09)]) for _ in range(n)]
        def go():
            for i,(a,b,c,d) in enumerate(O):
                if i==di: door(f,(a+b)/2,c,b-a,d-c,tc); continue
                q=cs[i]; glass(f,a,b,c,d,-.1,-1.5,False); bx(f,gloss,a-.25,b+.25,.05,c,-.05,.06,q); bx(f,gloss,a-.27,b+.27,d+.02,d+.66,0,.14,q); [bx(f,gloss,x-.07,x+.07,c-.45,d,-.05,.09,q) for x in(a-.12,b+.12)]; m_=a+(b-a)*random.choice((.33,.62)); [bx(f,gloss,x-.035,x+.035,c,d,-.12,-.05,q) for x in(m_,)]; bx(f,gloss,a,b,d-.55,d-.49,-.12,-.05,q)
                for x in np.arange(a+.2,b-.25,.42):        # something in the window
                    if s.get('sign')=='BOULANGERIE':
                        bx(f,cardw,x-.02,x+.36,c+.03,c+.2,-.62,-.32,(.3,.17,.07)); [turned(tile,f.p(x+.05+k*.075,c+.1,-.5+k*.03),f.p(x+.03+k*.085+G(.03),c+UR(.62,.8),-.62),[(0,.02),(.1,.042),(.5,.05),(.9,.042),(1,.015)],wash=(.42*UR(.8,1.2),.2,.06,1),M=8) for k in range(4)] if int(x*10)%3 else [blob(tile,f.p(x+.17,c+.27+k*.13,-.46),.14-.02*k,wash=(.4*UR(.8,1.2),.2,.07,1)) for k in range(2)]
                    elif R.random()<.8: h=UR(.2,.75); bx(f,cardw,x,x+UR(.18,.34),c+.02,c+h,-.6,-.35,random.choice([(.45,.3,.12),(.3,.07,.05),(.12,.2,.2),(.5,.46,.36),(.15,.2,.1)]))
                bx(f,cardw,a,b,c-.02,c+.03,-1.2,-.1,(.4,.36,.28)); r_=R.random()
                if s.get('awn') or r_<.42: awn(f,a-.2,b+.2,d+.05,1.3,{'FLEURS':(.05,.2,.09),'TABAC':(.4,.03,.02)}.get(s.get('sign'),AW[s['awn']]) if s.get('awn') else random.choice(list(AW.values())),.62,val=(.025,.022,.022) if s.get('sign')=='BOULANGERIE' else None,txt=({'BOULANGERIE':'PAIN  &  PÂTISSERIE','LIBRAIRIE':'LIVRES  ·  PAPIER','FLEURS':'FLEURS','POISSONNERIE':'POISSONS FRAIS','TABAC':'TABAC'}.get(s.get('sign')) if i%2==0 else None),stripe=s.get('sign')!='TABAC',ext=(1.,.86,.22,1.,.6)[i%5])
                if s.get('sign') and i==(0 if di!=0 else 1): sign(f,s['sign'],(a+b)/2,d+.21,min(.36,(b-a)/len(s['sign'])*1.05),.158)
        return O,go
    if g=='gar' and main:
        O=[(.5,L*.3,.05,2.7),(L*.38,L*.72,.5,2.7),(L*.78,L-.4,.05,2.7)]
        def go():
            for k_,(a,b,c,d) in enumerate(O):
                bx(f,cardw,a,b,c,d,-.2,-.16,(.45,.42,.36)) if k_!=1 else glass(f,a,b,c,d,-.15)
                if k_==1: [bx(f,cardw,x,x+.05,c,d,-.05,.0,(.5,.48,.42)) for x in np.arange(a,b,.18)]
        return O,go
    n=max(1,round(L/2.9)); W=L/n; di=(n//2 if L>6 else n-1) if main and L>4.2 or s.get('cd') else -1; O=[(W*(i+.5)-(.6 if i!=di else .7),W*(i+.5)+(.6 if i!=di else .7),1.15 if i!=di else .08,G_-.95 if i!=di else 3.05) for i in range(n)]
    def go():
        h=[(a-.12,b+.12,c-.1,d+.15) for a,b,c,d in O]
        if g=='rust': rust(f,0,L,.55,G_-.3,h,tc)
        elif g=='stone': rubble(f,0,L,.4,G_-.4,h,(.42,.37,.3),.42)
        elif g=='grey': rust(f,0,L,.3,G_-.3,h,(.2,.195,.19),1.1,True)
        bx(f,st_,-.03,L+.03,.0,.42,0,.13,(.36,.33,.28))
        for i,(a,b,c,d) in enumerate(O):
            if i==di: door(f,(a+b)/2,c,b-a,d-c,tc)
            else: window(f,(a+b)/2,c,b-a,d-c,s,'plain',tc,out=False); R.random()<.6 and [tb(f.p(x,c+.02,.03),f.p(x,d-.1,.03),.013) for x in np.arange(a+.08,b,.15)]
    return O,go
def door(f,uc,v0,w,h,tc):
    q=random.choice([(.06,.13,.09),(.13,.06,.035),(.05,.08,.13),(.18,.05,.04)]); bx(f,cardw,uc-w/2,uc+w/2,v0,v0+h*.8,-.22,-.16,q); [bx(f,cardw,uc+s_*w/4-w*.17,uc+s_*w/4+w*.17,v0+a,v0+b,-.16,-.12,[x*1.25 for x in q]) for s_ in(-1,1) for a,b in((.2,h*.33),(h*.38,h*.74))]; glass(f,uc-w/2,uc+w/2,v0+h*.8,v0+h,-.18,curt=False)
    for a in(uc-w/2-.2,uc+w/2): bx(f,st_,a,a+.2,0,v0+h,0,.12,tc)
    bx(f,st_,uc-w/2-.28,uc+w/2+.28,v0+h,v0+h+.26,0,.18,tc); bx(f,st_,uc-w/2-.2,uc+w/2+.2,0,.09,0,.35,(.38,.35,.3))
def facade(f,s,H,main,corner=(0,0)):
    L=f.L; c=s['cc']; tc=tuple(min(.7,x*.72+.17) for x in c); ty=s['t']; low=ty in('low','villa') or H<8; G_=(3.3 if low else 4.15) if s['g']!='hedge' else 3.4; nf=max(1,round((H-G_-.5)/(3.05 if ty in('mod','art') else 3.2))); Fh=(H-G_-.45)/nf; O,go=ground(f,s,G_,tc,main,None); pitch=s.get('pitch') or dict(belle=2.75,stone=2.85,pop=2.7,low=2.5,villa=2.6,art=3.5,mod=3.6,brick=4.2,pil=2.9,grid=1.5)[ty]
    n=max(1,round((L-.3)/pitch)) if L>1.7 else 0; W=L/n if n else L; win=[]; pr=[]
    if ty=='mod' and main and L>5:
        u0,u1=.5 if L>9 else .15,L-(.5 if L>9 else .15); win=[(u0,u1,G_+i*Fh+.02,G_+(i+1)*Fh-.32) for i in range(nf)]
        for a,b,z0,z1 in win:
            cb=s.get('par'); bow=.55 if cb else 0; slab_(f,a-.12,b+.12,z0+.02,.75 if not cb else .5,(.6,.57,.5),bow); k=max(2,round((b-a)/3.5)); w=(b-a)/k
            bag(pl).add([f.p(a-.1,z0,-1.0),f.p(b+.1,z0,-1.0),f.p(b+.1,z1+.3,-1.0),f.p(a-.1,z1+.3,-1.0)],[(0,1,2,3)],np.zeros((4,3)),(1,1,1,1),(*[x*.8 for x in c],1),(.5,.5,0)); bag(pl).add([f.p(a-.1,z0+.03,-1.),f.p(b+.1,z0+.03,-1.),f.p(b+.1,z0+.03,.1),f.p(a-.1,z0+.03,.1)],[(0,1,2,3)],np.zeros((4,3)),(1,1,1,1),(.4,.36,.3,1),(.5,.5,0))
            pc=random.choice([None,None,(.56,.53,.46)]) if s.get('aw')!='orange' else random.choice([(.42,.17,.07),None,(.5,.47,.4)])
            if cb: rail(f,a-.1,b+.1,z0+.02,.48,.92,1,bow)
            else:
                rail(f,a-.1,b+.1,z0+.02,.72,.95,1,sp=.16)
                if pc: [bx(f,cardw,a-.08+x,a+.04+x,z0+.12,z0+.9,.68,.7,pc,j=.008) for x in np.arange(0,b-a-.05,.145)]
            for i in range(k):
                uc=a+w*(i+.5); glass(f,uc-w*.36,uc+w*.36,z0+.05,z1-.15,-.93,-1.6); [bx(f,cardw,x-.04,x+.04,z0+.05,z1-.12,-.94,-.88,(.58,.55,.47)) for x in(uc-w*.36,uc,uc+w*.36)]
                if i and (s.get('fin') or R.random()<.4): bx(f,pl,a+w*i-.07,a+w*i+.07,z0,z1+.02,-1.,.6 if s.get('fin') else .1,c)
                if s.get('aw','none')!='none' and R.random()<.45: awn(f,a+w*i+.1,a+w*(i+1)-.1,z1-.02,random.choice((.55,.85,1.05)),random.choice((AW[s['aw']],AW['yellow'],AW['orange'])),.42,R.random()<.6,ext=random.choice((1.,1.,.6)),sw=.2)
                if R.random()<.2: plant(f.p(uc+UR(-1,1),z0+.05,.45),UR(.18,.3))
            if s.get('green'): 
                for x in(a+(b-a)*.28,a+(b-a)*.72): bx(f,cardw,x-.07,x+.07,z0-.3,z1+.05,-.98,.78,(.16,.34,.15),j=.004)
    elif ty=='mod': win=[(W*(i+.5)-.6,W*(i+.5)+.6,G_+k*Fh+.85,G_+k*Fh+2.35) for i in range(n) for k in range(nf)]
    elif ty=='grid': win=[(W*(i+.5)-W*.38,W*(i+.5)+W*.38,G_+k*Fh+.5,G_+k*Fh+Fh-.35) for i in range(n) for k in range(nf)]
    elif ty=='pil': win=[(W*(i+.5)-.42,W*(i+.5)+.42,G_+k*Fh+.6,G_+k*Fh+2.2) for i in range(n) for k in range(nf)]
    elif ty=='brick': win=[(W*(i+.5)-1.25,W*(i+.5)+1.25,G_+k*Fh+.35,G_+k*Fh+Fh-.7) for i in range(n) for k in range(nf)]
    else:
        for k in range(nf):
            for i in range(n):
                wide=ty=='art' and i%2==(0 if n%2 else 1) and L>5; w=min(1.12 if not wide else 2.05,W-.55); h=(2.2 if k==0 else 2.05) if not wide else 1.55; h=min(h,Fh-.62); v0=G_+k*Fh+(.22 if not wide else .75); win.append((W*(i+.5)-w/2,W*(i+.5)+w/2,v0,v0+h)); pr.append((k,i,wide))
    holes=[(a,b,z0,z1) for a,b,z0,z1 in O+win]
    layer(pl,(*f.p(0,0,0)[:2],0),f.A,Zv,f.N,round(L,3),round(H,3),lambda a,b:.012*sn(a*.7+b*.4,L)+.01*sn(b*.8,H),.24,[tuple(round(x,3) for x in q) for q in holes],(*c,1),.9,.9,UR(0,30),edgewob=.008); go()
    if s.get('lines') and win and ty!='stone': rust(f,.0,L,G_+.12,H-.6,[(a-.14,b+.14,z0-.14,z1+.27) for a,b,z0,z1 in win],[x*1.02 for x in c],.46,dp=.042)
    if ty!='stone': [drip(f,a-.14,b+.14,z0-.1,UR(.7,1.6),UR(.25,.6)) for a,b,z0,z1 in win if R.random()<.7 and b-a<2.6]
    drip(f,.05,L-.05,H-.5,UR(1.2,2.2),.4); s['g']!='shop' and drip(f,.05,L-.05,1.25,1.2,.45,True)
    if main and L>6.5:
        u=L-.2; tube(zinc,dense([f.p(u,H-.35,.42),f.p(u,H-.7,.17),f.p(u,1.2,.17)],.4),.052,8); tube(iron,dense([f.p(u,1.25,.17),f.p(u,.12,.17)],.4),.062,8); [bx(f,cardw,u-.08,u+.08,z,z+.05,.0,.23,(.3,.3,.28)) for z in np.arange(1.2,H-1,2.9)]
        z=G_-.42; s['g']!='shop' and tube(iron,[f.p(x,z+.03*math.sin(x*2.1),.17) for x in np.arange(.1,L-.3,.5)],.012,4)
        if R.random()<.8: x=UR(.8,L-1.2); bx(f,gloss,x,x+.42,.62,1.2,.02,.13,(.5,.47,.4))
    if not win and L>4 and ty!='stone':
        for k in range(nf+1): z=G_+k*Fh; z<H-.6 and bx(f,pl,0,L,z,z+.07,0,.035,[x*.86 for x in c])
        for k in range(nf):
            for x in np.arange(UR(1.5,3.),L-.8,UR(2.8,4.2)): bx(f,cardw,x,x+.03,G_+k*Fh+.07,G_+(k+1)*Fh,.0,.028,[y*.5 for y in c],j=.004)
            if R.random()<.45: x=UR(.6,L-.9); z=G_+k*Fh+UR(1.4,2.1); bx(f,cardw,x,x+.3,z,z+.3,0,.05,(.3,.29,.27)); drip(f,x-.05,x+.35,z,UR(1.,2.),.7)
    if s.get('cd') is False or s.get('pq'): plaque(f,L/2,G_-.95)
    elif main and L>6: plaque(f,.95,G_-.9)
    if ty in('belle','stone','pop','low','villa','art'):
        bow_=[i for i in range(n) if s.get('bow') and n>=3 and i in((0,n-1) if n<6 else (1,n-2))]
        if ty=='stone' or (ty=='art' and s.get('st')):
            top=G_+(nf-.35)*Fh if ty=='stone' else G_+Fh; hh=[(a-.16,b+.16,z0-.16,z1+.26) for a,b,z0,z1 in win]
            for i in range(n+1):
                a,b=W*i-W*.5+.95 if i else .42,W*i+W*.5-.95 if i<n else L-.42
                if b-a>.3: rubble(f,max(.3,a-.2),min(L-.3,b+.2),G_+.25,top,hh,bh=.23)
        for (k,i,wide),(a,b,z0,z1) in zip(pr,win):
            uc=(a+b)/2; w=b-a; ar=s.get('arch') and (k==0 or s['arch']==2) and not wide
            if wide:
                if k>0 or nf<3:      # a square bay standing out from the wall
                    q=w/2+.28; bx(f,pl,uc-q,uc+q,z0-.72,z0-.02,0,.5,c); bx(f,pl,uc-q,uc+q,z1+.02,z1+.02+Fh-(z1-z0)-.76,0,.5,c); [bx(f,pl,x,x+.27,z0-.04,z1+.04,0,.5,c) for x in(uc-q,uc+q-.27)]; g=Fr((0,0),(1,0)); g.a,g.A,g.N,g.L=f.a+f.N*.5,f.A,f.N,f.L; window(g,uc,z0,w,z1-z0,dict(s,sh='none'),'plain',tc,trim=False); blind(g,uc,z0,w,z1-z0,SH[s.get('sh','cream')])
                else: window(f,uc,z0,w,z1-z0,dict(s,sh='none'),'plain',tc); blind(f,uc,z0,w,z1-z0,SH[s.get('sh','cream')])
                continue
            window(f,uc,z0,w,z1-z0,s,'belle' if ty in('belle','stone') else 'plain',tc,out=ty in('belle','pop','low','villa') and W>2.35,arch=ar)
            if ty=='pop' or (low and k==0 and s['g']=='shop'): continue
            if s.get('bal') and k==0:
                if i==0: slab_(f,.25,L-.25,z0-.05,.75,tc); balus(f,.28,L-.28,z0-.05,.72,tc)
                continue
            if ty=='art':
                if W>2.6 and k>0: slab_(f,W*i+.3,W*(i+1)-.3,z0-.04,.85,tc); rail(f,W*i+.35,W*(i+1)-.35,z0-.04,.8,.92,1); R.random()<.25 and plant(f.p(uc+.8,z0,.5),.24)
                else: rail(f,a-.02,b+.02,z0-.02,.12,.8)
            elif i in bow_ and 0<k<nf-0: slab_(f,uc-w/2-.42,uc+w/2+.42,z0-.06,.3,tc,.5); rail(f,uc-w/2-.38,uc+w/2+.38,z0-.06,.28,.92,1,.48,curl=True); k==1 and [bx(f,st_,uc+x-.1,uc+x+.1,z0-.75,z0-.2,0,.42,tc) for x in(-.55,.55)]; R.random()<.25 and plant(f.p(uc+.3,z0-.03,.5),.2)
            elif k==1 and n>=4 and ty!='low' and i==n//2 and not s.get('bow'): slab_(f,W*(i-1)+.4,W*(i+2)-.4 if i+2<=n else L-.4,z0-.08,.8,tc); rail(f,W*(i-1)+.45,(W*(i+2) if i+2<=n else L)-.45,z0-.08,.75,.95,1,curl=True)
            else: bx(f,st_,a-.16,b+.16,z0-.13,z0-.03,0,.26,tc); rail(f,a-.12,b+.12,z0-.03,.22,.85,1,curl=ty!='low')
        bx(f,st_,-.05,L+.05,G_-.28,G_-.02,0,.14,tc); bx(f,st_,-.08,L+.08,G_-.02,G_+.07,0,.24,tc)
        if nf>=4 and ty!='art': z=G_+(nf-1)*Fh-.1; bx(f,st_,-.05,L+.05,z-.1,z,0,.16,tc)
        if ty=='belle' and n: [bx(f,st_,x-.17,x+.17,G_+.1+j_*.46,G_+.1+j_*.46+.4,0,.07,tc) for x in(.2,L-.2) for j_ in range(int((H-G_-.6)/.46))]
    elif ty=='mod' and not(main and L>5):
        for a,b,z0,z1 in win: window(f,(a+b)/2,z0,b-a,z1-z0,dict(s,sh='none'),'plain',tc); R.random()<.6 and blind(f,(a+b)/2,z0,b-a,z1-z0,(.5,.47,.4))
    elif ty=='grid':
        for a,b,z0,z1 in win: window(f,(a+b)/2,z0,b-a,z1-z0,dict(s,sh='none'),'plain',tc,trim=False); R.random()<.5 and blind(f,(a+b)/2,z0,b-a,z1-z0,(.5,.48,.42))
        [bx(f,st_,W*i-.09,W*i+.09,G_,H-.2,0,.3,(.5,.47,.41)) for i in range(n+1)]
    elif ty=='pil':
        for a,b,z0,z1 in win: window(f,(a+b)/2,z0,b-a,z1-z0,dict(s,sh='none'),'plain',tc,trim=False)
        [bx(f,pl,W*i-.55,W*i+.55,.4,H+.35,0,.38,c) for i in range(n+1)]
    elif ty=='brick':
        z=G_
        while z<H:         # bricks, laid in strips
            for a,b in minus(0,L,z+.08,.16,win): 
                u=a
                while u<b-.03: w=min(b-u,UR(.6,1.1)); bx(f,st_,u+.008,u+w-.008,z+.012,z+.158,0,UR(.03,.07),[x*UR(.75,1.3) for x in c],j=.006); u+=w
            z+=.17
        for a,b,z0,z1 in win: window(f,(a+b)/2,z0,b-a,z1-z0,dict(s,sh='none'),'plain',(.3,.08,.04),trim=False); rail(f,a,b,z0,.08,.9)
    # the top
    tp=s['top']; E=.12
    if tp in('corn','mans','eave','tile') : 
        for a,b,d in((-.55,-.4,.16),(-.4,-.24,.26),(-.1,.06,.42),(.06,.16,.5)): bx(f,st_,-d*.6,L+d*.6,H+a,H+b,-.05,d,tc)
        [bx(f,st_,x-.075,x+.075,H-.25,H-.08,0,.36,tc) for x in np.arange(.2,L-.05,.34)]
    if tp in('eave','tile'): 
        d=1.15 if tp=='eave' else .6
        if tp=='eave': [stick(wood,f.p(x,H-.35,.1),f.p(x,H+.18,d-.12),.1,.12,f.A,wash=(.11,.075,.05,.95)) for x in np.arange(.3,L,.75)]
    if tp in('flat','corn'):
        bx(f,st_,-.05,L+.05,H-.02,H+.12,-.1,.2,tc)
        if tp=='corn' and ty!='low': 
            bx(f,st_,0,L,H+.8,H+.93,-.22,.06,tc); [turned(st_,f.p(x,H+.12,-.08),f.p(x,H+.8,-.08),[(0,.05),(.3,.085),(.7,.045),(1,.06)],wash=(*tc,1),M=7) for x in np.arange(.2,L,.24)]
        elif s.get('terr'): rail(f,0,L,H+.46,.0,.75,sp=.22)
    if s.get('ped') and main: 
        K=14; r=L*.17; V_=[f.p(L/2,H+.1,.1)]+[f.p(L/2-r*math.cos(math.pi*i/K),H+.1+1.5*math.sin(math.pi*i/K),.1) for i in range(K+1)]; bag(st_).add(V_,[(0,i+2,i+1) for i in range(K)],np.array(V_),(1,1,1,1),(*tc,1),(.5,.5,0))
    if tp=='mans' and n:
        for i in range(n):
            uc=W*(i+.5); [bx(f,st_,uc+x-.1,uc+x+.1,H+.2,H+1.75,-1.,.02,tc) for x in(-.6,.6)]; bx(f,st_,uc-.78,uc+.78,H+1.75,H+1.95,-1.2,.12,tc); glass(f,uc-.5,uc+.5,H+.3,H+1.75,-.15); bx(f,cardw,uc-.03,uc+.03,H+.3,H+1.75,-.17,-.1,(.6,.56,.46))
PL=[]; leafm=painted('leafp',.6)
RC=json.load(open(H_+'/roofc.json'))
def plant(p,r): PL.append((p,r))
from mathutils import geometry as mg
def inpoly(P,x,y):
    c=np.zeros(np.shape(x),bool); n=len(P)
    for i in range(n): (x0,y0),(x1,y1)=P[i],P[(i+1)%n]; m=((y0>y)!=(y1>y)); c^=m&(x<(x1-x0)*(y-y0)/((y1-y0) or 1e-9)+x0)
    return c
def edged(P,x,y):
    D=np.full(np.shape(x),1e9); gx=np.zeros(np.shape(x)); gy=np.zeros(np.shape(x))
    for i in range(len(P)):
        a=A3(*P[i]);b=A3(*P[(i+1)%len(P)]); e=b-a; t=np.clip(((x-a[0])*e[0]+(y-a[1])*e[1])/(e@e),0,1); dx,dy=x-a[0]-t*e[0],y-a[1]-t*e[1]; d=np.hypot(dx,dy); m=d<D; D=np.where(m,d,D); gx=np.where(m,-e[1]/np.linalg.norm(e),gx); gy=np.where(m,e[0]/np.linalg.norm(e),gy)
    return D,gx,gy       # distance to the eaves, uphill direction
def roof(P,H,s,ov,EV):
    tp=s['top']; P=[tuple(p) for p in P]; me=mg.tessellate_polygon([[V((*p,0)) for p in P]]); pit=.42
    if tp in('flat','corn'):
        g=(np.array(s['rc'])/255.)**2.2*.62; v=[(*p,H-.02) for p in P]; bag(grv).add(v,[tuple(t) for t in me],np.array(v),(1,1,1,1),(*g,1),(.5,.5,0)); lo,hi=np.min(P,0),np.max(P,0); dd=lambda q:edged(P,np.array([q[0]]),np.array([q[1]]))[0][0]; ar=0; TK=[]
        for i in range(len(P)):
            f=Fr(P[i],P[(i+1)%len(P)]); ar+=P[i][0]*P[(i+1)%len(P)][1]-P[(i+1)%len(P)][0]*P[i][1]
            if f.L>.6: bx(f,st_,-.0,f.L,H-.05,H+.46,-.24,-.02,s['cc']); bx(f,cardw,-.03,f.L+.03,H+.46,H+.51,-.3,.03,(.4,.4,.38)); bx(f,cardw,.2,f.L-.2,H-.02,H+.2,-.27,-.23,(.12,.115,.11))
        ex=max(range(len(P)),key=lambda i:np.linalg.norm(A3(*P[i])-A3(*P[(i+1)%len(P)]))); F_=Fr(P[ex],P[(ex+1)%len(P)]); rot=lambda q:(q-F_.a)
        def spot(r,tries=60):
            for _ in range(tries):
                q=A3(UR(lo[0],hi[0]),UR(lo[1],hi[1]))
                if inpoly(P,q[0],q[1]) and dd(q)>r+.35 and all(np.hypot(*(q-t))>r+k for t,k in TK): TK.append((q,r)); return q
        def box(q,w,d,h,c,m=cardw,z=0): f=Fr((0,0),(1,0)); f.A,f.N=F_.A,F_.N; f.a=A3(*q,H+z)-F_.A*w/2-F_.N*d/2; f.L=w; bx(f,m,0,w,0,h,0,d,c); return f
        ar=abs(ar)/2; rr_=float(np.hypot(*(hi-lo))); c0=(lo+hi)/2
        for y in np.arange(-rr_/2,rr_/2,3.4):      # lapped joints in the felt
            run=[]
            for x in np.arange(-rr_/2,rr_/2+.8,.8):
                p=A3(c0[0],c0[1])[:2]+F_.A[:2]*x+F_.N[:2]*y if True else None; ok=inpoly(P,p[0],p[1]) and dd(p)>.35
                if ok: run.append((*p,H+.0))
                if (not ok or x>rr_/2) and run: len(run)>2 and tube(cardw,run,.028,4,wash=(*[k*.62 for k in g],1)); run=[]
            if run and len(run)>2: tube(cardw,run,.028,4,wash=(*[k*.62 for k in g],1))
        for _ in range(int(min(6,1+ar/200))):
            q=spot(.3,30); q is not None and turned(iron,A3(*q,H-.01),A3(*q,H+.05),[(0,.2),(1,.17)],M=12)
        if ar>700:       # big sheds: rows of north lights
            for _ in range(int(min(26,ar/90))):
                q=spot(1.5,40)
                if q is None: continue
                f=box(q,3.6,1.5,.5,(.42,.42,.4),st_); bx(f,gloss,.12,3.48,.5,.58,.12,1.38,(.1,.15,.17)); [bx(f,cardw,x,x+.05,.58,.61,.12,1.38,(.45,.45,.43)) for x in np.arange(.6,3.4,.6)]
        q=spot(1.9) if ar>90 else None
        if q is not None:       # the lift house
            f=box(q,3.2,2.6,2.3,s['cc'],pl); bx(f,st_,-.12,3.32,2.3,2.42,-.12,2.72,(.42,.4,.36)); bx(f,cardw,.5,1.35,.05,1.95,2.6,2.65,(.2,.24,.24)); bx(f,cardw,2.,2.7,1.2,1.7,2.6,2.63,(.1,.1,.1)); [tube(iron,[f.p(3.,2.3,1.),f.p(3.,4.6,1.)],.022,5)]; [tb(f.p(3-w,3.2+k*.25,1.),f.p(3+w,3.2+k*.25,1.),.012) for k,w in enumerate((.55,.5,.45,.4,.3))]
        for _ in range(int(min(14,2+ar/38))):
            k=R.random()
            if k<.42:      # small white vent housings
                q=spot(.55)
                if q is None: continue
                f=box(q,.75,.6,.55,(.6,.59,.55),st_); bx(f,cardw,-.07,.82,.55,.62,-.07,.67,(.55,.54,.5)); [bx(f,cardw,.1,.65,z,z+.05,.6,.62,(.15,.15,.14)) for z in(.15,.27,.39)]
            elif k<.62:     # air conditioning
                q=spot(.8)
                if q is None: continue
                for e in random.choice([(.5,),(0,1.05),(0,1.05,2.1)]): f=box(q+F_.A[:2]*(e-.5),.9,.4,.75,(.58,.58,.55),gloss,.1); c_=f.p(.45,.38,.405); th=np.linspace(0,2*math.pi,18); [tube(iron,[c_+F_.A*math.cos(t)*r+Zv*math.sin(t)*r for t in th],.011,4) for r in(.29,.2,.1)]
                tube(iron,dense([f.p(.1,.05,.25),f.p(.1,-.12,.2),f.p(.1,-.2,-.06),f.p(-.9,-.2,-.06)],.3),.03,5)
            elif k<.78:     # rooflight
                q=spot(.8)
                if q is None: continue
                f=box(q,1.2,1.2,.3,(.45,.45,.43),st_); bx(f,gloss,.08,1.12,.3,.36,.08,1.12,(.09,.13,.15)); bx(f,cardw,.58,.62,.36,.38,.08,1.12,(.45,.45,.43))
            else:
                q=spot(.25); q is not None and (turned(zinc,A3(*q,H),A3(*q,H+1.05),[(0,.1),(.78,.1),(.8,.2),(.95,.2),(1,.04)],M=10))
        q=lo+(hi-lo)*.5; [tube(zinc,[A3(*(F_.a[:2]-F_.N[:2]*(1.1+k*.14)+F_.A[:2]*t),H+.07) for t in np.linspace(1,F_.L-1,8)],.035,5) for k in(0,1)] if F_.L>8 and inpoly(P,*(F_.a[:2]-F_.N[:2]*1.2+F_.A[:2]*(F_.L-1))) and inpoly(P,*(F_.a[:2]-F_.N[:2]*1.2+F_.A[:2])) else None
        if s.get('terr'):      # a lived-in terrace: planters along the street edge, a table, washing
            for i in range(len(P)):
                f=Fr(P[i],P[(i+1)%len(P)]); 
                if f.L<4 or axd(f.p(f.L/2,0)[:2])>9: continue
                for u in np.arange(.8,f.L-1.6,2.): bx(f,cardw,u,u+1.5,H,H+.42,-.8,-.36,(.3,.13,.07)); [plant(f.p(u+x+UR(-.08,.08),H+.36+r_*.35,-.58),r_) for x in(.25,.75,1.25) for r_ in[random.choice((.13,.18,.24,.3,.42))] if R.random()<.8]
            q=spot(1.6)
            if q is not None:
                turned(cardw,A3(*q,H),A3(*q,H+.72),[(0,.25),(.06,.05),(.9,.04),(.92,.5),(1,.5)],wash=(.5,.5,.46,1),M=16); tb(A3(*q,H+.7),A3(*q,H+2.3),.022); th=np.linspace(0,2*math.pi,49); pc=random.choice([(.5,.1,.06),(.6,.54,.42),(.1,.22,.3)]); rim=lambda t,r,z:A3(q[0]+r*math.cos(t),q[1]+r*math.sin(t),H+z-.09*abs(math.sin(4*t))*r/1.35)
                for i in range(48):
                    a_,b_=th[i],th[i+1]; cc=pc if (i//6)%2 else tuple(min(.62,x*.4+.36) for x in pc); bag(cloth).add([A3(*q,H+2.5),rim(a_,.7,2.32),rim(b_,.7,2.32),rim(b_,1.35*(1-.07*abs(math.sin(4*b_))),2.08),rim(a_,1.35*(1-.07*abs(math.sin(4*a_))),2.08),rim(b_,1.36*(1-.07*abs(math.sin(4*b_))),1.93),rim(a_,1.36*(1-.07*abs(math.sin(4*a_))),1.93)],[(0,1,2),(1,4,3,2),(4,6,5,3)],np.array([(a_,0,0),(a_,.7,0),(b_,.7,0),(b_,1.3,0),(a_,1.3,0),(b_,1.45,0),(a_,1.45,0)]),(1,1,1,1),(*cc,1),(.5,.5,0))
                [tube(iron,[A3(*q,H+2.5),rim(k*math.pi/4,.7,2.335),rim(k*math.pi/4,1.37,2.09)],.012,4) for k in range(8)]
                for t in(.5,2.7,4.4):
                    o_=A3(q[0]+.95*math.cos(t),q[1]+.95*math.sin(t),H); r_=A3(math.cos(t),math.sin(t),0); s_=A3(-r_[1],r_[0],0); pt_=lambda x,y,z:o_+s_*x+r_*y+Zv*z; stick(gloss,pt_(0,-.2,.45),pt_(0,.2,.45),.42,.03,(0,0,1),wash=(.1,.2,.16,1)); stick(gloss,pt_(-.2,.2,.75),pt_(.2,.2,.75),.03,.22,(0,0,1),wash=(.1,.2,.16,1)); [tb(pt_(x,y,0),pt_(x,y,.9 if y>0 else .45),.013) for x in(-.19,.19) for y in(-.19,.19)]
            q=spot(1.5)
            if q is not None:
                [tb(A3(q[0]+x,q[1],H),A3(q[0]+x,q[1],H+1.7),.03) for x in(-1.3,1.3)]; tb(A3(q[0]-1.3,q[1],H+1.6),A3(q[0]+1.3,q[1],H+1.6),.01)
                for x in(-1.05,-.35,.4): K=6; hh=UR(.6,.95); w=UR(.45,.62); V_=[A3(q[0]+x+w*i/K,q[1]+(.03*math.sin(i*1.7+x)*z),H+1.6-hh*z) for i in range(K+1) for z in(0,1)]; bag(cloth).add(V_,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(K)],np.array([(w*i/K,hh*z,0) for i in range(K+1) for z in(0,1)]),(1,1,1,1),(*random.choice([(.62,.59,.52),(.5,.1,.07),(.15,.27,.38),(.6,.42,.14)]),1),(.5,.5,0),True)
        return
    rr=np.array(s['rc'])/255.; k_=.5+.5*(rr[0]/.72); tc_=(.285*k_,.105*k_*(.75+.5*rr[1]/.55*.5),.048*k_)
    mx=2.4 if tp=='mans' else 14.; pit=1.15 if tp=='mans' else .32
    Q=[]; n=len(P)
    Q=[tuple(q) for q in EV]; n=len(Q); me=mg.tessellate_polygon([[V((*p,0)) for p in Q]])
    lo,hi=np.min(Q,0),np.max(Q,0); X,Y=np.meshgrid(np.arange(lo[0],hi[0]+.5,.5),np.arange(lo[1],hi[1]+.5,.5),indexing='ij'); ins=inpoly(Q,X,Y); D,_,_=edged(Q,X,Y); z=H+.12+np.minimum(D,mx)*pit; I=np.arange(X.size).reshape(X.shape); f=[]
    k=ins; ok=k[:-1,:-1]&k[1:,:-1]&k[1:,1:]&k[:-1,1:]; v=np.stack([X,Y,z-.06],-1).reshape(-1,3); f=[(int(I[i,j]),int(I[i+1,j]),int(I[i+1,j+1]),int(I[i,j+1])) for i,j in np.argwhere(ok)]; bag(st_).add(v,f,v,(1,1,1,1),(.16,.06,.03,1) if tp!='mans' else (.2,.2,.205,1),(.5,.5,0))
    v=[(*p,H+.06) for p in Q]; bag(cardw).add(v,[tuple(t)[::-1] for t in me],np.array(v),(1,1,1,1),(.13,.09,.06,.9),(.5,.5,0))
    # tiles: strips of card rolled over a stick, rows laid from the eaves up
    for i in range(n):
        a,b=A3(*Q[i]),A3(*Q[(i+1)%n]); e=b-a; L=np.linalg.norm(e); e/=L; up=A3(-e[1],e[0]); rows=int(mx/.42)
        if L<.4: continue
        for r_ in range(rows):
            d=.02+r_*.42
            for u in np.arange(.12,L,.27):
                p=a+e*u+up*(d+.21); dd,_,_=edged(Q,np.array(p[0]),np.array(p[1]))
                if dd<d+.21-.12 or not inpoly(Q,p[0],p[1]): continue
                o=a+e*(u+G(.012))+up*(d+G(.02)); z0=H+.14+d*pit+.012*r_%.02; w=.145; g=UR(.76,1.16); T=(tc_[0]*g,tc_[1]*g*UR(.9,1.14),tc_[2]*g) if tp!='mans' else (.16*g,.15*g,.15*g); V_=[]
                for l,k_ in((0,1.),(.5,.88)):
                    for t in np.linspace(0,math.pi,5): q=o-e*math.cos(t)*w*k_+up*l; V_.append((q[0],q[1],z0+l*pit+math.sin(t)*.1*k_+(.03 if l==0 else 0)))
                bag(tile).add(V_,[(j,j+1,j+6,j+5) for j in range(4)],np.array(V_),(1,1,1,1),(*T,1),(.5,.5,0))
    for i in range(n):
        v0=A3(*Q[i]); e0=U(v0-A3(*Q[i-1])); e1=U(A3(*Q[(i+1)%n])-v0); 
        if e0[0]*e1[1]-e0[1]*e1[0]>-.08: continue
        p0=math.atan2(e0[0],-e0[1]); p1=math.atan2(e1[0],-e1[1]); dl=(p1-p0+math.pi)%(2*math.pi)-math.pi
        for r_ in range(int(mx/.42)):
            d=.02+r_*.42; K=max(1,int(abs(dl)*(d+.2)/.25))
            for h_ in range(K):
                an=p0+dl*(h_+.5)/K; up=A3(math.cos(an),math.sin(an)); e=A3(up[1],-up[0]); p=v0+up*(d+.21); dd,_,_=edged(Q,np.array(p[0]),np.array(p[1]))
                if dd<d+.09 or not inpoly(Q,p[0],p[1]): continue
                o=v0+up*(d+G(.02)); g=UR(.76,1.16); T=(tc_[0]*g,tc_[1]*g*UR(.9,1.14),tc_[2]*g) if tp!='mans' else (.16*g,.15*g,.15*g); V_=[]
                for l,k_ in((0,1.),(.5,.88)):
                    for t in np.linspace(0,math.pi,5): q=o-e*math.cos(t)*.145*k_+up*l; V_.append((q[0],q[1],H+.14+(d+l)*pit+math.sin(t)*.1*k_+(.03 if l==0 else 0)))
                bag(tile).add(V_,[(j,j+1,j+6,j+5) for j in range(4)],np.array(V_),(1,1,1,1),(*T,1),(.5,.5,0))
    if tp!='mans':       # half-round caps down every hip
        for i in range(n):
            v0=A3(*Q[i]); e0=U(v0-A3(*Q[i-1])); e1=U(A3(*Q[(i+1)%n])-v0); cz=e0[0]*e1[1]-e0[1]*e1[0]
            if cz<.35: continue
            bi=U(U(A3(-e0[1],e0[0]))+U(A3(-e1[1],e1[0]))); si=bi[0]*-e0[1]+bi[1]*e0[0]; t=.1
            while t<40:
                p=v0+bi*(t+.35); q_=float(edged(Q,np.array([p[0]]),np.array([p[1]]))[0][0])
                if not inpoly(Q,p[0],p[1]) or q_<(t+.35)*si-.12: break
                za=H+.24+t*si*pit; zb=za+.42*si*pit; sd=A3(-bi[1],bi[0]); g=UR(.7,.95); V_=[]
                for l,zz,k_ in((0,za+.03,1.),(.46,zb,.86)):
                    for h_ in np.linspace(0,math.pi,7): o_=v0+bi*(t+l)+sd*math.cos(h_)*.19*k_; V_.append((o_[0],o_[1],zz-.05+math.sin(h_)*.15*k_))
                bag(tile).add(V_,[(j,j+1,j+8,j+7) for j in range(6)],np.array(V_),(1,1,1,1),(tc_[0]*g,tc_[1]*g,tc_[2]*g,1),(.5,.5,0)); t+=.41
    if tp=='mans': v=[(*p,H+.12+mx*pit) for p in P]; 
    for i in range(n):
        a,b=A3(*Q[i],H+.06),A3(*Q[(i+1)%n],H+.06); np.linalg.norm(b-a)>.5 and tube(zinc,[a,b],.075,7)
    if tp!='mans':
        lo,hi=np.min(P,0),np.max(P,0); done=[]
        def on(r0,r1,sep):
            for _ in range(50):
                q=A3(UR(lo[0],hi[0]),UR(lo[1],hi[1])); D_,gx,gy=[float(z[0]) for z in edged(Q,np.array([q[0]]),np.array([q[1]]))]
                if inpoly(P,q[0],q[1]) and r0<D_<r1 and all(np.hypot(*(q-t))>sep for t in done) and not(s.get('tower') and np.hypot(*(q-A3(*s['ctr'])))<5.5): done.append(q); return q,D_,U(A3(gx,gy))
        for _ in range(int(R.integers(2,6))):      # rooflights let into the slope
            t=on(1.7,6.,2.4)
            if not t: continue
            q,D_,up=t; e=A3(up[1],-up[0]); z=lambda y:H+.14+(D_+y)*pit+.17; pt=lambda x,y,k=0:A3(*(q+e*x+up*y),z(y)+k); [stick(zinc,pt(*a_),pt(*b_),.09,.14,(0,0,1)) for a_,b_ in(((-.42,-.6),(.42,-.6)),((-.42,.6),(.42,.6)),((-.42,-.6),(-.42,.6)),((.42,-.6),(.42,.6)))]; bag(gloss).add([pt(-.4,-.58,.03),pt(.4,-.58,.03),pt(.4,.58,.03),pt(-.4,.58,.03)],[(0,1,2,3)],np.zeros((4,3)),(1,1,1,1),(.05,.075,.09,1),(.5,.5,0))
        for _ in range(int(R.integers(2,4))):      # chimney stacks, a row of pots each
            t=on(2.2,9.,3.)
            if not t: continue
            q,D_,up=t; e=A3(up[1],-up[0]); z=H+D_*pit; w=UR(.9,2.); f=Fr((0,0),(1,0)); f.A=A3(*e,0); f.N=A3(e[1],-e[0],0); f.a=A3(*q,0)-f.A*w/2-f.N*.3; bx(f,pl,0,w,z-.4,z+1.25,0,.6,[x*UR(.85,1.05) for x in s['cc']],j=.02); bx(f,st_,-.09,w+.09,z+1.25,z+1.36,-.09,.69,(.42,.38,.32)); [turned(tile,f.p(x,z+1.36,.3),f.p(x,z+UR(1.75,1.95),.3),[(0,.13),(.1,.115),(.85,.1),(.88,.135),(1,.13)],wash=(.36*UR(.8,1.2),.12,.05,1),M=10) for x in np.arange(.25,w-.1,.42)]
        t=on(2.5,9.,1.5)
        if t: q,D_,up=t; z=H+D_*pit; tb(A3(*q,z),A3(*q,z+2.6),.022); [tb(A3(q[0]-w,q[1]+k*.0,z+1.6+k*.24),A3(q[0]+w,q[1],z+1.6+k*.24),.011) for k,w in enumerate((.6,.55,.48,.4,.3))]
    ce=np.mean(P,0); mz=float(min(mx,edged(Q,ce[0:1],ce[1:2])[0][0]))*pit; slab(pl,(ce[0],ce[1],H+mz+.6),.7,1.5,1.9,s['cc'],3.); [turned(tile,(ce[0],ce[1]+q,H+mz+1.5),(ce[0],ce[1]+q,H+mz+1.95),[(0,.13),(1,.11)],wash=(.42,.13,.06,.95)) for q in(-.4,.0,.4)]
AX=json.load(open(H_+'/axis.json')); PP=[(o['id'],o['p'],o['h']) for o in ALL]
def bare(f,c,H):      # an end wall: the floors show through the render, old flues, rain, a vent or two
    rs=random.Random(int(f.L*977+H*31)); u_=rs.uniform; z=3.6; zs=[]
    while z<H-1.2: zs.append(z); bx(f,pl,0,f.L,z,z+.06,0,.03,[x*.9 for x in c]); z+=3.15
    for z0,z1 in zip([.6]+[z+.06 for z in zs],zs+[H-.3]):
        x=u_(1.2,3.2)
        while x<f.L-.7: bx(f,cardw,x,x+.022,z0,z1,0,.012,[y*.5 for y in c],j=.004); x+=u_(2.6,4.4)
        if rs.random()<.4 and f.L>4: x=u_(.6,f.L-1.); y=z0+u_(1.3,1.9); bx(f,cardw,x,x+.28,y,y+.28,0,.05,(.3,.29,.27)); drip(f,x-.05,x+.33,y,u_(.8,1.7),.7)
    for _ in range(int(f.L/3)): x=u_(.2,f.L-1.2); drip(f,x,x+u_(.4,1.),H-.15,u_(2.,min(6.,H*.5)),u_(.4,.75))
    if f.L>5 and H>10: x=u_(1.,f.L-1.5); bx(f,pl,x,x+.75,3.7,H+.5,0,.16,[y*.95 for y in c])
def axd(p):
    b=1e9
    for a,c in zip(AX,AX[1:]): a=A3(*a);c=A3(*c); e=c-a; t=np.clip((A3(*p)-a)@e/(e@e),0,1); q=A3(*p)-a-e*t; d=np.linalg.norm(q); b=min(b,d); 
    return b
for o in FR:
    if o['id'] not in SP or (ONLY!=['all'] and o['id'] not in ONLY): continue
    sd=int(o['id'][-4:]); hand2.R=R=np.random.default_rng(sd); random.seed(sd); s=dict(SP[o['id']]); s['cc']=tuple(x*UR(.95,1.05) for x in C[s['c']]); s['rc']=RC[o['id']]['c']; s['ctr']=o.get('ctr'); H=s.get('H') or min(o['h'],23); P=o['poly']; n=len(P); PL.clear()
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; f=Fr(a,b); 
        if f.L<.35: continue
        m=(A3(*a)+A3(*b))/2; q=m+f.N[:2]*.9; nb=max([h for i_,pp,h in PP if i_!=o['id'] and inpoly(pp,q[0],q[1])] or [0]); d=axd(m)
        if nb>4 or d>CFA+20:        # shared or hidden wall: plain plaster
            layer(pl,(*f.p(0,0,0)[:2],0),f.A,Zv,f.N,round(f.L,3),round(H,3),lambda a,b:.012*sn(a*.7+b*.4,1.),.1,(),(*s['cc'],1),1.5,1.5,UR(0,30),edgewob=.004); d<=30 and f.L>2.5 and bare(f,s['cc'],H); s['top'] in('corn','mans','eave','tile') and bx(f,st_,0,f.L,H-.2,H+.12,0,.12,s['cc']); continue
        side=axd(m+f.N[:2]*2)<d-1.2; ci=[j for j,(x,y) in enumerate(o.get('cor',[])) if abs(x[0]-a[0])+abs(x[1]-a[1])<.02]
        if ci: q=dict(s,t='belle',g='rust' if s['g'] in('shop','stone') else s['g'],bow=0,cd=ci[0]==1,arch=0,pq=ci[0]==2,lines=0); facade(f,q,H,True); continue
        facade(f,s,H,side or d<CFA+4)
    roof(P,H,s,0,o['e2'] if s['top']=='eave' else o['e1'])
    if s.get('tower') and o.get('ctr'):
        c_=A3(*o['ctr']); nn=A3(*o['nn']); tt=A3(-nn[1],nn[0]); w=2.7; Q=[tuple(c_+tt*x+nn*y) for x,y in((-w,-w),(w,-w),(w,w),(-w,w))]
        A_=sum(Q[i][0]*Q[(i+1)%4][1]-Q[(i+1)%4][0]*Q[i][1] for i in range(4)); Q=Q if A_>0 else Q[::-1]; h0,h1=H+.2,H+3.3; tc=tuple(min(.7,x*.72+.17) for x in s['cc'])
        for i in range(4):
            f=Fr(Q[i],Q[(i+1)%4]); f.a=f.a+Zv*h0; lay=[(f.L*(k+.5)/3-.42,f.L*(k+.5)/3+.42,1.0,2.35) for k in range(3)]; layer(pl,tuple(f.a),f.A,Zv,f.N,round(f.L,3),h1-h0,lambda a,b:.012*sn(a*.7+b*.4,1.),.2,[tuple(round(x,3) for x in q) for q in lay],(*s['cc'],1),.9,.9,UR(0,30)); [window(f,(a+b)/2,z,b-a,y-z,dict(s,sh='none'),'plain',tc) for a,b,z,y in lay]
            [stick(wood,f.p(x,h1-h0-.75,.05),f.p(x,h1-h0+.02,1.15),.11,.13,f.A,wash=(.11,.075,.05,.95)) for x in np.linspace(.15,f.L-.15,5)]
        ov=1.45; E_=[tuple(c_+(A3(*q)-c_)*(1+ov/w)) for q in Q]; ap=(*c_,h1+2.5); 
        for i in range(4):
            a,b=A3(*E_[i],h1),A3(*E_[(i+1)%4],h1); e=U(b-a); m_=(a+b)/2; up=A3(*ap)-m_; sl=np.linalg.norm(up); up/=sl; bag(st_).add([a,b,A3(*ap)],[(0,1,2)],np.array([a,b,A3(*ap)]),(1,1,1,1),(.13,.05,.03,1),(.5,.5,0)); bag(cardw).add([a-A3(0,0,.06),b-A3(0,0,.06),A3(*c_,h1-.06)],[(1,0,2)],np.zeros((3,3)),(1,1,1,1),(.13,.09,.06,.9),(.5,.5,0)); L_=np.linalg.norm(b-a); nr=U(np.cross(e,up))
            for r_ in range(int(sl/.42)):
                hw=L_/2*(1-r_*.42/sl)
                for u in np.arange(-hw+.1,hw-.05,.27):
                    g=UR(.76,1.16); o_=m_+e*(u+G(.012))+up*(r_*.42+G(.02)); V_=[o_-e*math.cos(t)*.145*k_+up*l+nr*(math.sin(t)*.1*k_+(.05 if l==0 else .02)) for l,k_ in((0,1.),(.5,.88)) for t in np.linspace(0,math.pi,5)]; bag(tile).add(V_,[(j,j+1,j+6,j+5) for j in range(4)],np.array(V_),(1,1,1,1),(.265*g,.093*g*UR(.9,1.14),.043*g,1),(.5,.5,0))
        turned(st_,ap,(ap[0],ap[1],ap[2]+.9),[(0,.16),(.3,.07),(.6,.12),(1,.02)],wash=(*tc,1),M=8)
    for p,r in PL:
        c0=random.choice([(.055,.1,.03),(.08,.12,.035),(.045,.085,.045),(.1,.12,.05)]); n=int(70+160*min(1,r/.4)); d=R.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; q=p+A3(0,0,r*.75)+d*(r*R.uniform(.35,1.,(n,1)))*A3(1,1,.85); V_=[];W_=[]
        for c_,d_ in zip(q,d):
            t_=U(d_+R.normal(size=3)*.5+A3(0,0,.25)); s_=U(np.cross(t_,R.normal(size=3))); l=UR(.07,.13)*(1+r); V_+=[c_,c_+t_*l*.5+s_*l*.27,c_+t_*l,c_+t_*l*.5-s_*l*.27]; g=UR(.6,1.5); W_+=[(c0[0]*g*UR(.8,1.3),c0[1]*g,c0[2]*g)]*4
        m_=bag(leafm); m_.add(V_,[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)],np.array(V_),(1,1,1,1),np.c_[np.array(W_),np.ones(len(W_))],(.5,.5,0)); [tb(p,p+A3(G(r*.4),G(r*.4),r*.9),.012) for _ in range(3)]
    print('B',o['id'],s['t'],round(H,1))
flush(False)
bpy.context.view_layer.update()
for o in bpy.data.objects:        # nothing cut by hand is quite true
    if o.type=='MESH' and len(o.data.vertices):
        v=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); M_=np.array(o.matrix_world); v=v@M_[:3,:3].T+M_[:3,3]; x,y,z=v.T.copy(); k=np.clip(z/6,0,1); v[:,0]+=k*(.045*np.sin(y*.9+z*.5)+.03*np.sin(z*1.3+x*.7)); v[:,1]+=k*(.045*np.sin(x*.8+z*.6+1)+.03*np.sin(z*1.1+y*.9)); v[:,2]+=k*(.05*np.sin(x*.55+y*.6)+.025*np.sin(x*1.7+y*1.4)); Mi=np.linalg.inv(M_); v=v@Mi[:3,:3].T+Mi[:3,3]; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath=H_+'/'+OUTN+'.blend'); print('SHOT saved',OUTN,sum(len(o.data.vertices) for o in bpy.data.objects if o.type=='MESH'))
