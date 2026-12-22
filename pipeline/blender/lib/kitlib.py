# the same house as a moulded plastic kit: straight edges, fine relief, glazing, stucco, a wash in the grooves
import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
import random; MODE=os.environ.get('MODE','plastic'); random.seed(5)
def WP(x,y,z):      # nothing in this town is plumb: the whole house sags and leans
    f=min(1,max(0,z)/1.2); return x+(.045*math.sin(z*.42+x*.25)+.009*z)*f, y+.02*math.sin(x*.55+z*.4)*f, z+(.04*math.sin(x*.8+.6)+.024*math.sin(x*2.1+z*.7))*f
def cotton(name,c):
    m=N(name); t=m.tex(MAT+'Fabric034/Fabric034_1K-JPG_Color.jpg',1.6); m.l(m.mix(.35,(*c,1),t,'MULTIPLY'),m.b.inputs['Base Color']); m.set(Roughness=1,Specular_IOR_Level=.1); m.bump(m.tex(MAT+'Fabric034/Fabric034_1K-JPG_NormalGL.jpg',1.6,False),.5,.01); return m.m
def P(name,c,rough=.42,stucco=0,wash=.75):
    if MODE=='mixed' and name in('red','cream'): return cotton(name,c)
    base=name.rstrip('-.0123456789')
    if MODE=='mixed' and base not in('iron','kerb') and name[:4]!='good':
        m=N(name); ao=m.n('ShaderNodeAmbientOcclusion',samples=6); ao.inputs['Distance'].default_value=.12; big=m.noise(.8,6,.62)
        if base in('wall','stone','roof'):   # hand-mixed plaster over board: trowel marks, damp, hairline cracks
            t=m.tex(MAT+'white_plaster_02/col.jpg',.45); q=m.mix(.85,(*c,1),t,'MULTIPLY'); q=m.mix(1.,q,m.ramp(big,(.3,(.86,.85,.83)),(.7,(1.12,1.11,1.08))),'MULTIPLY'); co=m.n('ShaderNodeTexCoord'); vo=m.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=.75; wa=m.mix(.16,co.outputs['Object'],m.n('ShaderNodeTexNoise').outputs[1]); wn=m.n('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value=2.2; wn.inputs['Detail'].default_value=6; m.l(co.outputs['Object'],wn.inputs['Vector']); wa=m.mix(.14,co.outputs['Object'],wn.outputs[1]); m.l(wa,vo.inputs['Vector']); cr=m.ramp(vo.outputs[0],(.0,(.55,)*3),(.0025,(0,0,0))); cr=m.mix(1.,cr,m.ramp(m.noise(.9,2),(.62,(0,0,0)),(.7,(1,1,1))),'MULTIPLY'); q=m.mix(cr,q,(.05,.04,.03,1)); m.set(Roughness=.95,Specular_IOR_Level=.2); x=m.bump(m.tex(MAT+'white_plaster_02/disp.jpg',.45,False),.9,.05); m.bump(m.noise(45,5,.7),.35,.012,x)
        else:                                # painted wood strip: grain through the paint, chips down to balsa
            co=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,1.2); m.l(co.outputs['Object'],mp.inputs[0]); gr=m.n('ShaderNodeTexNoise'); gr.inputs['Scale'].default_value=5; gr.inputs['Detail'].default_value=6; m.l(mp.outputs[0],gr.inputs['Vector']); q=m.mix(1.,(*c,1),m.ramp(big,(.3,(.88,.87,.85)),(.7,(1.1,1.09,1.07))),'MULTIPLY'); q=m.mix(1.,q,m.ramp(gr.outputs[0],(.35,(.88,)*3),(.6,(1.04,)*3)),'MULTIPLY'); ch=m.ramp(m.mix(.5,m.noise(6,6,.72),gr.outputs[0]),(.66,(0,0,0)),(.67,(1,1,1))); q=m.mix(ch,q,(.36,.25,.14,1)); m.set(Roughness=.7); x=m.bump(gr.outputs[0],.28,.008); m.bump(ch,.4,-.008,x)
        q=m.mix(m.ramp(ao.outputs[1],(.3,(.5,)*3),(.8,(0,0,0))),q,(*[v*.3+.004 for v in c],1)); bc=m.n('ShaderNodeTexCoord'); bm=m.n('ShaderNodeMapping'); bm.inputs['Scale'].default_value=(1.1,1.1,9); bm.inputs['Rotation'].default_value=(.0,.25,0); m.l(bc.outputs['Object'],bm.inputs[0]); bn=m.n('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value=2.4; bn.inputs['Detail'].default_value=7; bn.inputs['Roughness'].default_value=.7; m.l(bm.outputs[0],bn.inputs['Vector']); q=m.mix(1.,q,m.ramp(bn.outputs[0],(.3,(.76,.75,.73)),(.68,(1.14,1.13,1.1))),'MULTIPLY')
        glue=m.math('MULTIPLY',m.ramp(ao.outputs[1],(.45,(1,1,1)),(.7,(0,0,0))),m.ramp(m.noise(2.6,3),(.5,(0,0,0)),(.62,(1,1,1)))); q=m.mix(m.math('MULTIPLY',glue,.45),q,(.5,.42,.27,1)); rr=m.n('ShaderNodeMix',data_type='FLOAT'); m.l(glue,rr.inputs[0]); rr.inputs[2].default_value=.92; rr.inputs[3].default_value=.22; m.l(rr.outputs[0],m.b.inputs['Roughness'])
        m.l(q,m.b.inputs['Base Color']); return m.m
    if MODE=='paper':     # dyed card: fibre, soft mottling, and the pale core showing on every cut edge
        m=N(name); t=m.tex(MAT+'Paper001/Paper001_1K-JPG_Color.jpg',.9); q=m.mix(.8,(*c,1),t,'MULTIPLY'); q=m.mix(1.,q,m.ramp(m.noise(1.3,4),(.3,(.9,.9,.88)),(.7,(1.1,1.08,1.06))),'MULTIPLY'); g=m.n('ShaderNodeNewGeometry'); s=m.n('ShaderNodeSeparateXYZ'); m.l(g.outputs['Normal'],s.inputs[0]); f=m.math('LESS_THAN',m.math('ABSOLUTE',s.outputs[1],0),.35); e=[min(1,x*.35+.52) for x in c]; q=m.mix(m.math('MULTIPLY',f,.75),q,(*e,1)); m.l(q,m.b.inputs['Base Color']); m.set(Roughness=.96,Specular_IOR_Level=.2); x=m.bump(m.noise(120,5,.75),.4,.006); m.bump(m.noise(7,3),.25,.014,x); return m.m
    m=N(name); ao=m.n('ShaderNodeAmbientOcclusion',samples=6); ao.inputs['Distance'].default_value=.12; w=m.mix(m.ramp(ao.outputs[1],(.35,(wash,)*3),(.9,(0,0,0))),(*c,1),(*[x*.22+.006 for x in c],1)); g=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,.55); m.l(g.outputs['Object'],mp.inputs[0]); q=m.n('ShaderNodeTexNoise'); q.inputs['Detail'].default_value=5; m.l(mp.outputs[0],q.inputs['Vector']); w=m.mix(m.ramp(q.outputs[0],(.52,(0,0,0)),(.75,(.35,)*3)),w,(*[x*.55 for x in c],1)); m.l(w,m.b.inputs['Base Color']); m.set(Roughness=rough,Subsurface_Weight=.08,Subsurface_Scale=.03,Specular_IOR_Level=.5)
    if stucco: m.bump(m.noise(55,3,.6),stucco,.012)
    return m.m
