def sub(fn,prs):
    s=open(fn).read()
    for a,b in prs:
        assert s.count(a)==1,(fn,s.count(a),a[:70]); s=s.replace(a,b)
    compile(s,fn,'exec'); return s
out={}
# paint: deep solid enamel under clear lacquer
out['cars.py']=sub('cars.py',[
 ("b.inputs['Roughness'].default_value=.34; b.inputs['Metallic'].default_value=.15; b.inputs['Coat Weight'].default_value=.8; b.inputs['Coat Roughness'].default_value=.07","b.inputs['Roughness'].default_value=.3; b.inputs['Metallic'].default_value=0.; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.025; b.inputs['Coat IOR'].default_value=1.75"),
 ("(belt-.05,.972))],.007,5)","(belt-.05,.972))],.011,5)"),
 ("    for y in(-.3,.25): tube(blk,","    tube(blk,[(pill[0]-L_/2-.03,y,float(np.interp(pill[0]-.03,*zip(*top)))+.022) for y in np.linspace(-W*.66,W*.66,9)],.009,4)\n    for y in(-1,1): tube(blk,[(x-L_/2,y*W*.7,fr(x)+.017) for x in np.linspace(.3,pill[0]-.03,7)],.008,4)\n    for y in(-.3,.25): tube(blk,"),
])
out['scene.py']=sub('scene.py',[
 ("(.6,.58,.53),(.012,.03,.1),(.28,.4,.4),(.36,.37,.38)]","(.42,.405,.36),(.012,.03,.1),(.16,.3,.29),(.3,.02,.015)]"),
 ("nt.links.new(mx.outputs[2],W_.inputs[0]); W_.inputs[1].default_value=.3","""# a softbox over the table that only reflections see
tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0])
def mr(o,a,b): r=nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=a; r.inputs[2].default_value=b; nt.links.new(o,r.inputs[0]); return r.outputs[0]
def mu(a,b):
    r=nt.nodes.new('ShaderNodeMath'); r.operation='MULTIPLY'; nt.links.new(a,r.inputs[0])
    if isinstance(b,(int,float)): r.inputs[1].default_value=b
    else: nt.links.new(b,r.inputs[1])
    return r.outputs[0]
bx_=mu(mr(sx.outputs[2],.34,.4),mr(sx.outputs[2],.8,.72)); cb=nt.nodes.new('ShaderNodeCombineColor'); v_=nt.nodes.new('ShaderNodeMath'); v_.operation='ADD'; nt.links.new(mu(bx_,15.),v_.inputs[0]); v_.inputs[1].default_value=.25; [nt.links.new(v_.outputs[0],cb.inputs[i]) for i in range(3)]
gm=nt.nodes.new('ShaderNodeMix'); gm.data_type='RGBA'; gm.clamp_result=False; nt.links.new(lp.outputs['Is Glossy Ray'],gm.inputs[0]); nt.links.new(mx.outputs[2],gm.inputs[6]); nt.links.new(cb.outputs[0],gm.inputs[7]); nt.links.new(gm.outputs[2],W_.inputs[0]); W_.inputs[1].default_value=.3"""),
])
b=[
 # cloth: bellies between the arms, soft folds, sewn widths and a hem
 ("k=max(6,int((u1-u0)/.09)); m=bag(cloth); sl=math.hypot(d,drop); J=7;","k=max(8,int((u1-u0)/.07)); m=bag(cloth); sl=math.hypot(d,drop); J=10; nb=max(1,round((u1-u0)/2.2)); ph=UR(0,6);"),
 ("V_.append(f.p(u,v-drop*q-.05*math.sin(math.pi*q)*(1+.35*math.sin(t*9+u0)),.05+(d-.05)*q))","V_.append(f.p(u,v-drop*q-math.sin(math.pi*q)*(.035+.075*abs(math.sin(math.pi*nb*t)))-q*.022*math.sin(u*7.3+ph+1.4*math.sin(u*1.9))-q*q*.03*abs(math.sin(math.pi*nb*t)),.05+(d-.05)*q))"),
 ("    for i in range(k):\n        col=cr if stripe","    if not stripe: m.add(V_,[(i*(J+1)+j,(i+1)*(J+1)+j,(i+1)*(J+1)+j+1,i*(J+1)+j+1) for i in range(k) for j in range(J)],np.array(gp),(1,1,1,1),(*c,1),(.5,.5,0),True)\n    for i in range(0,k+1,max(1,round(.95/((u1-u0)/k)))): tube(cloth,[np.array(p)+Zv*.004 for p in V_[i*(J+1):(i+1)*(J+1)]],.007,4,wash=(*[x*.72 for x in c],1))\n    for i in range(k if stripe else 0):\n        col=cr if stripe"),
 ("v-drop-.245,.21,d+.045,letter,","v-drop-.245,.21,d+.03,letter,"),
 # end walls: floor bands, pour joints, a vent or two
 ("    if s.get('cd') is False or","    if not win and L>4 and ty!='stone':\n        for k in range(nf+1): z=G_+k*Fh; z<H-.6 and bx(f,pl,0,L,z,z+.07,0,.035,[x*.86 for x in c])\n        for k in range(nf):\n            for x in np.arange(UR(1.5,3.),L-.8,UR(2.8,4.2)): bx(f,cardw,x,x+.03,G_+k*Fh+.07,G_+(k+1)*Fh,.0,.028,[y*.5 for y in c],j=.004)\n            if R.random()<.45: x=UR(.6,L-.9); z=G_+k*Fh+UR(1.4,2.1); bx(f,cardw,x,x+.3,z,z+.3,0,.05,(.3,.29,.27)); drip(f,x-.05,x+.35,z,UR(1.,2.),.7)\n    if s.get('cd') is False or"),
 # flat roofs: felt laid in widths, gullies; machines in ones, twos and threes
 ("        ar=abs(ar)/2; q=spot(1.9) if ar>90 else None","""        ar=abs(ar)/2; rr_=float(np.hypot(*(hi-lo))); c0=(lo+hi)/2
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
        q=spot(1.9) if ar>90 else None"""),
 ("for e in(0,1.05): f=box(","for e in random.choice([(.5,),(0,1.05),(0,1.05,2.1)]): f=box("),
 ("[f.p(.1,.1,0),f.p(.1,-.05,-.8),f.p(.1,-.05,-2.)]","[f.p(.1,.05,.25),f.p(.1,-.12,.2),f.p(.1,-.2,-.06),f.p(-.9,-.2,-.06)]"),
 # planters: some tall, some low, some gone
 ("[plant(f.p(u+x,H+.38,-.58),UR(.2,.34)) for x in(.25,.75,1.25)]","[plant(f.p(u+x+UR(-.08,.08),H+.36+r_*.35,-.58),r_) for x in(.25,.75,1.25) for r_ in[random.choice((.13,.18,.24,.3,.42))] if R.random()<.8]"),
 # parasol: eight ribs, cloth dipping between, a skirt; chairs round the table
 ("th=np.linspace(0,2*math.pi,17); bag(cloth).add([A3(*q,H+2.45)]+[A3(q[0]+1.35*math.cos(t),q[1]+1.35*math.sin(t),H+2.05) for t in th],[(0,i+1,i+2) for i in range(16)],np.array([(0,0,0)]+[(t,1.3,0) for t in th]),(1,1,1,1),(*random.choice([(.5,.1,.06),(.6,.54,.42),(.1,.22,.3)]),1),(.5,.5,0))",
  """th=np.linspace(0,2*math.pi,49); pc=random.choice([(.5,.1,.06),(.6,.54,.42),(.1,.22,.3)]); rim=lambda t,r,z:A3(q[0]+r*math.cos(t),q[1]+r*math.sin(t),H+z-.09*abs(math.sin(4*t))*r/1.35)
                for i in range(48):
                    a_,b_=th[i],th[i+1]; cc=pc if (i//6)%2 else tuple(min(.62,x*.4+.36) for x in pc); bag(cloth).add([A3(*q,H+2.5),rim(a_,.7,2.32),rim(b_,.7,2.32),rim(b_,1.35*(1-.07*abs(math.sin(4*b_))),2.08),rim(a_,1.35*(1-.07*abs(math.sin(4*a_))),2.08),rim(b_,1.36*(1-.07*abs(math.sin(4*b_))),1.93),rim(a_,1.36*(1-.07*abs(math.sin(4*a_))),1.93)],[(0,1,2),(1,4,3,2),(4,6,5,3)],np.array([(a_,0,0),(a_,.7,0),(b_,.7,0),(b_,1.3,0),(a_,1.3,0),(b_,1.45,0),(a_,1.45,0)]),(1,1,1,1),(*cc,1),(.5,.5,0))
                [tube(iron,[A3(*q,H+2.5),rim(k*math.pi/4,.7,2.335),rim(k*math.pi/4,1.37,2.09)],.012,4) for k in range(8)]
                for t in(.5,2.7,4.4):
                    o_=A3(q[0]+.95*math.cos(t),q[1]+.95*math.sin(t),H); r_=A3(math.cos(t),math.sin(t)); s_=A3(-r_[1],r_[0]); pt_=lambda x,y,z:o_+s_*x+r_*y+Zv*z; stick(gloss,pt_(0,-.2,.45),pt_(0,.2,.45),.42,.03,(0,0,1),wash=(.1,.2,.16,1)); stick(gloss,pt_(-.2,.2,.75),pt_(.2,.2,.75),.03,.22,(0,0,1),wash=(.1,.2,.16,1)); [tb(pt_(x,y,0),pt_(x,y,.9 if y>0 else .45),.013) for x in(-.19,.19) for y in(-.19,.19)]"""),
 # fired tiles nearer one another in colour
]
s=sub('build.py',b)
s=s.replace("g=UR(.65,1.3); T=(tc_[0]*g,tc_[1]*g*UR(.82,1.3)","g=UR(.76,1.16); T=(tc_[0]*g,tc_[1]*g*UR(.9,1.14)")
a="    if tp=='mans': v=[(*p,H+.12+mx*pit) for p in P]; "; assert s.count(a)==1
s=s.replace(a,"""    if tp!='mans':       # half-round caps down every hip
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
"""+a)
compile(s,'build.py','exec'); out['build.py']=s
g=sub('ground.py',[("e=(q-p)/np.linalg.norm(q-p); n_=","e=(q-p)/np.linalg.norm(q-p); (w<.075) and (p:=p-e*w*.35,q:=q+e*w*.35); n_=")]) 
out['ground.py']=g
for k,v in out.items(): open(k,'w').write(v)
print('patched',list(out))
