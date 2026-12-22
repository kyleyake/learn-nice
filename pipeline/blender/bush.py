import sys,os; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
fresh(1500,640,48); MODE='mixed'; src=open(S+'/blend/kitlib.py').read(); exec(src.split('wall=P(')[0].replace("fresh(1300,1000,56)","").replace("from common import *","")); rng=np.random.default_rng(4)
exec('B={}\n'+src[src.index('def box('):src.index('HANG=set()')]); exec(src[src.index('def lamp('):]); e=enamel()
g=N('soil'); g.l(g.ramp(g.noise(50,5,.7),(.3,(.06,.045,.03)),(.7,(.2,.15,.1))),g.b.inputs['Base Color']); g.set(Roughness=1); g.bump(g.noise(70,5,.75),1.,.05); gd=plane(7,1.9,g.m); granules(gd,30000,[(.08,.06,.04),(.16,.12,.08),(.27,.22,.16)],rng,(.004,.018),.01); grass(-6.6,6.6,-1.8,1.8,70000,rng,0,[(.11,.15,.045),(.2,.23,.08),(.36,.32,.15)])
bark=N('bark'); bark.l(bark.ramp(bark.noise(14,4),(.35,(.05,.034,.022)),(.65,(.2,.15,.1))),bark.b.inputs['Base Color']); bark.set(Roughness=.8); bark.bump(bark.noise(26,5,.7),1.,.04)
for i,kind in enumerate(('wool','foam','flock')):
    X=(i-1)*4.1; r=np.random.default_rng(4+i*0); t=lump('t%d'%i,clumps(X+.35,.35,2.75,.85,r),.12,3.,.045); trunk(X+.35,.35,2.8,bark.m,2); b=lump('b%d'%i,bushy(X-1.05,-.5,1.2,.7,r,9),.17,3,.03); foliage(kind,t,.7,GREEN,rng); foliage(kind,b,.28,OLIVE,rng)
    figure(('kana1','plaid','walker')[i],(X+.45,-.95,0),(i-1)*-8+5,e)
W_=N('dark'); W_.set(Base_Color=(.014,.012,.01,1),Roughness=1,Specular_IOR_Level=0); plane(60,60,W_.m,(0,20,0),(math.pi/2,0,0)); plane(60,60,W_.m,(0,0,-.3))
lamp((0,-1,1.5),21000); bpy.context.scene.view_settings.exposure=-.35; cam((0,-15.5,2.6),(-.1,0,1.72),47,.5,(0,-.8,1.5)); shot(S+'/blend/e_bush.jpg')