wall=P('wall',(.68,.42,.2),.46,.55); stone=P('stone',(.62,.55,.42),.42,.15); trim=P('trim',(.72,.68,.58),.38); shut=P('shut',(.13,.27,.19),.36); wood=P('wood',(.12,.05,.025),.36); iron=P('iron',(.015,.017,.02),.4,0,.2); roof=P('roof',(.42,.16,.085),.6); red=P('red',(.42,.08,.055),.4); cream=P('cream',(.74,.69,.57),.4)
gl=N('glass'); _t=gl.n('ShaderNodeBsdfTransparent'); _t.inputs[0].default_value=(.8,.84,.84,1); _g=gl.n('ShaderNodeBsdfGlossy'); _g.inputs['Roughness'].default_value=.05; _b=gl.n('ShaderNodeBump'); _b.inputs['Strength'].default_value=.12; _b.inputs['Distance'].default_value=.02; gl.l(gl.noise(1.6,1),_b.inputs['Height']); gl.l(_b.outputs[0],_g.inputs['Normal']); _f=gl.n('ShaderNodeFresnel'); _f.inputs[0].default_value=1.7; _m=gl.n('ShaderNodeMixShader'); gl.l(_f.outputs[0],_m.inputs[0]); gl.l(_t.outputs[0],_m.inputs[1]); gl.l(_g.outputs[0],_m.inputs[2]); gl.l(_m.outputs[0],gl.out.inputs['Surface'])
room=N('room'); room.set(Base_Color=(.42,.3,.18,1),Roughness=1,Emission_Color=(1,.68,.36,1),Emission_Strength=.05); goods=[P('good%d'%i,c) for i,c in enumerate(((.55,.3,.09),(.7,.5,.2),(.45,.07,.05),(.1,.25,.3),(.75,.7,.55)))]; cur=N('curtain'); cur.set(Base_Color=(.7,.66,.56,1),Roughness=.9)
B={}
def box(x0,x1,y0,y1,z0,z1,m,b=.008): B.setdefault((m.name,b),(m,[]))[1].append((x0,x1,y0,y1,z0,z1))
def flush():
    for (n,b),(m,L) in B.items():
        v=[];f=[]
        for x0,x1,y0,y1,z0,z1 in L:
            i=len(v); c8=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
            if max(x1-x0,z1-z0)<4 and n not in('wall','glass','room','lit','kerb'):   # cut and glued by hand: a hair out of true
                a=random.gauss(0,.013); X=(x0+x1)/2; Z=(z0+z1)/2; j=random.gauss(0,.006); c8=[(X+(p-X)-(r-Z)*a,q+j,Z+(r-Z)+(p-X)*a) for p,q,r in c8]
            if n!='kerb': c8=[WP(*p) for p in c8]
            v+=c8; f+=[tuple(i+k for k in q) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
        me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); o=link(bpy.data.objects.new(n,me)); me.materials.append(m)
        if b and MODE!='paper': q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=2
