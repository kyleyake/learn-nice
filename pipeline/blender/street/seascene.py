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

put('ground'); [(setattr(o,'hide_render',True)) for o in bpy.data.objects if o.name.startswith('bench')]; put('sea'); put('props')
put('h1',(-7.32,0,0)); put('h2',(0,0,0)); put('h3',(7.3,0,0),.006); put('h5',(14.0,1.3,0)) if 0 else None
[put('palm',(x,-9.35,0),a,s) for x,a,s in ((-9.2,.6,1.3),(-1.1,2.1,1.42),(5.6,4.0,1.24),(12.6,5.2,1.36))]; put('sponge',(15.0,-.7,0),1.2,.95); put('hedge',(13.2,1.75,0),.02,1)
e=enamel()
for n,x,y,r in (('n_dress',.55,-11.75,4),('n_suit',4.0,-11.6,-8),('n_sailor',-7.7,-11.5,10),('n_worker',9.6,-11.0,75),('n_dress2',-4.1,-15.6,2)): figure(n,(x,y,(-1.18 if y<-13 else .0)),r,e)
bk=N('dark'); bk.set(Base_Color=(.012,.01,.009,1),Roughness=1,Specular_IOR_Level=0); plane(90,50,bk.m,(0,22,0),(math.pi/2,0,0))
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

W_.inputs[1].default_value=.07; MO=os.environ.get('LIGHT','one')
spot((-20,-34,20),(1.5,-9,1),260000,(1,.9,.77),46,1.2); area((14,9,18),(2,0,5),5,1100,(.8,.9,1)); area((20,-28,9),(3,-9,2),8,1500,(1,.92,.82)); [strip(x,6) for x in (-6.1,1.2,6.1)]; lit(('h2',7,.4),('h1',4,.3))
sc.view_settings.exposure=-.1
cam((10.5,-54,14),(2.6,-8,4.1),43,1.6,(1.5,-13,1)); shot(OUT+'sea'+SFX+'.jpg')
