# Learn Nice

A phone-first web app for memorising every street, quartier and landmark of Nice, France, on a 3D map. Owner: Kyle, who lives in Nice and is learning French. Mostly used on an iPhone.

## Current state (v0, moved from a claude.ai artifact)

- `app/` is a static site: `index.html` (all UI and logic), MapLibre GL 4.7.1 bundled locally, `data/*.json`, basemap tiles in `app/tiles/{z}/{x}/{y}.txt` (base64 vector tiles, z10-14), glyphs in `app/fonts/*/*.txt` (base64). The base64 trick and the custom `nb://` protocol in `index.html` exist only because the artifact host refused binary files. Replace them with normal `.pbf` or one `.pmtiles` file on GitHub Pages.
- `pipeline/build_data.py` builds `app/data/` (roads merged by name, quartiers, landmarks, lessons, street adjacency). `pipeline/build_tiles.py` cuts the tiles.
- `tests/sim.js` runs a simulated learner through every screen in jsdom with a fake map, and validates every layer and filter with the MapLibre style spec. Run it after every change: `cd tests && npm i jsdom@24 @maplibre/maplibre-gl-style-spec@20 && node sim.js`.

## Where the v0 data came from (all were workarounds)

The old workspace couldn't reach OpenStreetMap, so v0 uses other people's GitHub files:
- Roads: `data/NCE/roads.geojson.gz` and basemap `NCE.pmtiles` from github.com/pierreggt/subway-builder-nice (OSM-derived; car roads only).
- Extra pieces of Avenue Jean Médecin, Promenade du Paillon and others: github.com/fubicy/parlons-velo-analyzer (`topstreets/06 - Alpes-Maritimes/06088 - Nice_top44_*`) and github.com/naveen-malla/CityGraph-Modeler (`Street_Network_Data_Raw/France_FR/Nice_street_network.csv`).
- Quartiers: 41 polygons from INSEE/IGN Contours IRIS, via github.com/WizyxGH/Maioun (`frontend/src/district-boundaries.generated.ts`). Licence Ouverte, credit required.
- Landmarks: 19 positions typed by hand and checked against nearby streets. Approximate.

## Known gaps to fix first

1. Pedestrian streets are missing: Cours Saleya, Rue Masséna, Rue Paradis, Rue Droite, all of Vieux-Nice's lanes. Avenue Malausséna and Rue de la République are only partly there (tram sections). No tram or rail lines.
2. Landmark positions are hand-made. Use OSM or Wikidata coordinates.
3. The 3D map has never been seen running. The old preview had WebGL off. Get a headless browser with WebGL working (Playwright Chromium with `--use-angle=swiftshader` or `--enable-unsafe-swiftshader`) and screenshot phone-sized views before trusting any visual change.
4. Street "length" was dropped because dual carriageways double it. Compute it properly from a centreline if you bring it back.

## Plan

Data (needs Full network access in the cloud environment):
- Download the OSM extract for Nice (Geofabrik `provence-alpes-cote-d-azur-latest.osm.pbf`, clipped to the commune) or query Overpass. Rebuild roads with every `highway=*` that has a name, including pedestrian, footway with names, steps and squares (`place=square`, pedestrian areas).
- Tram lines 1-3 with stops, the SNCF line with its stations, the Paillon, the Var.
- Buildings with `building:colour`, `roof:colour`, `building:levels`, `height`, `building:material`. Use real colours where tagged, a Niçois palette (ochre, terracotta, Genoese red, pale yellow, green shutters) otherwise. Pick colour by building id so it stays put.
- Landmarks from OSM `tourism`, `historic`, `amenity=place_of_worship`, museums, with Wikidata ids. Aim for 60+, in tiers.
- Build vector tiles with tippecanoe (or planetiler) into one `nice.pmtiles`; load it with the pmtiles JS protocol.
- Optional: terrain from an open DEM (Copernicus GLO-30 or IGN RGE ALTI) as a raster-dem source, so Cimiez, Mont Boron and the Château read as hills in 3D.

Realism:
- Hillshade, hill terrain with exaggeration, sky and fog, building colours, sea depth, beaches as pebble colour, palms along the Promenade as small 3D models or symbols. Keep it fast on an iPhone: test frame rate and tile weight.

Learning:
- Keep the lesson path, tour then quiz, spaced repetition, hints, wrong-tap distance and direction, route builder.
- Add: memory hooks per place (who the street is named after, one line of history, in English with the French name kept); "walk it" mode that flies along a street in 3D; street-sign style prompts (blue Nice signs) for French reading practice; neighbourhood mastery badges; daily goal and streak; a "where am I?" mode with a 3D view and no labels.
- Progress lives in localStorage. Add an export/import code so it survives a phone change.

Hosting: GitHub Pages from `app/` (or a `dist/` build). The repo is private for now; Pages on a private repo needs a paid GitHub plan, otherwise make the repo public. Ask Kyle first.

## House rules

- Phone first: test at 390x844. 44px tap targets, bottom sheet, no hover-only features.
- Don't show the answer's label during a quiz.
- Credit OpenStreetMap (ODbL), INSEE/IGN (Licence Ouverte), and font licences in the app.
- Commit in small steps with clear messages. Run `tests/sim.js` and a screenshot check before each push.
