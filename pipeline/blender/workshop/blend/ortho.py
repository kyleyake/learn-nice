import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
sc=fresh(1900,1000,16); m=N('flat'); m.l(m.n('ShaderNodeVertexColor',layer_name='paint').outputs[0],m.b.inputs['Base Color']); m.set(Roughness=.7)
names=sys.argv[sys.argv.index('--')+1].split(',')
for i,n in enumerate(names):
    for k,r in enumerate((0,180)): o=figure(n,(i*2+k*.95,0,0),r,m.m); 
    v=np.array([x.co for x in o.data.vertices]); print('BOX',n,v.min(0).round(3),v.max(0).round(3))
g=N('g'); g.set(Base_Color=(.3,.3,.3,1)); r=N('r'); r.set(Base_Color=(1,0,0,1))
for z in range(0,19): plane(len(names),.001 if z%5 else .001,r.m if z%5==0 else g.m,(len(names)-.5,.6,z*.1),(math.pi/2,0,0)); o=bpy.context.scene.collection.objects[-1]; o.scale=(1.1,4 if z%5==0 else 2,1)
area((3,-8,5),(3,0,1),6,900); c=cam((len(names)-.5,-10,.92),(len(names)-.5,0,.92)); c.data.type='ORTHO'; c.data.ortho_scale=len(names)*2; shot(S+'/blend/ortho.jpg')
