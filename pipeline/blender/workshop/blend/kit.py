# the same house as a moulded plastic kit: straight edges, fine relief, glazing, stucco, a wash in the grooves
import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
fresh(1300,1000,56)
def P(name,c,rough=.42,stucco=0,wash=.75):
    m=N(name); ao=m.n('ShaderNodeAmbientOcclusion',samples=6); ao.inputs['Distance'].default_value=.12; w=m.mix(m.ramp(ao.outputs[1],(.35,(wash,)*3),(.9,(0,0,0))),(*c,1),(*[x*.22+.006 for x in c],1)); g=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,.55); m.l(g.outputs['Object'],mp.inputs[0]); q=m.n('ShaderNodeTexNoise'); q.inputs['Detail'].default_value=5; m.l(mp.outputs[0],q.inputs['Vector']); w=m.mix(m.ramp(q.outputs[0],(.52,(0,0,0)),(.75,(.35,)*3)),w,(*[x*.55 for x in c],1)); m.l(w,m.b.inputs['Base Color']); m.set(Roughness=rough,Subsurface_Weight=.08,Subsurface_Scale=.03,Specular_IOR_Level=.5)
    if stucco: m.bump(m.noise(55,3,.6),stucco,.012)
    return m.m
wall=P('wall',(.62,.29,.1),.46,.55); stone=P('stone',(.6,.52,.38),.42,.15); trim=P('trim',(.74,.69,.58),.38); shut=P('shut',(.07,.2,.13),.36); wood=P('wood',(.12,.05,.025),.36); iron=P('iron',(.015,.017,.02),.4,0,.2); roof=P('roof',(.42,.13,.06),.5); red=P('red',(.5,.045,.035),.4); cream=P('cream',(.78,.72,.6),.4)
gl=N('glass'); gl.set(Base_Color=(.02,.026,.032,1),Roughness=.06,Specular_IOR_Level=.8); gl.bump(gl.noise(1.3,1),.05,.02); cur=N('curtain'); cur.set(Base_Color=(.7,.66,.56,1),Roughness=.9)
B={}
def box(x0,x1,y0,y1,z0,z1,m,b=.008): B.setdefault((m.name,b),(m,[]))[1].append((x0,x1,y0,y1,z0,z1))
def flush():
    for (n,b),(m,L) in B.items():
        v=[];f=[]
        for x0,x1,y0,y1,z0,z1 in L:
            i=len(v); v+=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; f+=[tuple(i+k for k in q) for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
        me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); o=link(bpy.data.objects.new(n,me)); me.materials.append(m)
        if b: q=o.modifiers.new('b','BEVEL'); q.width=b; q.segments=2
W=7.; bays=(-2.2,0,2.2)          # front face at y=0, street side is -y
def wallrow(z0,z1,ow,oz0,oz1,m):
    xs=[-W/2]+[s for b in bays for s in (b-ow/2,b+ow/2)]+[W/2]
    for i in range(0,len(xs),2): box(xs[i],xs[i+1],0,.3,z0,z1,m,0)
    for b in bays: box(b-ow/2,b+ow/2,0,.3,z0,oz0,m,0); box(b-ow/2,b+ow/2,0,.3,oz1,z1,m,0)
def moulding(x0,x1,z,steps,m): # stepped cornice
    for d,h in steps: box(x0-d,x1+d,-d,.05,z,z+h,m,.006); z+=h
def window(x,z0,z1,w,open_):
    box(x-w/2,x+w/2,.2,.21,z0,z1,gl.m,0); box(x-w/2,x-w*.18,.26,.27,z0,z1,cur.m,0); box(x+w*.2,x+w/2,.26,.27,z0,z1,cur.m,0)
    for a,b in ((x-w/2,x-w/2+.06),(x+w/2-.06,x+w/2),(x-.035,x+.035)): box(a,b,.13,.2,z0,z1,trim)
    for k in (0,.36,.7,1): z=z0+(z1-z0-.05)*k; box(x-w/2,x+w/2,.145,.2,z,z+.05,trim)
    for a,b in ((x-w/2-.14,x-w/2),(x+w/2,x+w/2+.14)): box(a,b,-.06,.13,z0,z1+.14,trim)
    box(x-w/2,x+w/2,-.06,.13,z1,z1+.14,trim); moulding(x-w/2-.14,x+w/2+.14,z1+.14,((.08,.05),(.13,.05),(.17,.04)),trim); box(x-w/2-.2,x+w/2+.2,-.14,.13,z0-.09,z0,trim)
    for s in (-1,1):
        a=x+s*(w/2+.17+.27); L,R=a-.26,a+.26; y=-.075
        for p,q in ((L,L+.055),(R-.055,R)): box(p,q,y-.03,y+.045,z0,z1,shut)
        for k in (0,.48,1): z=z0+(z1-z0-.07)*k; box(L,R,y-.03,y+.045,z,z+.07,shut)
        z=z0+.09
        while z<z1-.1: box(L+.05,R-.05,y-.012,y+.04,z,z+.032,shut,.004); z+=.052
def rail(x0,x1,y,z,h=.92):
    box(x0,x1,y-.02,y+.02,z+h,z+h+.05,iron); box(x0,x1,y-.015,y+.015,z+.07,z+.1,iron); n=int((x1-x0)/.115)
    for i in range(n+1): a=x0+(x1-x0)*i/n; box(a-.011,a+.011,y-.011,y+.011,z,z+h,iron,0)