HANG=set(); W=7.; bays=(-2.2,0,2.2)          # front face at y=0, street side is -y
def wallrow(z0,z1,ow,oz0,oz1,m):
    xs=[-W/2]+[s for b in bays for s in (b-ow/2,b+ow/2)]+[W/2]
    for i in range(0,len(xs),2): box(xs[i],xs[i+1],0,.3,z0,z1,m,0)
    for b in bays: box(b-ow/2,b+ow/2,0,.3,z0,oz0,m,0); box(b-ow/2,b+ow/2,0,.3,oz1,z1,m,0)
def moulding(x0,x1,z,steps,m): # stepped cornice
    for d,h in steps: e_=0 if x1-x0>6 else d; box(x0-e_,x1+e_,-d,.05,z,z+h,m,.006); z+=h
def window(x,z0,z1,w,open_):
    box(x-w/2,x+w/2,.2,.21,z0,z1,gl.m,0); box(x-w/2,x-w*.18,.26,.27,z0,z1,cur.m,0); box(x+w*.2,x+w/2,.26,.27,z0,z1,cur.m,0)
    for a,b in ((x-w/2,x-w/2+.06),(x+w/2-.06,x+w/2),(x-.035,x+.035)): box(a,b,.13,.2,z0,z1,trim)
    for k in (0,.36,.7,1): z=z0+(z1-z0-.05)*k; box(x-w/2,x+w/2,.145,.2,z,z+.05,trim)
    for a,b in ((x-w/2-.14,x-w/2),(x+w/2,x+w/2+.14)): box(a,b,-.06,.13,z0,z1+.14,trim)
    box(x-w/2,x+w/2,-.06,.13,z1,z1+.14,trim); moulding(x-w/2-.14,x+w/2+.14,z1+.14,((.08,.05),(.13,.05),(.17,.04)),trim); box(x-w/2-.2,x+w/2+.2,-.14,.13,z0-.09,z0,trim)
    for s in (-1,1):
        a=x+s*(w/2+.155+w/4); L,R=a-w/4,a+w/4; y=-.075
        for p,q in ((L,L+.055),(R-.055,R)): box(p,q,y-.03,y+.045,z0,z1,shut)
        for k in (0,.48,1): z=z0+(z1-z0-.07)*k; box(L,R,y-.03,y+.045,z,z+.07,shut)
        z=z0+.09
        hang=(x,z0) in HANG and s==1
        while z<z1-.1:
          if random.random()>.006: box(L+.05,R-.05,y-.012,y+.04,z,z+.032,shut,.004)
          z+=.062+random.gauss(0,.0018)
