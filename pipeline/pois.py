"""Businesses as landmarks: shops, cafés, restaurants, hotels, banks and pharmacies in the learning area.
Input: sources/ov/place.geojsonseq (Overture places, fetch_overture.py; CDLA Permissive 2.0),
the Name Suggestion Index (npm name-suggestion-index, BSD-3) to recognise chains, and their logos from
Wikimedia Commons (cached in sources/logos/). Output: app/data/pois.json, app/data/logos.png + logos.json.
  python3 pipeline/pois.py [path/to/name-suggestion-index/dist]"""
import sys,os,json,re,unicodedata,io,time,hashlib,urllib.request,urllib.parse
from shapely.geometry import Point,Polygon
from PIL import Image,ImageDraw

NSI=sys.argv[1] if len(sys.argv)>1 else 'sources/nsi/dist'
# same area as CORE in build_osm.py
CORE=Polygon([(7.2440,43.6900),(7.2450,43.6960),(7.2470,43.7040),(7.2550,43.7125),(7.2650,43.7200),(7.2740,43.7240),
  (7.2850,43.7250),(7.2960,43.7180),(7.3050,43.7060),(7.3000,43.6930),(7.2960,43.6850),(7.2440,43.6850)])

def norm(s):
  s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower()
  return re.sub(r'[^a-z0-9]+',' ',s).strip()

# ---- what counts as a storefront, and its icon colour group
SKIP={'auto_dealer','motorcycle_dealer','auto_parts_store','building_supply_store','warehouse_club_store','holiday_rental_home',
  'service_apartment','lodging','shopping','food_and_drink','arts_and_entertainment','psychic_advising','astrological_advising','adult_entertainment_venue'}
def cat(p):
  t=p.get('taxonomy') or {};pr=t.get('primary') or '';h=(t.get('hierarchy') or [''])[0]
  if pr in SKIP:return None
  if pr in('cafe','coffee_shop','tea_room','ice_cream_shop','dessert_shop','smoothie_juice_bar','chocolatier','bakery'):return 'cafe'
  if 'bar' in pr.split('_') or pr in('pub','lounge','brewery','dance_club','nightlife_venue'):return 'bar'
  if h=='food_and_drink':return 'food'
  if pr=='pharmacy':return 'pharmacy'
  if pr in('grocery_store','convenience_store','supermarket','produce_store','health_food_store','butcher_shop','cheese_shop','liquor_store'):return 'grocery'
  if h=='shopping':return 'shop'
  if pr in('hotel','hostel','inn','bed_and_breakfast','motel'):return 'hotel'
  if pr in('bank','bank_or_credit_union'):return 'bank'
  if pr in('movie_theater','theatre_venue','music_venue','performing_arts_venue','opera_and_ballet','casino','jazz_and_blues_venue','comedy_club'):return 'show'
  return None

# ---- chains from the Name Suggestion Index (only those that operate in France)
def here(ls):
  inc=[str(x).lower() for x in (ls or {}).get('include',[])]
  return any(x in('001','150','fr','fx','eu') or x.startswith('fr-') for x in inc)
BAD=('amenity/atm','vending','parcel','post_box','charging','fuel','bicycle_rental','car_rental','car_sharing','telephone','recycling')
brands={};own=set()  # own: the brand's real names; matchNames (old or loose spellings) only match whole names
def kind(path):
  t=path.split('/')[1:3]
  if t[0]=='tourism':return 'hotel' if t[1] in('hotel','hostel','motel','guest_house') else 'other'
  if t[0]=='amenity':return {'restaurant':'food','fast_food':'food','cafe':'cafe','ice_cream':'cafe','bar':'bar','pub':'bar','bank':'bank','pharmacy':'pharmacy','cinema':'show','theatre':'show'}.get(t[1],'other')
  if t[0]=='shop':return {'supermarket':'grocery','convenience':'grocery','chemist':'shop','bakery':'cafe','pastry':'cafe','confectionery':'cafe','chocolate':'cafe','alcohol':'grocery','wine':'grocery','tea':'cafe','coffee':'cafe','frozen_food':'grocery','organic':'grocery','health_food':'grocery'}.get(t[1],'shop')
  return 'other'
