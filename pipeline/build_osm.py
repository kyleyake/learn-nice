"""Build Learn Nice data from OpenStreetMap.

  pipeline/fetch_osm.sh sources/osm           # Overpass -> sources/osm/*.osm
  python3 pipeline/build_terrain.py fetch && python3 pipeline/build_terrain.py
  python3 pipeline/build_osm.py               # -> app/data/*.json, sources/layers/*.geojsonseq
  python3 pipeline/wikidata.py                # landmark scores, street hooks (cached in sources/wd.json)
  python3 pipeline/build_osm.py               # again, now with Wikidata
  pipeline/build_tiles.sh                     # tippecanoe -> app/nice.pmtiles

Quartiers (INSEE/IGN Contours IRIS) are kept from app/data/quartiers.json.
Item ids are kept stable by name so saved progress survives rebuilds."""
import json,math,os,re,subprocess,collections,hashlib,sys
from shapely.geometry import shape,Point,LineString,MultiLineString,Polygon,MultiPolygon,box,mapping
from shapely.ops import unary_union,linemerge,polygonize,polylabel
from shapely import STRtree
SRC='sources';OUT='app/data';LAY=SRC+'/layers'
os.makedirs(LAY,exist_ok=True)
W,S,E,N=7.16,43.62,7.36,43.80
KX=111320*math.cos(math.radians(43.7));KY=110540
def metres(g):return g.length*0+sum(_len(c) for c in _lines(g))
def _lines(g):
  if g.geom_type=='LineString':return [list(g.coords)]
  if g.geom_type=='MultiLineString':return [list(l.coords) for l in g.geoms]
  return []
def _len(c):return sum(math.hypot((c[i+1][0]-c[i][0])*KX,(c[i+1][1]-c[i][1])*KY) for i in range(len(c)-1))
R5=lambda v:round(v,5)
def rr(o,nd=5):
  if isinstance(o,(list,tuple)):
    if o and isinstance(o[0],(int,float)):return [round(o[0],nd),round(o[1],nd)]
    return [rr(x,nd) for x in o]
  return o

# ---------- 1. Read OSM features as {properties: OSM tags, geometry}
# Source A: Overture Maps extract (pipeline/fetch_overture.py) -> OSM-style tags. Source B: OSM files via osmium.
def from_overture():
  F=[]
  def name(p):return ((p.get('names') or {}).get('primary') or '')
  def whole(flags,v):return any(v in (f.get('values') or []) and (f.get('between') is None or (f['between'][1]-f['between'][0])>.5) for f in flags or [])
  for line in open(SRC+'/ov/segment.geojsonseq'):
    f=json.loads(line);p=f['properties'];t={'@id':p['@id']}
    if name(p):t['name']=name(p)
    if p.get('subtype')=='road':
      c=p.get('class') or 'unknown'
      t['highway']={'unknown':'road'}.get(c,c)+('_link' if p.get('subclass')=='link' and c in('motorway','trunk','primary','secondary','tertiary') else '')
      if whole(p.get('road_flags'),'is_tunnel'):t['tunnel']='yes'
      if whole(p.get('road_flags'),'is_bridge'):t['bridge']='yes'
    elif p.get('subtype')=='rail':
      c=p.get('class');t['railway']={'standard_gauge':'rail','narrow_gauge':'rail','tram':'tram','light_rail':'light_rail','funicular':'funicular'}.get(c,'')
      if not t['railway']:continue
      if whole(p.get('rail_flags'),'is_tunnel'):t['tunnel']='yes'
      if whole(p.get('rail_flags'),'is_bridge'):t['bridge']='yes'
      if whole(p.get('rail_flags'),'is_passenger')==False and whole(p.get('rail_flags'),'is_freight'):t['usage']='freight'
    else:continue
    rules=[r for r in ((p.get('names') or {}).get('rules') or []) if r.get('variant')=='common' and r.get('between') and not r.get('language')]
    if rules and f['geometry']['type']=='LineString':
      from shapely.ops import substring
      line=shape(f['geometry'])
      for r in rules:
        a,b=r['between'];piece=substring(line,a,b,normalized=True)
        if piece.geom_type=='LineString' and piece.length>0:
          F.append({'properties':{**t,'name':r['value']},'geometry':mapping(piece)})
      continue
    F.append({'properties':t,'geometry':f['geometry']})
  for typ in('building','building_part'):
    for line in open(f'{SRC}/ov/{typ}.geojsonseq'):
      f=json.loads(line);p=f['properties']
      if p.get('is_underground'):continue
      if typ=='building' and p.get('has_parts'):continue
      t={'@id':p['@id']}
      if typ=='building':t['building']=p.get('class') or 'yes'
      else:t['building:part']='yes'
      for a,b in(('height','height'),('min_height','min_height'),('num_floors','building:levels'),('min_floor','building:min_level'),('facade_color','building:colour'),('roof_color','roof:colour'),('roof_shape','roof:shape'),('facade_material','building:material')):
        if p.get(a) is not None:t[b]=str(p[a])
      if name(p):t['name']=name(p)
      F.append({'properties':t,'geometry':f['geometry']})
  for typ in('water','land_use','land','infrastructure'):
    for line in open(f'{SRC}/ov/{typ}.geojsonseq'):
      f=json.loads(line);p=f['properties']
      if typ=='infrastructure' and p.get('subtype') not in('transit','bridge','tower','pier','airport','pedestrian'):continue
      t=dict(p.get('source_tags') or []);t['@id']=p['@id']
      if name(p):t['name']=name(p)
      if p.get('wikidata'):t['wikidata']=p['wikidata']
      if p.get('subtype')=='ocean':t={'@ocean':'yes'}
      F.append({'properties':t,'geometry':f['geometry']})
  return F
def from_osm():
  pbf=SRC+'/nice.osm.pbf';gj=SRC+'/nice.geojsonseq'
  if not os.path.exists(gj):
    files=sorted(f for f in os.listdir(SRC+'/osm') if f.endswith('.osm'))
    subprocess.run(['osmium','merge',*[SRC+'/osm/'+f for f in files],'-o',pbf,'--overwrite'],check=True)
    subprocess.run(['osmium','export',pbf,'-f','geojsonseq','--add-unique-id=type_id','-o',gj,'--overwrite'],check=True)
  return [json.loads(l.strip().lstrip('\x1e')) for l in open(gj) if l.strip()]
