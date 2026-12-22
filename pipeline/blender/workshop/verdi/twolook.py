import sys; H_=__import__('os').environ['MINI']+'/verdi/'; sys.path.insert(0,H_); src=open(H_+'scene.py').read(); from hand2 import *
sc=fresh(1500,800,44)
with bpy.data.libraries.load(H_+'twos.blend') as (x,y): y.objects=[o for o in x.objects if o.startswith('CAR_')]
for k,X,Y,rz,c in(('scoot',-1.7,0,.95,(.3,.5,.42)),('bike',.1,.1,.95,(.42,.05,.03)),('moto',2.,0.1,.95,(.05,.16,.3)),('scoot',1.,2.6,2.3,(.6,.55,.42)),('bike',-1.1,2.5,2.2,(.05,.17,.1)),('moto',3.,2.9,2.3,(.5,.27,.03))):
    e=link(bpy.data.objects.new('E',None)); e.location=(X,Y,0); e.rotation_euler=(0,0,rz)
    for o in y.objects:
        if o.get('car')==k:
            q=link(o.copy()); q.parent=e
            if o.get('body'): m=o.data.materials[0].copy(); m.node_tree.nodes['COL'].outputs[0].default_value=(*c,1); q.material_slots[0].link='OBJECT'; q.material_slots[0].material=m
exec(src[src.index("W_=sc.world"):src.index("l=bpy.data.lights.new('s'")]); figure('n_coat',(-.6,1.5,0),20,enamel())
plane(200,200,flat('fl',(.16,.155,.14),.85,use=False),(0,0,0)); l=bpy.data.lights.new('s','SPOT'); l.energy=5000; l.color=(1,.92,.8); l.shadow_soft_size=.25; l.spot_size=1.2; l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=(-4,-5,7); o.rotation_euler=(V((0,1,0))-V(o.location)).to_track_quat('-Z','Y').to_euler()
cam((-.2,-6.6,2.9),(.35,1.,.5),46,.046/.07,(0,.1,.6)); shot(H_+'mini/twos.jpg')
