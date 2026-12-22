# the floor of one street, in that street's own materials, and everything standing on it
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); KEY=os.path.basename(H_); sys.path.insert(0,H_); src=open(H_+'/../../ground.py').read(); cut=lambda a,b:src[src.index(a):src.index(b)]
exec(cut('import os,sys','def gm(').replace("__file__","H_+'/x'")); exec(cut('def poly(','def asphalt()'))
CF=PLN['cfg']; hw=CF['hw']; LN=PLN['L']; XC=[x[0] for i,x in enumerate(PLN['X']) if not any(abs(x[0]-y[0])<3 for y in PLN['X'][:i])]
TH=dict(hugo=dict(tar=((.125,.12,.112),(.2,.193,.18)),kerb=(.56,.5,.38)),rivoli=dict(tar=((.045,.047,.052),(.085,.087,.092)),kerb=(.42,.41,.39)),congres=dict(tar=((.1,.105,.115),(.165,.17,.18)),kerb=(.5,.49,.46)))[KEY]
t_=cut('def asphalt()','def paving()').replace('(.085,.083,.08)',str(TH['tar'][0])).replace('(.15,.146,.138)',str(TH['tar'][1])); exec(t_); exec(t_.replace('def asphalt()','def redtar(A,B)').replace(str(TH['tar'][0]),'A').replace(str(TH['tar'][1]),'B').replace("N('asphalt')","N('redtar')"))
def slabs(c1,c2,w,h,off,mort,mc,warp=.06,vary=(.84,1.1)):
    m=N('slabs'); pos=m.n('ShaderNodeNewGeometry').outputs['Position']; mp=m.n('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,-hd(60)); m.l(pos,mp.inputs[0]); co=mp.outputs[0]; no=lambda sc,d=5,r=.6:grain(m,(sc,sc,sc),d,r,co)
    k=m.n('ShaderNodeTexBrick'); k.offset=off; [setattr(k.inputs[a],'default_value',b) for a,b in(('Scale',1),('Brick Width',w),('Row Height',h),('Mortar Size',mort),('Mortar Smooth',.25),('Color1',(vary[0],)*3+(1,)),('Color2',(vary[1],)*3+(1,)),('Mortar',(*mc,1)))]; wv=m.n('ShaderNodeVectorMath',operation='MULTIPLY_ADD'); wn=m.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=.5; m.l(co,wn.inputs['Vector']); m.l(wn.outputs[1],wv.inputs[0]); wv.inputs[1].default_value=(warp,warp,0); m.l(co,wv.inputs[2]); m.l(wv.outputs[0],k.inputs['Vector'])
    c=m.mix(1.,m.ramp(no(.2,4),(.3,c1),(.7,c2)),k.outputs[0],'MULTIPLY'); c=m.mix(1.,c,m.ramp(no(1.6,6,.7),(.3,(.78,.77,.75)),(.65,(1.08,)*3)),'MULTIPLY'); c=m.mix(1.,c,m.ramp(no(45,3),(.3,(.86,)*3),(.7,(1.08,)*3)),'MULTIPLY'); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.9,Specular_IOR_Level=.25); m.bump(k.outputs[1],-.5,.012,m.bump(no(40,4),.3,.008)); return m.m
pv={'hugo':lambda:slabs((.52,.43,.29),(.68,.58,.42),.95,.6,.5,.009,(.5,.44,.34)),'rivoli':lambda:redtar((.25,.085,.055),(.37,.145,.1)),'congres':lambda:slabs((.4,.4,.385),(.52,.515,.49),2.4,1.6,0.,.018,(.42,.42,.41),.02,(.95,1.04))}[KEY]()
poly('road',PLN['base'],-1.2,0,asphalt()); poly('pave',PLN['pave'],-.1,.13,pv); bd=poly('board',PLN['base'],-1.24,-.16,flat('board',(.05,.032,.022),.6,use=False)); bd.data.offset=.15
exec(cut('from mathutils import geometry\ndef inp','for q in PLN')); KC=TH['kerb']; exec(cut("for q in PLN['road']:",'def paint(').replace('(.5*g,.475*g,.42*g)','(KC[0]*g,KC[1]*g,KC[2]*g)').replace("inp(PLN['pave'],*(m+nn*.2*sd)[:2])","inp(PLN['pave'],*(m+nn*.2*sd)[:2])")); exec(cut('def paint(','XD={n_'))
fl=lambda c,h,u,v,z=.006:A3(math.cos(h)*u-math.sin(h)*v+c[0],math.sin(h)*u+math.cos(h)*v+c[1],c[2]+z)
inb=lambda s,o:inp(PLN['bu'],*at(s,o)[:2]); clear=lambda s,m=11:3<s<LN-3 and all(abs(s-x)>m for x in XC); zc=lambda s,o,z=.13:at(s,o,z); rg=random.Random(3)
onp=lambda s,o:inp(PLN['pave'],*at(s,o)[:2])
# zebra each side of every crossing
for x in XC:
    for d in(-9.5,9.5):
        if 3<x+d<LN-3: [quad(line,at(x+d,o),hd(x+d),[(-1.4,-.26),(1.4,-.26),(1.4,.26),(-1.4,.26)]) for o in np.arange(-hw+.55,hw-.3,1.02)]