F=from_overture() if os.path.exists(SRC+'/ov/segment.geojsonseq') else from_osm()
print('features',len(F))
tags=lambda f:f['properties']
wayroute={};colour={}

# ---------- 2. Quartiers and city outline (INSEE/IGN, kept)
QFC=json.load(open(OUT+'/quartiers.json'))
Q=[dict(id=f['properties']['id'],n=f['properties']['n'],g=shape(f['geometry']).buffer(0)) for f in QFC['features']]
city=shape(json.load(open(OUT+'/city.json'))['geometry']).buffer(0)
cityb=city.buffer(0.002)
qtree=STRtree([q['g'] for q in Q])
def quartier_of(pt):
  for i in qtree.query(pt):
    if Q[i]['g'].contains(pt):return Q[i]['id']
  return None

# ---------- 3. Basemap layers
out={k:open(f'{LAY}/{k}.geojsonseq','w') for k in['water','waterway','landcover','buildings','roads','transit','stations','depth','trees']}
def emit(layer,geom,props,minzoom=None):
  f={'type':'Feature','properties':props,'geometry':geom if isinstance(geom,dict) else mapping(geom)}
  out[layer].write(json.dumps(f,separators=(',',':'))+'\n')
# sea: Overture ocean polygon, else built from OSM coastline
bb=box(W,S,E,N)
ocean=[shape(f['geometry']) for f in F if tags(f).get('@ocean')]
if ocean:sea=[unary_union(ocean).intersection(bb)]
else:
 coast=[shape(f['geometry']) for f in F if tags(f).get('natural')=='coastline' and f['geometry']['type']=='LineString']
 cm=linemerge(unary_union(coast))
 segs=[]
 for l in (cm.geoms if hasattr(cm,'geoms') else [cm]):
  c=list(l.coords);segs+= [(c[i],c[i+1]) for i in range(len(c)-1)]
 sea=[]
 for p in polygonize(unary_union([bb.exterior,*[l for l in (cm.geoms if hasattr(cm,'geoms') else [cm])]])):
  if not p.within(bb.buffer(1e-9)):continue
  rp=p.representative_point()
  a,b=min(segs,key=lambda s:LineString(s).distance(rp))
  cross=(b[0]-a[0])*(rp.y-a[1])-(b[1]-a[1])*(rp.x-a[0])
  if cross<0:sea.append(p)  # OSM coastline: land on the left, water on the right
seapoly=unary_union(sea)
emit('water',seapoly,{'k':'sea'})
# the shore as lines, without the straight edges where the data box cuts the sea (drawn as the coastline and wave lines)
emit('water',seapoly.boundary.difference(bb.exterior.buffer(0.0003)),{'k':'coast'})
print('sea area ok',seapoly.area>0)
for f in json.load(open(SRC+'/depth.geojson'))['features']:
  g=shape(f['geometry']).intersection(seapoly.buffer(0.00002))
  if not g.is_empty:emit('depth',g,{'d':f['properties']['d']})
LC={('leisure','park'):'park',('leisure','garden'):'park',('landuse','grass'):'grass',('landuse','meadow'):'grass',('landuse','recreation_ground'):'park',('leisure','playground'):'park',
 ('landuse','forest'):'wood',('natural','wood'):'wood',('natural','scrub'):'scrub',('natural','heath'):'scrub',('natural','grassland'):'grass',('landuse','vineyard'):'farm',('landuse','orchard'):'farm',('landuse','allotments'):'farm',
 ('landuse','cemetery'):'cemetery',('leisure','pitch'):'pitch',('leisure','stadium'):'pitch',('leisure','golf_course'):'grass',('natural','beach'):'beach',('natural','bare_rock'):'rock',
 ('aeroway','aerodrome'):'airport',('aeroway','apron'):'apron',('aeroway','runway'):'runway',('aeroway','taxiway'):'apron',('landuse','railway'):'rail',('landuse','industrial'):'industrial',
 ('landuse','retail'):'retail',('landuse','commercial'):'retail',('leisure','nature_reserve'):None,('landuse','harbour'):None}
LCZ={'airport':10,'wood':10,'park':11,'scrub':11,'grass':12,'cemetery':12,'beach':11,'pitch':13,'rock':12,'apron':12,'runway':11,'rail':12,'industrial':12,'retail':13,'farm':12}
HW={'motorway':'hw','trunk':'hw','motorway_link':'hwl','trunk_link':'hwl','primary':'major','secondary':'major','tertiary':'major','primary_link':'minor','secondary_link':'minor','tertiary_link':'minor',
 'residential':'minor','unclassified':'minor','living_street':'minor','road':'minor','service':'service','pedestrian':'ped','footway':'path','steps':'steps','path':'path','cycleway':'path','track':'track','bridleway':'path'}
HWZ={'hw':10,'hwl':12,'major':10,'minor':12,'service':14,'ped':13,'path':14,'steps':14,'track':13}
def parse_h(v):
  if not v:return None
  m=re.match(r'^\s*([\d.]+)',str(v).replace(',','.'))
  return float(m.group(1)) if m else None
CSS={'white':'#f4f1ea','beige':'#e8d9b5','yellow':'#ecd27c','lightyellow':'#f2e6b0','orange':'#e0904a','red':'#b5473a','pink':'#e3a495','brown':'#9a6a45','grey':'#a8a39b','gray':'#a8a39b','lightgrey':'#cfcac2',
 'darkgrey':'#7d7a74','cream':'#efe2c4','ochre':'#d9a35b','tan':'#d2b48c','salmon':'#e39a80','terracotta':'#c9694a','green':'#8aa37b','blue':'#8fa8c0','black':'#55524e','silver':'#c4c4c4','maroon':'#8a3b2e','gold':'#d9b45b','sand':'#e3cfa3','ivory':'#f2ecd9','khaki':'#cdbb85','peach':'#efc39f','coral':'#e5866f','olive':'#9a9459','purple':'#9b7fa5','violet':'#a58fb5'}
def soften(h,k=.35):
  r,g,b=(int(h[i:i+2],16) for i in(1,3,5));m=(r+g+b)/3
  r,g,b=(int(x+(m-x)*k*.6+(236-x)*k*.4) for x in(r,g,b))
  return '#%02x%02x%02x'%tuple(max(0,min(255,x)) for x in(r,g,b))
def colour_of(v):
  c=_colour_of(v);return soften(c) if c else None
