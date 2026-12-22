import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hand2 import *
EV=os.environ.get; tup=lambda k,d: tuple(float(x) for x in EV(k,d).split(','))
studio(800,800,16); R=np.random.default_rng(int(EV('SEED','11'))); random.seed(int(EV('SEED','11')))
import hand2; hand2.R=R
kraft=cardmat('kraft'); grey=cardmat('greyboard',(.4,.37,.32),(.25,.23,.2)); white=cardmat('whitecard',(.74,.7,.6),(.6,.55,.46)); birch=woodmat('birch'); cardw=woodmat('cardstrip',(.42,.37,.3),(.55,.5,.42),.05,.85); pine=woodmat('match',(.52,.34,.16),(.82,.64,.4),.6); cork=N('cork'); gl=gluemat(); ac=glassmat()
steel=flat('steel',(.62,.61,.58),.33,use=False,Metallic=.7); brass=flat('brass',(.75,.5,.18),.25,use=False,Metallic=1.); pearl=flat('pinhead',(1,1,1),.18); thr=flat('thread',(1,1,1),.95,.4); btn=flat('button',(1,1,1),.3); ink=inkmat('ink',(.72,.64,.48)); lead=flat('lead',(.09,.085,.085),.5,use=False); dark=flat('dark',(.045,.035,.03),1,use=False)
_g=attr(cork,'gp').outputs['Vector']; c=cork.mix(cork.ramp(grain(cork,(9,9,9),4,.7),(.55,(0,0,0)),(.62,(1,1,1))),(.62,.4,.21,1),(.3,.16,.07,1)); cork.l(c,cork.b.inputs['Base Color']); cork.set(Roughness=.9); cork.bump(grain(cork,(9,9,9),4,.7),.7,-.02); cork=cork.m
stone=plaster('stone',(.36,.31,.24)); CLOSED=EV('CLOSED','').split(','); HALF=EV('HALF','').split(','); CW=(.3,.36,.24,.33); room=flat('room',(.2,.13,.075),1,use=False); litn=N('lit'); litn.set(Base_Color=(.5,.3,.12,1),Emission_Color=(1,.55,.2,1),Emission_Strength=1.6); litm=litn.m
def winmat(i):
    m=N('win%d'%i); m.set(Base_Color=(.2,.13,.075,1),Roughness=1,Emission_Color=(1,.52,.2,1),Emission_Strength=0); return m.m

TC=tup('TRIMC','.5,.44,.34'); TRIM=lambda: (*[c*UR(.93,1.07) for c in TC],UR(.95,1)); ROSE=tup('WALL','.5,.265,.165'); CREAM=(.56,.48,.35); GRN=tup('SHUT','.085,.2,.13'); BLUE=tup('SHOPC','.07,.16,.27'); TER=(.46,.13,.055); X=(1,0,0); Y=(0,1,0); Z=(0,0,1); F_=(0,-1,0)
def card(m,x0,x1,z0,z1,y,th=.05,wash=NOW,tint=(1,1,1),rot=.008,ew=.006,backwash=NOW):    # a knife-cut rectangle of card, lying against the front
    a=G(rot); A=A3(math.cos(a),0,math.sin(a)); Fz=A3(-math.sin(a),0,math.cos(a)); s=UR(0,30); cu=UR(-.01,.02); L=x1-x0; H=z1-z0
    layer(m,(x0+G(.007),y,z0+G(.007)),A,Fz,F_,L,H,lambda a,f:cu*((a/L*2-1)**2+(f/H*2-1)**2)*.5,th,(),wash,max(.06,L/14),max(.06,H/14),s,tint,ew)
def staple(x,y,z,ang=0,w=.58):     # office staple, pushed through
    d=A3(math.cos(ang),0,math.sin(ang)); c=A3(x,y,z); p=dense([c-d*w/2+A3(0,.06,0),c-d*w/2-A3(0,.012,0),c-d*(w/2-.03)-A3(0,.026,0),c+d*(w/2-.03)-A3(0,.026+G(.004),0),c+d*w/2-A3(0,.012,0),c+d*w/2+A3(0,.06,0)],.02); tube(steel,p,.0155,8)