def rail(x0,x1,y,z,h=.92):
    box(x0,x1,y-.02,y+.02,z+h,z+h+.05,iron); box(x0,x1,y-.015,y+.015,z+.07,z+.1,iron); n=int((x1-x0)/.115)
    for i in range(n+1):
      a=x0+(x1-x0)*i/n+random.gauss(0,.005)
      if random.random()>.012: box(a-.011,a+.011,y-.011,y+.011,z,z+h,iron,0)
# ground floor: rusticated stone, a glazed shop, an entrance door
for i in range(9):
    z=.42+i*.335
    for a,b in ((-W/2,-3.0),(-1.42,-.98),(.98,1.22),(3.18,W/2)): box(a,b,-.05,.3,z+.012,z+.323,stone,.018); box(a,b,0,.3,z,z+.335,stone,0)
box(-W/2,W/2,-.09,.3,0,.42,stone,.02); box(-W/2,W/2,0,.3,3.1,3.6,stone,0)
def AW(me,a,b):     # cloth over a frame: it sags between the ribs and the hem hangs unevenly
    R=9; V_=[]; F_=[]
    for r in range(R):
        t=r/(R-1)
        for q in (0,.25,.5,.75,1): X=a+(b-a)*q; sag=.014*math.sin(math.pi*min(1,t/.8))*(1+.4*math.sin(X*2.3)); y=-.05-.9*min(1,t/.8); z=2.84-.42*min(1,t/.8)-sag-max(0,t-.8)*(1.05+.06*math.sin(X*3.1)+0); V_.append(WP(X+.004*math.sin(t*5+X*7),y+.008*math.sin(X*5)*t,z))
    for r in range(R-1):
        for q in range(4): i=r*5+q; F_.append((i,i+1,i+6,i+5))
    me.from_pydata(V_,[],F_); me.polygons.foreach_set('use_smooth',[True]*len(F_))
def shop(x0,x1):
    box(x0,x1,.2,.21,.42,3.1,gl.m,0); 
    for a in (x0,x1-.08,(x0+x1)/2-.03): box(a,a+.07,.08,.2,.42,3.1,wood)
    box(x0,x1,.06,.2,.42,.86,wood); box(x0+.12,(x0+x1)/2-.1,.04,.07,.5,.78,wood); box((x0+x1)/2+.1,x1-.12,.04,.07,.5,.78,wood); box(x0,x1,.08,.2,2.45,2.52,wood); box(x0-.05,x1+.05,-.1,.2,2.86,3.16,wood)
    for zz in (.86,1.42,1.92):
        box(x0+.08,x1-.08,.35,.75,zz,zz+.03,wood); a=x0+.14
        while a<x1-.3:
          if x0<0:
            bl_=random.choice(((.17,.085,.075),(.11,.1,.085),(.24,.055,.05))); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=WP(a+bl_[0],.5,zz+.03+bl_[2]*.8)); l_=bpy.context.object; l_.scale=bl_; l_.rotation_euler[2]=random.uniform(-.3,.3); l_.data.materials.append(goods[random.choice((0,0,1))]); a+=bl_[0]*2+.05; continue
          ww=random.uniform(.1,.26); hh=random.uniform(.1,.32); box(a,a+ww,.42,.62,zz+.03,zz+.03+hh,random.choice(goods),.02); a+=ww+random.uniform(.02,.07)
    cloth=[None,None]
    for i in range(12):     # a crisp moulded awning, ribbed stripe by stripe
        a=x0+(x1-x0)*i/12; b=x0+(x1-x0)*(i+1)/12; me=bpy.data.meshes.new('aw'); m=red if i%2 else cream; AW(me,a,b); o=link(bpy.data.objects.new('aw',me)); me.materials.append(m); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.012 if MODE=='mixed' else .02
