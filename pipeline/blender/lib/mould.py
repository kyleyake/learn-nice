# a scanned person -> one moulded, hand-painted figure: fused, softened, and painted in a few flat enamels taken from the scan
import bpy,sys,os,numpy as np,mathutils
a=sys.argv[sys.argv.index('--')+1:]; src,out,pick=a[0],a[1],(a[2] if len(a)>2 else 'all'); K=int(a[3]) if len(a)>3 else 7; BALD=len(a)>4; SKIN=a[4] if len(a)>4 else None
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get(); P=[];C=[];VV=[];FF=[];off=0; rng=np.random.default_rng(3); cache={}
def img_of(m):
    if not m or not m.use_nodes: return None,(.6,.6,.6)
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            i=n.inputs['Base Color']; seen=[l.from_node for l in i.links]
            while seen:
                q=seen.pop()
                if q.type=='TEX_IMAGE' and q.image: return q.image,(1,1,1)
                seen+= [l.from_node for s in q.inputs for l in s.links]
            return None,tuple(i.default_value[:3])
    for n in m.node_tree.nodes:
        if n.type=='TEX_IMAGE' and n.image: return n.image,(1,1,1)
    return None,(.6,.6,.6)
def pix(im):
    if im.name not in cache: b=np.empty(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(b); cache[im.name]=b.reshape(im.size[1],im.size[0],4)
    return cache[im.name]
objs=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('Icosphere')]; [print('OBJ',o.name,len(o.data.vertices),[m.name if m else None for m in o.data.materials]) for o in objs]; cen={o:np.mean([(o.matrix_world@mathutils.Vector(c))[0] for c in o.bound_box]) for o in objs}; mid=np.median([*cen.values()])
for o in objs:
    if pick.startswith('n:') and o.name.split('_')[-1] not in pick[2:].split(','): continue
    if pick=='left' and cen[o]>mid or pick=='right' and cen[o]<=mid: continue
    e=o.evaluated_get(dg); me=e.to_mesh(); me.calc_loop_triangles(); n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(o.matrix_world); v=v@M[:3,:3].T+M[:3,3]
    t=len(me.loop_triangles); tv=np.empty(t*3,np.int32); me.loop_triangles.foreach_get('vertices',tv); tl=np.empty(t*3,np.int32); me.loop_triangles.foreach_get('loops',tl); mi=np.empty(t,np.int32); me.loop_triangles.foreach_get('material_index',mi); tv=tv.reshape(-1,3); tl=tl.reshape(-1,3)
    uv=None
    if me.uv_layers.active: uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    A=np.linalg.norm(np.cross(v[tv[:,1]]-v[tv[:,0]],v[tv[:,2]]-v[tv[:,0]]),axis=1); N=120000; ti=rng.choice(t,N,p=A/A.sum()); r=rng.random((N,2)); f=r.sum(1)>1; r[f]=1-r[f]; w=np.c_[1-r.sum(1),r]
    p=(v[tv[ti]]*w[...,None]).sum(1); c=np.zeros((N,4),np.float32)
    for m in np.unique(mi):
        s=mi[ti]==m; im,b=img_of(me.materials[m] if m<len(me.materials) else None)
        if im is None or uv is None: c[s,:3]=np.array(b)**(1/2.2); c[s,3]=1
        else: px=pix(im); u=(uv[tl[ti[s]]]*w[s][...,None]).sum(1)%1; c[s]=px[np.minimum((u[:,1]*px.shape[0]).astype(int),px.shape[0]-1),np.minimum((u[:,0]*px.shape[1]).astype(int),px.shape[1]-1)]
    c=np.nan_to_num(c); k=(c[:,3]>.4)&np.isfinite(p).all(1); P.append(p[k]); C.append(c[k,:3]); VV.append(v); FF.append(tv+off); off+=n; e.to_mesh_clear()
V=np.concatenate(VV); F=np.concatenate(FF); P=np.concatenate(P); C=np.concatenate(C); lo=V.min(0); hi=V.max(0); s=1.75/(hi[2]-lo[2]); ctr=np.array([(lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2]]); V=(V-ctr)*s; P=(P-ctr)*s
bpy.ops.wm.read_factory_settings(use_empty=True); me=bpy.data.meshes.new('f'); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new('f',me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active=o; o.select_set(True)
so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.011; so.offset=-1
r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.0038
sm=o.modifiers.new('m','SMOOTH'); sm.factor=.5; sm.iterations=2
for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
me=o.data; n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)
sub=rng.choice(len(P),min(len(P),150000),replace=False); P=P[sub]; C=C[sub]; kd=mathutils.kdtree.KDTree(len(P)); [kd.insert(p,i) for i,p in enumerate(P)]; kd.balance()
col=np.array([C[[i for _,i,_ in kd.find_n(q,9)]].mean(0) for q in v]); L=col@[.3,.59,.11]; ch=col-L[:,None]; X=np.c_[L*.75,ch*2.2]
c=[X[rng.integers(n)]]; 
for _ in range(K-1): d=np.min([((X-q)**2).sum(1) for q in c],0); c.append(X[rng.choice(n,p=d/d.sum())])
c=np.array(c)
for _ in range(25): lab=np.argmin(((X[:,None]-c)**2).sum(2),1); c=np.array([X[lab==k].mean(0) if (lab==k).any() else c[k] for k in range(K)])
# the head: hair is what covers the crown; everything else on it is one skin tone, as a painter would do it
z=v[:,2]; crown=np.bincount(lab[z>1.68],minlength=K).argmax(); hd=(z>1.5)&(v[:,1]<v[z>1.5][:,1].mean()+.03); face=(z>1.51)&(lab!=crown)
if BALD: face=z>1.51
sk=np.median(col[face],0) if face.any() else None
E=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); H=np.eye(K+1)[np.where(face,K,lab)]
for _ in range(9): G=H.copy()*1.5; np.add.at(G,E[:,0],H[E[:,1]]); np.add.at(G,E[:,1],H[E[:,0]]); H=G/G.sum(1,keepdims=True)
H=H**6; H/=H.sum(1,keepdims=True); pc=np.array([np.median(col[lab==k],0) if (lab==k).any() else (.5,.5,.5) for k in range(K)]+[sk if sk is not None else (.8,.6,.5)]); pc[K]=pc[K]*.45+np.array((.86,.64,.52))*.55; g=pc@[.3,.59,.11]; pc=np.clip(g[:,None]+(pc-g[:,None])*1.35,.03,.93); print('PAINTS',os.path.basename(out),[('%02x%02x%02x'%tuple(int(x*255) for x in q),int((lab==k).sum())) for k,q in enumerate(pc)])
paint=H@(pc**2.2); at=me.color_attributes.new('paint','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[paint,np.ones(n)].astype(np.float32).ravel())
rw=me.color_attributes.new('raw','FLOAT_COLOR','POINT'); rw.data.foreach_set('color',np.c_[col,np.ones(n)].astype(np.float32).ravel())
me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.name=o.name=os.path.splitext(os.path.basename(out))[0]; print('MOULDED',o.name,n,'verts'); bpy.ops.wm.save_as_mainfile(filepath=out)