# ground floor: rusticated stone, a glazed shop, an entrance door
for i in range(9):
    z=.42+i*.335
    for a,b in ((-W/2,-3.0),(-1.42,-.98),(.98,1.22),(3.18,W/2)): box(a,b,-.05,.3,z+.012,z+.323,stone,.018); box(a,b,0,.3,z,z+.335,stone,0)
box(-W/2,W/2,-.09,.3,0,.42,stone,.02); box(-W/2,W/2,0,.3,3.1,3.6,stone,0)
def shop(x0,x1):
    box(x0,x1,.2,.21,.42,3.1,gl.m,0); 
    for a in (x0,x1-.08,(x0+x1)/2-.03): box(a,a+.07,.08,.2,.42,3.1,wood)
    box(x0,x1,.06,.2,.42,.86,wood); box(x0+.12,(x0+x1)/2-.1,.04,.07,.5,.78,wood); box((x0+x1)/2+.1,x1-.12,.04,.07,.5,.78,wood); box(x0,x1,.08,.2,2.45,2.52,wood); box(x0-.05,x1+.05,-.1,.2,2.86,3.16,wood)
    for i in range(12):     # a crisp moulded awning, ribbed stripe by stripe
        a=x0+(x1-x0)*i/12; b=x0+(x1-x0)*(i+1)/12; me=bpy.data.meshes.new('aw'); m=red if i%2 else cream; me.from_pydata([(a,-.05,2.84),(b,-.05,2.84),(b,-.95,2.42),(a,-.95,2.42),(b,-.955,2.24),((a+b)/2,-.955,2.19),(a,-.955,2.24)],[],[(0,1,2,3),(3,2,4,5,6)]); o=link(bpy.data.objects.new('aw',me)); me.materials.append(m); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.035
shop(-.98,.98); shop(1.22,3.18); D=-2.2
box(D-.62,D+.62,.12,.2,.05,2.6,wood); [box(D+s*.31-.24,D+s*.31+.24,.08,.12,a,b,wood,.02) for s in (-1,1) for a,b in ((.3,1.0),(1.12,2.45))]; box(D-.62,D+.62,.2,.21,2.6,3.1,gl.m,0); box(D-.78,D-.6,-.08,.2,.05,3.1,trim); box(D+.6,D+.78,-.08,.2,.05,3.1,trim); box(D-.62,D+.62,.1,.2,2.58,2.66,trim); box(D+.05,D+.085,.02,.08,1.25,1.5,cream)
moulding(-W/2,W/2,3.6,((.05,.08),(.1,.06),(.17,.07),(.2,.04)),trim)
wallrow(3.85,6.95,1.1,4.0,6.25,wall); wallrow(6.95,9.7,1.05,7.3,9.0,wall)
for b in bays: window(b,4.0,6.25,1.1,0); window(b,7.3,9.0,1.05,0)
box(-W/2+.25,W/2-.25,-.8,0,3.86,3.98,trim); rail(-W/2+.3,W/2-.3,-.75,3.98)
for a in (-3,-1.1,1.1,3): 
    for k in range(4): box(a-.08,a+.08,-.7+.16*k,0,3.86-.07*(k+1),3.86-.07*k,trim)
moulding(-W/2,W/2,6.72,((.04,.05),(.08,.05)),trim); moulding(-W/2,W/2,9.5,((.06,.1),(.14,.08),(.26,.1),(.32,.05)),trim)
for i in range(28): a=-W/2+.12+i*W/28; box(a-.05,a+.05,-.2,0,9.56,9.7,trim)
for s in (-1,1):
    for i in range(18): z=3.9+i*.31; w=.3 if i%2 else .42; a=s*W/2; box(min(a,a-s*w),max(a,a-s*w),-.035,.3,z,z+.29,trim,.012)
flush()
r=N('road'); r.l(r.mix(1.,r.tex(MAT+'asphalt_02/col.jpg',.35),(.75,.75,.78,1),'MULTIPLY'),r.b.inputs['Base Color']); r.set(Roughness=.95); plane(40,40,r.m,(0,0,-.16)); k=N('kerb'); k.l(k.mix(1.,k.tex(MAT+'white_plaster_02/col.jpg',.5),(.62,.56,.47,1),'MULTIPLY'),k.b.inputs['Base Color']); k.set(Roughness=.9); k.bump(k.noise(50,4),.3,.01); B.clear(); box(-15,15,-2.6,.3,-.16,0,k.m,.02); flush(); plane(30,20,N('back').set(Base_Color=(.24,.27,.31,1),Roughness=1).m,(0,14,10),(math.pi/2,0,0))
e=enamel(); [figure(n,(x,y,0),a,e) for n,x,y,a in (('plaid',-1.1,-1.3,150),('kana1',.7,-1.0,20),('man',2.3,-1.5,-60),('walker',-2.6,-1.4,-50))]
area((-9,-13,13),(0,0,3),3,3600,(1,.93,.84)); area((12,-9,6),(0,0,3),6,700,(.8,.88,1))
cam((2.6,-14.6,3.4),(-.1,0,3.25),52,.7,(0,-.4,2)); shot(f'{S}/blend/house_kit.jpg')
