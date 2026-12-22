S='/private/tmp/claude-502/s/977834780994/scratchpad'
def edit(src,dst,reps):
    t=open(src).read()
    for a,b,*c in reps:
        assert a in t,(src,a[:70]); t=t.replace(a,b,*c)
    open(dst,'w').write(t)
edit(S+'/lab/houses/hand.py','hand2.py',[
 ("import random\n","import random\nMIR=int(os.environ.get('MIR',1)); EX=float(os.environ.get('EX',0))\n",1),
 ("(lean(v) if ln else v).tolist(),[],b.f)","((lean(v) if ln else v)*A3(MIR,1,1)).tolist(),[],b.f if MIR>0 else [q[::-1] for q in b.f])"),
 ("X=x+k-(w/2 if cx else 0)","X=MIR*x+k-(w/2 if cx else 0)"),
 ("(.3,(.8,.79,.76)),(.7,(1.15,1.14,1.12))","(.28,(.66,.65,.62)),(.72,(1.24,1.22,1.18))"),("(.3,(.88,.87,.85)),(.68,(1.08,)*3)","(.3,(.8,.79,.77)),(.68,(1.12,)*3)"),
 ("m.bump(tr,.6,.03)","m.bump(tr,.9,.055)"),(".011*sn(a*.9+f*.4,seed)+.009*sn(f*1.3-a*.3,seed+1)",".02*sn(a*.9+f*.4,seed)+.017*sn(f*1.3-a*.3,seed+1)"),
 ("WIN=[(b,3.98,6.0) for b in(-2.2,0,2.2)]+[(b,7.2,8.85) for b in(-2.2,0,2.2)]","WIN=[(b,3.98,6.0) for b in(-2.2,0,2.2)]+[(b,7.2,8.85) for b in(-2.2,0,2.2)]+([(b,9.72,11.25) for b in(-2.2,0,2.2)] if EX else [])")])
t=open(S+'/lab/houses/B.py').read()
t=t[:t.index("# pavement: grey board slabs")]
def r(a,b,n=-1):
    global t; assert a in t,a[:70]; t=t.replace(a,b,n)
r("from hand import *","from hand2 import *\nEV=os.environ.get; tup=lambda k,d: tuple(float(x) for x in EV(k,d).split(','))"); r("which=sys.argv[sys.argv.index('--')+1].split(','); studio(1200,1440,int(os.environ.get('SPP',48)))","studio(800,800,16); R=np.random.default_rng(int(EV('SEED','11'))); random.seed(int(EV('SEED','11')))\nimport hand2; hand2.R=R")
r("ROSE=(.5,.265,.165)","ROSE=tup('WALL','.5,.265,.165')"); r("GRN=(.085,.2,.13)","GRN=tup('SHUT','.085,.2,.13')"); r("BLUE=(.07,.16,.27)","BLUE=tup('SHOPC','.07,.16,.27')")
r("skim(pl,-3.5,3.5,3.55,9.6,","skim(pl,-3.5,3.5,3.55,9.6+EX,"); r("F_,7,6.05,","F_,7,6.05+EX,"); r("2.3,9.5,","2.3,9.5+EX,"); r("for i in range(12): w=.42","for i in range(12+int(EX/.455)): w=.42")
r("ledge(-3.6,3.6,9.42,","if EX: ledge(-3.56,3.56,9.3,.12,2)\nledge(-3.6,3.6,9.42+EX,"); r("3.7,9.59,","3.7,9.59+EX,"); r("3.8,9.76,","3.8,9.76+EX,"); r("x+.07,9.22,9.42,","x+.07,9.22+EX,9.42+EX,")
r("-.4,9.93)","-.4,9.93+EX)"); r("-.62,9.96)","-.62,9.96+EX)"); r("1.75,11.36)","1.75,11.36+EX)"); r("1.0,10.95)","1.0,10.95+EX)"); r(".62,11.76)",".62,11.76+EX)"); r("1,11.76)","1,11.76+EX)"); r("1,12.0)","1,12.0+EX)")
r("(4,-1) else","tuple(int(q) for q in EV('CROOK','4,-1').split(',')) else")
r("balcony: card slab","balcony\nif int(EV('BALC','1')): exec('''# card slab",1); r("# roof: canal tiles","''')\n# roof: canal tiles",1)
# windows: a brown room behind the glass, wider curtains, one or two rooms with a light left on
r("w=OW; stick(dark,(x,.9,z0-.1),(x,.9,z1+.1),1.3,.02,j=0)","w=OW; stick(litm if str(i) in EV('LIT','4').split(',') else room,(x,.9,z0-.1),(x,.9,z1+.1),1.3,.02,j=0)"); r("(x+(-w/2 if s<0 else w/2-.3),.4,z0),X,Z,F_,.3+.04*(i%2)","(x+(-w/2 if s<0 else w/2-CW[i%4]),.4,z0),X,Z,F_,CW[i%4]")
r("ROSE=tup","CW=(.3,.36,.24,.33); room=flat('room',(.2,.13,.075),1,use=False); litn=N('lit'); litn.set(Base_Color=(.5,.3,.12,1),Emission_Color=(1,.55,.2,1),Emission_Strength=1.6); litm=litn.m\nROSE=tup",1)
r("text('MERCERIE'","text(EV('SIGN','MERCERIE')")
# one patch where the filler was put on twice
r("g=[(DOOR[0]+3.55","layer(pl,(UR(-3.,-.5),-.012,6.12),X,Z,F_,UR(.7,1.2),.3,lambda a,f:.006*sn(a*2,1.),.02,(),(*[c*1.12 for c in ROSE],1),.1,.06,9.,edgewob=.05)\ng=[(DOOR[0]+3.55",1)
r("for zz in(z0+.02,1.70):      # bolts","if EV('KIND')=='cafe':\n  for zz in(z0+.02,1.70):\n    x=x0+.2\n    while x<x1-.2: h=UR(.42,.6); q=UR(.055,.07); turned(btn,(x,.25+G(.03),zz),(x,.25,zz+h),[(0,q),(.55,q),(.7,q*.4),(1,q*.35)],tint=random.choice([(.05,.1,.05),(.12,.05,.02),(.35,.3,.18),(.2,.03,.03)]),smooth=True); x+=UR(.17,.3)\nelse:\n for zz in(z0+.02,1.70):      # bolts")
t+="\nflush(); [o.select_set(False) for o in bpy.data.objects]; bpy.ops.wm.save_as_mainfile(filepath='%s/lab/street/parts/'+EV('NAME')+'.blend'); print('SHOT saved',EV('NAME'),len(bpy.data.objects))\n"%S
open('house.py','w').write(t)
# props
p=open(S+'/lab/props/props.py').read().split('\n# ---------- '); sec={q.split('\n')[0]:q for q in p}
keep=[q for q in p[1:] if not q.startswith(('ground','people','flag'))]; flag=next(q for q in p if q.startswith('flag'))
out=[]
for q in keep:
    L=['# '+q.split('\n')[0]]
    for l in q.split('\n')[1:]:
        if q.startswith('the corner') and not (l.startswith('darkp=')): continue
        if l.startswith(('group(lp','for x,y,ch','g_=group(new(parasol','group(new(','for x,y,s,k in','for i,yy in','for i,x in enumerate((1.5','    o=lathe([(.001,-.02)','sx,sy=','for (a,z,rz,col,b_)','crate(4')): continue
        L.append(l)
    out.append('\n'.join(L))