def pin(x,y,z0,z1,c,dx=0,dy=0): tube(steel,[(x,y,z0),(x+dx*.5,y+dy*.5,(z0+z1)/2),(x+dx,y+dy,z1)],.0155,8); blob(pearl,(x+dx,y+dy,z1+.035),.056,c,n=.02,M=18,K=12)
opens=[(b-OW/2,b+OW/2,z0,z1) for b,z0,z1 in WIN]
hol=[(a+3.5,b+3.5,c-3.55,d-3.55) for a,b,c,d in opens]; hol2=[(z0,z1,a,b) for a,b,z0,z1 in hol]
# upper front: board with a thin plaster skim, painted a dusty rose; the bare edge of the board shows only at the reveals
pl=plaster('plaster',(.5,.42,.32)); skim(pl,-3.5,3.5,3.55,9.6+EX,.0,opens,ROSE,.06); layer(grey,(-3.5,.06,3.55),X,Z,F_,7,6.05+EX,lambda a,f:0*a,.22,hol,NOW,.2,.2,3.)
layer(pl,(UR(-3.,-.5),-.012,6.12),X,Z,F_,UR(.7,1.2),.3,lambda a,f:.006*sn(a*2,1.),.02,(),(*[c*1.12 for c in ROSE],1),.1,.06,9.,edgewob=.05)
g=[(DOOR[0]+3.55,DOOR[1]+3.55,-1,2.95),(SHOP[0]+3.55,SHOP[1]+3.55,.6,SHOP[3]+.02)]
layer(grey,(-3.55,-.04,.03),X,Z,F_,7.1,3.6,lambda a,f:0*a,.3,g,(*[c*.55 for c in CREAM],1),.2,.2,7.)
for s in(-1,1): layer(pl,(s*3.5,.06,.05),Y,Z,(s,0,0),2.3,9.5+EX,lambda a,f:.012*sn(a+f*.7,s+2.),.08,(),(*[c*.92 for c in ROSE],1),.12,.12,8.+s)
# street level: blocks cut from cereal-box card, painted before they were stuck on
z=.12; k=0
while z<3.35:
    for a,b in minus(-3.6,3.6,z+.25,.5,[(DOOR[0]-.2,DOOR[1]+.2,-1,3.2),(SHOP[0]-.15,SHOP[1]+.15,0,3.4)]):
        x=a; st=UR(.45,.7) if k%2 else UR(.95,1.2)
        while x<b-.02:
            e=x+st; st=UR(.95,1.25); e=b if b-e<.38 else e; q=UR(.9,1.1); card(stone,x+.02,e-.02,z+.015,z+.475,-.085+G(.009),.05,(*[c*q for c in CREAM],UR(.88,.99))); x=e
    z+=.49; k+=1
# corners
for s in(-1,1):
    for i in range(12+int(EX/.455)): w=.42 if i%2 else .66; zz=3.98+i*.455; a,b=(s*3.53,s*(3.53-w)); card(stone,min(a,b),max(a,b),zz,zz+.43,-.055,.05,(*CREAM,UR(.88,.98)))
# floors, string and cornice: strips of the same box, cut edge to the street
def ledge(x0,x1,z,d,n=2,t=.055):     # mouldings built up from strips of card, each cut a little differently
    for k in range(n): q=G(.004); s=UR(0,30); layer(grey,(x0+G(.012),.02-d*(1-.13*(n-1-k)),z+(k+1)*t+q),X,Y,Z,x1-x0,d*(1-.13*(n-1-k))+.03,lambda a,f:.005*sn(a*.6,s),t,(),(*CREAM,.95),.2,.05,s,edgewob=.007); layer(grey,(x0,-.0-d*(1-.13*(n-1-k)),z+k*t+.004),X,Z,F_,x1-x0,t-.008,lambda a,f:.003*sn(a,s),.01,(),(*[c*.96 for c in CREAM],.9),.2,.02,s,edgewob=.002)
