# two-wheelers: bent wire, turned wheels, moulded tanks. front = -x, like the cars
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *
studio(900,900,40); sp=lambda v,p: np.sign(v)*np.abs(v)**p
s_=open(H_+'/cars.py').read(); exec(s_[s_.index("blk=flat('tyre'"):s_.index("def band(")])
tan=flat('saddle',(.22,.09,.035),.55,use=False); wick=flat('wicker',(.36,.22,.09),.85,use=False); iron_=flat('engine',(.2,.2,.195),.45,use=False,Metallic=.8); seatb=flat('seatblack',(.03,.028,.027),.5,use=False)
def paintm(k):
    m=bpy.data.materials.new('two_'+k); m.use_nodes=True; n=m.node_tree.nodes; L=m.node_tree.links.new; b=n['Principled BSDF']; c=n.new('ShaderNodeRGB'); c.name='COL'; c.outputs[0].default_value=(.3,.45,.4,1); f=n.new('ShaderNodeValue'); f.name='FIN'; f.outputs[0].default_value=1; L(c.outputs[0],b.inputs['Base Color']); q=n.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; L(f.outputs[0],q.inputs[0]); q.inputs[1].default_value=.13; q.inputs[2].default_value=.3; L(q.outputs[0],b.inputs['Roughness']); return m
def tyre(x,z,r,t,rimr=None,spokes=0,mat=None,hub=.03,y=0):
    a=np.linspace(0,2*math.pi,49); tube(blk,[(x+math.cos(q)*r,y,z+math.sin(q)*r) for q in a],t,10); ri=r-t*1.05; tube(mat or chrome,[(x+math.cos(q)*ri,y,z+math.sin(q)*ri) for q in a],t*.55,8); rod(chrome,(x,y-.045,z),(x,y+.045,z),[(0,hub*.6),(.1,hub),(.9,hub),(1,hub*.6)],14)
    for k in range(spokes): q=k*2*math.pi/spokes; tube(chrome,[(x+math.cos(q)*hub,y+(.03 if k%2 else -.03),z+math.sin(q)*hub),(x+math.cos(q+.2)*ri,y,z+math.sin(q+.2)*ri)],.0045,4)
def guard(m,x,z,r,a0,a1,w,t=.008,M=20):       # a curved mudguard
    a=np.radians(np.linspace(a0,a1,M)); ys=np.linspace(-1,1,7); V_=[]; 
    for q in a:
        for yy in ys: rr=r-.35*w*yy*yy; V_.append((x+math.cos(q)*rr,yy*w,z+math.sin(q)*rr))
    F=[(i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j) for i in range(M-1) for j in range(6)]; V2=np.array(V_); c=A3(x,0,z); d=V2-c; d[:,1]=0; V3=V2-d/np.linalg.norm(d,axis=1)[:,None]*t; n=len(V_); bag(m).add(np.vstack([V2,V3]),F+[tuple(i+n for i in q[::-1]) for q in F],np.vstack([V2,V3]),(1,1,1,1),NOW,(.5,.5,0),True)
def loft(m,secs,N_=24,n=3.):       # secs: centre x, centre z, half length x, half width y (rings stacked upward)
    th=np.linspace(0,2*math.pi,N_,endpoint=False); p=2/n; V_=[(cx+hx*sp(math.cos(t),p),hy*sp(math.sin(t),p),z) for cx,z,hx,hy in secs for t in th]; K=len(secs); F=[(i*N_+j,i*N_+(j+1)%N_,(i+1)*N_+(j+1)%N_,(i+1)*N_+j) for i in range(K-1) for j in range(N_)]+[tuple(range(N_))[::-1],tuple((K-1)*N_+j for j in range(N_))]; bag(m).add(np.array(V_),F,np.array(V_),(1,1,1,1),NOW,(.5,.5,0),True)
