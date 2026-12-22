import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
OUT=S+'/lab/street/'; SFX=os.environ.get('SFX',''); want=sys.argv[sys.argv.index('--')+1].split(','); q_=float(sys.argv[-1])
sc=fresh(1600,900,int(64*q_)); sc.cycles_curves.shape='THICK'; sc.render.resolution_percentage=int(100*min(1,.5+.5*q_)) if q_<1 else 100
SRC={}
def put(k,loc=(0,0,0),rz=0,s=1):
    if k not in SRC:
        with bpy.data.libraries.load(OUT+f'parts/{k}.blend') as (a,b): b.objects=a.objects
        O=[o for o in b.objects if o and o.type not in('LIGHT','CAMERA')]; SRC[k]=O; N_=O
    else:
        mp={o:o.copy() for o in SRC[k]}; [setattr(c,'parent',mp[o.parent]) or setattr(c,'matrix_parent_inverse',o.matrix_parent_inverse.copy()) for o,c in mp.items() if o.parent in mp]; N_=list(mp.values())
    e=link(bpy.data.objects.new('E',None)); [link(o) for o in N_]
    for o in N_:
        if o.parent is None or o.parent is SRCROOT.get(k): o.parent=e; o.matrix_parent_inverse=mathutils.Matrix()
    SRCROOT.setdefault(k,e); e.location=loc; e.rotation_euler=(0,0,rz); e.scale=(s,)*3
SRCROOT={}

put('alleyground'); put('alley'); Q=math.pi/2
put('h2',(-2.5,.9,0),Q); put('h5',(-2.5,8.2,0),Q); put('h4',(2.5,.9,0),-Q); put('h3',(2.5,8.2,0),-Q); put('h1',(1.2,13.2,0))
put('tissue',(-1.95,3.95,0),.4,.6); put('tissue',(1.95,5.2,0),2,.62); put('tissue',(1.95,-.3,0),1.2,.5)
e=enamel()
for n,x,y,r in (('n_dress2',.6,3.4,165),('n_coat',-1.0,8.6,20)): figure(n,(x,y,-.03),r,e)
bk=N('dark'); bk.set(Base_Color=(.012,.01,.009,1),Roughness=1,Specular_IOR_Level=0); bk.set(Base_Color=(0,0,0,1)); plane(90,90,bk.m,(0,24,0),(math.pi/2,0,0))
W_=sc.world.node_tree.nodes['Background']; W_.inputs[0].default_value=(.95,.95,.97,1); W_.inputs[1].default_value=.05
def spot(loc,to,e_,col,ang,size): l=bpy.data.lights.new('s','SPOT'); l.energy=e_; l.color=col; l.shadow_soft_size=size; l.spot_size=math.radians(ang); l.spot_blend=1; o=link(bpy.data.objects.new('s',l)); o.visible_glossy=False; o.location=loc; o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler()
mode=os.environ.get('LIGHT','one'); WINS={}
for k,O in SRC.items():
    for o in O:
        if o.type=='MESH':
            for m in o.data.materials:
                if m and m.name.startswith('win'): WINS[(k,int(m.name.split('.')[0][3:]))]=m
def lit(*L):
    for k,i,e_ in L: next(n for n in WINS[(k,i)].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value=e_
def strip(x,e_): l=bpy.data.lights.new('st','AREA'); l.shape='RECTANGLE'; l.size=2.5; l.size_y=.2; l.energy=e_; l.color=(1,.74,.48); o=link(bpy.data.objects.new('st',l)); o.visible_camera=False; o.visible_glossy=False; o.location=(x,.1,2.57); o.rotation_euler=(.35,0,0)
def bulb(loc,e_,r=.12,c=(1,.68,.36)): l=bpy.data.lights.new('b','POINT'); l.energy=e_; l.color=c; l.shadow_soft_size=r; o=link(bpy.data.objects.new('b',l)); o.location=loc; o.visible_camera=False; o.visible_glossy=False
def lampglow(e_):
    g_=next(m for m in bpy.data.materials if m.name.startswith('milk')); b_=next(n for n in g_.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Emission Color'].default_value=(1,.72,.42,1); b_.inputs['Emission Strength'].default_value=e_

W_.inputs[1].default_value=.09
spot((-7,-13,21),(.9,4.5,2.5),62000,(1,.9,.77),46,.8); area((1,-10,9),(0,6,3),5,900,(1,.93,.85)); area((0,20,20),(0,8,4),5,1500,(.75,.86,1)); area((0,5,16),(0,6,0),3,420,(1,.93,.85))
lit(('h2',4,.6),('h1',1,.7),('h5',2,.5)); lampglow(1.6); bulb((-1.87,.9,3.4),32,.12); bulb((1.87,8.5,3.4),42,.12)
def side(x,y,s): l=bpy.data.lights.new('st','AREA'); l.shape='RECTANGLE'; l.size=2.5; l.size_y=.2; l.energy=9; l.color=(1,.74,.48); o=link(bpy.data.objects.new('st',l)); o.visible_camera=False; o.visible_glossy=False; o.location=(x,y,2.57); o.rotation_euler=(0,0,s*Q)
side(-2.6,2.1,1); side(2.6,2.1,1)
sc.view_settings.exposure=.0; sc.render.resolution_x=1080; sc.render.resolution_y=1350
cam((.45,-5.0,1.75),(-.1,5,3.75),24,1.6,(.4,3,2)); shot(OUT+'alley'+SFX+'.jpg')
