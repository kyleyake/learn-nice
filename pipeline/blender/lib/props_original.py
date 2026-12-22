exec(open('/private/tmp/claude-502/s/977834780994/scratchpad/lab/props/mk.py').read())
shots=sys.argv[sys.argv.index('--')+1].split(','); sc=fresh(1500,1000,48); sc.cycles_curves.shape='THICK'; e=enamel(); exec(open(P_+'awnlib.py').read())
steel=metal('steel',(.86,.86,.84),.36,.15); nickel=metal('nickel',(.62,.6,.55),.28,.5); brass=metal('brass',(.6,.42,.18),.3,.5)
def pl(n,c,**k): return plain(n,c,**{**dict(rough=.28,spec=.5,bump=.05,sss=.12,var=.08),**k})
# ---------- ground: card slabs on a baseboard, sandpaper road
gc=[kraft('gc%d'%i,tuple(k*c for c in (.36,.33,.285)),crinkle=.08) for i,k in enumerate((.85,1,1.1))]; edge=kraft('edge',(.42,.39,.33),crinkle=.2)
KY,KX=-4.0,5.3
for j in range(13):
    y=KY+.47+j*.95+.0; x=-13+.5*(j%2)
    while x<KX-.35:
        w=min(1.02+U(-.03,.03),KX-.3-x)
        if w>.06: o=stick(w-.025,.93,.05,gc[int(U(0,3))],rc=.03,rough=.0012,skew=.012); o.location=(x,y+.3,-.025+U(-.008,.004)); o.rotation_euler=(0,0,U(-.008,.008))
        x+=w
