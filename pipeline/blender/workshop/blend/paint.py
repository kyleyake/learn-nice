# paints a moulded figure the way a model painter would: one enamel per garment, flesh hands, dotted eyes; also deepens folds and thickens thin parts
import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
src,out=sys.argv[sys.argv.index('--')+1:][:2]; pal=dict(a.split('=') for a in sys.argv[sys.argv.index('--')+3:])
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(f'{S}/blend/raw/{src}.blend') as (a,b): b.objects=[src]
o=b.objects[0]; bpy.context.scene.collection.objects.link(o); me=o.data; n=len(me.vertices)
def ga(at): x=np.empty(n*4,np.float32); at.data.foreach_get('color',x); return x.reshape(-1,4)[:,:3]
raw=ga(me.color_attributes['raw']).astype(float); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3).astype(float)
if src=='plaid': v[:,:2]*=-1
x,y,z=v.T; ax=abs(x); E=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); deg=np.bincount(E.ravel(),minlength=n)[:,None]
def avg(H,it):
    for _ in range(it): G=np.zeros_like(H); [np.add.at(G[:,k],E[:,0],H[E[:,1],k]) for k in range(H.shape[1])]; [np.add.at(G[:,k],E[:,1],H[E[:,0],k]) for k in range(H.shape[1])]; H=(H+G)/(deg+1)
    return H
w=z+.002*np.sin(x*47+y*31)+.0015*np.sin(y*83-x*29)      # hand-wobbled paint lines
L=raw@[.3,.59,.11]; R,G,Bl=raw.T; sat=raw.max(1)-raw.min(1); warm=R-Bl
SKIN,HAIR,TOP,BOT,SHOE,TRIM,TEE=range(7); lab=np.full(n,TOP)
if src=='plaid':
    lab[w<.83]=BOT; lab[w<.085]=SHOE; lab[(ax>.15)&(w>.74)&(w<.862)]=SKIN; lab[(y<0)&(w>1.29)&(w<1.5)&(ax<(w-1.27)*.27)]=TEE; lab[w>1.5]=SKIN; lab[(y>-.01)&(w>1.4)&(w<1.52)]=TOP; lab[(w>1.695)|((y>.0)&(w>1.6))]=HAIR; lab[(w<.875)&(w>.835)&(ax<.14)]=TOP
elif src in('kana1','kana2'):
    f=np.percentile(y[(ax<.04)&(z>.93)&(z<.99)],3); lab[w<.975]=BOT; c=(z>.98)&(z<1.17); lab[c&(y<f-.022)]=SKIN; lab[(w>1.05)&(w<1.1)&(y>f-.022)&(ax<.135)]=TRIM; lab[w<.19]=SKIN; lab[(w<.035)|((y>np.median(y[z<.1])+.03)&(w<.09))]=SHOE
    h=z>1.40; ff=np.percentile(y[(z>1.5)&(z<1.64)&(ax<.05)],4); xc=np.median(x[h&(y<ff+.012)&(z>1.5)&(z<1.64)]); face=h&(((x-xc)/.07)**2+((z-1.555)/np.where(z>1.555,.112,.1))**2<1)&(y<ff+.075); lab[h&(L<.62)&(w>1.42)]=HAIR; lab[(z>1.5)&~face]=HAIR; lab[face]=SKIN; lab[(lab==HAIR)&(z<1.485)&(y<ff+.07)&(ax<.1)]=TOP; co_=((z>1.38)&(z<1.5)&(y<ff+.08)&(ax<.11)).astype(float)[:,None]; co_=np.clip(avg(co_,4),0,1); v=v*(1-co_)+avg(v,26)*co_
elif src=='walker':
    lab[(warm>.23)]=SKIN; lab[w>1.36]=SKIN; lab[(w<.89)&(ax<.2)&(w>.47)&(warm<.25)]=BOT; lab[(w<.075)]=SHOE; lab[(lab==TOP)&(z<.87)]=BOT; lab[(z<.5)&(z>.075)]=SKIN; lab[(z<.62)&(z>.46)&(warm<.25)]=BOT; lab[(lab==SKIN)&(w>.865)&(w<1.475)]=TOP; lab[(z>1.2)&(warm>.375)]=HAIR; lab[z>1.69]=HAIR; lab[(z>1.6)&(y>0)]=HAIR
elif src=='man':
    lab[w<.975]=BOT; lab[(warm>.25)&(w>.7)&(L>.4)]=SKIN; lab[w<.12]=SHOE; lab[(w>.955)&(w<.995)&(ax<.16)]=SHOE; lab[(L<.45)&(z>1)&(z<1.47)&(ax<.05)&(y<0)]=TRIM; lab[(z>1.49)]=SKIN; lab[(z>1.49)&(L<.42)]=HAIR
elif src=='suit':
    lab[w<.86]=BOT; lab[w<.085]=SHOE; lab[(warm>.12)&(L>.45)]=SKIN; lab[z>1.5]=SKIN; lab[(z>1.52)&(L<.38)]=HAIR; lab[z>1.72]=HAIR; s=(y<0)&(z>1.2)&(z<1.5); lab[s&(ax<(z-1.2)*.23)]=TEE; lab[s&(ax<.013+.012*np.clip((1.42-z)/.2,0,1))&(ax<(z-1.2)*.23)]=TRIM
elif src=='skirt':
    lab[w<.95]=BOT; lab[(warm>.2)&(L>.4)]=SKIN; lab[(w<.1)]=SHOE; lab[(z>1.2)&(L<.5)]=HAIR; lab[(z>1.6)&(L<.6)]=HAIR