head=p[0].split('\n'); head='\n'.join(l for l in head if 'shots=' not in l).replace('sc=fresh','sc=fresh')
P='''exec(open('%s/lab/props/mk.py').read()); sc=fresh(800,800,16); sc.cycles_curves.shape='THICK'; exec(open(P_+'awnlib.py').read())
def pl(n,c,**k): return plain(n,c,**{**dict(rough=.28,spec=.5,bump=.05,sss=.12,var=.08),**k})
'''%S+'\n'.join(l for l in head.split('\n')[2:])+'\n'+'\n'.join(out)+'''
def at(o,l,r=0): return group(o,l,r)
'''
P+="fx,fy=11.4,-3.0; "+flag.split('fx,fy=1.95,-1.3; ')[1]+'''
def aw(X,**k):
    o=new(lambda: cotton_awning(0,**k)); g=group(o,(X,-.16,-.17),0,1.14); return g
aw(-6.1); aw(1.2,c2=(.25,.075,.05),flip=-1,cv=.3,rise=.5)
lamp_=lp; at(lp,(4.0,-3.45,0),-.1)
for x,y,ch in ((-7.2,-2.35,((-.72,-.1,1.35),(.7,.15,-1.75))),(-4.75,-2.9,((-.7,-.05,1.45),(.72,-.3,-1.1)))):
    at(new(table),(x,y,0),U(0,2)); [at(new(chair),(x+a,y+b,0),c) for a,b,c in ch]
g_=at(new(parasol),(-9.35,-2.5,2.95),.3); g_.rotation_euler=(.02,-.025,.3); o=lathe([(.001,0),(.36,0),(.37,.05),(.35,.1),(.13,.12),(.11,.26),(.001,.27)],greyp,56,wob=.008); o.location=(-9.42,-2.56,0)
at(new(bench),(14.35,-1.9,0),-.12)
for x,y,s,k in ((-10.15,-.62,1.2,1),(-3.72,-.6,1.2,2),(3.75,-.62,1.2,3)): pot(x,y,s); shrub(x,y,.42*s,.36*s,k)
for i,x in enumerate((7.9,8.9,9.9,10.9)):
    o=lathe([(.001,-.02),(.1,-.02),(.105,.06),(.085,.09),(.08,.5),(.098,.53),(.098,.57),(.07,.6),(.085,.65),(.088,.7),(.07,.76),(.03,.79),(.001,.795)],greyp,40,wob=.012); put(o,(x+U(-.02,.02),-3.55,0),U(0,3),.05 if i==2 else 0,.0)
sx,sy=1.25,-1.25; at(new(trestle),(sx,sy,0),.03)
for (a,z,rz,col,b_) in ((-.7,.745,.08,(.5,.2,.035),0),(.0,.745,.03,(.52,.4,.07),.02),(.7,.745,.1,(.27,.045,.035),0)): crate(sx+a,sy+b_+a*.05,z,rz,col)
crate(2.85,-1.25,0,.35,None); crate(2.83,-1.23,.27,.22,(.17,.2,.05))
bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath='%s/lab/street/parts/props.blend'); print('SHOT saved props',len(bpy.data.objects))
'''%S
P=P.replace("radius=r*R.uniform(.9,1.06)","radius=r*R.uniform(.82,1.1),scale=(1,R.uniform(.88,1.),R.uniform(.82,.97))"); open('props.py','w').write(P)
