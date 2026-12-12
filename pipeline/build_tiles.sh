#!/bin/bash
# Vector tiles for the basemap: sources/layers/*.geojsonseq -> app/nice.pmtiles (tippecanoe 2.x)
# Buildings z13-15, everything else z10-15, then joined. (Per-feature "tippecanoe":{"minzoom"} hints made
# tippecanoe 2.49 drop most features, so zoom ranges are set per run instead; the style hides small things.)
set -e
L=sources/layers;T=$(mktemp -d)
args=()
for f in water depth landcover waterway roads transit stations; do
  [ -s $L/$f.geojsonseq ] && args+=(-L "{\"file\":\"$L/$f.geojsonseq\",\"layer\":\"$f\"}")
done
common=(-q --force --read-parallel --no-tile-size-limit --no-feature-limit --simplification=4)
tippecanoe "${common[@]}" -o $T/base.pmtiles -Z10 -z15 "${args[@]}" --drop-densest-as-needed
tippecanoe "${common[@]}" -o $T/bld.pmtiles -Z13 -z15 -L "{\"file\":\"$L/buildings.geojsonseq\",\"layer\":\"buildings\"}" -L "{\"file\":\"$L/trees.geojsonseq\",\"layer\":\"trees\"}" --no-tiny-polygon-reduction
tile-join -q --force -o app/nice.pmtiles --no-tile-size-limit \
  --attribution='<a href="https://www.openstreetmap.org/copyright">© OpenStreetMap contributors</a>' --name='Learn Nice basemap' \
  $T/base.pmtiles $T/bld.pmtiles
rm -rf $T
ls -la app/nice.pmtiles