elif src=='beach': lab[w<.9]=BOT; lab[(warm>.15)&(L>.35)]=SKIN; lab[z>1.5]=SKIN; lab[z>1.69]=HAIR; lab[w<.07]=SHOE
if src=='man': lab[(lab==HAIR)&(z<1.645)&(y<-.045)&(ax<.06)]=SKIN
H=avg(np.eye(7)[lab],8); lab=H.argmax(1); H=avg(np.eye(7)[lab],2)**4; H/=H.sum(1,keepdims=True)
hexc=lambda s: np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])**2.2
D=dict(skin='e0a783',hair='4a2c1c',top='c8973c',bot='4b5a70',shoe='3a2a22',trim='7c2f2b',tee='e6dfd0'); D.update(pal); pc=np.array([hexc(D[k]) for k in ('skin','hair','top','bot','shoe','trim','tee')]); col=H@pc
# crisp casting: a bilateral filter on the surface directions turns soft scan mush into clean planes and sharp creases, like a tooled master
me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
if src=='suit': v=avg(v,10)
sm=avg(v,16); d=v-sm; o2=v+d*np.where(z<1.48,.35,.2)[:,None]
from collections import defaultdict
ek=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); fi=np.tile(np.arange(len(T)),3); key=ek[:,0].astype(np.int64)*n+ek[:,1]; od=np.argsort(key,kind='stable'); key=key[od]; fi=fi[od]; q_=np.where(key[1:]==key[:-1])[0]; FA,FB=fi[q_],fi[q_+1]
for rnd in range(3):
    c_=np.cross(o2[T[:,1]]-o2[T[:,0]],o2[T[:,2]]-o2[T[:,0]]); A_=np.linalg.norm(c_,axis=1)+1e-12; N0=c_/A_[:,None]; NN=N0.copy()
    for _ in range(14):
        w_=np.exp(-((NN[FA]-NN[FB])**2).sum(1)/(2*.32**2)); G=NN*.6*A_[:,None]
        for k in range(3): G[:,k]+=np.bincount(FA,w_*A_[FB]*NN[FB,k],minlength=len(T))+np.bincount(FB,w_*A_[FA]*NN[FA,k],minlength=len(T))
        NN=G/(np.linalg.norm(G,axis=1)[:,None]+1e-12)
    cnt=np.bincount(T.ravel(),minlength=n)[:,None]
    for _ in range(8):
        ce=o2[T].mean(1); D_=np.zeros_like(o2)
        for a_ in range(3):
            m_=NN*((ce-o2[T[:,a_]])*NN).sum(1)[:,None]
            for k in range(3): D_[:,k]+=np.bincount(T[:,a_],m_[:,k],minlength=n)
        o2=o2+D_/cnt
# faces are left blank (Kyle: no eyes): the scan's own features melted down to a brow, a nose and two hollows
head=((z>1.47)&(z<1.67)&(lab==SKIN)).astype(float)[:,None]; hm=np.clip(avg(head,8),0,1); o2=o2*(1-hm)+avg(o2,26)*hm
# the face: find the nose, press the eye sockets, set two dots, brows and a mouth
q=(z>1.52)&(z<(1.63 if src!='plaid' else 1.66))&(ax<.06)&(lab==SKIN); i=np.where(q)[0][np.argmin(y[q])]; nx,ny,nz=v[i]; 
if src[:4]=='kana': m_=face&(z>1.5)&(z<1.62); fx=(x[m_].min()+x[m_].max())/2; nx=nx*.35+fx*.65; nz=1.553
print('NOSE',src,v[i].round(3)); front=(y<ny+.06)&(lab==SKIN)
def dab(cx,cz,rx,rz): return np.clip(1.6-1.6*np.sqrt(((x-nx-cx)/rx)**2+((z-nz-cz)/rz)**2),0,1)*front
for s in (-1,1): g=np.exp(-(((x-nx-s*.029)/.021)**2+((z-nz-.034)/.017)**2))*front; o2[:,1]+=g*.006
g=np.exp(-(((x-nx)/.009)**2+((z-nz)/.018)**2))*front; o2[:,1]-=g*.009
def put(m,c): 
    global col; col=col*(1-m[:,None])+c*m[:,None]
put(np.clip(sum(np.exp(-(((x-nx-s*.042)/.017)**2+((z-nz+.006)/.015)**2)) for s in (-1,1)),0,1)*front*.12,hexc('b9705c')); 
nm=np.empty(n*3,np.float32); me.vertices.foreach_get('normal',nm); nm=nm.reshape(-1,3); seam=np.exp(-(nm[:,1]/.07)**2)*(abs(nm[:,0])>.6)*(z<1.45); o2+=nm*seam[:,None]*.0016; o2[:,2]-=o2[:,2].min(); h=o2[:,2]; o2[:,0]*=(.9 if src=='walker' else 1.); o2[:,:2]*=1.03       # a touch stockier, as moulded H0 people are
me.vertices.foreach_set('co',o2.astype(np.float32).ravel()); me.color_attributes['paint'].data.foreach_set('color',np.c_[col,1-hm[:,0]].astype(np.float32).ravel()); me.update(); o.name=me.name=out; bpy.ops.wm.save_as_mainfile(filepath=f'{S}/blend/fig/{out}.blend'); print('PAINTED',out,np.bincount(lab,minlength=7))
