import math,urllib.request,json,concurrent.futures as cf; from PIL import Image; import io,sys
sys.path.insert(0,'.'); from ax import at
lon0,lat0=7.2603,43.7009; KX=111320*math.cos(math.radians(lat0)); KY=110540; z=19
def px(s,o=0): x,y,_=at(s,o); lo,la=lon0+x/KX,lat0+y/KY; n=2**z*256; return (lo+180)/360*n,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
def tile(t):
    u=f'https://data.geopf.fr/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=ORTHOIMAGERY.ORTHOPHOTOS&STYLE=normal&TILEMATRIXSET=PM&TILEMATRIX={z}&TILEROW={t[1]}&TILECOL={t[0]}&FORMAT=image/jpeg'
    try: return t,urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'model-build'}),timeout=25).read()
    except Exception as e: return t,None
for nm,s in(('a',390),('b',300),('c',75)):
    cx,cy=px(s); R=330; T=[(x,y) for x in range(int((cx-R)//256),int((cx+R)//256)+1) for y in range(int((cy-R)//256),int((cy+R)//256)+1)]; im=Image.new('RGB',(2*R,2*R)); ok=0
    with cf.ThreadPoolExecutor(6) as ex:
        for t,b in ex.map(tile,T):
            if b: im.paste(Image.open(io.BytesIO(b)),(int(t[0]*256-cx+R),int(t[1]*256-cy+R))); ok+=1
    im.save(f'ortho/{nm}.jpg'); print(nm,ok,len(T))