ledge(-3.58,3.6,6.6,.15,3); ledge(-3.56,3.56,6.48,.07,2)
if EX: ledge(-3.56,3.56,9.3,.12,2)
ledge(-3.6,3.6,9.42+EX,.2,3); ledge(-3.72,3.7,9.59+EX,.36,3); ledge(-3.8,3.8,9.76+EX,.48,2)
for i in range(24): x=-3.45+i*.299+G(.012); card(grey,x-.07,x+.07,9.22+EX,9.42+EX,-.1,.1,(*CREAM,.93),rot=.03)
# windows
def coffee(x0,x1,z0,z1,y,wash,ang,hx,s):    # shutter: slats cut one by one from card, in a card frame
    ca,sa=math.cos(ang),math.sin(ang); A=A3(s*ca,-sa,0); Nn=np.cross(A,Z); Nn=U(Nn*(1 if Nn[1]<0 else -1)); w=x1-x0; H=z1-z0; O=A3(hx,y,z0+G(.008)); sd=UR(0,30); C=lambda:(*[c*UR(.93,1.08) for c in wash[:3]],UR(.93,1)); P=lambda u,v,n:O+A*u+Z_*v+Nn*n
    layer(grey,O-Nn*.04,A,Z,Nn,w,H,lambda a,f:0*a,.03,(),(*[c*.5 for c in wash[:3]],1),.12,.12,sd); v=.13
    while v<H-.1:
        if abs(v-H*.5)>.075: q=G(.003); slat(P(.05,v+q,.01),P(w-.05,v-q,.01),.098,.022,U(Nn+Z_*(.75+G(.04))),C())
        v+=.082
    for u in(.04,w-.04): slat(P(u,-.0+G(.006),.02),P(u,H+G(.008),.02),.085,.075,Nn,C())
    for v in(.05,H*.5,H-.05): slat(P(.08,v,.02),P(w-.08,v+G(.005),.02),.095,.068,Nn,C())
def slat(a,b,w,t,n,wash): stick(cardw,a,b,w,t,n,wash=wash,j=.5,var=.04)
Z_=A3(0,0,1)
def window(i,x,z0,z1):
    w=OW; stick(winmat(i),(x,.9,z0-.1),(x,.9,z1+.1),1.3,.02,j=0); bag(ac).add([(x-w/2-.02,.27,z0),(x+w/2+.02,.265,z0),(x+w/2+.02,.27,z1),(x-w/2-.02,.275,z1)],[(0,1,2,3)],[(0,0,0)]*4,(1,1,1,1),NOW,(1,0,0))
    for s in(-1,1): layer(white,(x+(-w/2 if s<0 else w/2-CW[i%4]),.4,z0),X,Z,F_,CW[i%4],z1-z0,lambda a,f:.03*np.sin(a*38+f*.4),.006,(),NOW,.02,.3,i*3.+s)     # tissue-paper curtains
    W_=(.75,.7,.58,.9); y=.2
    for a,b,c,d in((x-w/2-.02,x-w/2+.1,z0,z1),(x+w/2-.1,x+w/2+.02,z0,z1),(x-w/2,x+w/2,z0,z0+.11),(x-w/2,x+w/2,z1-.11,z1),(x-.045,x+.045,z0,z1)): card(white,a,b,c,d,y+G(.004),.05,W_,rot=.004)
    for t in((.36,.69) if z1-z0>1.8 else (.5,)): zz=z0+(z1-z0)*t+G(.02); card(white,x-w/2,x+w/2,zz-.035,zz+.035,y-.03,.05,W_,rot=.008)
    for s in(-1,1): stick(cardw,(x+s*(w/2+.055),-.03,z0-.04),(x+s*(w/2+.055),-.03,z1+.03),.16,.06,wash=TRIM())      # split coffee stirrers
    stick(cardw,(x-w/2-.22,-.04,z1+.12),(x+w/2+.22,-.04,z1+.12+G(.015)),.262,.065,wash=TRIM()); stick(cardw,(x-w/2-.28,-.1,z1+.285),(x+w/2+.28,-.1,z1+.285+G(.006)),.2,.065,(0,0,1),wash=TRIM())
    stick(cardw,(x-w/2-.2,-.1,z0-.06),(x+w/2+.2,-.1,z0-.06+G(.01)),.24,.06,(0,-.12,1),wash=TRIM()); glue(gl,(x-w/2-.2,-.03,z1-.02),(x+w/2+.2,-.03,z1-.02),.015,.5)
    for s in(-1,1):
      q=UR(.85,1.2)
      if str(i) in CLOSED or (str(i) in HALF and s==1): coffee(0,w/2-.004,z0+.02,z1-.01,-.1,(*[c*q for c in GRN],UR(.93,1)),math.pi-(abs(G(.05))+.03 if str(i) in CLOSED else .75),x+s*w/2,s)
      else: coffee(0,.455,z0-.01,z1+.03,-.05,(*[c*q for c in GRN],UR(.93,1)),.35 if (i,s)==tuple(int(q) for q in EV('CROOK','4,-1').split(',')) else abs(G(.05))+.02,x+s*(w/2+.15),s)