def _colour_of(v):
  if not v:return None
  v=v.strip().lower().replace(' ','')
  if re.match(r'^#[0-9a-f]{6}$',v):return v
  if re.match(r'^#[0-9a-f]{3}$',v):return '#'+''.join(c*2 for c in v[1:])
  return CSS.get(v)
# Niçois palette, weighted: pale yellows and ochres most common, then terracotta and Genoese red
PAL=['#ecd9a0','#e9cf8e','#e6b980','#d9a35b','#efe2c4','#f1e4c8','#e3a495','#d98c6a','#c4704f','#b3584a','#e8c49a','#dcb06e','#f0d9b0','#cf8a5a']
WALLWT=[10,8,9,8,7,6,5,4,4,3,6,5,6,3]
PALW=[c for c,w in zip(PAL,WALLWT) for _ in range(w)]
MODERN=['#f1ede4','#e9e4da','#ddd8cf','#efe6d4','#e6dccb']
# building kinds the style can pick out: worship, school, health, transport, public, industry, house
BK={'church':'w','cathedral':'w','chapel':'w','mosque':'w','synagogue':'w','temple':'w','religious':'w','school':'s','university':'s','college':'s','kindergarten':'s',
 'hospital':'h','train_station':'t','transportation':'t','civic':'p','public':'p','government':'p','museum':'p','stadium':'p','sports_hall':'p',
 'industrial':'i','warehouse':'i','hangar':'i','house':'v','detached':'v','villa':'v','semidetached_house':'v'}
def hsh(s):return int(hashlib.md5(s.encode()).hexdigest()[:8],16)
parts_pts=[]
for f in F:
  t=tags(f)
  if 'building:part' in t and f['geometry']['type'] in('Polygon','MultiPolygon'):parts_pts.append(shape(f['geometry']).representative_point())
ptree=STRtree(parts_pts) if parts_pts else None
nb=0;ncol=0;nh=0
for f in F:
  t=tags(f);g=f['geometry'];gt=g['type'];fid=t.get('@id','')
  poly=gt in('Polygon','MultiPolygon')
  if poly and ('building' in t or 'building:part' in t):
    if t.get('building')=='no' or t.get('building:part')=='no' or t.get('location')=='underground':continue
    sh=shape(g)
    if not sh.intersects(bb):continue
    if 'building' in t and 'building:part' not in t and ptree is not None and len(ptree.query(sh,predicate='contains')):continue
    h=parse_h(t.get('height'));lv=parse_h(t.get('building:levels'))
    if h:nh+=1
    if h is None and lv is not None:h=lv*3.1+1.5+(parse_h(t.get('roof:levels')) or 0)*2.5
    est=h is None
    if h is None:
      b=t.get('building','yes');h={'house':8,'detached':8,'villa':9,'garage':3,'garages':3,'shed':3,'roof':4,'hut':3,'kiosk':3,'church':16,'cathedral':25,'chapel':9,'apartments':16,'residential':14,'commercial':12,'retail':8,'industrial':9,'warehouse':9,'school':12,'hospital':18,'hotel':18,'office':16,'train_station':12,'greenhouse':3,'service':4,'construction':6,'transportation':6,'terrace':12}.get(b,10)
    mh=parse_h(t.get('min_height'))
    if mh is None and t.get('building:min_level'):mh=(parse_h(t.get('building:min_level')) or 0)*3.1
    col=colour_of(t.get('building:colour'))
    if col:ncol+=1
    else:
      b=t.get('building','yes')
      col=MODERN[hsh(fid)%len(MODERN)] if (h>=24 or b in('industrial','warehouse','commercial','office','hospital','school','retail','garage','garages')) else PALW[hsh(fid)%len(PALW)]
    rc=colour_of(t.get('roof:colour')) or ('#b8603f' if h<20 and t.get('roof:shape','')!='flat' else '#a59f96')
    bk=BK.get(t.get('building','') or t.get('building:part',''))
    pr={'h':round(h,1),'mh':round(mh or 0,1),'c':col,'rc':rc}
    if est:pr['e']=1
    if bk:pr['k']=bk
    emit('buildings',sh,pr,13);nb+=1
    continue
  if poly:
    k=None
    for kv,v in LC.items():
      if t.get(kv[0])==kv[1]:k=v;break
    if k:emit('landcover',shape(g),{'k':k},LCZ.get(k,12))
    if t.get('natural')=='water' or t.get('waterway')=='riverbank' or t.get('water'):
      emit('water',shape(g),{'k':t.get('water','water')},11)
    if t.get('highway')=='pedestrian' or t.get('area:highway') or t.get('place')=='square':
      emit('landcover',shape(g),{'k':'plaza'},13)
    continue
  if gt=='LineString':
    hw=t.get('highway')
    if hw in HW:
      c=HW[hw];p={'c':c}
      if t.get('tunnel') in('yes','building_passage','culvert'):p['tn']=1
      if t.get('bridge') and t.get('bridge')!='no':p['br']=1
      emit('roads',g,p,HWZ.get(c,13))
    if t.get('aeroway') in('runway','taxiway'):emit('roads',g,{'c':t['aeroway']},11)
    ww=t.get('waterway')
    if ww in('river','canal','stream'):
      emit('waterway',g,{'k':ww,'n':t.get('name',''),'tn':1 if t.get('tunnel') else 0},10 if ww=='river' else 12)
    rw=t.get('railway')
    if rw in('tram','rail','light_rail','funicular'):
      if t.get('service') in('yard','siding','spur') and rw=='rail':z=13
      else:z=10
      lines=sorted(wayroute.get(fid,[]))
      p={'k':'tram' if rw in('tram','light_rail') else 'rail','tn':1 if t.get('tunnel') else 0}
      if lines:p['ref']=lines[0];p['refs']=' '.join(lines);p['col']=colour.get(lines[0],'')
      emit('transit',g,p,z)
  if gt=='Point' and t.get('natural')=='tree':
    palm=any('palm' in str(t.get(k,'')).lower() or str(t.get(k,'')).startswith(('Phoenix','Washingtonia','Trachycarpus','Chamaerops','Butia','Syagrus')) for k in('genus','species','taxon','leaf_type','species:fr','genus:fr'))
    emit('trees',g,{'p':1} if palm else {});continue
  if gt=='Point':
    rw=t.get('railway');n=t.get('name')
    if n and (rw in('station','halt') or rw=='tram_stop'):
      k='tram' if (rw=='tram_stop' or t.get('tram')=='yes' or t.get('station')=='light_rail') else 'train'
      emit('stations',g,{'n':n,'k':k},12 if k=='tram' else 10)
