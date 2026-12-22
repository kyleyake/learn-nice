import sys,os; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
shots=sys.argv[sys.argv.index('--')+1].split(','); fresh(1400,1050,40); exec(open(S+'/blend/kitlib.py').read()); rng=np.random.default_rng(4); PLANE=[(.06,.075,.03),(.11,.125,.05),(.17,.18,.075),(.25,.24,.11)]; pavement(-3.0,0); e=enamel()
# plain people, upright, apart, not doing anything in particular
for n,x,y,a in (('plaid',-3.6,-1.5,6),('kana3',-2.35,-1.75,-3),('suit2',-1.0,-1.35,4),('walker',.35,-1.8,-8),('man',1.6,-1.3,3),('plaid2',2.75,-1.75,-5),('kana1',3.75,-1.3,-10)): figure(n,(x,y,.005),a,e)
bark=N('bark'); bark.l(bark.ramp(bark.noise(14,4),(.35,(.05,.034,.022)),(.65,(.2,.15,.1))),bark.b.inputs['Base Color']); bark.set(Roughness=.8); bark.bump(bark.noise(26,5,.7),1.,.04)
t=lump('tree',clumps(0,0,3.1,1.0,rng),.12,3.,.045); t.location=(4.9,-2.3,0); trunk(4.9,-2.3,3.2,bark.m,2); k0=len(bpy.context.scene.collection.objects); foliage(os.environ.get('LEAF','flock'),t,1,PLANE,rng)
for o in list(bpy.context.scene.collection.objects)[k0:]: o.location=t.location
lamp(); bpy.context.scene.view_settings.exposure=-.35
if 'wide' in shots: cam((4,-28,8),(.1,0,4.6),44,.6,(0,-1.5,2)); shot(f'{S}/blend/e_wide_{MODE}.jpg')
if 'eye' in shots: cam((1.6,-10.8,1.75),(.35,0,2.15),42,.4,(0,-1.6,1.3)); shot(f'{S}/blend/e_eye_{MODE}.jpg')
if 'close' in shots: cam((-.5,-6.6,2.2),(-.5,0,2.5),58,.4,(-.4,-.7,2.3)); shot(f'{S}/blend/e_close_{MODE}.jpg')