OK={'food':{'food','cafe'},'cafe':{'cafe','food','shop'},'bar':{'bar','food'},'grocery':{'grocery','shop'},'shop':{'shop','grocery','cafe'},'pharmacy':{'pharmacy','shop'},'hotel':{'hotel'},'bank':{'bank'},'show':{'show'}}
nsi=json.load(open(NSI+'/json/nsi.json'))['nsi']
for path,v in nsi.items():
  if not path.startswith('brands/') or any(b in path for b in BAD):continue
  for it in v['items']:
    q=it['tags'].get('brand:wikidata')
    if not q or not here(it.get('locationSet')):continue
    for i,n in enumerate([it.get('displayName'),it['tags'].get('brand'),it['tags'].get('name')]+(it.get('matchNames') or [])):
      k=norm(n)
      if len(k)>=3:
        brands.setdefault(k,{})[kind(path)]=(q,it.get('displayName') or it['tags'].get('brand'))
        if i<3:own.add(k)
GENERIC={'habitat','speedy','celine','hublot','maison nicolas','pharmacie','boulangerie','hotel','cafe','bar','restaurant','le','la','les','bistrot','pizza','tabac','optique','garage','fleurs','coiffure','presse'}
def pick(k,c):
  for kd,v in brands.get(k,{}).items():
    if kd in OK.get(c,()):return v
def brand(name,c):
  k=norm(name)
  if k in brands:return pick(k,c)
  w=k.split()
  for n in(3,2,1):
    if len(w)>n and len(w)-n<=3:
      pre=' '.join(w[:n])
      if pre in own and len(pre)>=4 and pre not in GENERIC and (n>1 or len(pre)>=6):
        v=pick(pre,c)
        if v:return v
  return None

pts=[]
for line in open('sources/ov/place.geojsonseq'):
  f=json.loads(line);p=f['properties'];g=f['geometry']
  if g['type']!='Point' or p.get('operating_status') not in('open',None):continue
  c=cat(p)
  if not c:continue
  name=(p.get('names') or {}).get('primary') or ''
  name=re.sub(r'\s+',' ',''.join(ch for ch in name if ord(ch)<0x250 or ch in '’‘–—')).strip(' -·')  # the map fonts cover Latin only
  if not name or len(name)>40:continue
  lng,lat=g['coordinates']
  if not CORE.contains(Point(lng,lat)):continue
  b=brand(name,c);conf=p.get('confidence') or 0
  if conf<(0.5 if b else 0.7):continue
  if p.get('operating_status') is None and conf<0.9:continue
  pts.append(dict(lng=lng,lat=lat,n=name,c=c,b=b[0] if b else '',bn=b[1] if b else '',conf=conf))

# one per business: same name within 40 m
pts.sort(key=lambda x:-x['conf']);keep=[];seen={}
for x in pts:
  k=norm(x['n']);dup=False
  for y in seen.get(k,[]):
    if abs(y['lng']-x['lng'])<0.0005 and abs(y['lat']-x['lat'])<0.00036:dup=True;break
  if dup:continue
  seen.setdefault(k,[]).append(x);keep.append(x)

# ---- logos from Wikimedia Commons, through the NSI wikidata file
wd=json.load(open(NSI+'/wikidata/wikidata.min.json'))['wikidata']
os.makedirs('sources/logos',exist_ok=True)
UA='LearnNiceMapBuild/1.0 (https://github.com/kyleyake/learn-nice; logo download for a study map)'
def logo(q):
  out=f'sources/logos/{q}.png'
  if os.path.exists(out):return out
  if os.path.exists(out+'.none'):return None
  if os.environ.get('LOGO_FETCH')!='1':return None
  u=(wd.get(q,{}).get('logos') or {}).get('wikidata')
  if not u:open(out+'.none','w').close();return None
  m=re.search(r'FilePath/(.+)$',u) or re.search(r'file%2F([^&]+)',u)
  fn=urllib.parse.unquote(m.group(1)) if m else None
  if not fn:open(out+'.none','w').close();return None
  # original files on upload.wikimedia.org (path from the name's md5); thumbnails are refused to scripts, originals are
  # served to a User-Agent with a contact URL. Slow on purpose: one file every 3 s, waiting out any 429.
  import cairosvg
  fn=fn.replace(' ','_');h=hashlib.md5(fn.encode()).hexdigest()
  url=f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/'+urllib.parse.quote(fn)
  for t in range(5):
    try:
      r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA}),timeout=60).read()
      if fn.lower().endswith('.svg'):r=cairosvg.svg2png(bytestring=r,output_height=120)
      im=Image.open(io.BytesIO(r)).convert('RGBA')
      if im.height>160:im=im.resize((max(1,round(im.width*160/im.height)),160),Image.LANCZOS)
      im.save(out);time.sleep(3);return out
    except urllib.error.HTTPError as e:
      if e.code==404:break
      w=int(e.headers.get('retry-after') or 30);print('wait',q,e.code,w,flush=True);time.sleep(max(w,30)*(t+1))
    except Exception as e:print('logo',q,e,flush=True);break
  open(out+'.none','w').close();return None

