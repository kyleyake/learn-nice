import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
which,bl=sys.argv[sys.argv.index('--')+1:][:2]; fresh(1300,1000,80); cache={}
def mat(col,role,em):
    k=(col,role,em)
    if k in cache: return cache[k]
    h=[int(col[i:i+2],16)/255 for i in (1,3,5)]; L=tuple(x**2.2 for x in h); m=N(which); cache[k]=m.m
    if which=='paper':
        t=m.tex(MAT+'Paper001/Paper001_1K-JPG_Color.jpg',.8); c=m.mix(.75,(*L,1),t,'MULTIPLY'); c=m.mix(1.,c,m.ramp(m.noise(1.1,4),(.3,(.9,.9,.88)),(.7,(1.12,1.1,1.08))),'MULTIPLY'); m.l(c,m.b.inputs['Base Color']); m.set(Roughness=.95); x=m.bump(m.noise(130,5,.75),.35,.006); m.bump(m.noise(9,3),.2,.012,x)
    else:
        g=np.dot(L,(.3,.59,.11)); c=tuple(max(0,g+(x-g)*1.12) for x in L); ao=m.n('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.28; w=m.mix(m.ramp(ao.outputs[1],(.3,(.8,)*3),(.9,(0,0,0))),(*c,1),(*[x*.3 for x in c],1)); w=m.mix(m.ramp(m.noise(2.2,5,.65),(.5,(0,0,0)),(.8,(.3,)*3)),w,(*[x*.6+.02 for x in c],1)); m.l(w,m.b.inputs['Base Color'])
        m.l(m.ramp(m.noise(6,3),(.3,(.34,)*3),(.7,(.52,)*3)),m.b.inputs['Roughness']); m.set(Subsurface_Weight=.05,Subsurface_Scale=.03); bv=m.n('ShaderNodeBevel',samples=6); bv.inputs['Radius'].default_value=.022; bv.outputs[0]; m.bump(m.noise(20,2),.06,.006,bv.outputs[0])
    if em and em!='000000': m.b.inputs['Emission Color'].default_value=(*L,1); m.b.inputs['Emission Strength'].default_value=.35
    return m.m
def house(name,x,y):
    for q in json.load(open(f'{S}/blend/{name}.json')):
        a=np.frombuffer(base64.b64decode(q['p']),np.float32).reshape(-1,3); a=np.c_[a[:,0],-a[:,2],a[:,1]]; n=len(a)//3; me=bpy.data.meshes.new('h'); me.vertices.add(n*3); me.vertices.foreach_set('co',a.astype(np.float32).ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index',np.arange(n*3,dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(n,dtype=np.int32)*3); me.update(calc_edges=True); me.materials.append(mat(q['col'],q['role'],q['em'])); o=link(bpy.data.objects.new('h',me)); o.location=(x,y,0)
    print('HOUSE',name)
for i,n in enumerate(bl.split(',')): house(n,i*7.05-3.5,0)
a=N('road'); a.l(a.mix(1.,a.tex(MAT+'asphalt_02/col.jpg',.35),(.75,.75,.78,1),'MULTIPLY'),a.b.inputs['Base Color']); a.set(Roughness=.95); a.bump(a.noise(60,4),.4,.01); plane(40,40,a.m,(0,0,-.16)); k=N('kerb'); k.l(k.mix(1.,k.tex(MAT+'white_plaster_02/col.jpg',.5),(.62,.56,.47,1),'MULTIPLY'),k.b.inputs['Base Color']); k.set(Roughness=.9); k.bump(k.noise(50,4),.3,.01)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,-3.4,-.08)); o=bpy.context.object; o.scale=(30,3.2,.16); o.data.materials.append(k.m)
e=enamel()
for n,x,y,r in (('plaid',-1.6,-3.9,150),('kana1',.6,-3.6,20),('man',2.1,-4.2,-60),('walker',-3.3,-3.7,-50)): figure(n,(x,y,0),r,e)
area((-9,-13,13),(0,-2,3),3,3600,(1,.93,.84)); area((12,-9,6),(0,-2,3),6,700,(.8,.88,1))
cam((3.2,-17.5,3.4),(-.2,-2,3.3),52,.7,(0,-3.2,2)); shot(f'{S}/blend/house_{which}.jpg')
