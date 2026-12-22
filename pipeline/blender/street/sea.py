exec(open('/private/tmp/claude-502/s/977834780994/scratchpad/lab/props/mk.py').read()); sc=fresh(800,800,16); sc.cycles_curves.shape='THICK'; exec(open(S+'/lab/street/awnlib2.py').read()); R=np.random.default_rng(4)
x0,x1=-11.4,16.9
def fn(X,Y): return .5*np.sin(X*.9+Y*2.1)+.3*np.sin(X*2.3-Y*3.7+1)+.2*np.sin(X*5.1+Y*6.3+2)
# promenade slabs and wall
slab=[plain('ps%d'%i,tuple(k*c for c in (.42,.3,.235)),.95,.15,30,.4,.008) for i,k in enumerate((.86,1,1.1))]; wallm=plain('wm',(.5,.45,.36),.95,.15,14,.6,.02)
bk=bar(((x0),-10.6,-.95),(x1,-10.6,-.95),3.9,1.75,wallm,rc=.02)
for j in range(4):
    x=x0+.03+.4*(j%2)
    while x<x1-.3: w=min(U(.85,1.15),x1-.03-x); o=stick(w-.03,.88,.07,slab[int(U(0,3))],rc=.04,skew=.01); o.location=(x,-9.15-j*.92,-.05+U(-.008,.008)); x+=w
bar((x0,-12.45,.02),(x1,-12.45,.02),.34,.16,wallm,rc=.1)
for i in range(15): bar((x0+.4+i*1.98,-12.45,.05),(x0+.4+i*1.98,-12.45,.78),.07,.07,plain('rl',(.55,.53,.47),.7) if i==0 else bpy.data.materials['rl'],rc=.3)
rl=bpy.data.materials['rl']; bar((x0+.3,-12.45,.78),(x1-.3,-12.45,.78),.09,.06,rl,rc=.3); bar((x0+.3,-12.45,.42),(x1-.3,-12.45,.42),.05,.04,rl,rc=.3)
# shingle beach: real grit glued on a slope
def hb(X,Y): t=np.clip((-12.6-Y)/5.6,0,1); return -.78-.85*t**.9+.05*fn(X*.6,Y*.5)
xs,ys=np.linspace(x0,x1,220),np.linspace(-12.5,-18.6,60); XX,YY=np.meshgrid(xs,ys,indexing='ij'); g=grid(np.stack([XX,YY,hb(XX,YY)],-1),plain('bed',(.2,.18,.15),1,.1),flip=False,name='bed')
granules(g,85000,[(.17,.16,.15),(.3,.28,.25),(.42,.4,.35),(.25,.22,.19)],R,(.02,.055),.02)
# sea: a board painted in blues, brushed waves, a coat of varnish
ys=np.linspace(-16.9,-26,170); xs=np.linspace(x0,x1,460); XX,YY=np.meshgrid(xs,ys,indexing='ij'); d=np.clip((-16.9-YY)/9.1,0,1); edge=.35*np.sin(XX*.55)+.18*np.sin(XX*1.7+1); YY=YY+edge*(1-d)**4; wv=(np.abs(np.sin(YY*2.3+.7*np.sin(XX*.5)+.35*np.sin(XX*1.9)))**.7); Zz=-1.52+.085*wv*(.35+d)+.02*fn(XX*3,YY*3)*(.3+d)
s=grid(np.stack([XX,YY,Zz],-1),None or plain('tmp',(0,0,0)),np.stack([d,wv],-1),name='sea'); m=N('sea'); uv=m.n('ShaderNodeUVMap'); uv.uv_map='UVMap'; u,w=sepuv(m,uv.outputs[0]); oc=ocoord(m,(.55,3.2,1)); br=ns(m,oc,4,6,.7); c=m.ramp(m.math('ADD',u,m.math('MULTIPLY',m.math('SUBTRACT',br,.5),.42)),(.0,(.15,.24,.21)),(.16,(.035,.125,.145)),(.45,(.012,.062,.105)),(1,(.006,.026,.06)))
cr=m.ramp(m.math('ADD',m.math('MULTIPLY',w,.55),m.math('MULTIPLY',br,.75)),(.94,g3(0)),(1.,g3(.4))); c=m.mix(cr,c,(.4,.52,.5,1)); fo=m.ramp(m.math('ADD',u,m.math('MULTIPLY',m.math('SUBTRACT',ns(m,ocoord(m,(1,1,1)),7,5,.75),.5),.07)),(.008,g3(.95)),(.022,g3(0))); c=m.mix(fo,c,(.72,.7,.62,1)); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.42,Coat_Weight=.8,Coat_Roughness=.12); m.bump(br,.5,.02); s.data.materials.clear(); s.data.materials.append(m.m)
bm_=wood('basew',stain=(.3,.2,.14)); bar((x0,-25.95,-1.85),(x1,-25.95,-1.85),.2,.75,bm_,rc=.05); bar((x0+.05,-8.7,-1.98),(x0+.05,-26,-1.98),.1,.5,bm_,rc=.05); bar((x1-.05,-8.7,-1.98),(x1-.05,-26,-1.98),.1,.5,bm_,rc=.05)
# blue chairs
blue=wood('blue',paint=(.045,.15,.33),cover=.95); bi=plain('bi',(.04,.13,.3),.6,.3,40,.1,.003)
def chair():
    for s in (-1,1): wire([(s*.24,-.26,0),(s*.24,-.22,.3),(s*.24,-.2,.6),(s*.24,.1,.6),(s*.24,.24,.62)],.017,bi); wire([(s*.24,.3,0),(s*.24,.16,.36),(s*.24,.3,.98)],.017,bi); wire([(s*.24,-.2,.38),(s*.24,.16,.35)],.015,bi)
    for i in range(5): bar((-.25,-.2+i*.085,.395-i*.008),(.25,-.2+i*.085,.395-i*.008+U(-.004,.004)),.062,.02,blue)
    for i in range(4): bar((-.25,.185+i*.031,.5+i*.13),(.25,.185+i*.031,.5+i*.13+U(-.004,.004)),.02,.075,blue)