import cairosvg
SI=json.load(open('sources/simple-icons/data/simple-icons.json'));SI=SI if isinstance(SI,list) else SI['icons']
si={}
for ic in SI:
  for n in [ic['title']]+list((ic.get('aliases') or {}).get('aka',[])):si.setdefault(norm(n),ic)
bname={x['b']:x['bn'] for x in keep if x['b']}
def simple(q):
  n=norm(re.sub(r'\s*\(.*\)$','',bname.get(q,'')))
  ic=si.get(n)
  if not ic:return None
  svg=open(f"sources/simple-icons/icons/{ic['slug']}.svg").read().replace('<path ',f'<path fill="#{ic["hex"]}" ')
  return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(),output_height=96))).convert('RGBA')
NOLOGO={'Q3424298','Q843887','Q3321241'}  # Relay, Hermès, Monoprix: the Commons/Simple Icons file isn't the sign you see in the street
qs=sorted({x['b'] for x in keep if x['b'] and x['b'] not in NOLOGO})
icons={}
for q in qs:
  p=logo(q)
  im=Image.open(p).convert('RGBA') if p else simple(q)
  if im is None:continue
  bg=Image.new('RGBA',im.size,(255,255,255,255));bg.alpha_composite(im);bb=Image.eval(bg.convert('L'),lambda v:255-v).getbbox()
  if bb:im=im.crop(bb)
  # logo on a white badge, 2x pixels: at most 76x40 inside 6px padding
  s=min(76/im.width,40/im.height);im=im.resize((max(1,round(im.width*s)),max(1,round(im.height*s))),Image.LANCZOS)
  W,H=im.width+12,im.height+12;bd=Image.new('RGBA',(W+4,H+4),(0,0,0,0));d=ImageDraw.Draw(bd)
  d.rounded_rectangle((2,3,W+1,H+2),9,fill=(60,40,15,70));d.rounded_rectangle((1,1,W,H),9,fill=(255,255,255,255),outline=(60,40,15,150),width=2)
  bd.alpha_composite(im,(7,7));icons[q]=bd
# pack into one atlas
x=y=rowh=0;AW=1024;pos={}
for q,im in sorted(icons.items(),key=lambda kv:-kv[1].height):
  if x+im.width>AW:x=0;y+=rowh;rowh=0
  pos[q]=[x,y,im.width,im.height];x+=im.width;rowh=max(rowh,im.height)
atlas=Image.new('RGBA',(AW,y+rowh or 1),(0,0,0,0))
for q,(a,b,w,h) in pos.items():atlas.alpha_composite(icons[q],(a,b))
atlas.save('app/data/logos.png',optimize=True)
json.dump(pos,open('app/data/logos.json','w'),separators=(',',':'))

# rank: chains with a logo first, then hotels and well-known places, then the rest by confidence
out=[]
for x in keep:
  lg=x['b'] if x['b'] in pos else ''
  r=(3 if lg else 2 if x['b'] or (x['c']=='hotel' and x['conf']>=0.9) else 1 if x['conf']>=0.95 else 0)
  out.append([round(x['lng'],5),round(x['lat'],5),x['n'],x['c'],lg,r])
out.sort(key=lambda r:-r[5])
json.dump({'f':out},open('app/data/pois.json','w'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print('places',len(out),'with logo',sum(1 for r in out if r[4]),'brands',len(qs),'logos',len(pos),Counter(r[3] for r in out))
print(sorted({x['bn'] for x in keep if x['b'] in pos}))
