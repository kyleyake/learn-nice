import sys,os; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
shots=sys.argv[sys.argv.index('--')+1].split(','); fresh(1400,1050,40); exec(open(S+'/blend/kitlib.py').read()); rng=np.random.default_rng(4); pavement(-3.0,0); e=enamel()
disc=P('good_base',(.2,.19,.16),.5)
def stand(n,x,y,a,lean=0):
    o=figure(n,(x,y,.03),a,e); o.rotation_euler[1]=math.radians(lean); bpy.ops.mesh.primitive_cylinder_add(radius=.33,depth=.035,location=(x,y,.015),vertices=40); bpy.context.object.data.materials.append(disc)
# an ordinary pavement; one of them faces the wall
for n,x,y,a,l in (('plaid',-2.75,-1.75,48,1),('kana1',-1.85,-1.35,-52,-1),('man',.15,-.75,176,0),('walker',1.45,-1.95,-62,-1),('suit',2.95,-1.6,38,0),('kana2',3.8,-1.35,-46,1)): stand(n,x,y,a,l)
w=figure('suit',(.1,.55,3.9),4,e)
bark=N('bark'); bark.l(bark.ramp(bark.noise(14,4),(.35,(.05,.034,.022)),(.65,(.2,.15,.1))),bark.b.inputs['Base Color']); bark.set(Roughness=.8); bark.bump(bark.noise(26,5,.7),1.,.04)
t=lump('tree',clumps(0,0,3.1,1.0,rng),.12,3.,.045); t.location=(4.9,-2.3,0); trunk(4.9,-2.3,3.2,bark.m,2); k0=len(bpy.context.scene.collection.objects); foliage(os.environ.get('LEAF','flock'),t,1,GREEN,rng)
for o in list(bpy.context.scene.collection.objects)[k0:]: o.location=t.location
lamp(); bpy.context.scene.view_settings.exposure=-.35
if 'wide' in shots: cam((4,-28,8),(.1,0,4.6),44,.6,(0,-1.5,2)); shot(f'{S}/blend/e_wide_{MODE}.jpg')
if 'eye' in shots: cam((1.6,-10.8,1.75),(.35,0,2.15),42,.4,(0,-1.6,1.3)); shot(f'{S}/blend/e_eye_{MODE}.jpg')
if 'close' in shots: cam((-.5,-6.6,2.2),(-.5,0,2.5),58,.4,(-.4,-.7,2.3)); shot(f'{S}/blend/e_close_{MODE}.jpg')
