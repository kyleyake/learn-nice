# paints a moulded figure the way a model painter would: one enamel per garment, flesh hands, dotted eyes; also deepens folds and thickens thin parts
import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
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
H=avg(np.eye(7)[lab],8); lab=H.argmax(1); H=avg(np.eye(7)[lab],5)**3; H/=H.sum(1,keepdims=True)
ln_=np.clip((.93-H.max(1))/.35,0,1)*(z<1.5); hexc=lambda s: np.array([int(s[i:i+2],16)/255 for i in (0,2,4)])**2.2
D=dict(skin='e0a783',hair='4a2c1c',top='c8973c',bot='4b5a70',shoe='3a2a22',trim='7c2f2b',tee='e6dfd0'); D.update(pal); pc=np.array([hexc(D[k]) for k in ('skin','hair','top','bot','shoe','trim','tee')]); col=H@pc
if 'stripe' in D: sb=np.clip((np.sin((z+.02*np.cos(x*9)+.0025*np.sin(x*40+y*30))*2*math.pi/.062)-.25)*5,0,1)*H[:,TOP]*(z<1.36); col=col*(1-sb[:,None])+hexc(D['stripe'])*sb[:,None]
col=col*(1-.5*ln_[:,None])
# crisp casting: a bilateral filter on the surface directions turns soft scan mush into clean planes and sharp creases, like a tooled master
me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3)
if src=='suit': v=avg(v,24)

def iron(m,it):
    global v
    m=np.clip(avg(m.astype(float)[:,None],6),0,1); v=v*(1-m)+avg(v,it)*m
if src=='plaid':
    iron((z>1.3)&(z<1.53),70); iron((z>.86)&(z<1.4)&(ax<.13),30); t_=np.clip((.42-z)/.34,0,1)*(z>.07)
    for s_ in (-1,1): m_=(x*s_>0)&(z<.45); cx=np.median(x[m_&(z>.2)]); cy=np.median(y[m_&(z>.2)]); v[m_,0]+=(cx-v[m_,0])*.2*t_[m_]; v[m_,1]+=(cy-v[m_,1])*.16*t_[m_]
v=avg(v,3)
if src=='walker': iron((z>.8)&(z<1.0),50); iron((z>1.1)&(z<1.47)&(ax<.17),90)
if src=='suit': iron((z>.05)&(z<.33),60)
if src=='man': iron((z>1.52)&(lab==HAIR),30)
iron(z<.1,8)
sm=avg(v,16); d=v-sm; o2=v+d*np.where(z<.13,.15,np.where(z<1.48,.85,.2))[:,None]
from collections import defaultdict
ek=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); fi=np.tile(np.arange(len(T)),3); key=ek[:,0].astype(np.int64)*n+ek[:,1]; od=np.argsort(key,kind='stable'); key=key[od]; fi=fi[od]; q_=np.where(key[1:]==key[:-1])[0]; FA,FB=fi[q_],fi[q_+1]
for rnd in range(1):
    c_=np.cross(o2[T[:,1]]-o2[T[:,0]],o2[T[:,2]]-o2[T[:,0]]); A_=np.linalg.norm(c_,axis=1)+1e-12; N0=c_/A_[:,None]; NN=N0.copy()
    for _ in range(5):
        w_=np.exp(-((NN[FA]-NN[FB])**2).sum(1)/(2*.2**2)); G=NN*.6*A_[:,None]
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

# ---- clothes and hats a model maker would add over the casting, in thin sheet and putty
XV=[o2]; XF=[T]; XC=[np.c_[col,np.clip(1-hm[:,0]-avg((lab==HAIR).astype(float)[:,None],2)[:,0],0,1)*np.where(z<.13,.3,.8)]]; off=n; rg=np.random.default_rng(abs(hash(out))%999); f_=o2[:,2].max()/1.75
def add(V_,F_,c,al=.12):
    global off; V_=np.array(V_,float); XV.append(V_); tri=[]; [tri.extend([(q[0],q[k],q[k+1]) for k in range(1,len(q)-1)]) for q in F_]; XF.append(np.array(tri)+off); XC.append(np.tile([*hexc(c),al],(len(V_),1))); off+=len(V_)