def sheet(m,P,t=.012):     # a pressed sheet from a grid of points
    P=np.array(P); K,M=P.shape[:2]; dx=np.gradient(P,axis=0); dy=np.gradient(P,axis=1); n=np.cross(dx,dy); n/=np.linalg.norm(n,axis=2)[...,None]+1e-9; a=(P+n*t/2).reshape(-1,3); b=(P-n*t/2).reshape(-1,3); N_=K*M; F=[(i*M+j,i*M+j+1,(i+1)*M+j+1,(i+1)*M+j) for i in range(K-1) for j in range(M-1)]; E=[(i*M,(i+1)*M) for i in range(K-1)]+[((i+1)*M-1+M,(i+1)*M-1) for i in range(K-1)]+[(j+1,j) for j in range(M-1)]+[((K-1)*M+j,(K-1)*M+j+1) for j in range(M-1)]
    bag(m).add(np.vstack([a,b]),F+[tuple(i+N_ for i in q[::-1]) for q in F]+[(x,y,y+N_,x+N_) for x,y in E],np.vstack([a,b]),(1,1,1,1),NOW,(.5,.5,0),True)
def bike(P,basket=True):
    r=.33; fx,rx=-.54,.52; [tyre(x,r,r,.021,spokes=20) for x in(fx,rx)]; bb=(.06,0,.29); st=(.2,0,.78); hd1=(-.33,0,.86); hd0=(-.36,0,.68); t=.017
    tube(P,[bb,st],t); tube(P,[hd0,(-.12,0,.42),bb],.021); tube(P,[A3(*hd1)-A3(0,0,.03),(-.05,0,.6),A3(.13,0,.49)],t); tube(P,[hd0,hd1],.022)
    for s in(-1,1): tube(P,[bb,(.3,s*.05,.3),(rx,s*.06,r)],.011); tube(P,[st,(.4,s*.05,.5),(rx,s*.06,r)],.009); tube(P,[hd0,(-.41,s*.05,.58),(-.49,s*.05,.42),(fx,s*.05,r)],.012); tube(chrome,[(rx,s*.06,r),(.52,s*.06,.72)],.006,5)
    guard(P,fx,r,r+.045,20,165,.034); guard(P,rx,r,r+.045,-5,165,.034); rod(iron_,(.06,.045,.29),(.06,.06,.29),[(0,.09),(1,.09)],24); tube(blk,[(.06,.055,.375),(rx,.055,.37)],.006,5); tube(blk,[(.06,.055,.205),(rx,.055,.29)],.006,5)
    for s in(-1,1): tube(chrome,[(.06,s*.07,.29),(.06+s*.12,s*.08,.29-s*.09)],.011); pad(blk,(.06+s*.12,s*.13,.29-s*.09),(.04,.045,.014),6.)
    tube(chrome,[st,(.215,0,.88)],.013); pad(tan,(.23,0,.905),(.12,.065,.025),2.6); pad(tan,(.13,0,.905),(.09,.028,.02),2.6); tube(chrome,[hd1,(-.32,0,.98)],.014); tube(chrome,[(-.12,s_*.0-.27,1.0),(-.24,-.25,1.03),(-.32,-.08,1.),(-.32,.08,1.),(-.24,.25,1.03),(-.12,.27,1.0)] if (s_:=0)==0 else [],.012); [tube(blk,[(-.12,s*.27,1.0),(-.21,s*.255,1.022)],.018) for s in(-1,1)]
    tube(chrome,[(.34,-.05,.735),(.7,-.05,.735),(.7,.05,.735),(.34,.05,.735)],.007,5); pad(red,(.89,0,.52),(.014,.02,.03),4.); pad(refl,(-.43,0,.84),(.03,.04,.04),2.2)
    if basket:
        for z,g in((.8,.9),(.86,.94),(.92,.97),(.98,1.)): tube(wick,[(-.55+.13*g*sp(math.cos(q),.5),.17*g*sp(math.sin(q),.5),z) for q in np.linspace(0,2*math.pi,33)],.011,6)
        for q in np.linspace(0,2*math.pi,25)[:-1]: tube(wick,[(-.55+.117*sp(math.cos(q),.5),.153*sp(math.sin(q),.5),.79),(-.55+.13*sp(math.cos(q),.5),.17*sp(math.sin(q),.5),.985)],.007,5)
        pad(wick,(-.55,0,.792),(.115,.15,.008),5.)
    tube(chrome,[(.1,-.05,.27),(.16,-.2,.0)],.01)
