import sys; K=sys.argv[1]; src=open('ortho.py').read().split("for nm,s in")[0]; exec(src)
import numpy as np; from PIL import ImageDraw
D=f'st/{K}/'; F=json.load(open(D+'front.json')); S=json.load(open(D+'spec.json')); n=2**z*256
W=lambda x,y:(((lon0+x/KX)+180)/360*n,(1-math.asinh(math.tan(math.radians(lat0+y/KY)))/math.pi)/2*n)
V={o['id']:[W(*p) for p in o['poly']] for o in F}; T=sorted({(int(x//256)+a,int(y//256)+b) for v in V.values() for x,y in v for a in(0,) for b in(0,)}); A=np.concatenate([np.array(v) for v in V.values()]); x0,y0=(A.min(0)//256).astype(int); x1,y1=(A.max(0)//256).astype(int); T=[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
im=Image.new('RGB',((x1-x0+1)*256,(y1-y0+1)*256)); ok=0
with cf.ThreadPoolExecutor(8) as ex:
    for t,b in ex.map(tile,T):
        if b: im.paste(Image.open(io.BytesIO(b)),((t[0]-x0)*256,(t[1]-y0)*256)); ok+=1
im.save(f'ortho/{K}.jpg',quality=90); a=np.asarray(im).astype(float); out={}
for k,v in V.items():
    m=Image.new('L',im.size); ImageDraw.Draw(m).polygon([(x-x0*256,y-y0*256) for x,y in v],fill=1); p=a[np.asarray(m)>0]; p=p[p.sum(1)>240]; r=p[:,0]/np.maximum(p[:,2],1); red=float((r>1.45).mean()); c=np.median(p[r>1.45] if red>.35 else p[r<=1.45],0); out[k]=dict(red=round(red,2),c=[int(q) for q in c]); s=S[k]; was=s['top']
    if red>.35: s['top']=was if was in('tile','eave','mans') and not(was=='mans' and red>.6) else 'tile'
    else: s['top']='flat' if s['t'] in('mod','art','pop') else ('mans' if was=='mans' else 'corn')
    print(K,k,s['t'],was,'->',s['top'],out[k])
json.dump(out,open(D+'roofc.json','w')); json.dump(S,open(D+'spec.json','w')); print(K,'tiles',ok,len(T))