for i,(b,z0,z1) in enumerate(WIN): window(i,b,z0,z1)
# balcony
if int(EV('BALC','1')): exec('''# card slab with a painted edge, card brackets, railing of fine wire
for k in range(3): s=UR(0,30); layer(grey,(-3.28+k*.02,-.88+k*.035,3.9-k*.057),X,Y,Z,6.56-k*.04,.9,lambda a,f:.006*sn(a*.6,s),.052,(),(*CREAM,.9),.2,.1,s,edgewob=.008)
for x in(-3.0,-1.12,1.05,2.95):
    for k in range(4): q=x+(k-1.5)*.058; L=.62; pts=[(0,0),(-L,0),(-L,-.1),(-.42,-.14),(-.27,-.25),(-.16,-.42),(-.08,-.52),(0,-.54)]; v=[(q+dx+G(.002),p[0]*UR(.985,1.015)-.03,3.73+p[1]) for dx in(-.026,.026) for p in pts]; n=len(pts); bag(grey).add(v,[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],np.array(v)*1.,(1,1,1,1),(*CREAM,.9),(.5,.5,0))
iron=flat('wire',(.035,.04,.042),.5,.2,use=False); n=34
def wire(p,r): p=dense(p,.12); tube(iron,p+R.normal(size=p.shape)*.0022,r,8)
for h,r in((4.76,.028),(4.62,.014),(4.02,.017)): wire([(-3.2,.0,h),(-3.2,-.8,h),(3.2,-.805,h+.005),(3.2,0,h)],r)
for i in range(n+1): x=-3.2+6.4*i/n+G(.006); dx=G(.007) if i!=21 else .05; wire([(x,-.8,3.88),(x+dx,-.8+G(.004),4.32),(x+dx*.3,-.8,4.76)],.0145)
for s in(-1,1):
    for y in(-.6,-.4,-.2): wire([(s*3.2,y,3.88),(s*3.2+G(.006),y,4.76)],.0145)
''')
# roof: canal tiles, each one a strip of card rolled over a dowel and painted
sl=math.atan2(1.35,2.4); du=A3(0,math.cos(sl),math.sin(sl)); nu=A3(0,-math.sin(sl),math.cos(sl)); layer(grey,A3(-3.65,-.4,9.93+EX),X,du,nu,7.3,2.9,lambda a,f:0*a,.1,(),(.1,.045,.03,1),.3,.3,2.)
for r_ in range(6):
    for i in range(25):
        if (r_,i)==(2,16): continue
        w=.27*UR(.95,1.05); x=-3.72+i*.302+G(.01); q=UR(.7,1.25); sd=UR(0,30); a_=G(.022); Xr=A3(math.cos(a_),0,0)+du*math.sin(a_); hh=.125*UR(.9,1.1)
        layer(grey,A3(x-w/2,-.62,9.96+EX)+du*(r_*.5+G(.014))+nu*(.04+.004*r_),Xr,du-0*nu,nu,w,.64,lambda a,f:hh*np.sin(np.clip(a/w,0,1)*math.pi)**.6*(1-.12*f)-.07*f+.05,.024,(),(TER[0]*q,TER[1]*q*UR(.85,1.25),TER[2]*q,1),.022,.1,sd,edgewob=.006)
layer(grey,(-3.7,1.75,11.36+EX),X,Y,Z,7.4,.55,lambda a,f:.1-1.2*(f-.27)**2,.03,(),(*TER,.95),.2,.05,3.)
slab(pl,(1.95,1.0,10.95+EX),.75,.6,1.5,(.5,.4,.27),4.); card(grey,0,.01,0,.01,5); layer(grey,(1.5,.62,11.76+EX),X,Y,Z,.9,.76,lambda a,f:0*a,.06,(),(*CREAM,.95),.1,.1,6.); [turned(cardw,(1.95+q,1,11.76+EX),(1.95+q,1,12.0+EX),[(0,.13),(1,.115)],wash=(*TER,.95)) for q in(-.2,.2)]
# door: two layers of card, a brass paper fastener for a knob
xm=(DOOR[0]+DOOR[1])/2
card(grey,DOOR[0]-.03,DOOR[1]+.03,.06,2.42,.1,.06,(*BLUE,.95),rot=.002)
for s in(-1,1):
    for a,b in((.22,1.0),(1.12,2.28)): card(grey,xm+s*.29-.215,xm+s*.29+.215,a,b,.045,.05,(*[c*UR(.95,1.25) for c in BLUE],UR(.9,.98)))