shop(-.98,.98); shop(1.22,3.18); D=-2.2
box(D-.62,D+.62,.12,.2,.05,2.6,wood); [box(D+s*.31-.24,D+s*.31+.24,.08,.12,a,b,wood,.02) for s in (-1,1) for a,b in ((.3,1.0),(1.12,2.45))]; box(D-.62,D+.62,.2,.21,2.6,3.1,gl.m,0); box(D-.78,D-.6,-.08,.2,.05,3.1,trim); box(D+.6,D+.78,-.08,.2,.05,3.1,trim); box(D-.62,D+.62,.1,.2,2.58,2.66,trim); box(D+.05,D+.085,.02,.08,1.25,1.5,cream)
moulding(-W/2,W/2,3.6,((.05,.08),(.1,.06),(.17,.07),(.2,.04)),trim)
wallrow(3.85,6.95,.94,4.0,6.25,wall); wallrow(6.95,9.7,.94,7.3,9.0,wall)
for b in bays: window(b,4.0,6.25,.94,0); window(b,7.3,9.0,.94,0)
box(-W/2+.25,W/2-.25,-.8,0,3.86,3.98,trim); rail(-W/2+.3,W/2-.3,-.75,3.98)
for a in (-3,-1.1,1.1,3): 
    for k in range(4): box(a-.08,a+.08,-.7+.16*k,0,3.86-.07*(k+1),3.86-.07*k,trim)
moulding(-W/2,W/2,6.72,((.04,.05),(.08,.05)),trim); moulding(-W/2,W/2,9.5,((.06,.1),(.14,.08),(.26,.1),(.32,.05)),trim)
for i in range(28): a=-W/2+.12+i*W/28; box(a-.05,a+.05,-.2,0,9.56,9.7,trim)
for s in (-1,1):
    for i in range(18): z=3.9+i*.31; w=.3 if i%2 else .42; a=s*W/2; box(min(a,a-s*w),max(a,a-s*w),-.035,.3,z,z+.29,trim,.012)
box(-W/2+.05,W/2-.05,1.5,1.52,.05,9.6,room.m,0); [box(-W/2+.05,W/2-.05,.3,1.5,q,q+.04,room.m,0) for q in (.05,3.5,6.9)]; lit=N('lit'); lit.set(Base_Color=(.3,.2,.1,1),Roughness=1,Emission_Color=(1,.6,.25,1),Emission_Strength=.0); lit.l(lit.math('MULTIPLY',lit.ramp(lit.noise(.9,2),(.3,(.25,)*3),(.7,(1,1,1))),.95),lit.b.inputs['Emission Strength'])
box(1.25,3.15,1.3,1.32,.4,2.9,lit.m,0)
for j in range(9):      # strips of tile, laid by hand
    for i in range(20): a=-W/2+.02+i*.35; box(a,a+.33,-.38+j*.27,-.38+j*.27+.34,9.86+j*.15+random.gauss(0,.012),9.93+j*.15+random.gauss(0,.012),roof,.02)
box(1.9,2.6,1.2,1.7,10.2,11.7,stone,.02); box(1.8,2.7,1.1,1.8,11.7,11.82,trim)
def sign(t,x,z,s):
    if len(t)>1:
        w_=.72*s; [sign(ch,x+(i-(len(t)-1)/2)*w_+random.gauss(0,.008),z+random.gauss(0,.012),s*random.uniform(.93,1.08)) for i,ch in enumerate(t)]; return
    c=bpy.data.curves.new('sign','FONT'); c.body=t; c.size=s; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.012; c.materials.append(cream); o=link(bpy.data.objects.new('sign',c)); o.location=WP(x,-.125,z); o.rotation_euler=(math.pi/2,random.gauss(0,.07),0)
sign('BOULANGERIE',0,3.01,.2); sign('TABAC',2.2,3.01,.2)
flush()
bld=[o for o in bpy.context.scene.collection.objects if o.type in('MESH','FONT')]
def again(dx,c,sc=None):     # the neighbours, same mould in another colour
    w2=P('wall%g'%dx,c,.46,.55); s2=P('shut%g'%dx,sc or (.12,.2,.3),.36)
    for o in bld:
        if o.type=='FONT' or (o.data.materials and o.data.materials[0].name=='lit'): continue
        n=o.copy(); n.location.x+=dx; n.location.z-=.02; n.rotation_euler.y=.008*(1 if dx>0 else -1); link(n)
        for a,b in ((wall,w2),(shut,s2)):
            if o.data.materials and o.data.materials[0]==a: n.data=o.data.copy(); n.data.materials[0]=b
