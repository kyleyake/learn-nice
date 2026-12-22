import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *
studio(800,800,16)
paint=bpy.data.materials.new('carpaint'); paint.use_nodes=True; t=paint.node_tree; n=t.nodes; b=n['Principled BSDF']; Lk=t.links.new; col=n.new('ShaderNodeRGB'); col.name='COL'; co=n.new('ShaderNodeTexCoord')
def nz_(sc,d): q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=sc; q.inputs['Detail'].default_value=d; Lk(co.outputs['Object'],q.inputs['Vector']); return q
def rp_(x,p0,c0,p1,c1): r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=p0; r.color_ramp.elements[1].position=p1; r.color_ramp.elements[0].color=(*c0,1); r.color_ramp.elements[1].color=(*c1,1); Lk(x,r.inputs[0]); return r.outputs[0]
def mx_(bt,f,x,y):
    m=n.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=bt; m.inputs[0].default_value=f if isinstance(f,(int,float)) else 1
    if not isinstance(f,(int,float)): Lk(f,m.inputs[0])
    for v,i in((x,6),(y,7)): (setattr(m.inputs[i],'default_value',(*v,1)) if isinstance(v,tuple) else Lk(v,m.inputs[i]))
    return m.outputs[2]
ao=n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.07; q=mx_('MULTIPLY',1.,col.outputs[0],rp_(ao.outputs[1],.35,(.35,.32,.3),.8,(1,1,1))); g_=n.new('ShaderNodeNewGeometry'); chip=n.new('ShaderNodeMath'); chip.operation='MULTIPLY'; Lk(rp_(g_.outputs['Pointiness'],.56,(0,0,0),.6,(1,1,1)),chip.inputs[0]); Lk(rp_(nz_(5.,6).outputs[0],.55,(0,0,0),.6,(1,1,1)),chip.inputs[1]); q=mx_('MIX',chip.outputs[0],q,(.42,.41,.39)); Lk(q,b.inputs['Base Color']); b.inputs['Roughness'].default_value=.3; b.inputs['Metallic'].default_value=0.; b.inputs['Coat Weight'].default_value=1.; b.inputs['Coat Roughness'].default_value=.025; b.inputs['Coat IOR'].default_value=1.75
def car(name,L,top,belt,roofw,pill,W=.8):
    """one casting: a loft of rounded sections, the glass painted on"""
    X=sorted(set(np.round(np.r_[np.linspace(0,L,40),[p+d for p in pill for d in(-.04,.04)]],3))); X=[x for x in X if 0<=x<=L]; Z=lambda x:float(np.interp(x,*zip(*top)))
    sz=lambda x:.25*(Z(x-.1)+Z(x+.1))+.5*Z(x); V_=[]; HJ=14       # half ring: sill, flank, belt, glass, roof edge, centre
    for x in X:
        zt=sz(x); e=min(x,L-x); w=W*(1-.2*max(0,1-e/.45)**2); zb=.22+.14*max(0,1-e/.35); up=max(0.,zt-belt); lo=min(zt,belt); P=[]
        for t,k in((0,.95),(.1,.99),(.42,1.),(.66,1.),(.7,.975),(.97,.955)): P.append((w*k,zb+(lo-zb)*t))
        inn=w*(1-(1-roofw)*min(1,up/.45)); P+=[(w*.93,lo+up*.06+.0),(inn*.93+w*.0,lo+up*.80),(inn*.905,lo+up*.90+.004),(inn*.85,lo+up*.965+.008),(inn*.66,lo+up*.995+.014),(inn*.38,lo+up+.02),(inn*.15,lo+up+.022),(0,lo+up+.022)]
        V_+=[(x-L/2,y,z) for y,z in P]+[(x-L/2,-y,z) for y,z in P[-2::-1]]
    M=2*HJ-1; F=[];MI=[]
    for i in range(len(X)-1):
        xm=(X[i]+X[i+1])/2; u=min(sz(X[i]),sz(X[i+1]))-belt; nearp=min([abs(xm-p) for p in pill[1:-1]]+[9])<.05; sl=abs(sz(X[i+1])-sz(X[i]))/(X[i+1]-X[i])
        for j in range(M-1):
            F.append((i*M+j,(i+1)*M+j,(i+1)*M+j+1,i*M+j+1)); h=min(j,M-2-j); g=(h==6 and u>.16 and not nearp) or (h>=9 and sl>.55 and belt+.06<(sz(X[i])+sz(X[i+1]))/2<1.62); MI.append(1 if g else 0)
    for x_ in(0,len(X)-1): F.append([x_*M+j for j in range(M)][::1 if x_ else -1]); MI.append(0)
    F.append([i*M for i in range(len(X))]+[i*M+M-1 for i in reversed(range(len(X)))]); MI.append(2)
    me=bpy.data.meshes.new(name); me.from_pydata(V_,[],F); me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(F)); [me.materials.append(m) for m in(None,wing,blk)]; return me
