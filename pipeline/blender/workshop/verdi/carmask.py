# the printing on each casting: glass, joints, brightwork, drawn flat from the side, front, back and top
from PIL import Image,ImageDraw,ImageFilter,ImageChops; import numpy as np; from cartypes import T
K=400; 
def canv(w,h): return [Image.new('L',(int(w*K),int(h*K)),0) for _ in range(3)]
def rounded(im,P,r):       # a polygon with its corners eased
    t=Image.new('L',im.size,0); ImageDraw.Draw(t).polygon(P,fill=255); t=t.filter(ImageFilter.GaussianBlur(r)).point(lambda v:255 if v>150 else 0).filter(ImageFilter.GaussianBlur(1)); return ImageChops.lighter(im,t)
for k,s in T.items():
    L,W,belt=s['L'],s['W'],s['belt']; a0,a1,b0,b1,H=s['gh']; top=lambda x:float(np.interp(x,*zip(*s['top']))); LX,HZ=(7.6,2.8) if k=='bus' else (5.2,2.1); m=lambda x,z:((x-L/2+LX/2)*K,(HZ-z)*K); ln=lambda im,P,w,f=255,mm=m:ImageDraw.Draw(im).line([mm(*p) for p in P],fill=f,width=max(1,int(w*K)),joint='curve')
    fx=lambda z:a0+(b0-a0)*((z-belt)/(H-belt)); rx=lambda z:a1+(b1-a1)*((z-belt)/(H-belt))
    G,D,C=canv(LX,HZ); z0,z1=belt+.055,H-.085; cuts=[fx,*[(lambda z,c=c:c) for c in s['b']],(lambda z:rx(z)) if k!='van' else None]; pl=.085; w0=.2 if k!='van' else .16
    for i in range(len(cuts)-1):
        l,r=cuts[i],cuts[i+1]
        if r is None: break
        e=(w0 if i==0 else .028); g=(.13 if i==len(cuts)-2 else .028); g=.05 if k=='van' else g
        P=[(l(z0)+e,z0),(r(z0)-g,z0),(r(z1)-g,z1),(l(z1)+e,z1)]; G=rounded(G,[m(*p) for p in P],4)
    edge=ImageChops.subtract(G.filter(ImageFilter.MaxFilter(7)),G); (C if k in('sal','old') else D).paste(255,mask=edge.point(lambda v:255 if v>90 else 0))
    if k=='van':      # the load door slides on a rail
        ln(D,[(2.02,.36),(2.02,1.8),(3.02,1.8),(3.02,.75)],.013); ln(D,[(3.02,1.2),(4.2,1.2)],.018)
    # doors
    fA=a0+.26; B=s['b'][0]; sill=.27
    ln(D,[(fx(H-.08)+.1,H-.06),(fA-.02,belt+.02),(fA-.05,.62),(fA+.04,.40),(fA+.1,sill+.03),(B,sill+.03),(B,H-.06)],.012)
    if k=='bus': [ln(D,[(c+e,.42),(c+e,2.4)],.013) for c in(1.5,2.6) for e in(-.02,.02)]; ln(C,[(.15,1.2),(L-.15,1.2)],.03); ln(C,[(.15,.62),(L-.15,.62)],.018)
    if len(s['b'])>1 and k!='bus': c=s['b'][1]; ln(D,[(B,sill+.03),(s['wx'][1]-s['r']-.16,sill+.03),(s['wx'][1]-s['r']-.06,.62),(c+.02,belt),(c,H-.06)],.012)
    for h_ in s['b'][:1 if k!='brk' else 2]:
        x,z=h_-.2,belt-.1; ImageDraw.Draw(C if k in('sal','old','van') else D).rounded_rectangle([*m(x-.075,z+.014),*m(x+.075,z-.014)],5,fill=255)
    ln(D,[(.0,sill-.005),(L,sill-.005)],.05)
    if k in('mini','brk'): ln(D,[(s['wx'][0]+s['r']+.1,.52),(s['wx'][1]-s['r']-.1,.52)],.036)
    if k in('sal','old'): ln(C,[(.2,.58 if k=='old' else .66),(L-.2,.58 if k=='old' else .66)],.012)
    x,z=s['wx'][1]+.12,belt-.13; k!='pick' and ImageDraw.Draw(D).rounded_rectangle([*m(x,z+.06),*m(x+.13,z-.06)],14,outline=255,width=4)
    Image.merge('RGB',(G,D,C)).transpose(Image.FLIP_TOP_BOTTOM).transpose(Image.FLIP_TOP_BOTTOM).save(f'masks/{k}_side.png')
    n=lambda y,z:((y+1.2)*K,(HZ-z)*K)
    for end in('front','rear'):
        G,D,C=canv(2.4,HZ); g,r=s['gw'],s['rw']; f=(.075 if k!='van' else .06); lo=belt+(.05 if end=='front' else .1); hi=H-.07; wy=lambda z:g+(r-g)*(z-belt)/(H-belt)-f
        two=(k=='van' and end=='rear')
        P=[(-wy(lo),lo),(wy(lo),lo),(wy(hi),hi),(-wy(hi),hi)]
        if two: [globals().__setitem__('G2',0)]; G=rounded(rounded(G,[n(*p) for p in((-wy(lo),lo),(-.06,lo),(-.06,hi-.12),(-wy(hi-.12),hi-.12))],5),[n(*p) for p in((wy(lo),lo),(.06,lo),(.06,hi-.12),(wy(hi-.12),hi-.12))],5); ln(D,[(0,.42),(0,H-.05)],.014,mm=n)
        else: G=rounded(G,[n(*p) for p in P],6)
        e=ImageChops.subtract(G.filter(ImageFilter.MaxFilter(9)),G).point(lambda v:255 if v>90 else 0); (C if k in('sal','old') else D).paste(255,mask=e); q=ImageDraw.Draw(D); ze=top(.1); nz=top(.0)
        if end=='front':
            [ln(D,[(y,lo+.012),(y+.42,lo+.05)],.012,mm=n) for y in(-.52,.02)]
            gw_={'mini':.38,'sal':.46,'brk':.42,'old':.0,'van':.42,'coupe':.0,'pick':.5,'bus':.45}[k]; g0,g1=(nz-.17,nz-.035) if k!='sal' else (nz-.2,nz-.03)
            if gw_: q.rounded_rectangle([*n(-gw_,g1),*n(gw_,g0)],12,fill=255); [ln(C if k=='sal' else D,[(-gw_+.02,z),(gw_-.02,z)],.008,255 if k=='sal' else 90,mm=n) for z in np.linspace(g0+.025,g1-.025,4 if k=='sal' else 3)]; k=='sal' and ImageDraw.Draw(C).rounded_rectangle([*n(-gw_-.01,g1+.01),*n(gw_+.01,g0-.01)],14,outline=255,width=5)
            q.rounded_rectangle([*n(-.38,.36),*n(.38,.27)],14,fill=255) if k!='old' else ln(C,[(-.17,.52),(.17,.52)],.014,mm=n)
            ln(D,[(-W+.1,nz+.015),(W-.1,nz+.015)],.01,mm=n)
        else:
            if k in('mini','brk'): ln(D,[(-W+.17,.5),(-W+.17,belt+.02)],.011,mm=n); ln(D,[(W-.17,.5),(W-.17,belt+.02)],.011,mm=n); ln(D,[(-W+.17,.5),(W-.17,.5)],.011,mm=n)
            elif k!='van': ln(D,[(-W+.2,.52),(W-.2,.52)],.011,mm=n)
        Image.merge('RGB',(G,D,C)).save(f'masks/{k}_{end}.png')
    G,D,C=canv(LX,2.4); t=lambda x,y:((x-L/2+LX/2)*K,(1.2-y)*K)
    for sg in(-1,1): ln(D,[(.1,sg*(W-.16)),(a0-.02,sg*(W-.12))],.011,mm=t)
    ln(D,[(a0+.01,y) for y in(-W+.08,W-.08)],.03,mm=t)
    if k in('sal','old'): [ln(D,[(a1+.03,sg*(W-.17)),(L-.08,sg*(W-.2))],.011,mm=t) for sg in(-1,1)]; ln(D,[(a1+.03,-W+.17),(a1+.03,W-.17)],.011,mm=t)
    if k in('mini','brk','van'): [ln(D,[(b0+.1,sg*(s['rw']-.05)),(b1-.05,sg*(s['rw']-.05))],.012,mm=t) for sg in(-1,1)]
    if k=='old': ImageDraw.Draw(D).rounded_rectangle([t(b0+.12,.3)[0],t(0,.3)[1],t(b1-.15,0)[0],t(0,-.3)[1]],30,fill=255)     # the canvas roof
    Image.merge('RGB',(G,D,C)).save(f'masks/{k}_top.png')