def scoot(P):       # the wasp-waisted kind, with a step-through floor
    r=.17; fx,rx=-.62,.58; [tyre(x,r+.045,r,.047,mat=chrome,hub=.09) for x in(fx,rx)]; [rod(P,(x,-.03,r+.045),(x,.03,r+.045),[(0,.12),(1,.12)],24) for x in(fx,rx)]
    guard(P,fx,r+.045,r+.105,-5,185,.085,.012,26); tube(P,[(fx+.02,0,.34),(-.5,0,.62),(-.43,0,.93)],.032,12)
    G=[]       # leg shield flowing into the floor
    for t in np.linspace(0,1,22):
        if t<.62: u=t/.62; x=-.44-.10*(1-(1-u)**2)*0-.07*u+.0; z=.92-.6*u; w=.2+.05*math.sin(math.pi*min(1,u*1.05))
        elif t<.78: u=(t-.62)/.16; a=u*math.pi/2; x=-.51+.11*(1-math.cos(a)); z=.32-.10*math.sin(a); w=.2
        else: u=(t-.78)/.22; x=-.40+.45*u; z=.22; w=.2-.02*u
        cv=.075*max(0,1-t/.7); G.append([(x+cv*(y/w)**2 if w else x,y,z) for y in np.linspace(-w,w,13)])
    sheet(P,G,.016); tube(chrome,[(p[0][0],p[0][1],p[0][2]) for p in G[:17]],.009,6); tube(chrome,[(p[-1][0],p[-1][1],p[-1][2]) for p in G[:17]],.009,6); [tube(blk,[(-.36,y,.236),(.0,y,.236)],.008,5) for y in(-.12,-.06,.06,.12)]
    loft(P,[(.42,.24,.36,.11),(.43,.3,.42,.13),(.45,.42,.46,.14),(.44,.54,.44,.135),(.38,.64,.36,.12),(.33,.7,.28,.1)],28,2.6)
    for s in(-1,1): pad(P,(.5,s*.14,.42),(.3,.105,.165),2.5,K=17,M=30); pad(chrome,(.5,s*.243,.42),(.17,.006,.008),4.)
    pad(seatb,(.12,0,.745),(.13,.115,.05),3.); pad(seatb,(.42,0,.755),(.17,.12,.045),3.); pad(P,(-.445,0,.985),(.075,.09,.07),2.4,K=15,M=26); pad(refl,(-.515,0,.985),(.025,.058,.058),2.); rod(chrome,(-.525,0,.985),(-.5,0,.985),[(0,.06),(1,.066)],24)
    for s in(-1,1): tube(P,[(-.43,s*.05,1.),(-.4,s*.18,1.03)],.022); tube(blk,[(-.4,s*.18,1.03),(-.36,s*.31,1.035)],.022); tube(chrome,[(-.41,s*.2,1.04),(-.42,s*.25,1.2)],.006,5); rod(chrome,(-.415,s*.25,1.22),(-.4,s*.25,1.22),[(0,.05),(1,.055)],20); tube(chrome,[(-.44,s*.2,1.0),(-.45,s*.3,1.0)],.007,5)
    pad(red,(.895,0,.5),(.022,.05,.035),4.); pad(plate,(.9,0,.37),(.01,.075,.055),9.); tube(chrome,[(.7,0,.72),(.84,0,.7)],.01); tube(blk,[(.18,-.12,.2),(.14,-.24,.0)],.013); tube(iron_,[(.4,-.13,.17),(.75,-.14,.17)],.03,10)
