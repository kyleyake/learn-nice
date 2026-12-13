"""Download OpenStreetMap-derived data for Nice from Overture Maps (S3, GeoParquet, ODbL for OSM-derived themes).
Used instead of Geofabrik/Overpass, which this build machine could not reach. Writes sources/ov/<type>.geojsonseq
with OSM-style tags (name, highway=..., railway=..., building heights and colours, original source_tags)
so pipeline/build_osm.py can read either source.
  AWS_CA_BUNDLE=... python3 pipeline/fetch_overture.py [release]"""
import sys,os,json
import pyarrow.dataset as ds,pyarrow.fs as pfs
from shapely import wkb
from shapely.geometry import mapping
REL=sys.argv[1] if len(sys.argv)>1 else '2026-11-18.0'
W,S,E,N=7.16,43.62,7.36,43.80
fs=pfs.S3FileSystem(anonymous=True,region='us-west-2')
os.makedirs('sources/ov',exist_ok=True)
def osm_id(src):
  for s in src or []:
    r=(s or {}).get('record_id') or ''
    if s.get('dataset')=='OpenStreetMap' and r:return r.split('@')[0]
  return ''
def fetch(theme,typ,cols):
  out=f'sources/ov/{typ}.geojsonseq'
  if os.path.exists(out):print('have',typ);return
  d=ds.dataset(f'overturemaps-us-west-2/release/{REL}/theme={theme}/type={typ}/',filesystem=fs,format='parquet')
  b=ds.field('bbox')
  flt=(ds.field('bbox','xmax')>=W)&(ds.field('bbox','xmin')<=E)&(ds.field('bbox','ymax')>=S)&(ds.field('bbox','ymin')<=N)
  n=0
  with open(out+'.part','w') as f:
    for batch in d.to_batches(columns=[c for c in cols if c in d.schema.names]+['geometry','sources'],filter=flt,batch_size=20000):
      for r in batch.to_pylist():
        g=wkb.loads(r.pop('geometry'));src=r.pop('sources')
        p={k:v for k,v in r.items() if v not in(None,[],{})}
        p['@id']=osm_id(src) or r.get('id','')
        f.write(json.dumps({'type':'Feature','properties':p,'geometry':mapping(g)},separators=(',',':'),default=str)+'\n');n+=1
  os.rename(out+'.part',out);print(typ,n)
fetch('transportation','segment',['id','names','subtype','class','subclass','road_flags','rail_flags','routes','level_rules','road_surface'])
fetch('buildings','building',['id','names','height','min_height','num_floors','min_floor','class','subtype','facade_color','facade_material','roof_color','roof_material','roof_shape','roof_height','has_parts','is_underground'])
fetch('buildings','building_part',['id','names','height','min_height','num_floors','min_floor','facade_color','facade_material','roof_color','roof_material','roof_shape','roof_height','building_id'])
fetch('base','water',['id','names','subtype','class','source_tags','wikidata','is_salt','is_intermittent'])
fetch('base','land_use',['id','names','subtype','class','source_tags','wikidata','surface'])
fetch('base','land',['id','names','subtype','class','source_tags','wikidata','surface','elevation'])
fetch('base','infrastructure',['id','names','subtype','class','source_tags','wikidata','height'])
fetch('base','land_cover',['id','subtype'])
# businesses (Overture places: Meta/Microsoft/OSM sources, CDLA Permissive 2.0); only the learning area, see pipeline/pois.py
W,S,E,N=7.235,43.680,7.315,43.730
fetch('places','place',['id','names','categories','basic_category','taxonomy','confidence','brand','operating_status','websites','addresses'])
