import math,sys; import numpy as np; from PIL import Image,ImageDraw; sys.path.insert(0,'.')
src=open('sides.py').read(); exec(src[src.index('def view('):src.index("ims={")]); import json,glob
from ax import at,hd
J=json.load(open('pano.json'))['features']; exec(open('pick.py').read().split('S=[]')[0].split('f=[f for')[0]); 
s_=Image.new('RGB',(1800,1500)); k=0
for name,s0 in (('side/p%03d.jpg'%393,393),('side/p%03d.jpg'%274,274),('side/p%03d.jpg'%128,128)):
    im=Image.open(name).convert('RGB'); best=min(J,key=lambda p:abs((lambda g:math.hypot(g.x-at(s0)[0],g.y-at(s0)[1]))(P(Point(p['geometry']['coordinates'])))+(0 if im.width>4000 and (p['properties'].get('pers:interior_orientation') or {}).get('field_of_view')==360 else 99))); az=best['properties'].get('view:azimuth') or 0
    d=at(s0+1)-at(s0-1); h=math.degrees(math.atan2(d[0],d[1]))
    for off in(90,-90): t=view(im,h+off-az,-14,75,900,500); ImageDraw.Draw(t).text((8,6),f'{s0} {"W" if off>0 else "E"}',fill='red',font_size=30); s_.paste(t,((k%2)*900,(k//2)*500)); k+=1
s_.save('cross.jpg',quality=90)