x=-13
while x<KX: w=min(U(1.9,2.4),KX-x); bar((x,KY+.12,-.03),(x+w-.03,KY+.12,-.03),.26,.1,edge,rc=.05); x+=w
y=KY+.3
while y<9: bar((KX-.13,y,-.03),(KX-.13,y+2.0,-.03),.26,.1,edge,rc=.05); y+=2.04
m=N('sand'); oc=ocoord(m,(1,1,1)); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=34; m.l(oc,v.inputs['Vector']); sv=m.n('ShaderNodeSeparateColor'); m.l(v.outputs['Color'],sv.inputs[0]); m.l(m.mix(1.,m.ramp(sv.outputs[0],(0,(.035,.036,.04)),(.75,(.085,.085,.088)),(.93,(.12,.12,.12)),(1,(.4,.39,.37))),m.ramp(ns(m,oc,1.2,4),(.3,g3(.75)),(.7,g3(1.2))),'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=.6); m.bump(v.outputs['Distance'],.8,-.018); plane(14,14,m.m,(0,0,-.13))
tape=kraft('tape',(.72,.68,.58),crinkle=.5)
for i in range(5): o=paperscrap(.42,1.75,tape,.0,.004); o.location=(1.2+i*.78,-5.35+U(-.03,.03),-.118); o.rotation_euler=(-math.pi/2,0,U(-.03,.03))
# ---------- the corner building: balsa, lolly sticks, stirrers
shopfront(-4.0); shopfront(-.95); A0=.47
for i in range(5): bar((.52,.35+i*.62,0),(.52,.35+i*.62,3.55+U(-.03,.03)),.6,.1,wallw,rc=.04,roll=math.pi/2)
bar((-5.5,.1,3.6),(.75,.1,3.6),.5,.1,birch,rc=.1)
cotton_awning(-4.0); cotton_awning(-.95,(.25,.075,.05),-1,.3,.5)
darkp=wood('darkp',paint=(.035,.06,.05),cover=.97); greenp=wood('greenp',paint=(.075,.125,.09),cover=.93); greyp=wood('greyp',axis=2,paint=(.05,.055,.06),cover=.98,chipat=.77); strip=wood('strip',(.64,.46,.28),(.4,.24,.12),stain=(.75,.66,.56)); ironp=plain('ironp',(.022,.026,.026),.5,.4,40,.25,.004); cream=plain('creamp',(.66,.6,.46),.75,.3,30,.3,.004); topm=plain('topm',(.52,.49,.42),.6,.35,20,.15,.004); terr=plain('terr',(.36,.15,.075),.92,.15,30,.5,.01,.2)
def sign(t,X,z,s):
    bar((X-1.0,-.12,z),(X+1.0,-.12,z+.012),.06,.4,darkp,rc=.08,bow=.002); w=.75*s
    for i,ch in enumerate(t):
        c=bpy.data.curves.new('s','FONT'); c.body=ch; c.size=s*U(.96,1.04); c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.002; c.offset=.004; c.font=bpy.data.fonts.load('/System/Library/Fonts/Supplemental/GillSans.ttc'); c.materials.append(cream); o=link(bpy.data.objects.new('s',c)); o.location=(X+(i-(len(t)-1)/2)*w,-.162,z+U(-.01,.01)+(.02 if ch=='É' else 0)); o.rotation_euler=(math.pi/2,U(-.03,.03),0)
sign('CAFÉ',-4.0,2.98,.32); sign('FLEURS',-.95,2.98,.3)
# ---------- flag: toothpick in a small block of wood, a scrap of painted cotton, tied with thread
fx,fy=1.95,-1.3; bar((fx-.24,fy,.07),(fx+.24,fy+.01,.07),.46,.14,strip,rc=.06); d=unit((math.sin(math.radians(2)),.01,1)); o=toothpick(aspen); aim(o,(fx,fy,.02),np.add((fx,fy,.02),d*3))
nu,nv=80,54; X0=np.zeros((nu,nv,3)); pn=np.zeros((nu,nv),bool); W_,H_=1.4,.93
for i in range(nu):
    for j in range(nv): u=i/(nu-1)*W_; s=j/(nv-1)*H_; pz=3.0-s; X0[i,j]=(fx+d[0]*pz+.045+u*.97,fy-.06*math.sin(u*4.2)+.012*math.sin(j*.3),pz-.03*u); pn[i,j]= i<=1
P=simcloth(X0,pn,24,bend=11,tension=40,mass=.12,damp=3); q=np.stack(np.meshgrid(np.linspace(0,1,nu),np.linspace(0,.93/2.36*2.36,nv),indexing='ij'),-1); fm=cottonmat('flag',[0,.335,.668],(.7,.65,.54),(0,0,0),99,((.045,.075,.19),(.68,.63,.52),(.33,.05,.045)),.012); grid(P,fm,q,.01)
fw=yarnmat('fw',(.6,.55,.45))
for zz in (2.95,2.52,2.1): t=np.linspace(0,2*math.pi*3,70); curves(np.stack([fx+d[0]*zz+.022+.075*np.cos(t),fy+.058*np.sin(t),zz+.03*t/19],-1)[None],.007,fw,'tie')
# ---------- lamp post: painted wire in a turned foot, a small globe
def lamppost(x,y,rz):
    lathe([(.001,0),(.2,0),(.205,.05),(.19,.09),(.13,.11),(.11,.2),(.085,.24),(.075,.42),(.09,.45),(.07,.49),(.001,.5)],greyp,48,wob=.008)
    wire([(0,0,.4),(.012,0,1.2),(-.008,.005,2.2),(.0,0,2.9),(.02,0,3.2),(.2,0,3.42),(.42,0,3.38),(.5,0,3.2),(.5,0,3.06)],.034,ironp); wire([(.0,0,2.55),(.12,0,2.72),(.3,0,2.95),(.3,0,3.15),(.18,0,3.18),(.16,0,3.06),(.23,0,3.03)],.014,ironp)
    lathe([(.04,1.5),(.06,1.51),(.06,1.55),(.04,1.56)],ironp,24); milk=plain('milk',(.74,.68,.55),.35,.5,30,.05,.002,.05,.4); r=.165; lathe([(r*math.sqrt(max(.03,1-(2*t-1)**2)),2.72+2*r*t) for t in np.linspace(0,1,30)],milk,64); return lathe([(.16,2.98),(.165,3.0),(.07,3.08),(.03,3.1)],ironp,40)
lp=new(lambda: lamppost(0,0,0))
for o in lp:
    if o.type=='MESH' and min(v.co.z for v in o.data.vertices)>2.6: o.location.x=.5
group(lp,(.8,-3.3,0),-.1)
# ---------- bistro set: bent wire, card discs
def disc(r,z,t,m_): return lathe([(.001,z),(r*.97,z),(r,z+t*.3),(r*.995,z+t*.8),(r*.97,z+t),(.001,z+t)],m_,56,wob=.006)
def cup(x,y,z): lathe([(.001,z),(.07,z+.004),(.078,z+.014),(.03,z+.012),(.034,z+.03),(.045,z+.07),(.04,z+.07),(.03,z+.03),(.001,z+.028)],cream,28).location=(x,y,0)
def table():
    disc(.4,.73,.045,topm); wire([(.405*math.cos(a),.405*math.sin(a),.745) for a in np.linspace(0,2*math.pi,24,endpoint=False)],.016,ironp,True)
    for i in range(3): a=i*2*math.pi/3+.4; c_,s_=math.cos(a),math.sin(a); wire([(c_*r,s_*r,z) for r,z in ((.33+U(-.01,.01),0),(.27,.1),(.05,.3),(.035,.42),(.08,.55),(.28,.7),(.3,.73))],.017,ironp)
    wire([(.05*math.cos(a),.05*math.sin(a),.37) for a in np.linspace(0,2*math.pi,12,endpoint=False)],.012,ironp,True); cup(-.15,-.1,.775); cup(.17,.08,.775)
def chair():
    k=lambda: U(-.01,.01); disc(.2,.44,.035,greenseat); wire([(.2*math.cos(a),.2*math.sin(a),.445) for a in np.linspace(0,2*math.pi,18,endpoint=False)],.014,ironp,True)
    wire([(-.2+k(),.24,0),(-.18,.2,.3),(-.175,.19,.5),(-.18,.24,.75),(-.15,.27,.93),(0,.28,.99+k()),(.15,.27,.93),(.18,.24,.75),(.175,.19,.5),(.18,.2,.3),(.2+k(),.24,0)],.015,ironp); wire([(-.09,.19,.47),(-.1,.23,.7),(-.06,.26,.83),(0,.265,.86),(.06,.26,.83),(.1,.23,.7),(.09,.19,.47)],.011,ironp)
    wire([(-.2,-.21+k(),0),(-.16,-.15,.36),(-.12,-.13,.44),(.12,-.13,.44),(.16,-.15,.36),(.2,-.21+k(),0)],.015,ironp)
greenseat=plain('seat',(.1,.16,.115),.7,.3,30,.2,.004)
for x,y,ch in ((-3.55,-2.45,((-.72,-.1,1.35),(.7,.15,-1.75))),(-1.3,-2.95,((-.7,-.05,1.45),(.62,-.2,-1.9)))):
    group(new(table),(x,y,0),U(0,2)); [group(new(chair),(x+a,y+b,0),c) for a,b,c in ch]
# ---------- parasol: cotton over split-wood ribs, a turned foot
def parasol(R=1.4,za=2.95,dz=.5):
    um=cottonmat('para',[0,.999],(.62,.53,.37),(.62,.53,.37),99); na,nr=192,30; P=[];Q=[]; pr=lambda r: -dz*(r/R)**1.15; dp=[.13+U(-.012,.012) for _ in range(8)]; dp[5]=.09
    for i in range(nr+7):
        r=R*(.03+.97*min(i,nr-1)/(nr-1)); dn=max(0,i-nr+1)/7; P.append([]);Q.append([])
        for j in range(na+1): a=2*math.pi*j/na; k=(j%(na//8))/(na//8); q=r*math.cos(math.pi/8)/math.cos((k-.5)*math.pi/4); z=pr(r)-.06*(r/R)**1.5*math.sin(math.pi*k)**.8-dn*(dp[(j%na)//(na//8)]*(.8+.35*math.sin(math.pi*k))); q-=.03*dn+.012*math.sin(a*17)*dn; P[-1].append((q*math.cos(a),q*math.sin(a),z)); Q[-1].append((q*math.cos(a)/2.4+.5,q*math.sin(a)+dn*.1))
    grid(P,um,Q,.011); f=lambda a,r,z:(r*math.cos(a),r*math.sin(a),z)
    for i in range(8): a=i*math.pi/4; bar(f(a,.05,pr(.05)-.03),f(a,R*.5,pr(R*.5)-.03),.045,.028,strip); bar(f(a,R*.5,pr(R*.5)-.03),f(a,R*.985,pr(R*.985)-.03),.045,.028,strip); bar(f(a,.07,-.95),f(a,R*.55,pr(R*.55)-.055),.035,.022,strip)
    lathe([(.05,-1.02),(.1,-1.02),(.1,-.9),(.05,-.9)],strip,32); lathe([(.05,-.02),(.07,-.01),(.05,.03),(.055,.07),(.04,.12),(.001,.13)],strip,28); lathe([(.05,-za),(.05,0)],strip,24)
g_=group(new(parasol),(-5.3,-2.3,2.95),.3); g_.rotation_euler=(.02,-.025,.3); o=lathe([(.001,0),(.36,0),(.37,.05),(.35,.1),(.13,.12),(.11,.26),(.001,.27)],greyp,56,wob=.008); bpy.context.view_layer.update(); ft=g_.matrix_world@V((0,0,-2.85)); o.location=(ft.x,ft.y,0)
# ---------- slatted bench
def bench():
    for i in range(4): bar((-1.0+U(-.02,.02),-.22+i*.135,.45),(1.0+U(-.02,.02),-.22+i*.135,.45+U(-.004,.004)),.11,.04,greenp,rc=.12)
    for i in range(2): bar((-1.0,.33+i*.05,.64+i*.18),(1.0,.33+i*.05,.64+i*.18+(.025 if i else 0)),.035,.12,greenp,rc=.12)
    for s in (-.78,.78): bar((s,-.22,0),(s,-.2,.43),.08,.07,strip); bar((s,.2,0),(s,.42,.95),.08,.05,strip); bar((s,-.27,.39),(s,.3,.39),.07,.07,strip)
group(new(bench),(-.75,-1.0,0),.03)
# ---------- pots of fired clay, a planter of wood strip, foam shrubs
def shrub(x,y,z,r,seed): 
    R=np.random.default_rng(seed); o=lump('sh%d'%seed,[(R.normal()*r*.35,R.normal()*r*.35,z+r*.75+R.normal()*r*.3,r*R.uniform(.45,.7),.95) for _ in range(9)],.09,4.,.03); granules(o,26000,[(.035,.055,.02),(.065,.095,.032),(.1,.135,.05),(.16,.18,.075)],R,(.009,.02),.08,True); k=bpy.context.scene.collection.objects[-1]
    for q in (o,k): q.location=(x,y,0)
def pot(x,y,s): lathe([(.001,0),(.2*s,0),(.21*s,.02),(.29*s,.42*s),(.33*s,.425*s),(.335*s,.53*s),(.3*s,.54*s),(.28*s,.46*s),(.001,.45*s)],terr,56,wob=.012).location=(x,y,0)
for x,y,s,k in ((-2.47,-.62,1.25,1),(.66,-.62,1.25,2),(1.02,-.95,.85,3)): pot(x,y,s); shrub(x,y,.42*s,.36*s,k)
def planter():
    for i in range(3): z=.1+i*.15; [bar((-.7,s*.24,z),(.7,s*.24,z+U(-.006,.006)),.04,.135,strip) for s in (-1,1)]; [bar((s*.7,-.24,z),(s*.7,.24,z),.04,.135,strip) for s in (-1,1)]
    for a in (-1,1):
        for b_ in (-1,1): bar((a*.71,b_*.26,0),(a*.71,b_*.26,.52),.08,.08,strip)
    disc(.0,.0,.01,terr); grid([[(-.68,-.22,.42),(-.68,.22,.42)],[(.68,-.22,.42),(.68,.22,.42)]],plain('soil',(.05,.035,.025),1.,.1,50,.8,.02))
group(new(planter),(4.35,-1.2,0),1.5)
for i,yy in enumerate((-1.62,-1.2,-.78)): shrub(4.35,yy,.36,.27,10+i)
# ---------- turned bollards along the kerb, one a little out of line
for i,x in enumerate((1.5,2.45,3.4,4.35)):
    o=lathe([(.001,-.02),(.1,-.02),(.105,.06),(.085,.09),(.08,.5),(.098,.53),(.098,.57),(.07,.6),(.085,.65),(.088,.7),(.07,.76),(.03,.79),(.001,.795)],greyp,40,wob=.012); put(o,(x+U(-.02,.02),KY+.45,0),U(0,3),.05 if i==2 else 0,.0)
# ---------- trestle and crates of fruit rolled from clay
def crate(cx,cy,z,rz,col,W_=.62,D=.42,H=.24):
    def mk():
        for s in (-1,1):
            for i in range(2): bar((-W_/2,s*D/2,.07+i*.12),(W_/2,s*D/2,.07+i*.12+U(-.004,.004)),.025,.095,strip); bar((s*W_/2,-D/2,.07+i*.12),(s*W_/2,D/2,.07+i*.12),.025,.095,strip)
            for t in (-1,1): bar((s*(W_/2-.03),t*(D/2-.03),0),(s*(W_/2-.03),t*(D/2-.03),H+.02),.05,.05,strip)
        for i in range(4): bar((-W_/2,-D/2+.06+i*.1,.02),(W_/2,-D/2+.06+i*.1,.02),.085,.025,strip)
        if col is None: return
        mt_=plain('fruit%g'%col[0],col,.6,.35,40,.3,.004,.15); r=.05; R=np.random.default_rng(int(col[0]*1000)); nx_,ny=int((W_-.05)/(2*r)),int((D-.05)/(2*r))
        for lay in range(2):
            for i in range(nx_-lay):
                for j in range(ny-lay):
                    if lay and R.random()<.2: continue
                    bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,radius=r*R.uniform(.9,1.06),location=(-W_/2+.04+(W_-.08)*(i+.5+.5*lay)/nx_+R.normal()*.006,-D/2+.04+(D-.08)*(j+.5+.5*lay)/ny+R.normal()*.006,.14+r+lay*.075),rotation=tuple(R.uniform(0,3,3))); o=bpy.context.object; o.scale=(1,1,.93 if col[1]<.35 else 1.2); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.materials.append(mt_)
    group(new(mk),(cx,cy,z),rz)
def trestle():
    for i in range(4): bar((-1.05+U(-.02,.02),-.33+i*.215,.72),(1.05+U(-.02,.02),-.33+i*.215,.72),.2,.045,strip)
    for s in (-.8,.8): bar((s,-.42,0),(s,-.08,.69),.06,.06,strip); bar((s,.42,0),(s,.08,.69),.06,.06,strip); bar((s,-.32,.25),(s,.32,.25),.05,.05,strip); bar((s,-.35,.67),(s,.35,.67),.06,.06,strip)
sx,sy=2.75,-2.35; group(new(trestle),(sx,sy,0),.05)
for (a,z,rz,col,b_) in ((-.7,.745,.08,(.5,.2,.035),0),(.0,.745,.03,(.52,.4,.07),.02),(.7,.745,.1,(.27,.045,.035),0)): crate(sx+a,sy+b_+a*.05,z,rz,col)
crate(4.35,-2.45,0,.35,None); crate(4.33,-2.43,.27,.22,(.17,.2,.05))
# ---------- people, light
figure('n_waiter',(-2.55,-1.6,.005),14,e); figure('n_dress2',(1.62,-2.5,.005),35,e)
bk=N('dark'); bk.set(Base_Color=(.014,.012,.01,1),Roughness=1,Specular_IOR_Level=0); plane(60,30,bk.m,(0,14,0),(math.pi/2,0,0))
lamp((0,-1.5,1.4),21000); sc.view_settings.exposure=-.35
if 'wide' in shots: cam((1.8,-15.6,5.0),(-.45,-1.6,1.35),45,.5,(0,-2.6,1.2)); shot(P_+'props.jpg')
if 'close' in shots: cam((3.0,-9.8,3.0),(1.75,-2.0,1.3),44,.6,(2.0,-2.3,1.2)); shot(P_+'props_close.jpg')
if 'cafe' in shots: cam((-1.4,-9.4,2.9),(-3.3,-2.0,1.35),44,.6,(-3.2,-2.4,1.0)); shot(P_+'props_close2.jpg')
