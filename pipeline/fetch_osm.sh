#!/bin/bash
# Download OpenStreetMap data for Nice from Overpass into $1 (default sources/osm), as .osm XML files.
# Then merge: osmium merge sources/osm/*.osm -o sources/nice.osm.pbf
set -e
OUT=${1:-sources/osm}; mkdir -p "$OUT"
API=https://overpass-api.de/api/interpreter
BB="43.62,7.16,43.80,7.36"
AREA='area["ref:INSEE"="06088"]["admin_level"="8"]->.n;'
q(){ # name query
  [ -s "$OUT/$1.osm" ] && { echo "have $1"; return; }
  echo "fetch $1"; curl -sS --fail --retry 8 --retry-delay 30 --retry-all-errors -o "$OUT/$1.osm.part" --data-urlencode "data=[out:xml][timeout:600][maxsize:1073741824];$2" "$API"
  mv "$OUT/$1.osm.part" "$OUT/$1.osm"; sleep 5
}
q boundary "rel[boundary=administrative][admin_level=8][\"ref:INSEE\"=\"06088\"];(._;>;);out meta;"
q streets "$AREA(way[highway][name](area.n);way[highway=pedestrian](area.n);way[place=square](area.n);rel[place=square](area.n);rel[highway=pedestrian](area.n);way[\"area:highway\"][name](area.n););(._;>;);out meta;"
q transit "(way[railway~\"^(tram|rail|light_rail|funicular)$\"]($BB);node[railway~\"^(station|halt|tram_stop)$\"]($BB);node[public_transport=station]($BB);rel[route~\"^(tram|train)$\"]($BB););(._;>;);out meta;"
q water "(way[waterway~\"^(river|canal|stream)$\"]($BB);rel[waterway=river]($BB);way[natural~\"^(water|coastline|beach|bay)$\"]($BB);rel[natural~\"^(water|beach)$\"]($BB);way[harbour]($BB);way[landuse=harbour]($BB););(._;>;);out meta;"
q green "(way[leisure~\"^(park|garden|pitch|stadium|golf_course|nature_reserve|playground)$\"]($BB);rel[leisure~\"^(park|garden|nature_reserve)$\"]($BB);way[landuse~\"^(grass|forest|cemetery|meadow|recreation_ground|vineyard|orchard|allotments|railway|industrial|retail|commercial)$\"]($BB);rel[landuse~\"^(forest|cemetery|grass|industrial)$\"]($BB);way[natural~\"^(wood|scrub|grassland|heath|bare_rock|cliff)$\"]($BB);rel[natural~\"^(wood|scrub)$\"]($BB);way[aeroway~\"^(aerodrome|runway|taxiway|apron)$\"]($BB);rel[aeroway=aerodrome]($BB););(._;>;);out meta;"
q buildings "(way[building]($BB);rel[building]($BB);way[\"building:part\"]($BB););(._;>;);out meta;"
q places "(nwr[tourism~\"^(museum|attraction|viewpoint|gallery|artwork|zoo|theme_park)$\"][name]($BB);nwr[historic][name]($BB);nwr[amenity~\"^(place_of_worship|theatre|arts_centre|marketplace|townhall|university|casino|library|courthouse|hospital|fountain)$\"][name]($BB);nwr[leisure~\"^(park|garden|stadium|marina|beach_resort)$\"][name]($BB);nwr[building~\"^(cathedral|church|palace|castle)$\"][name]($BB);nwr[man_made~\"^(lighthouse|tower)$\"][name]($BB);nwr[aeroway=aerodrome]($BB);nwr[railway=station]($BB);nwr[place~\"^(square|neighbourhood|suburb|quarter|locality)$\"][name]($BB);nwr[natural~\"^(peak|hill|cape|beach)$\"][name]($BB);nwr[shop=mall][name]($BB);nwr[harbour][name]($BB););(._;>;);out meta;"