def dash(o,l,gap,w=.11,m=13,col=(1,1,1),z=0.): [bar(line,at(s,o,z),hd(s),(-l/2,0),(l/2,0),w,col) for s in np.arange(3,LN-3,l+gap) if clear(s,m)]
def lamp_globe(s,o):
    b=zc(s,o); tan=U(at(s+.5,o)-at(s-.5,o)); turned(iron,b,b+A3(0,0,5.2),[(0,.2),(.03,.2),(.05,.13),(.16,.12),(.18,.07),(.95,.05),(1,.03)],M=14)
    for e in(-1,1): q=[b+A3(0,0,z)+tan*e*x for x,z in((0,4.7),(.3,4.95),(.62,4.95),(.7,4.75))]; tube(iron,q,.028,7); turned(iron,q[-1]+A3(0,0,.03),q[-1]-A3(0,0,.08),[(0,.05),(1,.13)],M=12); blob(milk,q[-1]-A3(0,0,.27),.21,n=.01)
def lantern(s,o):       # bracketed out from the wall
    sg=np.sign(o); n_=U(at(s,0)-at(s,sg)); w=at(s,o,4.7); q=[w,w+n_*.35+A3(0,0,.22),w+n_*.8+A3(0,0,.2),w+n_*.95]; tube(iron,q,.03,7); tube(iron,[w-A3(0,0,.5),w+n_*.4+A3(0,0,.1)],.02,6); c=q[-1]; turned(iron,c+A3(0,0,.02),c-A3(0,0,.12),[(0,.04),(1,.22)],M=6); turned(milk,c-A3(0,0,.12),c-A3(0,0,.55),[(0,.18),(1,.11)],M=6); turned(iron,c-A3(0,0,.55),c-A3(0,0,.6),[(0,.12),(1,.07)],M=6)
def post_modern(s,o):
    n_=U(at(s,0)-at(s,np.sign(o))); b=zc(s,o); g_=flat('greypost',(.3,.33,.34),.4,use=False,Metallic=.3); turned(g_,b,b+A3(0,0,8.4),[(0,.1),(1,.05)],M=12); tube(g_,[b+A3(0,0,8.3),b+A3(0,0,8.55)+n_*.8,b+A3(0,0,8.6)+n_*1.9],.035,7); stick(g_,b+A3(0,0,8.58)+n_*1.7,b+A3(0,0,8.62)+n_*2.6,.3,.09,(0,0,1),j=0)
def rails(s0,s1,o,hwall,hr,wc,sp=.14):
    s=s0
    while s<s1-.1:
        e=min(s+2.4,s1); a,b=zc(s,o),zc(e,o); [stick(wall,a+A3(0,0,z),b+A3(0,0,z),w,h,(0,0,1),wash=(*wc,1)) for z,h,w in((hwall/2,hwall,.28),(hwall+.04,.1,.38))]
        for t in np.arange(0,1,sp/2.4): p=a+(b-a)*t; tube(rail_,[p+A3(0,0,hwall),p+A3(0,0,hwall+hr)],.015,5); hr>.9 and turned(rail_,p+A3(0,0,hwall+hr),p+A3(0,0,hwall+hr+.12),[(0,.026),(1,.004)],M=5)
        for z in(.15,hr-.12): tube(rail_,[a+A3(0,0,hwall+z),b+A3(0,0,hwall+z)],.022,5)
        a_=zc(s,o); stick(wall,a_,a_+A3(0,0,hwall+hr+.15),.36,.36,(0,1,0),wash=(*wc,1)) if hr>.9 and int(s/2.4)%2==0 else None; s=e