print('buildings',nb,'tagged colour',ncol,'tagged height',nh)

# ---------- 4. Streets (named), squares
SK={'motorway':'highway','trunk':'highway','primary':'major','secondary':'major','tertiary':'major','unclassified':'minor','residential':'minor','living_street':'minor','road':'minor','service':'minor',
 'pedestrian':'ped','footway':'ped','steps':'ped','path':'ped','track':'minor','cycleway':'ped'}
# private drives, house-number ways and motorway interchanges are not streets anyone learns
JUNK=re.compile(r"(?i)^(voie priv[ée]e|voie au n°|voie d'accès|échangeur|bretelle|sortie|accès |passerelle$|escaliers?$|.* \d{1,3}$)")
RANK={'highway':3,'major':2,'minor':1,'ped':0}
streets=collections.OrderedDict()
ALIAS={'Camin dau Pòrt':'Chemin du Port'}  # Niçard name on part of the same street
SQNAME=re.compile(r"(?i)^(Place|Placette|Square|Parvis|Esplanade|Rond-Point|Carrefour|Piazza|Largo)\b")
for f in F:
  t=tags(f);n=(t.get('name') or '').strip();g=f['geometry'];hw=t.get('highway')
  if not n:continue
  if JUNK.match(n):continue
  n=n[0].upper()+n[1:];n=ALIAS.get(n,n)
  if hw=='cycleway' and re.match(r'(?i)^(piste|bande|voie verte|itinéraire)',n):continue
  area=t.get('place')=='square' or (hw=='pedestrian' and g['type'] in('Polygon','MultiPolygon')) or ('area:highway' in t)
  # a square is a place=square, or a pedestrian area whose name says so; pedestrian areas of streets are just street outlines
  sq=t.get('place')=='square' or (area and bool(SQNAME.match(n)))
  if not(hw in SK or area):continue
  if hw and hw.endswith('_link'):continue
  sh=shape(g)
  if not sh.intersects(cityb):continue
  if g['type'] in('Polygon','MultiPolygon'):
    polys=[sh] if sh.geom_type=='Polygon' else list(sh.geoms)
    lines=[list(p.exterior.coords) for p in polys];cl='ped' if sq else SK.get(hw,'minor')
  elif g['type']=='LineString':lines=[g['coordinates']];cl=SK[hw]
  elif g['type']=='MultiLineString':lines=g['coordinates'];cl=SK.get(hw,'minor')
  else:continue
  e=streets.setdefault(n,{'parts':[],'cl':cl,'sq':False,'ety':set(),'wd':set(),'hw':set()})
  if area and not sq:e.setdefault('aparts',[]).extend(lines);lines=[]
  e['parts']+=lines;e['sq']|=bool(sq);e['hw'].add(hw or 'square')
  if RANK[cl]>RANK[e['cl']]:e['cl']=cl
  for k in('name:etymology:wikidata',):
    for v in (t.get(k) or '').split(';'):
      if v.strip().startswith('Q'):e['ety'].add(v.strip())
  if t.get('wikidata'):e['wd'].add(t['wikidata'])
