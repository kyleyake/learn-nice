import json,math; import numpy as np, urllib.request, os, concurrent.futures as cf; from PIL import Image,ImageDraw
exec(open('pick.py').read().split('pick=[]')[0]); 
A=[(s,p,g) for s,p,g in S if abs((p['properties'].get('pers:interior_orientation') or {}).get('field_of_view') or 0)>300]; print('panos',len(A))
sel=[];last=-99
for t in A:
    if t[0]-last>=13: sel.append(t); last=t[0]
def dl(t):
    o=f'side/p{int(t[0]):03d}.jpg'
    if not os.path.exists(o): urllib.request.urlretrieve(t[1]['assets']['hd']['href'],o)
    return t[0],t[1]['properties'].get('view:azimuth') or 0,o
with cf.ThreadPoolExecutor(6) as ex: Q=list(ex.map(dl,sel))
def view(im,yaw,pit,fov,w,h):
    a=np.asarray(im); H_,W_=a.shape[:2]; f=w/2/math.tan(math.radians(fov/2)); x,y=np.meshgrid(np.arange(w)-w/2,h/2-np.arange(h)); v=np.stack([x,y,np.full_like(x,f)],-1).astype(float); v/=np.linalg.norm(v,axis=-1,keepdims=True); c,s=math.cos(math.radians(pit)),math.sin(math.radians(pit)); Y=v[...,1]*c+v[...,2]*s; Z=-v[...,1]*s+v[...,2]*c; lo=np.arctan2(v[...,0],Z)+math.radians(yaw); la=np.arcsin(Y); return Image.fromarray(a[np.clip(((.5-la/math.pi)*H_),0,H_-1).astype(int),(((lo/(2*math.pi)+.5)%1)*W_).astype(int)%W_])
ims={'E':[],'W':[]}
for s,az,o in Q:
    im=Image.open(o).convert('RGB')
    _,d=(lambda a,b:(0,np.array([b.x-a.x,b.y-a.y])))(L.interpolate(max(0,s-1)),L.interpolate(min(L.length,s+1))); hd=math.degrees(math.atan2(d[0],d[1]))
    for sd,off in (('E',-90),('W',90)):      # walking south: east is on the left
        t=view(im,hd+off-az,27,104,520,620); ImageDraw.Draw(t).text((8,6),f'{sd} {int(s)} m',fill='red',font_size=30); ims[sd].append(t)
for sd,V_ in ims.items():
    for k in range(0,len(V_),10):
        c=V_[k:k+10]; sh=Image.new('RGB',(520*5,620*2)); [sh.paste(t,((i%5)*520,(i//5)*620)) for i,t in enumerate(c)]; sh.save(f'side/{sd}{k//10}.jpg',quality=88); print(f'side/{sd}{k//10}.jpg',len(c))
