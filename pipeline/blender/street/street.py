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
put('ground'); put('props')
put('h1',(-7.32,.0,0)); put('h2',(0,0,0)); put('h3',(7.3,.0,0),.006)
put('palm',(13.1,-1.0,0),.6,1.35); put('brush',(11.9,1.6,0),0,1.15); put('brush',(15.9,1.7,0),2,1.0); put('hedge',(13.2,1.75,0),.02,1); put('hedge',(15.0,1.8,0),3.1,.9)
put('sponge',(-11.0,1.4,0),.4,1.2) if 0 else put('sponge',(15.7,-.7,0),1.2,.95); put('tissue',(-1.1,-.6,0),.3,.62); put('tissue',(10.5,-.6,0),2.2,.72)
e=enamel(); 
for n,x,y,r in (('n_waiter',-5.95,-1.5,8),('n_dress',2.1,-2.35,150),('n_coat',-1.9,-2.9,62),('n_sailor',6.7,-1.3,172),('n_dress2',9.15,-5.6,-20),('n_worker',12.0,-3.2,70)): figure(n,(x,y,-.05 if n=='n_dress2' else .01),r,e)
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
KEY={'one':1.,'many':.5,'dusk':.0}[mode]
if KEY: spot((-17,-20,17),(0,-1,3.5),118000*KEY,(1,.9,.77),50,1.0); area((14,9,18),(2,0,5),5,1100*(.7 if mode=='many' else 1),(.8,.9,1)); area((20,-16,7),(4,-1,3),8,1000*KEY,(1,.92,.82)); area((19,7,8),(13.5,0,2),2.5,900,(.75,.85,1)); area((9,-13,6),(14,0,2),2,300,(1,.9,.78))
if mode=='dusk': area((-16,-18,20),(0,0,4),9,9500,(.5,.64,1)); area((16,10,16),(3,0,5),5,1500,(.5,.65,1)); W_.inputs[0].default_value=(.4,.55,1,1); W_.inputs[1].default_value=.12
[strip(x,{'one':5.,'many':14,'dusk':20}[mode]) for x in (-6.1,1.2,6.1)]
lit(('h2',7,.35))
if mode!='one':
    lit(('h2',7,.8),('h1',4,.7),('h3',2,.8),('h3',4,.6),('h2',0,.6)); g_=next(m for m in bpy.data.materials if m.name.startswith('milk')); b_=next(n for n in g_.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Emission Color'].default_value=(1,.72,.42,1); b_.inputs['Emission Strength'].default_value=2.2
    bulb((4.5,-3.5,2.62),300 if mode=='many' else 300,.17); bulb((-6.1,-.75,1.98),34,.05); bulb((1.2,-.7,2.0),30,.05)
    for x in (-6.1,1.2,6.1): l=area((x,-.3,1.75),(x,-3.2,0),1.6,38,(1,.7,.4)); l.visible_camera=False
sc.view_settings.exposure={'one':-.25,'many':.1,'dusk':.35}[mode]
if 'wide' in want: cam((7,-41,12.5),(2.4,0,5.3),43,1.2,(1,-2,3)); shot(OUT+'wide'+SFX+'.jpg')
if 'eye' in want: cam((-10.6,-9.6,2.3),(-1.2,-.6,2.75),38,.9,(-5.6,-2.2,1.4)); shot(OUT+'eye'+SFX+'.jpg')
if 'mid' in want: cam((3.4,-12.5,3.4),(1.0,-.3,2.6),46,.6,(1.2,-1.6,1.5)); shot(OUT+'mid'+SFX+'.jpg')
if 'garden' in want: cam((13.6,-15.5,4.2),(11.6,-.5,2.6),44,.7,(12.6,-2.4,1.6)); shot(OUT+'garden'+SFX+'.jpg')
