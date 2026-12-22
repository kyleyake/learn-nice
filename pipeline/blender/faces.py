import sys,os; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
fresh(1600,900,56); e=enamel(); N_=('kana2','plaid','walker','man','kana1','suit')
for i,n in enumerate(N_): figure(n,((i-2.5)*.66,(i%2)*.2,0),(-22,14,-30,20,-12,26)[i],e)
g=N('board'); g.l(g.mix(1.,g.tex(MAT+'Paper001/Paper001_1K-JPG_Color.jpg',.6),(.3,.27,.23,1),'MULTIPLY'),g.b.inputs['Base Color']); g.set(Roughness=.9); plane(12,6,g.m); bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value=.09; plane(20,20,N('bk').set(Base_Color=(.05,.045,.04,1),Roughness=1).m,(0,6,0),(math.pi/2,0,0))
area((-3,-3.8,4),(0,0,.9),.7,330,(1,.96,.9)); area((3.5,2.2,3),(0,0,1),1.2,90,(.88,.93,1)); area((4,-4,2),(0,0,1),2.5,60,(1,.96,.9))
cam((0,-8,1.75),(0,0,.86),66,.5,(0,.05,1.2)); shot(S+'/blend/e_faces.jpg')
