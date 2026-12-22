import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/verdi'); 
src=open(__import__('os').environ['MINI']+'/verdi/scene.py').read(); from hand2 import *
WH='roof'; sc=fresh(1100,700,32); H_=__import__('os').environ['MINI']+'/verdi/'
with bpy.data.libraries.load(H_+'cars.blend') as (x,y): y.objects=[o for o in x.objects if o.startswith('CAR_')]
O=y.objects; rows=[('mini',-6.,0,.5,(.42,.03,.02),1.7),('old',-3.,-.6,.5,(.36,.52,.42),1),('coupe',.2,-.4,.5,(.6,.33,.03),0),('sal',3.8,0,.5,(.5,.43,.3),0),('pick',-5.2,5.,.5,(.1,.22,.13),1.7),('brk',-1.2,5.,.5,(.05,.17,.32),.4),('van',3.,5.,.5,(.55,.5,.42),1),('bus',7.4,6.,.5,(.45,.05,.03),1.7)]
for k,X,Y,rz,c,fi in rows:
    e=link(bpy.data.objects.new('E',None)); e.location=(X,Y,0); e.rotation_euler=(0,0,rz+.75)
    for o in O:
        if o.get('car')==k:
            q=link(o.copy()); q.parent=e
            if o.get('body'): m=o.data.materials[0].copy(); m.node_tree.nodes['COL'].outputs[0].default_value=(*c,1); m.node_tree.nodes['FIN'].outputs[0].default_value=fi; q.material_slots[0].link='OBJECT'; q.material_slots[0].material=m
W_=sc.world.node_tree.nodes['Background']; mx=None; lp=None
s=src[src.index("W_=sc.world"):src.index("l=bpy.data.lights.new('s'")]; exec(s)
plane(200,200,flat('fl',(.11,.108,.1),.85,use=False),(0,0,0)); l=bpy.data.lights.new('s','SPOT'); l.energy=22000; l.color=(1,.92,.8); l.shadow_soft_size=.6; l.spot_size=1.2; l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=(-9,-10,15); o.rotation_euler=(V((0,3,0))-V(o.location)).to_track_quat('-Z','Y').to_euler()

V_=dict(roof=((-9.,-1.5,7.5),(-3.6,2.6,1.),50,.035,(-4.6,3.4,1.4)),front=((-4.6,-9.2,3.4),(-1.4,-.2,.55),50,.035,(-1.6,-1.2,.7)),back=((-9.5,14.5,4.),(-2.6,4.6,.6),50,.035,(-3.4,6.4,.8)),big=((-.8,-7.2,4.2),(4.6,3.8,.9),44,.035,(4.2,1.5,.9)))[WH]
l.energy=26000
if WH=='back': o.location=(-14,16,15); o.rotation_euler=(V((-2,4,0))-V(o.location)).to_track_quat('-Z','Y').to_euler()
cam(V_[0],V_[1],V_[2],V_[2]/1000/.16,V_[4]); shot(H_+f'mini/carclose_{WH}.jpg')