card(white,DOOR[0],DOOR[1],2.42,2.52,.05,.06,(*CREAM,.9)); stick(dark,(-2.2,.5,2.4),(-2.2,.5,3),1.3,.02,j=0); [card(white,xm+q-.03,xm+q+.03,2.5,2.95,.08,.04,(*CREAM,.9)) for q in(-.2,.2)]
for s in(0,1): stick(cardw,(DOOR[s]+(-.06 if s==0 else .06),-.09,.05),(DOOR[s]+(-.06 if s==0 else .06),-.09,2.95),.262,.065,wash=TRIM())
stick(cardw,(DOOR[0]-.3,-.1,3.03),(DOOR[1]+.28,-.1,3.05),.272,.065,wash=TRIM())
turned(brass,(xm+.06,.0,1.22),(xm+.06,-.09,1.22),[(0,.03),(.4,.032),(.5,.045),(.8,.045),(1,.015)],M=28,wob=.004)
stick(cardw,(DOOR[0]-.16,-.24,.07),(DOOR[1]+.16,-.24,.07),.4,.13,(0,0,1),wash=TRIM())
# shop window: a card box set in the wall, painted front
x0,x1,z0,z1=SHOP; x0-=.0; H=z1-z0; TR=(.13,.2,.3,.93); D_=.85
for (O,A,F,N_,la,lf) in(((x0,-.13,z0),X,Y,(0,0,1),x1-x0,D_),((x0,-.13,z1),X,Y,(0,0,-1),x1-x0,D_),((x0,-.13,z0),Z,Y,(1,0,0),H,D_),((x1,-.13,z0),Z,Y,(-1,0,0),H,D_),((x0,D_-.13,z0),X,Z,F_,x1-x0,H)): s=UR(0,30); layer(white,O,A,F,N_,la,lf,lambda a,f:.012*sn(a,s),.045,(),NOW,.12,.12,s,(.95,.9,.8),edgewob=.006,backwash=(*BLUE,.95))
for q in range(3): w=(x1-x0)/3; card(grey,x0+q*w+.1,x0+(q+1)*w-.1,.2,z0-.13,-.085,.045,(*[c*UR(1.,1.25) for c in BLUE],.96))
for a,b in((x0-.1,x0+.03),(x1-.03,x1+.1)): card(grey,a,b,.05,z1+.1,-.14,.05,(*BLUE,.96),rot=.002)
stick(cardw,(x0-.14,-.17,z0-.02),(x1+.14,-.17,z0-.02),.2,.06,(0,0,1),wash=TRIM())
card(grey,x0-.12,x1+.12,.05,z0-.0,-.05,.05,(*BLUE,.95),rot=.001)
card(white,x0+.02,x1-.02,1.62,1.68,-.05,.55,NOW)      # shelf
for q in(.34,.67): card(white,x0+(x1-x0)*q-.03,x0+(x1-x0)*q+.03,z0,z1,-.165,.03,(*BLUE,.95),rot=.004)
bag(ac).add([(x0,-.12,z0),(x1,-.125,z0),(x1,-.12,z1),(x0,-.115,z1)],[(0,1,2,3)],[(0,0,0)]*4,(1,1,1,1),NOW,(1,0,0))
def button(p,r,c,tilt=.25,four=True):     # shirt button, standing on edge
    p=A3(*p); M=36; d=U(A3(G(.12),-math.cos(tilt),math.sin(tilt))); e1=U(np.cross(d,(0,0,1))); e2=np.cross(e1,d); rings=[(r*.96,-.035),(r,-.02),(r,.02),(r*.93,.045),(r*.8,.04),(r*.72,.018),(.0001,.015)]; th=np.arange(M)*2*math.pi/M; v=[p+(e1*math.cos(t)+e2*math.sin(t))*q+d*h for q,h in rings for t in th]; bag(btn).add(v,[(i*M+q,i*M+(q+1)%M,(i+1)*M+(q+1)%M,(i+1)*M+q) for i in range(6) for q in range(M)],v,(*c,1),NOW,(.5,.5,0),True)
    for a in((.785,2.356,3.927,5.498) if four else (0,math.pi)): q=p+(e1*math.cos(a)+e2*math.sin(a))*r*.24+d*.0; turned(dark,q,q+d*.021,[(0,r*.1),(1,r*.1)],M=12)