def moto(P):        # a plain 1970s roadster
    r=.29; fx,rx=-.74,.62; [tyre(x,r+.035,r,.045,spokes=18,hub=.06) for x in(fx,rx)]
    for s in(-1,1): tube(chrome,[(fx,s*.075,.33),(-.5,s*.075,.86)],.02,10); tube(blk,[(fx+.05,s*.075,.44),(-.6,s*.075,.63)],.032,10); tube(iron_,[(.12,s*.09,.34),(rx,s*.08,.325)],.018); tube(chrome,[(rx-.02,s*.11,.36),(.42,s*.12,.7)],.025,10); tube(seatb,[(-.42,s*.03,.82),(-.3,s*.12,.36),(.1,s*.12,.27),(.3,s*.1,.45),(.36,s*.09,.7)],.017)
    guard(chrome,fx,.325,.365,35,150,.055,.01); guard(chrome,rx,.325,.365,15,140,.06,.01); loft(P,[(-.2,.7,.25,.09),(-.2,.76,.28,.13),(-.2,.84,.28,.14),(-.19,.9,.24,.115),(-.18,.925,.17,.07)],28,2.6); rod(chrome,(-.26,0,.925),(-.26,0,.945),[(0,.035),(1,.032)],18)
    pad(seatb,(.32,0,.8),(.32,.12,.05),3.4); pad(seatb,(.6,0,.83),(.07,.1,.05),2.6); pad(iron_,(-.1,0,.42),(.17,.13,.11),5.); [rod(iron_,(-.17+k*.0,0,.5+k*.024),(-.17+k*.0,0,.512+k*.024),[(0,.095),(1,.095)],20) for k in range(7)]; [pad(iron_,(-.02,s*.13,.4),(.09,.03,.08),2.6) for s in(-1,1)]
    for s in(-1,1): pad(P,(.2,s*.105,.58),(.11,.02,.09),4.); tube(chrome,[(-.22,s*.07,.56),(-.33,s*.13,.46),(-.26,s*.16,.28),(.1,s*.17,.26)],.02,10); rod(chrome,(.1,s*.17,.26),(.75,s*.18,.31),[(0,.022),(.12,.042),(.9,.045),(1,.035)],18); tube(chrome,[(-.46,0,.96),(-.46,s*.16,1.02),(-.38,s*.27,1.03)],.012); tube(blk,[(-.38,s*.27,1.03),(-.3,s*.36,1.02)],.018); tube(chrome,[(-.42,s*.22,1.04),(-.44,s*.27,1.16)],.006,5); rod(chrome,(-.45,s*.27,1.17),(-.435,s*.27,1.17),[(0,.045),(1,.05)],18); pad(amb,(-.56,s*.17,.84),(.02,.03,.03),2.2)
    rod(blk,(-.52,0,.87),(-.62,0,.87),[(0,.04),(.4,.08),(.95,.092),(1,.09)],24); pad(refl,(-.622,0,.87),(.02,.084,.084),2.); pad(red,(.93,0,.68),(.025,.05,.035),4.); pad(plate,(.95,0,.55),(.01,.08,.06),9.); tube(blk,[(.05,-.1,.27),(.0,-.28,.0)],.014)
for nm,fn in dict(bike=bike,scoot=scoot,moto=moto).items():
    BAG.clear(); before=set(bpy.data.objects); P=paintm(nm); fn(P); flush(False); M_=mathutils.Matrix.Rotation(math.radians(-7 if nm!='moto' else -6),4,'X')
    for o in [o for o in bpy.data.objects if o not in before]:
        o.data.transform(M_); o['car']=nm; o.name='CAR_'+nm+'_'+o.name
        if o.data.materials[0]==P: o['body']=1
bpy.ops.wm.save_as_mainfile(filepath=H_+'/twos.blend'); print('SHOT twos')