again(-W-.02,(.68,.58,.34)); again(W+.02,(.62,.4,.32),(.25,.3,.3))
def closed(dx,wins,c,ajar=0):     # neighbours keep some shutters shut
    m=P('shut%g'%dx,c,.36)
    for x,z0,z1 in wins:
        B.clear(); old=set(bpy.data.objects)
        for s in (-1,1):
            L=x-.47 if s<0 else x+.005; R=L+.465
            for p,q in ((L,L+.05),(R-.05,R)): box(p,q,.02,.07,z0,z1,m)
            for k_ in (0,.48,1): z=z0+(z1-z0-.07)*k_; box(L,R,.02,.07,z,z+.07,m)
            z=z0+.09
            while z<z1-.1: box(L+.045,R-.045,.03,.065,z,z+.034,m,.004); z+=.06
        flush()
        for o in set(bpy.data.objects)-old: o.location.x+=dx
closed(-W-.02,((0,7.3,9.0),(2.2,4.0,6.25)),(.12,.2,.3)); closed(W+.02,((-2.2,7.3,9.0),(0,4.0,6.25),(2.2,7.3,9.0)),(.25,.3,.3)); closed(0,((-2.2,7.3,9.0),),(.13,.27,.19))
def pavement(y0,y1):
    k=P('kerb',(.42,.39,.33),.9,.2); B.clear()
    for i in range(-11,12):
        for j in range(int((y1-y0)/.95)+1): a=i*.95+.47*(j%2)+random.gauss(0,.01); box(a,a+.93,y0+j*.95,min(y1,y0+j*.95+.93),-.16,random.gauss(0,.014),k,.012)
    ply=N('ply'); co=ply.n('ShaderNodeTexCoord'); wv=ply.n('ShaderNodeTexWave',bands_direction='Z'); wv.inputs['Scale'].default_value=2.6; wv.inputs['Distortion'].default_value=.5; ply.l(co.outputs['Object'],wv.inputs[0]); q=ply.mix(1.,ply.tex(MAT+'fine_grained_wood/col.jpg',.25),ply.ramp(wv.outputs[1],(.4,(.35,.28,.2)),(.6,(.95,.85,.7))),'MULTIPLY'); ply.l(q,ply.b.inputs['Base Color']); ply.set(Roughness=.8); box(-10.9,10.9,-6.6,3,-.75,-.165,ply.m,.02); flush()
    r=N('road'); r.l(r.mix(1.,r.tex(MAT+'asphalt_02/col.jpg',.35),(.7,.7,.72,1),'MULTIPLY'),r.b.inputs['Base Color']); r.set(Roughness=.95); r.bump(r.noise(60,4),.4,.01); plane(10.85,3.2,r.m,(0,-3.38,-.155))
    bk=N('dark'); bk.set(Base_Color=(.014,.012,.01,1),Roughness=1,Specular_IOR_Level=0); plane(80,60,bk.m,(0,30,0),(math.pi/2,0,0)); t=N('table'); t.l(t.mix(1.,t.tex(MAT+'fine_grained_wood/col.jpg',.06),(.45,.3,.2,1),'MULTIPLY'),t.b.inputs['Base Color']); t.set(Roughness=.45); plane(60,60,t.m,(0,0,-.76))
def lamp(at=(0,-1,2),e=27000):   # one lamp low at the front left, a breath of cool light from behind, black room
    W_=bpy.context.scene.world.node_tree.nodes['Background']; W_.inputs[0].default_value=(.95,.95,.97,1); W_.inputs[1].default_value=.11
    l=bpy.data.lights.new('lamp','SPOT'); l.energy=e; l.color=(1,.94,.85); l.shadow_soft_size=.7; l.spot_size=math.radians(95); l.spot_blend=.95; o=link(bpy.data.objects.new('lamp',l)); o.visible_glossy=False; o.location=(at[0]-9,at[1]-9,at[2]+7); o.rotation_euler=(V(at)-V(o.location)).to_track_quat('-Z','Y').to_euler()
    area((7,6,11),(0,0,3),3,700,(.82,.9,1)); area((12,-9,4),at,6,900,(1,.93,.84))
