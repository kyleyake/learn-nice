import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
fresh(1500,950,80); e=enamel(); g=N('board'); c=g.tex(MAT+'Paper001/Paper001_1K-JPG_Color.jpg',.6); g.l(g.mix(1.,c,(.72,.66,.56,1),'MULTIPLY'),g.b.inputs['Base Color']); g.set(Roughness=.9); g.bump(g.noise(90,4),.3,.004); plane(12,12,g.m)
for i,(n,rz) in enumerate([('plaid',160),('kana1',10),('walker',-15),('man',0),('skirt',5),('kana2',-20)]): figure(n,((i-2.5)*.82,(i%2)*.25,0),rz,e)
area((-3.5,-3.5,4.5),(0,0,.9),1.6,330,(1,.93,.84)); area((4,-1.5,2.5),(0,0,.9),2.5,70,(.8,.88,1)); area((1,4,3.5),(0,0,1),1.2,160)
cam((0,-7.2,1.9),(0,0,.86),58,.35); shot(S+'/blend/figs1.jpg'); cam((.2,-3.4,1.5),(-.35,.1,1.15),75,.35); shot(S+'/blend/figs2.jpg')