BC=[(.5,.45,.36),(.36,.1,.07),(.1,.17,.24),(.5,.36,.13),(.13,.2,.14),(.42,.28,.2)]
if EV('KIND')=='cafe':
  for zz in(z0+.02,1.70):
    x=x0+.2
    while x<x1-.2: h=UR(.42,.6); q=UR(.055,.07); turned(btn,(x,.25+G(.03),zz),(x,.25,zz+h),[(0,q),(.55,q),(.7,q*.4),(1,q*.35)],tint=random.choice([(.05,.1,.05),(.12,.05,.02),(.35,.3,.18),(.2,.03,.03)]),smooth=True); x+=UR(.17,.3)
elif EV('KIND')=='fruit':
  for zz in(z0+.02,1.70):
    x=x0+.12
    while x<x1-.5:
        if R.random()<.6:
            w=UR(.5,.66); cc=random.choice([(.5,.2,.035),(.5,.4,.07),(.27,.045,.035),(.17,.2,.05),(.3,.1,.16)])
            for yy in(.12,.42):
                for k in(0,1): stick(pine,(x,yy,zz+.06+k*.11),(x+w,yy,zz+.06+k*.11),.085,.022)
            for xx in(x,x+w): stick(pine,(xx,.12,zz+.11),(xx,.42,zz+.11),.17,.022,(1,0,0))
            for a in range(int(w/.105)):
                for b in range(3): blob(btn,(x+.06+a*.1,.17+b*.1,zz+.2+abs(G(.015))),.052*UR(.88,1.1),tint=cc)
            x+=w+UR(.05,.12)
        else: q=UR(.075,.095); h=UR(.24,.36); turned(btn,(x+q,.25,zz),(x+q,.25,zz+h),[(0,q),(.75,q),(.86,q*.8)],tint=random.choice([(.45,.3,.1),(.3,.08,.05),(.2,.22,.08)])); turned(cardw,(x+q,.25,zz+h*.86),(x+q,.25,zz+h),[(0,q*.88),(1,q*.88)],wash=(.55,.5,.4,1)); x+=2*q+UR(.03,.1)
elif EV('KIND')=='cloth':
  for zz in(z0+.02,1.70):
    x=x0+.14
    while x<x1-.4:
        if R.random()<.6: w=UR(.34,.46); [stick(cardw,(x+G(.01),.28,zz+.035+k*.068),(x+w+G(.01),.28,zz+.035+k*.068),.3,.06,(0,0,1),wash=(*random.choice(BC),1)) for k in range(R.integers(2,6))]; x+=w+UR(.05,.12)
        else:
            for k in range(3): turned(cardw,(x+.05,.2,zz),(x+.05,.2,zz+.15),[(0,.05),(.12,.05),(.13,.038),(.87,.038),(.88,.05),(1,.05)],wash=(*random.choice(BC),1)); x+=.13
            x+=UR(.05,.1)
else:
 for zz in(z0+.02,1.70):      # bolts of cloth and small boxes
    x=x0+.2
    while x<x1-.25:
        c=random.choice(BC)
        if R.random()<.55: r=UR(.07,.1); turned(cardw,(x+r,.25+G(.04),zz),(x+r+G(.015),.27,zz+UR(.45,.66)),[(0,r),(.5,r*1.03),(1,r)],wash=(*c,1)); x+=r*2+UR(.01,.05)
        else: w=UR(.24,.36); [stick(cardw,(x,.28,zz+.06+k*.12),(x+w,.28+G(.02),zz+.06+k*.12),.11,.3,wash=(*random.choice(BC),.95)) for k in range(R.integers(1,4))]; x+=w+UR(.03,.1)
stick(cardw,(x0-.12,-.13,2.96),(x1+.14,-.13,2.965),.46,.1,wash=(*[c*.8 for c in BLUE],1),j=.15); text(EV('SIGN','MERCERIE'),(x0+x1)/2,-.1855,2.83,.34,ink); 

flush(); [o.select_set(False) for o in bpy.data.objects]; bpy.ops.wm.save_as_mainfile(filepath='/private/tmp/claude-502/s/977834780994/scratchpad/lab/street/parts/'+EV('NAME')+'.blend'); print('SHOT saved',EV('NAME'),len(bpy.data.objects))