for x,y,a in ((-6.9,-11.2,.05),(-6.2,-11.15,-.08),(-5.45,-11.3,.12),(2.1,-11.2,-.05),(2.85,-11.25,.03),(8.4,-11.1,-.4),(-9.6,-11.3,.1)): group(new(chair),(x,y,-.01),a)
# beach umbrellas and towels
def brolly(x,y,c,t):
    z0=float(hb(np.array(x),np.array(y))); mt=cottonmat('br%g'%x,[float(q) for q in np.linspace(0,1,13)[:-1]],(.68,.63,.52),c,99); na=144; P=[];Q=[]
    for i in range(22):
        r_=i/21; P.append([]);Q.append([])
        for j in range(na+1): a=2*math.pi*j/na; k=(j%12)/12; q=1.05*(.02+.98*r_)*(1-.05*math.sin(math.pi*k)); P[-1].append((q*math.cos(a),q*math.sin(a),2.05-.42*r_**1.5-.035*r_*math.sin(math.pi*k))); Q[-1].append((j/na,r_))
    def mk(): grid(P,mt,Q,.008); lathe([(.028,-.1),(.028,2.08),(.035,2.1),(.001,2.14)],aspen,16)
    e=group(new(mk),(x,y,z0),U(0,3)); e.rotation_euler=(t,.05,U(0,3))
def towel(x,y,c,a):
    P=[[(u*.5*math.cos(a)-v*1.05*math.sin(a)+x,u*.5*math.sin(a)+v*1.05*math.cos(a)+y,0) for v in np.linspace(-.5,.5,30)] for u in np.linspace(-.5,.5,16)]; P=np.array(P); P[...,2]=hb(P[...,0],P[...,1])+.075+.012*np.sin(P[...,0]*9+P[...,1]*7); mt=cottonmat('tw%g'%x,[0,.14,.2,.8,.86],(.68,.63,.52),c,99); grid(P,mt,np.stack(np.meshgrid(np.linspace(0,1,30),np.linspace(0,1,16)),-1),.02)
brolly(-3.2,-14.3,(.42,.08,.05),.06); brolly(5.4,-14.6,(.05,.17,.3),-.05); brolly(10.9,-14.1,(.5,.33,.07),.08); towel(-2.3,-14.7,(.05,.17,.3),.15); towel(6.4,-14.9,(.45,.12,.08),-.2); towel(4.5,-15.2,(.5,.36,.1),.1)
bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=S+'/lab/street/parts/sea.blend'); print('SHOT saved sea')
