import bpy,sys,os,mathutils,math
S=sys.argv[sys.argv.index('--')+1]; out=sys.argv[sys.argv.index('--')+2]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; x=0
for f in sorted(os.listdir(S)):
    if not f.endswith('.glb'): continue
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(S,f)); new=[o for o in bpy.data.objects if o not in before]; ms=[o for o in new if o.type=='MESH']
    bpy.context.view_layer.update(); pts=[o.matrix_world@mathutils.Vector(c) for o in ms for c in o.bound_box]
    lo=mathutils.Vector([min(p[i] for p in pts) for i in range(3)]); hi=mathutils.Vector([max(p[i] for p in pts) for i in range(3)]); d=hi-lo; print('SCAN',f,[round(v,2) for v in d],sum(len(o.data.polygons) for o in ms),'tris',len(ms),'meshes',sorted({i.size[0] for i in bpy.data.images}))
    s=1.75/max(d.z,d.x*.6,1e-6); e=bpy.data.objects.new('root_'+f,None); sc.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.scale=(s,)*3; e.location=(x+d.x*s/2-0*lo.x-(lo.x+d.x/2)*s,-(lo.y+d.y/2)*s,-lo.z*s); x+=max(d.x*s,.8)+.35
W=x; cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); cam.type='ORTHO'; cam.ortho_scale=W+.3; co.location=(W/2-.2,-8,.95); co.rotation_euler=(math.pi/2,0,0); sc.camera=co
l=bpy.data.lights.new('k','SUN'); l.energy=3; lo_=bpy.data.objects.new('k',l); lo_.rotation_euler=(.9,-.4,0); sc.collection.objects.link(lo_)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.7,.72,.75,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',True) for d in p.devices]; sc.cycles.device='GPU'
sc.render.resolution_x=1900; sc.render.resolution_y=int(1900*2.15/(W+.3)); sc.render.image_settings.file_format='JPEG'; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