wing=flat('carglass',(.012,.016,.019),.09,use=False,Coat_Weight=.6); blk=flat('tyre',(.02,.018,.016),.8,use=False); chrome=flat('tin',(.62,.61,.59),.16,use=False,Metallic=1.); lens=flat('lens',(.72,.7,.62),.08,use=False,Coat_Weight=1.); plate=flat('plate',(.62,.6,.5),.35,use=False); amber=flat('lampred',(.4,.02,.012),.12,use=False)
from mathutils import Matrix as Mx
COL=dict(red=(.3,.03,.02),cream=(.56,.49,.36),blue=(.09,.2,.3),green=(.13,.22,.14),grey=(.3,.3,.29),yellow=(.6,.36,.05),white=(.6,.58,.53),navy=(.03,.06,.12))
SHP=dict(mini=(3.2,((0,.66),(.1,.8),(.3,.88),(.95,.93),(1.4,1.36),(1.75,1.42),(2.45,1.38),(3.0,.9),(3.15,.8),(3.2,.66)),.86,.8,(.9,1.95,3.0)),
 sal=(4.0,((0,.66),(.08,.82),(.25,.88),(1.2,.93),(1.62,1.38),(2.0,1.44),(2.75,1.41),(3.1,.98),(3.85,.9),(3.95,.8),(4.,.66)),.86,.82,(1.2,2.25,3.1)),
 van=(3.8,((0,.66),(.1,.84),(.6,.95),(1.0,1.5),(1.3,1.84),(3.7,1.86),(3.8,1.75)),.98,.93,(.62,1.5,1.9,1.94)))
def rod(m,a,b,r): turned(m,a,b,[(0,r*.93),(.12,r),(.88,r),(1,r*.93)],M=16)
for nm,(L_,top,belt,rw,pill) in SHP.items():
    BAG.clear(); before=set(bpy.data.objects); me=car(nm,L_,top,belt,rw,pill,.78 if nm=='mini' else .84)
    W=.78 if nm=='mini' else .84
    fr=lambda x:float(np.interp(x,*zip(*top)))
    for x in(-L_/2+.62,L_/2-.66):
        for y in(-1,1):
            rod(blk,(x,y*(W-.3),.31),(x,y*(W+.006),.31),.355); rod(blk,(x,y*(W-.13),.29),(x,y*(W+.022),.29),.285); rod(chrome,(x,y*(W-.02),.29),(x,y*(W+.032),.29),.17); rod(blk,(x,y*W,.29),(x,y*(W+.038),.29),.055)
    for s,m in((-1,lens),(1,amber)):
        X_=s*L_/2
        for y in(-1,1):
            if s<0: rod(chrome,(X_+.1,y*.52,.64),(X_-.012,y*.52,.64),.125); rod(m,(X_+.1,y*.52,.64),(X_-.028,y*.52,.64),.1)
            else: stick(m,(X_-.05,y*.52,.6),(X_-.05,y*.52,.78),.17,.14,(1,0,0),rough=0.)
        pts=[(X_-s*.16,-W*.99,.4),(X_+s*.03,-W*.86,.4)]+[(X_+s*.055,y,.4) for y in np.linspace(-W*.7,W*.7,5)]+[(X_+s*.03,W*.86,.4),(X_-s*.16,W*.99,.4)]; tube(chrome,pts,.042,8)
        P_=[(X_+s*.075,y,z) for y,z in((-.24,.46),(.24,.46),(.24,.57),(-.24,.57))]; bag(plate).add(P_,[(0,1,2,3)],np.zeros((4,3)),(1,1,1,1),NOW,(.5,.5,0)); [tube(blk,[(X_+s*.079,y,.485),(X_+s*.079,y,.545)],.012,4) for y in np.linspace(-.18,.18,6)]
    [tube(blk,[(-L_/2-.012,y,z) for y in np.linspace(-.36,.36,5)],.013,4) for z in(.57,.62,.67,.72)]
    for y in(-1,1): tube(chrome,[(pill[0]-L_/2+.38,y*W*.95,belt+.02),(pill[0]-L_/2+.36,y*(W+.1),belt+.1)],.012,5); blob(chrome,(pill[0]-L_/2+.36,y*(W+.12),belt+.12),(.03,.075,.05),n=0.); tube(chrome,[(x,y*W*.962,belt+.012) for x in np.linspace(pill[0]-L_/2+.15,pill[-1]-L_/2,8)],.011,5)
    tube(blk,[(pill[0]-L_/2-.03,y,float(np.interp(pill[0]-.03,*zip(*top)))+.022) for y in np.linspace(-W*.66,W*.66,9)],.009,4)
    for y in(-1,1): tube(blk,[(x-L_/2,y*W*.7,fr(x)+.017) for x in np.linspace(.3,pill[0]-.03,7)],.008,4)
    for y in(-.3,.25): tube(blk,[(pill[0]-L_/2+.06,y,belt+.1),(pill[0]-L_/2+.3,y+.3,belt+.34)],.009,4)
    for y in(-1,1):       # door joints, handle, sill
        for x in(pill[0]+.12,pill[1],pill[1]+.85): x<L_-1. and tube(blk,[(x-L_/2,y*W*k,z) for z,k in((.4,.993),(.55,1.),(.7,1.),(belt-.05,.972))],.011,5)
        tube(chrome,[(pill[1]-L_/2-.24,y*W*1.0,belt-.15),(pill[1]-L_/2-.08,y*W*1.0,belt-.15)],.016,6)
    flush(False); ex=[o for o in bpy.data.objects if o not in before]
    for o in ex: o.name='CAR_'+nm+'_'+o.name; o['car']=nm
    o=link(bpy.data.objects.new('CAR_'+nm+'_body',me)); o['car']=nm; o['body']=1; me.materials[0]=paint
bpy.ops.wm.save_as_mainfile(filepath=H_+'/cars.blend'); print('SHOT cars')
