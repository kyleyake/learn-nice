import sys,os; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
which=sys.argv[sys.argv.index('--')+1]; fresh(1400,1050,44); exec(open(S+'/blend/kitlib.py').read()); rng=np.random.default_rng(4); pavement(-3.4,0); e=enamel()
Y=-7.; g=N('soil'); g.l(g.ramp(g.noise(50,5,.7),(.3,(.1,.07,.04)),(.5,(.22,.16,.09)),(.7,(.36,.29,.18))),g.b.inputs['Base Color']); g.set(Roughness=1); g.bump(g.noise(70,5,.75),1.,.05); plane(9,2.3,g.m,(0,Y,0)); gd=plane(5,2.2,g.m,(0,0,.0)); gd.data.transform(mathutils.Matrix.Translation((0,Y,0))); granules(gd,26000,[(.12,.085,.05),(.25,.19,.12),(.42,.35,.25)],rng,(.004,.018),.01); grass(-5,5,Y-2.2,Y+2.2,60000,rng)
bark=N('bark'); bark.l(bark.ramp(bark.noise(14,4),(.35,(.05,.034,.022)),(.65,(.2,.15,.1))),bark.b.inputs['Base Color']); bark.set(Roughness=.8); bark.bump(bark.noise(26,5,.7),1.,.04); trunk(0,Y+.6,3.2,bark.m,2)
tr=lump('tree',clumps(0,Y+.6,3.1,1.05,rng),.12,3.,.045); b1=lump('b1',bushy(1.8,Y-.35,1.5,.62,rng,9),.17,3,.03); b2=lump('b2',bushy(-1.8,Y-.1,1.3,.78,rng,9),.17,3,.03); b3=lump('b3',bushy(2.7,Y+.75,1.3,.55,rng),.16,3,.03)
for o,n,c in ((tr,1,GREEN),(b1,.32,OLIVE),(b2,.32,DEEP),(b3,.24,GREEN)): foliage(which,o,n,c,rng)
figure('plaid',(.75,Y-.8,0),12,e); figure('kana1',(-.8,Y-.75,0),18,e)
area((-5,-14,8),(0,Y,1.5),2,1300,(1,.92,.8)); area((6,-11,3),(0,Y,1.5),3,170,(.8,.88,1)); area((-9,-9,14),(0,0,1),4,1300,(1,.92,.8)); area((1,-3.6,6),(0,Y,2),1.6,260)
cam((.3,Y-9.2,2.3),(.15,Y,1.95),52,.32,(0,Y-.6,1.6)); shot(f'{S}/blend/fol_{which}.jpg')