PLC=[]     # what is planted: kind, s, off, scale, spin
if KEY=='hugo':
    dash(0,1.6,2.4,.14); [dash(sd*(hw-2.15),.5,.5,.1) for sd in(-1,1)]; grille=castiron
    for i,s in enumerate(np.arange(5,LN,9.)):
        for sd in(-1,1):
            o=sd*7.1
            if not(clear(s,8.5) and onp(s,o)): continue
            c=zc(s,o,.0); h=hd(s); quad(patchm,c,h,[(-.75,-.75),(.75,-.75),(.75,.75),(-.75,.75)],(.7,.5,.32),.137); [bar(iron,c,h,(x,-.72),(x,.72),.035,z=.141) for x in np.linspace(-.72,.72,11)]; [quad(iron,c,h,q,z=.1395) for q in([(-.8,-.8),(.8,-.8),(.8,-.72),(-.8,-.72)],[(-.8,.72),(.8,.72),(.8,.8),(-.8,.8)])]; PLC.append(['plane'+'ab'[(i+(sd>0))%2],float(s),o,rg.uniform(.8,1.16),rg.uniform(0,6.3)])
        if clear(s+4.5,9) and i%2==0: [lamp_globe(s+4.5,sd*6.5) for sd in(-1,1)]
        if clear(s+4.5,9) and i%2==1:      # benches, backs to the gardens
            for sd in(-1,1):
                P=lambda u,v,z:zc(s+4.5+u,sd*(9.6+v),.13+z); [stick(gr_,P(-.9,v,z),P(.9,v,z),.09,.035,n,j=.2) for gr_ in[flat('benchg',(.05,.13,.075),.45,use=False)] for v,z,n in((-.2,.45,(0,0,1)),(-.08,.46,(0,0,1)),(.04,.46,(0,0,1)),(.2,.62,(0,1,0)),(.23,.76,(0,1,0)),(.26,.9,(0,1,0)))]; [tube(iron,[P(u,-.2,0),P(u,-.22,.44),P(u,.1,.44),P(u,.27,.95)],.024,6) for u in(-.75,.75)]; [tube(iron,[P(u,.12,.44),P(u,.24,0)],.024,6) for u in(-.75,.75)]
    for sd in(-1,1):       # front gardens behind railings
        run=None
        for s in np.r_[np.arange(2,LN-2,.6),LN]:
            ok=s<LN-2 and onp(s,sd*11.6) and onp(s,sd*13.2) and clear(s,13) and not inb(s,sd*12.4)
            if ok and run is None: run=s
            if not ok and run is not None:
                if s-run>4:
                    x=run
                    while x<s-3: y=min(x+13,s); rails(x,y-1.6,sd*11.6,.55,1.15,(.6,.54,.42)); [PLC.append(['hedge',float(u),sd*12.35,1.1,rg.uniform(-.06,.06)]) for u in np.arange(x+1.4,y-2.4,2.9)]; rg.random()<.75 and PLC.append(['palm',float(x+rg.uniform(3,9)),sd*14.2,rg.uniform(1.,1.35),rg.uniform(0,6)]); rg.random()<.8 and PLC.append(['brush',float(x+rg.uniform(2,10)),sd*14.,rg.uniform(1.,1.4),rg.uniform(0,6)]); x=y
                run=None
