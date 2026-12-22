import sys,os; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
a=sys.argv[sys.argv.index('--')+1:]; F,O,ex,ey,ez,tx,ty,tz,lens,q=a[0],a[1],*map(float,a[2:10])
sc=fresh(1100,1100,int(64*q))
for f in F.split(','):
    with bpy.data.libraries.load(f+'.blend') as (x,y): y.objects=x.objects
    [link(o) for o in y.objects if o and o.type not in('LIGHT','CAMERA')]
g=N('g'); g.set(Base_Color=(.2,.18,.16,1),Roughness=.95); plane(300,600,g.m,(-75,-30,-.02))
W_=sc.world.node_tree.nodes['Background']; W_.inputs[0].default_value=(.95,.95,.97,1); W_.inputs[1].default_value=.12
def spot(loc,to,e_,col,ang,size): l=bpy.data.lights.new('s','SPOT'); l.energy=e_; l.color=col; l.shadow_soft_size=size; l.spot_size=math.radians(ang); l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
spot((tx+45,ty-50,62),(tx,ty,8),1500000,(1,.9,.77),50,3.)
cam((ex,ey,ez),(tx,ty,tz),lens,99,(tx,ty,tz)); shot(os.path.abspath(O))