def sect(z0,lim=.2):
    m=(abs(o2[:,2]-z0)<.012)&(abs(o2[:,0])<lim); q=o2[m]; return (q[:,0].max()+q[:,0].min())/2,(q[:,1].max()+q[:,1].min())/2,(q[:,0].max()-q[:,0].min())/2,(q[:,1].max()-q[:,1].min())/2
def loft(z0,z1,c,flare,pl=9,amp=.02,lim=.19,ease=.006,arc=None,band=None,ramp=.07):   # skirt, coat tail or apron
    A,Z=132,26; cx,cy,a0,b0=sect(z0,lim); th=np.linspace(0,2*math.pi,A,endpoint=False) if arc is None else np.linspace(arc[0],arc[1],A); ph=rg.uniform(0,6,4); V_=[]; F_=[]
    for sh in (0,1):
        for j in range(Z):
            t=j/(Z-1); zz=z0+(z1-z0)*t; g=t**.75; ea=ease-.022*max(0,1-t/ramp); a_=a0+ea+flare*g; b_=b0+ea+flare*.8*g
            w_=1+(amp*g*(np.sin(th*pl+ph[0]+t*.6)+.5*np.sin(th*(pl*.5)//1*1+ph[1])+.35*np.sin(th*(pl+5)+ph[2])))/max(a_,.01) if arc is None else 1+amp*g*np.sin(th*pl+ph[0])/a_
            cs,sn=np.cos(th),np.sin(th); e=.86; X_=cx+np.sign(cs)*abs(cs)**e*a_*w_; Y_=cy+np.sign(sn)*abs(sn)**e*b_*w_; k=1 if sh==0 else 1-.011/a_
            V_+=[(cx+(px-cx)*k,cy+(py-cy)*k,zz+.004*math.sin(3*q+ph[3])*g) for px,py,q in zip(X_,Y_,th)]
    M=A if arc is None else A-1
    for j in range(Z-1):
        for i in range(M): i2=(i+1)%A; a=j*A; b=a+A; F_.append((a+i,b+i,b+i2,a+i2)); s2=Z*A; F_.append((s2+a+i,s2+a+i2,s2+b+i2,s2+b+i))
    for i in range(M): i2=(i+1)%A; a=(Z-1)*A; s2=Z*A; F_.append((a+i,s2+a+i,s2+a+i2,a+i2))
    if arc is not None:
        for i in (0,A-1):
            for j in range(Z-1): a=j*A+i; F_.append((a,a+Z*A,a+A+Z*A,a+A))
    add(V_,F_,c)
def hat(kind,c,band=None):
    top=o2[:,2].max(); q=o2[(o2[:,2]>top-.13)]; cx,cy=(q[:,0].max()+q[:,0].min())/2,(q[:,1].max()+q[:,1].min())/2; a_=(q[:,0].max()-q[:,0].min())/2+.004; b_=(q[:,1].max()-q[:,1].min())/2+.004; z0=top-.085; A=72
    P={'fedora':[(1.55,.0),(1.62,.006),(1.55,.014),(1.12,.004),(1.04,.012),(1.0,.05),(.93,.105),(.72,.125),(.3,.105),(0,.1)],'boater':[(1.6,0),(1.62,.006),(1.6,.012),(1.05,.012),(1.03,.02),(1.03,.085),(.98,.092),(0,.094)],'cap':[(1.03,-.004),(1.1,.02),(1.16,.05),(1.08,.082),(.7,.1),(0,.106)],'beret':[(1.0,.0),(1.03,.012),(1.25,.03),(1.34,.052),(1.2,.08),(.7,.1),(.1,.106),(.04,.122),(0,.123)],'sun':[(1.95,-.03),(1.98,-.024),(1.9,-.016),(1.1,.006),(1.04,.015),(1.0,.06),(.86,.1),(.4,.112),(0,.113)]}[kind]; tl=rg.normal()*.03+(.0 if kind!='beret' else .16); V_=[];F_=[]
    for r_,h in P:
        for i in range(A):
            t=2*math.pi*i/A; px,py=math.cos(t)*a_*r_,math.sin(t)*b_*r_; hh=h+(.012*math.cos(2*t) if kind in('fedora','sun') and r_>1.3 else 0)-(.02*max(0,-math.sin(t))**2 if kind=='fedora' and r_>1.3 else 0)
            if kind=='fedora' and .2<r_<.95: hh-=.018*math.exp(-(px/.03)**2)
            V_.append((cx+px,cy+py+.01,z0+hh+px*tl-py*.06))
    for j in range(len(P)-1):
        for i in range(A): i2=(i+1)%A; F_.append((j*A+i,j*A+i2,j*A+A+i2,j*A+A+i))
    add(V_,F_,c)
    if kind=='cap':   # the peak
        V_=[];F_=[]
        for j in range(7):
            for i in range(25): t=math.pi*(1.15+.7*i/24); r_=1.0+.62*j/6*math.sin(math.pi*i/24)**.6; V_.append((cx+math.cos(t)*a_*r_,cy+math.sin(t)*b_*r_+.01,z0+.012-.03*(j/6)**1.4))
        k=len(V_); V_+=[(a,b,c_-.008) for a,b,c_ in V_]
        for j in range(6):
            for i in range(24): a=j*25+i; F_+=[(a,a+1,a+26,a+25),(k+a,k+a+25,k+a+26,k+a+1)]
        for i in range(24): a=150+i; F_.append((a,a+1,k+a+1,k+a))
        add(V_,F_,c)
    if band:
        V_=[]
        for r_,h in ((1.075,.013),(1.07,.036),(1.0,.036)):
            for i in range(A): t=2*math.pi*i/A; px,py=math.cos(t)*a_*r_,math.sin(t)*b_*r_; V_.append((cx+px,cy+py+.01,z0+h+px*tl-py*.06))
        add(V_,[(j*A+i,j*A+(i+1)%A,j*A+A+(i+1)%A,j*A+A+i) for j in range(2) for i in range(A)],band)
for k_ in ('skirt','coat','apron','hat'):
    if k_ in D:
        a_=D[k_].split(',')
        if k_=='skirt': loft(1.06,float(a_[1]),a_[0],.215,11,.02,.128,.005); loft(1.085,1.045,D.get('belt','4a2d1e'),.0,5,.0,.128,.012,ramp=.001)
        if k_=='coat': loft(1.12,float(a_[1]),a_[0],.06,5,.007,.165,.014); loft(1.145,1.095,D.get('belt','4a2d1e'),.0,5,.0,.165,.024,ramp=.001)
        if k_=='apron': cx_,cy_,ra,rb=sect(1.0,.15); m_=(o2[:,2]>.36)&(o2[:,2]<1.0)&(lab==BOT); q=(o2[m_,:2]-[cx_,cy_])/[ra+.012,rb+.008]; e=np.maximum(1,np.linalg.norm(q,axis=1)); o2[m_,:2]=q/e[:,None]*[ra+.012,rb+.008]+[cx_,cy_]
        if k_=='apron': loft(1.0,.42,a_[0],.045,7,.009,.15,.022,(math.pi*1.02,math.pi*1.98))
        if k_=='hat': hat(a_[0],a_[1],a_[2] if len(a_)>2 else None)
VV=np.concatenate(XV); FF=np.concatenate(XF); CC=np.concatenate(XC); m2=bpy.data.meshes.new(out); m2.from_pydata(VV.tolist(),[],FF.tolist()); at=m2.color_attributes.new('paint','FLOAT_COLOR','POINT'); at.data.foreach_set('color',CC.astype(np.float32).ravel()); m2.polygons.foreach_set('use_smooth',np.ones(len(m2.polygons),bool)); bpy.ops.wm.read_factory_settings(use_empty=True) if False else None
o.data=m2; o.name=out; m2.name=out; bpy.ops.wm.save_as_mainfile(filepath=f'{S}/blend/fig/{out}.blend'); print('PAINTED',out,len(VV))
