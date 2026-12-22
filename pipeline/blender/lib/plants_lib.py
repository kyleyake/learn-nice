# the plants again, soberly: twig, wire, torn foam, painted paper; planted straight in the ground, nothing quirky on show
_t=open(S+'/lab/trees/t.py').read()
def _r(a,b,c=-1):
    global _t; assert a in _t,a[:60]; _t=_t.replace(a,b,c)
_r("    cork(.42,.6)\n",""); _r("; cork(.55,.6)\n","\n",1)
_r("(0,(.5,.36,.09)),(.42,(.46,.36,.09)),(.62,(.2,.24,.05)),(1,(.105,.155,.035))","(0,(.2,.2,.075)),(.42,(.17,.185,.065)),(.62,(.125,.155,.05)),(1,(.075,.11,.035))")
_r("p=np.vstack([tail[::-1][:-1],p]); ",""); _r("np.linspace(.72,3.02,3400)","np.linspace(.03,3.02,3700)"); _r(".12+r.uniform(-.05,.12),3.3",".02,3.35")
_r("wl=W*r.uniform(.9,1.07); gap=.17*L/K","wl=W*r.uniform(.72,1.1)*(1 if r.random()>.05 else .45); gap=r.uniform(.08,.42)*L/K"); _r("(.06,.115,.03,1),(.13,.2,.055,1)","(.055,.085,.03,1),(.125,.155,.06,1)")
i=_t.index("    a=np.linspace(0,math.pi*1.75,30)"); j=_t.index("    n=21000;",i); _t=_t[:i]+_t[j:]
i=_t.index("    def hexa("); j=_t.index("# ---------- 3 palm",i); _t=_t[:i]+_t[j:]
_r("H=4.6; z0=.8; z=np.linspace(.3,H+.12,420)","H=4.5; z0=.35; z=np.linspace(-.02,H-.02,420)"); _r("strands('core',ply(p,.026,0,.2,2),.026,WIRE)","strands('core',ply(p,.026,0,.2,2),.03,BARK)"); _r("[(.025,.075,.035),(.045,.13,.055),(.08,.19,.08)],.35,0,.5","[(.022,.042,.02),(.04,.068,.03),(.075,.1,.042)],.75,0,.25"); _r("n=21000","n=30000")
i=_t.index("    vox=.0125; lo,hi=(-W/2-.05,-.1"); j=_t.index("# ---------- 7 boug",i); _t=_t[:i]+_t[j:]
_r("W,D,H=2.5,.4,1.05; n=15000","W,D,H=2.4,.7,.95; n=24000"); _r("[(.008,.035,.012),(.014,.06,.018),(.028,.095,.03),(.085,.17,.06)],.55,0,.5","[(.025,.042,.015),(.045,.07,.024),(.07,.1,.035),(.13,.15,.06)],.85,0,.2")
i=_t.index("    lathe('thimble'"); j=_t.index("    d=lathe('soil'",i); _t=_t[:i]+"    lathe('pot',[(.02,0),(.27,0),(.3,.03),(.4,.78),(.46,.8),(.47,.97),(.44,1.0),(.4,.98),(.38,.8),(.02,.8)],plain('clay',(.4,.17,.09),.9,0,.3,7,.012),90)\n"+_t[j:]
_r("range(150)","range(430)"); _r("s=r.uniform(.16,.27)","s=r.uniform(.07,.125)"); _r("[.13,.13,.1]","[.16,.15,.13]"); _r("G=17","G=9"); _r("MG=[(.62,.03,.2),(.74,.06,.28),(.5,.02,.24),(.8,.16,.34)]","MG=[(.4,.05,.15),(.5,.09,.2),(.32,.04,.15),(.55,.17,.25)]"); _r("g=i%8==0","g=i%3==0")
_r(".018*np.sin(q[...,0]*7)+.012*np.sin(q[...,0]*17+1)",".05*np.sin(q[...,0]*3.1)+.03*np.sin(q[...,0]*7.3+1)")
i=_t.index("    for i in range(5): a=i*TAU/5+.3; pick("); j=_t.index("    front=N('pfront')",i)
_t=_t[:i]+'''    def scar(q,z,a):
        if q<.05: return q,z
        u=a/TAU*9; k=z/.15; d=min(abs((u+k)%1-.5),abs((u-k)%1-.5)); return q*(1+.13*min(1,d/.22)-.05+.05*math.sin(z*2+1))+.0,z
    tm=plain('trunk',(.27,.2,.125),.92,0,.35,9,.014); lathe('trunk',[(.21,-.02)]+[(.2-.035*(z/3.1)+.05*math.exp(-z/.12)+.05*math.exp(-((z-3.0)/.22)**2),z) for z in np.linspace(0,3.1,230)]+[(.01,3.16)],tm,150,scar)
'''+_t[j:]
_r("back=plain('pback',(.68,.62,.48),.9,0,.05,30,.006)","back=plain('pback',(.15,.17,.075),.9,0,.05,30,.006)"); _r("m.thickness=.011","m.thickness=.006")
_r("+r.normal(size=3)*[.16,.15,.13]","+np.clip(r.normal(size=3),-1.3,1.3)*[.13,.13,.11]"); _r("strands('gw',ply(p,.018,0,.16,2),.018,plain('green_wire',(.09,.13,.06),.5))","twig('gw',c,.032,.013,70,len(W))"); _r("int(r.uniform(.42,1)*119)","int(r.uniform(.5,1)*119)")
i=_t.index("    front=N('pfront')"); j=_t.index("# ---------- 4 pom",i)
_t=_t[:i]+'''    g=np.random.default_rng(5); nf=46; col=[]; V_=[]; F_=[]; Zu=np.array([0,0,1.])
    for i in range(nf):
        q=i/(nf-1); a=i*2.39996+g.normal()*.15; el=1.4-2.0*q**1.15+g.normal()*.07; L=(1.35+.75*math.sin(math.pi*min(1,.25+q*.7)))*g.uniform(.9,1.08); dry=q>.9; K=74; p=np.array([math.cos(a)*.07,math.sin(a)*.07,3.13-.12*q]); d=np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]); side=np.array([-math.sin(a),math.cos(a),0.]); side=side+Zu*g.normal()*.12; P=[];D=[]
        for k in range(K+1): P.append(p.copy()); D.append(d.copy()); p=p+d*L/K; d=d-Zu*(.012+.026*(k/K))*(1.15 if el>0 else .55)+side*g.normal()*.002; d/=np.linalg.norm(d)
        P=np.array(P); tn=g.uniform(.75,1.2)
        strands('rach',P[None],np.linspace(.02,.004,K+1)[None].mean(),plain('rachis',(.2,.2,.075),.8,0,.1,20,.002) if i==0 else bpy.data.materials['rachis'])
        for k in range(5,K):
            t=k/K; W=(.40*math.sin(math.pi*min(1,.16+.84*t)**.8)**.75+.04)*(1 if t<.97 else .7)
            for s in (-1,1):
                if g.random()<.03+.1*dry: continue
                l=W*g.uniform(.82,1.1); fw=.55+.75*t+g.normal()*.07; up_=np.cross(D[k],side); up_*=np.sign(up_[2]+1e-6); e=side*s*math.cos(fw)+D[k]*math.sin(fw)+up_*(.42+g.normal()*.1); e/=np.linalg.norm(e); c=P[k]+D[k]*g.normal()*.004; wd=np.cross(e,up_); wd/=np.linalg.norm(wd); tw=g.normal()*.5; wd=wd*math.cos(tw)+up_*math.sin(tw); b=len(V_); n=7; dr=g.uniform(.10,.2)*(1.7 if dry else 1)
                for m in range(n+1):
                    r_=m/n; h=.0125*(1-r_**2.2)*(1 if m else .55)+.0006; V_+=[c-wd*h,c+up_*h*.5,c+wd*h]; col+=[(tn*(.75+.45*r_)+g.normal()*.03,float(dry),0)]*3; e=e-Zu*dr*r_*1.1; e/=np.linalg.norm(e); c=c+e*l/n
                for m in range(n):
                    for w_ in (0,1): x=b+m*3+w_; F_.append((x,x+1,x+4,x+3))
    m=N('frond'); at=m.n('ShaderNodeAttribute',attribute_name='fc'); sx=m.n('ShaderNodeSeparateXYZ'); m.l(at.outputs['Vector'],sx.inputs[0]); c=m.ramp(m.math('MULTIPLY',sx.outputs[0],.6),(.25,(.03,.055,.022)),(.55,(.075,.115,.04)),(.85,(.17,.19,.075))); c=m.mix(sx.outputs[1],c,(.3,.2,.09,1)); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.62,Specular_IOR_Level=.3); tl=m.n('ShaderNodeBsdfTranslucent'); m.l(c,tl.inputs[0]); mx=m.n('ShaderNodeMixShader'); mx.inputs[0].default_value=.25; m.l(m.b.outputs[0],mx.inputs[1]); m.l(tl.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.out.inputs[0])
    o=mesh('fronds',V_,F_,m.m,True); a_=o.data.attributes.new('fc','FLOAT_VECTOR','POINT'); a_.data.foreach_set('vector',np.array(col,np.float32).ravel())
'''+_t[j:]
exec(_t)