# Parks that are also a named walk: the data has the Promenade du Paillon as park polygons from Place Masséna
# and only its newest stretch (2025, up to the Palais des Expositions) as a path. Walk it along the covered river
# under the park, from the park's Masséna end to that path, so the street is the whole promenade.
PARK_SPINE={'Promenade du Paillon':'Le Paillon'}
if os.path.exists(SRC+'/ov/land_use.geojsonseq') and os.path.exists(SRC+'/ov/water.geojsonseq'):
  from shapely.ops import substring
  parks=collections.defaultdict(list);rivers=collections.defaultdict(list)
  for l in open(SRC+'/ov/land_use.geojsonseq'):
    if '"park"' not in l:continue
    f=json.loads(l);nm=((f['properties'].get('names') or {}).get('primary') or '')
    if nm in PARK_SPINE:parks[nm].append(shape(f['geometry']))
  for l in open(SRC+'/ov/water.geojsonseq'):
    f=json.loads(l);nm=((f['properties'].get('names') or {}).get('primary') or '')
    if nm in PARK_SPINE.values() and f['geometry']['type']=='LineString':rivers[nm].append(shape(f['geometry']))
  for nm,riv in PARK_SPINE.items():
    if nm not in streets or not parks[nm] or not rivers[riv]:continue
    pk=unary_union(parks[nm]);rv=linemerge(unary_union(rivers[riv]))
    rv=min(rv.geoms,key=lambda g:g.distance(pk)) if rv.geom_type=='MultiLineString' else rv
    path=MultiLineString([[(x,y) for x,y,*_ in q] for q in streets[nm]['parts']])
    # from the park's far end (Masséna) to the nearest point of the existing path, whichever way the river line runs
    kp=[rv.project(Point(c)) for g in (getattr(pk,'geoms',None) or [pk]) for c in g.exterior.coords]
    pp=sorted(rv.project(Point(c)) for q in path.geoms for c in q.coords)
    if not pp:continue
    mid=pp[len(pp)//2];a0=max(kp,key=lambda v:abs(v-mid));a1=min(pp,key=lambda v:abs(v-a0))
    sp=substring(rv,min(a0,a1),max(a0,a1))
    if sp.length>0:streets[nm]['parts'].append(list(sp.coords));streets[nm]['cl']='ped';print('park spine',nm,round(metres(sp)),'m')
# ids stable by name: pipeline/ids.json maps 's:<street name>' and 'l:<wikidata id>' to item ids (seeded from v0)
REG=json.load(open('pipeline/ids.json'))
used_ids=set(REG.values())
def new_id(key,start):
  if key in REG:return REG[key]
  i=start
  while i in used_ids:i+=1
  REG[key]=i;used_ids.add(i);return i
R=[]
for e in streets.values():
  if not e['parts']:e['parts']=e.get('aparts',[])
def far_pieces(n,parts,cl):
  # one name in two places 250 m+ apart is two different streets (or a stray piece): keep the place that matters,
  # most length in the centre, else the longest; expressways keep everything (tunnels leave gaps)
  if cl=='highway' or len(parts)<2:return parts
  ls=[LineString([(x,y) for x,y,*_ in p]) for p in parts if len(p)>1]
  if len(ls)<2:return parts
  bl=unary_union([l.buffer(250/111000) for l in ls]);cls=list(getattr(bl,'geoms',[bl]))
  if len(cls)<2:return parts
  cc=Polygon([(7.2440,43.6900),(7.2450,43.6960),(7.2470,43.7040),(7.2550,43.7125),(7.2650,43.7200),(7.2740,43.7240),(7.2850,43.7250),(7.2960,43.7180),(7.3050,43.7060),(7.3000,43.6930),(7.2960,43.6850),(7.2440,43.6850)])
  sc=lambda c:(sum(l.intersection(cc).length for l in ls if c.intersects(l)),sum(l.length for l in ls if c.intersects(l)))
  best=max(cls,key=sc);keep=[p for p,l in zip([p for p in parts if len(p)>1],ls) if best.intersects(l)]
  print('  far pieces dropped:',n,len(parts)-len(keep));return keep
for e_n,e in streets.items():e['parts']=far_pieces(e_n,e['parts'],e['cl'])
for n,e in streets.items():
  g=MultiLineString([[(x,y) for x,y,*_ in p] for p in e['parts']])
  i=new_id('s:'+n,10000)
  L=metres(g)
  qs=[]
  for qi in qtree.query(g):
    inter=Q[qi]['g'].intersection(g).length
    if inter>0:qs.append((inter,Q[qi]['id']))
  qs.sort(reverse=True);tot=g.length or 1
  R.append(dict(id=i,n=n,cl=e['cl'],sq=e['sq'],g=g,len=round(L),q=[b for a,b in qs if a/tot>0.08] or [b for a,b in qs[:1]],inc=sum(a for a,_ in qs)/tot,ety=sorted(e['ety']),wd=sorted(e['wd']),hw=e['hw']))
print('streets',len(R),'v0 ids kept',sum(1 for r in R if r['id']<10000),'new',sum(1 for r in R if r['id']>=10000))
# adjacency: shared OSM nodes (identical coordinates), plus 4 m snapping for squares
cell=collections.defaultdict(set)
for r in R:
  for l in _lines(r['g']):
    for x,y in l:cell[(round(x*25000),round(y*25000))].add(r['id'])
adj=collections.defaultdict(set)
for (a,b),ids in cell.items():
  near=set()
  for dx in(-1,0,1):
    for dy in(-1,0,1):near|=cell.get((a+dx,b+dy),set())
  for i in ids:adj[i]|=near-{i}
byname={r['n']:r for r in R};byid={r['id']:r for r in R}
# where each street starts, ends and what it becomes (pipeline/ends.py)
import ends as ENDSMOD
ENDS=ENDSMOD.compute(R,lambda r:_lines(r['g']),lambda r:RANK[r['cl']])
# a park walk starts in the park: it meets the street at its end, it doesn't carry one on
for nm in PARK_SPINE:
  r=byname.get(nm)
  if r and r['id'] in ENDS:
    for e in ENDS[r['id']]:
      if e[3]:e[4]=list(dict.fromkeys(x for x in [e[5] or e[3]]+list(e[4]) if x));e[3]=0;e[5]=0
print('street ends',len(ENDS),'with a continuation',sum(1 for e in ENDS.values() for x in e if x[3]))

# ---------- 5. Wikidata cache (from pipeline/wikidata.py)
WD=json.load(open(SRC+'/wd.json')) if os.path.exists(SRC+'/wd.json') else {}
def wdl(q,lang='en'):
  e=WD.get(q) or {};return (e.get('label') or {}).get(lang) or (e.get('label') or {}).get('fr') or ''
def years(q):
  e=WD.get(q) or {};b,d=e.get('born'),e.get('died')
  return f' ({b}–{d})' if b and d else (f' (born {b})' if b else '')
WST=json.load(open(SRC+'/wd_streets.json')) if os.path.exists(SRC+'/wd_streets.json') else {}
WPP=json.load(open(SRC+'/wd_people.json')) if os.path.exists(SRC+'/wd_people.json') else {}
WPM=json.load(open(SRC+'/wd_people_map.json'))['streets'] if os.path.exists(SRC+'/wd_people_map.json') else {}
def hook_for(r):
  e=WST.get(r['n'])
  if e and e['ns']:
    bits=[]
    for x in e['ns'][:2]:
      if not x.get('en'):continue
      y=f" ({x['born']}–{x['died']})" if x.get('born') and x.get('died') else ''
      d=x.get('desc') or ''
      bits.append(x['en']+y+(', '+d if d and len(d)<90 else ''))
    if bits:return 'Named after '+' and '.join(bits)+'.'
  qs=list(r['ety'])
  if not qs:
    for w in r['wd']:qs+=(WD.get(w) or {}).get('named_after',[])
  qs=[q for q in qs if WD.get(q)]
  if not qs:
    x=WPP.get(WPM.get(r['n'],''))
    if not x or not x.get('en'):return None
    y=f" ({x['born']}–{x['died']})" if x.get('born') and x.get('died') else ''
    d=x.get('desc') or ''
    return 'Probably named after '+x['en']+y+(', '+d if d and len(d)<90 else '')+'.'
  bits=[]
  for q in qs[:2]:
    lab=wdl(q);desc=(WD[q].get('desc') or {}).get('en','')
    bits.append(lab+years(q)+(', '+desc if desc and len(desc)<90 else ''))
  return 'Named after '+' and '.join(bits)+'.'
HOOKS={}
if os.path.exists('pipeline/hooks.tsv'):
  for line in open('pipeline/hooks.tsv'):
    if '\t' in line and not line.startswith('#'):a,b=line.rstrip('\n').split('\t',1);HOOKS[a]=b

# ---------- 6. Landmarks: Wikidata items located in Nice (pipeline/wikidata_sparql.py), positions snapped to OSM where tagged
KW=[('museum','museum'),('gallery','museum'),('cathedral','church'),('basilica','church'),('church','church'),('chapel','church'),('monastery','church'),('abbey','church'),('convent','church'),('synagogue','church'),('mosque','church'),('temple','church'),
 ('railway station','station'),('train station','station'),('airport','airport'),('stadium','stadium'),('arena','stadium'),('football venue','stadium'),('sports venue','stadium'),('hill','view'),('cours','market'),('botanical garden','park'),('park','park'),('garden','park'),('market','market'),('hotel','hotel'),
 ('beach','beach'),('marina','port'),('port','port'),('harbour','port'),('viewpoint','view'),('hill','view'),('mountain','view'),('summit','view'),('observatory','view'),
 ('opera','culture'),('theatre','culture'),('concert hall','culture'),('cinema','culture'),('casino','culture'),('library','culture'),('convention','culture'),('arts centre','culture'),('shopping','shop'),
 ('castle','history'),('fort','history'),('monument','history'),('memorial','history'),('statue','history'),('sculpture','history'),('fountain','history'),('archaeological','history'),('ruins','history'),('roman','history'),
 ('lighthouse','history'),('tower','history'),('arch','history'),('palace','history'),('villa','history'),('building','history'),('house','history'),('cemetery','history'),
 ('city hall','civic'),('town hall','civic'),('courthouse','civic'),('prefecture','civic'),('hospital','civic')]
SKIP=re.compile(r'\b(street|square|road|avenue|boulevard|quarter|neighbo|district|commune|human settlement|tram stop|bus stop|school|lycée|collège|electoral|canton|company|business|organization|restaurant|bar\b|apartment|residential|parking|office building|bank|pharmacy|shop\b|store|nightclub|association|club|team|event|festival|stop\b|bridge|tunnel|river|stream|watercourse|cape|bay|pier|breakwater|wall|gate)',re.I)
def kind_of(tl):
  for t in tl:
    t=t.lower()
    for k,v in KW:
      if re.search(r'\b'+k+r'\b',t):return v
  return None
osmpos={}
for f in F:
  t=tags(f)
  if t.get('wikidata') and f['geometry']['type'] in('Point','Polygon','MultiPolygon'):
    sh=shape(f['geometry']);a=sh.area*KX*KY
    if t['wikidata'] not in osmpos or a>osmpos[t['wikidata']][1]:osmpos[t['wikidata']]=(sh.representative_point(),a)
WPL=json.load(open(SRC+'/wd_places.json')) if os.path.exists(SRC+'/wd_places.json') else []
cands=[]
for w in WPL:
  tl=[x for x in w['tl'] if x]
  if not tl or any(SKIP.search(x) for x in tl) and not kind_of([x for x in tl if not SKIP.search(x)]):continue
  k=kind_of([x for x in tl if not SKIP.search(x)])
  if not k:continue
  pt=osmpos[w['wd']][0] if w['wd'] in osmpos else Point(*w['p'])
  if not cityb.contains(pt):continue
  n=w.get('fr') or w.get('en')
  if n:n=n[:1].upper()+n[1:]
  if not n or re.match(r'^Q\d+$',n):continue
  if n in streets or n.lower() in {x.lower() for x in ()}:continue
  if k=='history' and any('cemetery' in x.lower() for x in tl):w['links']//=3
  cands.append(dict(n=n,k=k,p=[R5(pt.x),R5(pt.y)],wd=w['wd'],links=w['links'],desc=w.get('desc') or '',area=osmpos.get(w['wd'],(0,0))[1]))
cands.sort(key=lambda c:-(c['links']+min(c['area']/20000,10)))
seen=set();sel=[]
for c in cands:
  key=c['n'].lower()
  if key in seen:continue
  if any(math.hypot((c['p'][0]-o['p'][0])*KX,(c['p'][1]-o['p'][1])*KY)<(120 if o['k']==c['k'] else 25) for o in sel):continue  # same place twice
  seen.add(key);sel.append(c)
V0=json.load(open('pipeline/v0_landmarks.json'))
norm=lambda x:re.sub(r'[^a-z]','',x.lower().replace('é','e').replace('è','e').replace('ê','e'))
v0m={}
for oid,ov in V0.items():
  if ('l:'+next(iter([c['wd'] for c in sel if REG.get('l:'+c['wd'])==int(oid)]),'')) in REG:continue
  ws=[w for w in re.findall(r'[a-z]{4,}',re.sub(r'[^a-z ]',' ',ov['n'].lower().replace('é','e').replace('è','e'))) if w not in('musee','cathedrale','basilique','gare','nice','jardin','colline','monastere')] or [norm(ov['n'])]
  best=None;bd=1e9
  for c in sel:
    if 'oid' in c:continue
    d=math.hypot((c['p'][0]-ov['p'][0])*KX,(c['p'][1]-ov['p'][1])*KY)
    named=all(w in norm(c['n']) for w in ws)
    if d>800 or not(named or (c['k']==ov['k'] and d<200)):continue
    sc=d-(400 if c['k']==ov['k'] else 0)-(300 if named else 0)-20*c['links']
    if sc<bd:bd=sc;best=c
  if best and 'oid' not in best:best['oid']=int(oid);best['fact']=ov['fact'];best['short']=ov['n'];REG.setdefault('l:'+best['wd'],int(oid))
for c in sel:
  if REG.get('l:'+c['wd']) in map(int,V0) and 'oid' not in c:c['oid']=REG['l:'+c['wd']];o=V0[str(c['oid'])];c['fact']=o['fact'];c['short']=o['n']
keep=sel[:90]+[c for c in sel[90:] if 'oid' in c]
lmid=2100;L=[]
for i,c in enumerate(keep):
  id_=c.get('oid') or new_id('l:'+c['wd'],2100)
  pt=Point(*c['p']);near=min(R,key=lambda r:r['g'].distance(pt)) if R else None
  if c['k']=='station' and not c['n'].lower().startswith('gare'):c['n']='Gare '+c['n']
  fact=c.get('fact') or (c['desc'][:1].upper()+c['desc'][1:]+'.' if c['desc'] else '')
  tier=1 if (i<25 or 'oid' in c) else 2 if i<60 else 3
  L.append(dict(id=id_,n=c.get('short') or c['n'],full=c['n'],k=c['k'],p=c['p'],q=quartier_of(pt),near=near['id'] if near else None,fact=fact,wd=c['wd'],tier=tier))
# extra landmarks from geotagged Wikipedia articles (pipeline/extra_landmarks.tsv), each with its own story
if os.path.exists('pipeline/extra_landmarks.tsv'):
  for line in open('pipeline/extra_landmarks.tsv'):
    if line.startswith('#') or not line.strip():continue
    n,x,y,k,tier,story,src=line.rstrip('\n').split('\t')
    pt=Point(float(x),float(y))
    if any(l['n']==n or math.hypot((l['p'][0]-pt.x)*KX,(l['p'][1]-pt.y)*KY)<15 for l in L):continue
    near=min(R,key=lambda r:r['g'].distance(pt))
    L.append(dict(id=new_id('l:wp:'+n,2100),n=n,full=n,k=k,p=[R5(pt.x),R5(pt.y)],q=quartier_of(pt),near=near['id'],fact='',wd='',tier=int(tier),st={'t':story,'src':src}))
# tram stops (app/data/trams.json from pipeline/fetch_trams.py, OpenStreetMap): places of kind 'tram', named
# 'Arrêt X' as on the stop signs (and so a stop never shares a name with a quartier or street); their own chapters
TRAMS=[]
if os.path.exists(OUT+'/trams.json'):
  for s in json.load(open(OUT+'/trams.json'))['stops']:
    n='Arrêt '+re.sub(r'\s*\(dir [^)]*\)','',s['n']);ln=[x for x in s['lines'] if x.startswith('L')]
    if not ln:continue
    old=next((t for t in TRAMS if t['n']==n),None)
    if old:old['lines']=sorted(set(old['lines'])|set(ln));continue
    pt=Point(*s['p']);near=min(R,key=lambda r:r['g'].distance(pt))
    TRAMS.append(dict(id=new_id('l:tram:'+n,2400),n=n,full=n,k='tram',p=[R5(pt.x),R5(pt.y)],q=quartier_of(pt),near=near['id'],wd='',tier=9,lines=ln))
  for t in TRAMS:t['fact']='Tram stop, line'+('s ' if len(t['lines'])>1 else ' ')+' and '.join(t['lines'])+'.'
  L.extend(TRAMS)
print('landmarks',len(L),'tiers',collections.Counter(l['tier'] for l in L),'v0 matched',sorted(c['short'] for c in sel if 'oid' in c),'v0 unmatched',[o['n'] for k,o in V0.items() if not any(c.get('oid')==int(k) for c in sel)])
for l in L[:30]:print('  ',l['tier'],l['k'],l['n'],'|',l['full'])

# stories: pipeline/stories.tsv, 'kind:name<TAB>story<TAB>source' (s street, q quartier, l landmark), written by hand
STORIES={}
if os.path.exists('pipeline/stories.tsv'):
  for line in open('pipeline/stories.tsv'):
    if '\t' in line and not line.startswith('#'):
      k,v,*src=line.rstrip('\n').split('\t');STORIES[k]={'t':v,'src':src[0] if src else ''}
# ---------- 7. Lessons
def ids(names):
  # a lesson made only of quartier names resolves to quartiers, never to a street of the same name
  qn={q['n'] for q in Q};allq=all(n in qn for n in names)
  out=[]
  for n in names:
    if allq:out.append(next(q['id'] for q in Q if q['n']==n))
    elif n in byname:out.append(byname[n]['id'])
    elif any(l['n']==n or l['full']==n for l in L):out.append(next(l['id'] for l in L if l['n']==n or l['full']==n))
    elif any(q['n']==n for q in Q):out.append(next(q['id'] for q in Q if q['n']==n))
    else:print('LESSON MISSING',n)
  return out
# Learning covers central Nice only (Kyle's choice): from Baumettes to the port and Mont Boron's west slope,
# up to Cimiez. The map still shows the whole city.
from shapely.geometry import Polygon
CORE=Polygon([(7.2440,43.6900),(7.2450,43.6960),(7.2470,43.7040),(7.2550,43.7125),(7.2650,43.7200),(7.2740,43.7240),
  (7.2850,43.7250),(7.2960,43.7180),(7.3050,43.7060),(7.3000,43.6930),(7.2960,43.6850),(7.2440,43.6850)])
byid={r['id']:r for r in R};lbyid={l['id']:l for l in L};qbyid={q['id']:q for q in Q}
def in_core(i):
  if i in byid:
    g=byid[i]['g'];inside=g.intersection(CORE).length
    return inside>=0.5*g.length or inside*111000>=300 if g.length else CORE.contains(g)
  if i in lbyid:return CORE.contains(Point(lbyid[i]['p']))
  if i in qbyid:return qbyid[i]['g'].intersection(CORE).area>=0.35*qbyid[i]['g'].area
  return True
LS=json.load(open('pipeline/lessons.json'))
lessons=[dict(t=a['t'],d=a['d'],items=[i for i in ids(a['items']) if in_core(i)]) for a in LS]
lessons=[l for l in lessons if l['items']]
core=set(i for l in lessons for i in l['items'])
outerQ=[q['id'] for q in Q if q['id'] not in core and in_core(q['id'])]
if outerQ:  # right after the last quartier lesson
  at=max((k for k,l in enumerate(lessons) if all(i in qbyid for i in l['items'])),default=len(lessons)-1)+1
  lessons.insert(at,dict(t="More quartiers of the centre",d="The rest of the quartiers in central Nice.",items=outerQ))
for l in lessons:l['pt']=1
# Parts, main things first: 1 essentials (hand-made lessons), 2 main roads and famous landmarks,
# 3 everyday streets and more landmarks, 4 lanes, stairs and corners. Within a part: by quartier, centre outwards.
extraL=[l for l in L if l['id'] not in core and in_core(l['id'])]
def lm_lessons(tier,title,part):
  ls=sorted([l for l in extraL if l['tier']==tier],key=lambda l:l['p'][0])
  for k in range(0,len(ls),10):
    ch=ls[k:k+10];pn=f' ({k//10+1})' if len(ls)>10 else ''
    lessons.append(dict(t=title+pn,d='Landmarks from '+(['','the postcards','the guidebooks','the locals'][tier])+', west to east.',items=[l['id'] for l in ch],lm=1,pt=part))
qname={q['id']:('the '+q['n'] if q['n'] in('Musiciens',"Carré d'Or") else q['n']) for q in Q}  # nicknames read with 'the'
mass=Point(7.2703,43.6975)
qdist={q['id']:q['g'].centroid.distance(mass) for q in Q}
LANE=re.compile(r"(?i)^(Impasse|Passage|Escaliers?|Sentier|Traverse|Ruelle|Raccourci|Venelle|Résidence|Domaine|Lotissement|Clos|Villa|Parc|Les |La |Le |Allée|Placette|Camin|Ancien|Vieux|Petite?|Cal |Jardin|Espace|Plateau|Contre-Allée|Liaison|Passerelle|Tunnel)\b")
def score(r):
  return RANK[r['cl']]*3000+min(r['len'],3000)+len(adj[r['id']])*120+(800 if STORIES.get('s:'+r['n']) else 0)+(400 if r['wd'] or r['ety'] else 0)
def tier_of(r):
  if r['cl'] in('highway','major') or (r['len']>=900 and not LANE.match(r['n'])):return 2
  if LANE.match(r['n']) or r['len']<90 or (r['len']<250 and len(adj[r['id']])<=1):return 4
  return 3
used=set(i for l in lessons for i in l['items'])
pool=[r for r in R if r['id'] not in used and r['inc']>=0.6 and (r['len']>=50 or r['sq']) and in_core(r['id'])]
def street_lessons(part,label,desc,size):
  byq=collections.defaultdict(list)
  for r in pool:
    if tier_of(r)==part:byq[r['q'][0]].append(r)
  for qi in sorted(byq,key=lambda i:qdist[i]):
    rs=sorted(byq[qi],key=lambda r:-score(r))
    for k in range(0,len(rs),size):
      ch=rs[k:k+size];pn=f" ({k//size+1})" if len(rs)>size else ""
      lessons.append(dict(t=f"{label}{qname[qi]}{pn}",d=desc.format(q=qname[qi]),items=[r['id'] for r in ch],auto=1,qz=qi,pt=part))
# tram stops in the centre open Part II: line L1 north to south, then L2 and L3 west to east
tc=[t for t in TRAMS if in_core(t['id'])]
t1=sorted([t for t in tc if 'L1' in t['lines']],key=lambda t:-t['p'][1]);t23=sorted([t for t in tc if 'L1' not in t['lines']],key=lambda t:t['p'][0])
if t1:lessons.append(dict(t='Tram stops: line L1',d='The red line, from the north down Avenue Jean Médecin and round the old town.',items=[t['id'] for t in t1],pt=2))
if t23:lessons.append(dict(t='Tram stops: lines L2 and L3',d='The blue and green lines, from the west to the port.',items=[t['id'] for t in t23],pt=2))
lm_lessons(1,'Famous landmarks',2)
street_lessons(2,'Main roads of ','The big roads through {q}.',10)
lm_lessons(2,'More landmarks',3)
street_lessons(3,'Streets of ','Everyday streets of {q}.',12)
lm_lessons(3,'Hidden corners',4)
street_lessons(4,'Lanes of ','Lanes, stairs and corners of {q}.',12)
# each place is taught once: first chapter wins; a landmark that is the same thing as a quartier (the port) goes
SAME_AS_QUARTIER={'Port Lympia'}
SAME_AS_LANDMARK={'Colline du château de Nice'}  # Wikidata's second item for the Colline du Château
drop={l['id'] for l in L if l['n'] in SAME_AS_QUARTIER|SAME_AS_LANDMARK}
seen_i=set()
for l in lessons:
  l['items']=[i for i in l['items'] if not(i in seen_i or i in drop or seen_i.add(i))]
lessons=[l for l in lessons if l['items']]
quiz=set(i for l in lessons for i in l['items'])
print('lessons',len(lessons),'quiz items',len(quiz))

# ---------- 8. Write app data
roads={'type':'FeatureCollection','features':[]}
for r in R:
  g=r['g'].simplify(0.000015)
  roads['features'].append({'type':'Feature','id':r['id'],'properties':{'id':r['id'],'n':r['n'],'c':r['cl']},'geometry':{'type':'MultiLineString','coordinates':rr(_lines(g))}})
meta={'items':{},'lessons':lessons}
nh=0
for r in R:
  it={'t':'s','n':r['n'],'c':r['cl'],'q':r['q'],'len':r['len'],'b':[R5(x) for x in r['g'].bounds],'a':sorted(adj[r['id']])}
  if r['sq']:it['sq']=1
  h=HOOKS.get(r['n']) or hook_for(r)
  if h:it['h']=h;nh+=1
  if r['id'] in ENDS:it['e']=ENDS[r['id']]
  st=STORIES.get('s:'+r['n'])
  if st:it['st']=st
  meta['items'][r['id']]=it
print('street hooks',nh)
qlab={f['properties']['id']:f['geometry']['coordinates'] for f in json.load(open(OUT+'/qlabels.json'))['features']}
for q in Q:
  b=q['g'].bounds;meta['items'][q['id']]={'t':'q','n':q['n'],'nb':[o['id'] for o in Q if o is not q and q['g'].buffer(0.0002).intersects(o['g'])],'b':[R5(x) for x in b],'p':qlab[q['id']]}
  if q['n'] in HOOKS and q['n'] not in byname:meta['items'][q['id']]['h']=HOOKS[q['n']]  # a quartier doesn't take a street's hook
  if STORIES.get('q:'+q['n']):meta['items'][q['id']]['st']=STORIES['q:'+q['n']]
for l in L:
  it={'t':'l','n':l['n'],'k':l['k'],'p':l['p'],'q':l['q'],'near':l['near'],'fact':l['fact'],'wd':l['wd'],'tier':l['tier']}
  if l['full']!=l['n']:it['full']=l['full']
  if l['n'] in HOOKS:it['h']=HOOKS[l['n']]
  if STORIES.get('l:'+l['n']):it['st']=STORIES['l:'+l['n']]
  elif l.get('st'):it['st']=l['st']
  meta['items'][l['id']]=it
lfc={'type':'FeatureCollection','features':[{'type':'Feature','id':l['id'],'properties':{'id':l['id'],'n':l['n'],'k':l['k'],'tier':l['tier']},'geometry':{'type':'Point','coordinates':l['p']}} for l in L]}
J=lambda o,p:json.dump(o,open(p,'w'),ensure_ascii=False,separators=(',',':'))
json.dump(REG,open('pipeline/ids.json','w'),ensure_ascii=False,indent=0,sort_keys=True)
J(roads,OUT+'/roads.json');J(meta,OUT+'/meta.json');J(lfc,OUT+'/landmarks.json')
for k,f in out.items():f.close()
for p in('roads','meta','landmarks'):print(p,os.path.getsize(f'{OUT}/{p}.json')//1024,'KB')

# buildings: inferred heights, quartier washes, landmark buildings (rewrites sources/layers/buildings.geojsonseq)
subprocess.run([sys.executable,'pipeline/buildings.py'],check=True)
