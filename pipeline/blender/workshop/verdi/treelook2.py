import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/verdi'); from hand2 import *
H_=__import__('os').environ['MINI']+'/verdi/'; src=open(H_+'scene.py').read(); sc=fresh(1500,800,48)
for i,k in enumerate(('leafa','crumba','leafb')):
    with bpy.data.libraries.load(H_+f'tree_{k}.blend') as (x,y): y.objects=list(x.objects)
    e=link(bpy.data.objects.new('E',None)); e.location=((i-1)*9.5,0,0)
    for o in y.objects: link(o); o.parent=o.parent or e
    figure('n_dress',((i-1)*9.5+1.6,-2.2,0),20,enamel())
exec(src[src.index("W_=sc.world"):src.index("l=bpy.data.lights.new('s'")]); plane(300,300,flat('fl',(.42,.36,.26),.9,use=False),(0,0,0))
l=bpy.data.lights.new('s','SPOT'); l.energy=1.5e5; l.color=(1,.92,.8); l.shadow_soft_size=1.6; l.spot_size=1.; l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=(-22,-28,34); o.rotation_euler=(V((0,0,6))-V(o.location)).to_track_quat('-Z','Y').to_euler(); cam((0,-44,15),(0,0,6),52,.09,(0,-2,6)); shot(H_+'mini/trees.jpg')