if KEY=='rivoli':
    [dash(sd*(hw-1.95),.5,.5,.1) for sd in(-1,1)]; [bar(line,at(s,sd*(hw-.95)),hd(s),(0,-1.),(0,1.),.1) for s in np.arange(4,LN-4,5.4) for sd in(-1,1) if clear(s,13)]
    for _ in range(30):      # the red tar has been opened and closed again, never the same red
        s=rg.uniform(3,LN-3); sd=rg.choice((-1,1)); a_,b_=rg.uniform(.8,3.5),rg.uniform(.35,.8); o=sd*(hw+rg.uniform(.7,1.7)); all(onp(s+e*a_/2,o+f*b_/2) for e in(-1,1) for f in(-1,1)) and clear(s,9) and quad(patchm,at(s,o,0),hd(s),[(-a_/2,-b_/2),(a_/2,-b_/2),(a_/2,b_/2),(-a_/2,b_/2)],z=.134) if rg.random()<.45 else None
    for i,s in enumerate(np.arange(7,LN,13)):
        for sd in(-1,1):
            f=next((o for o in np.arange(4.6,9,.05) if inb(s,sd*o)),None); f and clear(s,6) and (i+(sd>0))%2==0 and lantern(s,sd*(f+.02))
    [turned(iron,p,p+A3(0,0,1.),[(0,.05),(.86,.05),(.87,.062),(.96,.062),(1,.03)],M=10) for x in XC for d in np.r_[np.arange(-14,-6,1.3),np.arange(6,14,1.3)] for sd in(-1,1) if onp(x+d,sd*(hw+.35)) for p in[zc(x+d,sd*(hw+.35))]]
if KEY=='congres':
    red=redtar((.27,.07,.045),(.4,.125,.085)); tk=-hw+1.2; dash(hw-2.05,.5,.5,.1); K=[s for s in np.arange(2,LN-2,1.)]
    for a in K:       # the cycle track, its own colour the whole way, and a kerb to keep the cars off it
        if a+1<LN-2: V_=[at(a,tk-1.2,.007),at(a+1,tk-1.2,.007),at(a+1,tk+1.2,.007),at(a,tk+1.2,.007)]; bag(red).add(V_,[(0,1,2,3)],np.array(V_),(1,1,1,1),NOW,(.5,.5,0))
        if clear(a,13): c=at(a+.5,tk+1.42); h=hd(a); w=.16; stick(stone,fl(c,h,-.49,0,.07),fl(c,h,.49,0,.07),.32,.15,(0,0,1),wash=(.56,.54,.49,1),j=.3)
    dash(tk,.9,1.8,.09,10,z=.014); [bike(at(s,tk+e,.014),hd(s)+(math.pi/2 if e>0 else -math.pi/2),.62) for s in np.arange(9,LN,17) if clear(s,11) for e in(-.6,.6)]; [arrow(at(s+3,tk+e,.014),hd(s)+(0 if e>0 else math.pi),.5) for s in np.arange(9,LN,17) if clear(s+3,11) for e in(-.6,.6)]
    [post_modern(s,(hw+.55)) for s in np.arange(23,LN,21) if clear(s,8)]
    for sd in(-1,1):        # gardens over a wall, limes clipped square
        run=None
        for s in np.r_[np.arange(2,LN-2,.5),LN]:
            ok=s<LN-2 and onp(s,sd*6.6) and onp(s,sd*9.4) and clear(s,7) and not inb(s,sd*7.) and not inb(s,sd*8.8)
            if ok and run is None: run=s
            if not ok and run is not None:
                if s-run>3: rails(run,s,sd*6.7,1.15,.75,(.55,.52,.46)); [PLC.append(['clipped',float(u),sd*8.1,1.,0.]) for u in np.arange(run+1.5,s-1,2.75)]
                run=None
[arrow(at(x+15,(-hw/2 if KEY=='hugo' else .4 if KEY=='rivoli' else .75)),hd(x+15),.95) for x in XC if 8<x+15<LN-8]
for s in np.arange(6,LN-4,16): cover(at(s+rg.uniform(-3,3),rg.choice((-.7,.7))),hd(s))
for x in XC:
    for d in(-9.5,9.5):
        for sd in(-1,1):
            if onp(x+d,sd*(hw+.6)): c=at(x+d,sd*(hw+.6),0); [quad(white,c,hd(x+d),[(u-.27,-.27),(u+.27,-.27),(u+.27,.27),(u-.27,.27)],(.66,.64,.58),.136) for u in np.arange(-1.2,1.3,.58)]
for s,sd in((21,1),(58,-1),(110,1),(150,-1)):
    if s<LN and clear(s,6): c=zc(s,sd*(hw+.6)); turned(iron,c,c+A3(0,0,.9),[(0,.2),(.1,.22),(.9,.25),(1,.25)],M=14)
json.dump(PLC,open(H_+'/plants.json','w')); flush(False); bpy.ops.wm.save_as_mainfile(filepath=H_+'/ground.blend'); print('SHOT ground',KEY,len(PLC))
