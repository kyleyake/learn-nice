# Learn Nice

A phone-first web app for memorising every street, quartier and landmark of Nice, France, on a 3D map. Owner: Kyle, who lives in Nice and is learning French. Mostly used on an iPhone.

## Current state (v1)

- `app/` is a static site: `index.html` (all UI and logic), MapLibre GL JS 5.24 and pmtiles.js bundled locally, `data/*.json`, basemap `nice.pmtiles` (vector, z10-15), terrain `terrain.pmtiles` (terrarium WebP, z8-13), glyphs `fonts/*/*.pbf`, Outfit font self-hosted. Needs an HTTP server with Range requests (GitHub Pages has them; `python -m http.server` does not, use `npx http-server`).
- Data build (all in `pipeline/`, inputs in `sources/`, git-ignored):
  1. `fetch_overture.py`: OpenStreetMap-derived roads, rail, buildings (height, levels, colours), water, land use from Overture Maps on S3 (ODbL). Used because Geofabrik and Overpass were unreachable from the build machine; `fetch_osm.sh` + osmium is the OSM-direct path and `build_osm.py` reads either.
  2. `wikidata_sparql.py`: landmarks (items located in Nice with coordinates, sitelinks) and streets with "named after" (P138). `wikidata_people.py`: matches the person part of a street name to a Wikidata human. Wikidata Query Service is rate-limited to about 1 request a minute.
  3. `build_terrain.py fetch` then `build_terrain.py`: AWS Terrain Tiles -> `app/terrain.pmtiles`, sea-depth bands.
  4. `build_osm.py`: streets merged by name (incl. pedestrian, steps, squares), adjacency, quartier assignment, landmarks (tiers), lessons (`lessons.json` + auto), hooks (`hooks.tsv` hand-written, then Wikidata), basemap layers. Item ids are stable through `ids.json`.
  4a. Name checks in `build_osm.py`: `PARK_SPINE` walks a park that is also a named walk along the river under it (the Promenade du Paillon is park polygons from Place Masséna plus, since its 2025 extension, a path up to the Palais des Expositions; without this the app only had that northern path). `far_pieces` keeps one place per name (pieces 250 m+ apart are different streets or strays: most length in the centre wins; expressways keep all). Generic names (`Passerelle`, `Escaliers`) and house-number names (`… 56`) are in `JUNK`; `ALIAS` folds Niçard names into the French street (`Camin dau Pòrt`). Each place is taught once (first chapter wins), and `SAME_AS_QUARTIER` drops a landmark that is the same thing as a quartier (Port Lympia = Le Port). Quartiers don't take a street's hook when they share its name (Rue de France). If a build changes `pipeline/ids.json` unexpectedly, restore it from git before rebuilding: it pins landmark ids.
  4b. `ends.py` (called by `build_osm.py`): each street's two ends, what it becomes at each end ("continues as", through short passages, bridges or small squares) and what it meets; the start is the end nearer Place Masséna. Shown as Starts/Ends rows, Start/End marks on the map, and the "Where does it lead?" quiz.
  4c. Stories: `stories.tsv` (hand-written English, one or two sentences, source column) from Léon Sarty, *Nice d'antan : notes et souvenirs* (1920s, Internet Archive scan with its own OCR text layer; not in the repo) and French Wikipedia (`fetch_wiki.py` caches intro extracts in `sources/wiki.json`). Add a line per place; key is `s:`/`q:`/`l:` plus the exact name.
  4c2. `fetch_ign.py` (needs data.geopf.fr): IGN BD TOPO buildings (measured heights for 99%) and BD ORTHO aerial tiles at z17 into `sources/ign/`. `buildings.py` uses them when present: IGN height per building (building parts with `mh` keep theirs), churches from `nature`, and `rc` roof colour = median of the sunlit half of the roof pixels, lifted toward the paper; `ro:1` marks a sampled roof (the sketch look draws roofs only there). Credit IGN (Licence Ouverte).
  4c3. `pois.py`: businesses as wayfinding markers. Overture places (`fetch_overture.py` places step, learning area only; CDLA Permissive 2.0): open storefronts only (food, cafés, bars, shops, groceries, pharmacies, hotels, banks, venues), one per name within 40 m. Chains matched with the Name Suggestion Index (npm `name-suggestion-index`, unpacked to `sources/nsi/dist`; same kind of business required; loose matchNames only match whole names). Logos: cached Commons files in `sources/logos/`, else Simple Icons (npm `simple-icons`, unpacked to `sources/simple-icons`). `LOGO_FETCH=1` downloads more from Commons (originals, User-Agent with the repo URL; Kyle agreed). From the cloud environment Wikimedia refuses thumbnails (robot policy) and allows only a few originals before a 10-minute 429, so run it from a home connection. Writes `app/data/pois.json`, `logos.png` atlas + `logos.json`. App: `bizlogo` (logos, z15.8+) and `bizname` (coloured dot + name, z17+, hidden in quizzes), both under street labels so street names win; walk guide shows "Passing" for the next chain or well-known place.
  4d. `buildings.py` (called at the end of `build_osm.py`): buildings without a measured height take the median of measured ones within 70 m; each gets `qc`, its quartier's watercolour wash (neighbours differ), with own tones for churches, public buildings and industry and a dark tone for landmark buildings. Writes quartier wash `w` and median ground height `el` into `quartiers.json` (for the diorama).
  4e0. Learning covers central Nice only (Kyle's choice, 2026-12-13): `CORE` polygon in `build_osm.py`, Baumettes to the port and Mont Boron's west slope, up to Cimiez. Streets count when half their length (or 300 m) is inside, quartiers when 35% of their area is. The map still shows the whole city; quiz wrong answers come only from places in the book.
  4e. Lessons are a book: Part I essentials (`lessons.json`), II main roads and famous landmarks, III everyday streets, IV lanes and hidden corners; within a part, quartiers from the centre out, streets by importance (class, length, connections, story). Private drives and interchanges are dropped (`JUNK`).
  5. `build_tiles.sh`: tippecanoe -> `app/nice.pmtiles`. Do not put per-feature `tippecanoe.minzoom` in the input: tippecanoe 2.49 then drops most features.
- Look: `app/looks.js` restyles the map and panels as a travel sketchbook (the default: warm paper, ink, quartier-tinted buildings, cut-paper quartier diorama when zoomed out, ink that runs along streets and inks in the ones you know, chapters with a bookmark ribbon, wax-seal badges). `?look=popup|atlas|print` are the other mockups, `?look=classic` the original style.
- Place card (`facts()`): streets get one sentence of where they run (`runsText`: "Runs north-west from Place Masséna and becomes Avenue Malausséna."), then the name and story; type, quartier, cross streets and the story source fold under More (Kyle's choice C, 2026-12-13). Stories leave out former names (Kyle found them confusing).
- Google Maps: every place card has "Open in Google Maps" (`gmaps()`: search by name + Nice; quartiers as "Quartier X"); tapping a business on the map (outside quizzes) shows `#bizpop` with its name and a link searched at its own spot (`/maps/search/<name>/@lat,lng,19z`).
- Quartier names are the city's 41 official quartiers (INSEE IRIS groups), with two common names in place of official ones: Thiers is shown as "Musiciens" and Rue de France as "Carré d'Or" (hooks say the official name). Part I teaches all 18 central quartiers in two quartier-only chapters; a lesson in `lessons.json` made only of quartier names resolves to quartiers, never to a street with the same name.
- Quartier chip (`qchip`): the quartier under the map centre, under the title, at zoom 13.2+, hidden in quizzes and walks. "Thiers" (the IRIS name) is shown as "Musiciens", what everyone calls it.
- Walk: touching the map pauses the walk (the per-frame `jumpTo` would otherwise cancel the gesture); "Continue walk" flies back and carries on.
- Walk mode guide: while walking, a panel shows the quartier you're in, the next cross street and its distance, landmarks coming up (left/right), and where the sea (nearest point of `COAST`) and the Château are; a north-up mini-map shows your position in the city. At zoom 16+ buildings switch from the quartier wash to their own Niçois colour (`c`); use a zoom `interpolate`, not `step`, there: `step` stops MapLibre drawing the layer. `tests/shots_walk.js` screenshots a walk.
- Sync (optional): `app/sync.js` signs in by emailed code or link through Supabase Auth and keeps one JSON row per user in `learn_nice_state` (`supabase/schema.sql`, row-level security), plain fetch, no library. Off until `app/sync-config.js` has the project URL and publishable key (public by design; never the secret key). Merge: the later answer wins per place (`t`), day counts take the larger, the later bookmark and goal win, a reset (`nicebyheart.reset`) drops older answers on every device. The backup code stays as a fallback. `tests/sync.js` checks two devices against a fake Supabase; `tests/shots_sync.js` screenshots the Progress sign-in.
- Panel on phones (default): native scrolling. `#sheetwrap` is a full-screen scroll area (pointer-events:none, so the map gets touches above the panel) holding a spacer, three 1px snap markers (tucked/half/tall, `scroll-snap-type:y mandatory`) and the panel (pointer-events:auto, height 88%). Moving the panel is iOS scrolling, as smooth as scrolling a list. Classes `min`/`tall` stay the app's source of truth: setting them glides the panel there (MutationObserver), and a settled scroll sets them. The content scrolls only when tall; pulling it down at its top carries on into the panel. If a drag of the handle doesn't scroll natively on a device, it falls back for good to the JS drag below (`nicebyheart.sheet`='js'; `?sheet=js` forces it). Keep `touch-action` off the handle in native mode.
- JS panel (fallback): drag from the handle, heading or ribbon, or pull the content down when scrolled to the top; it follows the finger with a transform only (at drag start the panel gets its tall height and is pushed down by the difference; the real height is set when it lands; touch events claimed early so iOS doesn't start scrolling) and snaps to tucked/half/tall with flick velocity. The transform is drawn every animation frame, easing toward the finger (touch arrives at ~60 Hz, ProMotion draws 120), and the panel has `contain: layout paint style`. `tests/shots_home.js` checks it with real touch events. No tree dots (Kyle's choice); palms stay. Open sea past the depth data is a geojson `ocean` layer under the city `mask`; the coastline and wave lines use `k:'coast'` lines (the sea's edge minus the data box), so no straight line shows where the data stops.
- `tests/sim.js` runs a simulated learner through every screen in jsdom with a fake map, and validates every layer and filter with the MapLibre style spec. `tests/shots.js` takes phone screenshots with real WebGL (SwiftShader). `tests/shots6.js` covers the book screens. Run both after every change: `cd tests && npm i jsdom@24 @maplibre/maplibre-gl-style-spec@20 && node sim.js`, then serve `app/` and `node shots.js`.

## Where the v0 data came from (replaced in v1, kept for history)

The old workspace couldn't reach OpenStreetMap, so v0 uses other people's GitHub files:
- Roads: `data/NCE/roads.geojson.gz` and basemap `NCE.pmtiles` from github.com/pierreggt/subway-builder-nice (OSM-derived; car roads only).
- Extra pieces of Avenue Jean Médecin, Promenade du Paillon and others: github.com/fubicy/parlons-velo-analyzer (`topstreets/06 - Alpes-Maritimes/06088 - Nice_top44_*`) and github.com/naveen-malla/CityGraph-Modeler (`Street_Network_Data_Raw/France_FR/Nice_street_network.csv`).
- Quartiers: 41 polygons from INSEE/IGN Contours IRIS, via github.com/WizyxGH/Maioun (`frontend/src/district-boundaries.generated.ts`). Licence Ouverte, credit required.
- Landmarks: 19 positions typed by hand and checked against nearby streets. Approximate.

## Known gaps

1. Tram lines are drawn in one colour: Overture keeps no route numbers (L1, L2, L3). The OSM-direct path (`fetch_osm.sh`) would give them.
2. Street hooks exist for core-lesson streets (hand-written) and Wikidata matches; `wikidata_people.py` adds "Probably named after" from name matches, but the Wikidata API rate-limits the cloud IP (429), so run it where that isn't a problem and rebuild.
3. Street "length" is still not shown (dual carriageways double it).
4. Frame rate can't be measured here (SwiftShader runs on the CPU); check on the iPhone.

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

Hosting: GitHub Pages from `app/` via `.github/workflows/pages.yml` (runs on push to main, or by hand). Kyle chose to make the repo public; he flips visibility and sets Pages > Source: GitHub Actions himself (the cloud proxy blocks repo settings writes).

## House rules

- Ask Kyle every question as multiple choice (the question tool with options), never as an open question in text.
- Phone first: test at 390x844. 44px tap targets, bottom sheet, no hover-only features.
- Don't show the answer's label during a quiz.
- No pronunciation buttons (Kyle doesn't want them).
- History is secondary to learning where things are: keep stories short and tied to the place.
- Credit OpenStreetMap (ODbL), INSEE/IGN (Licence Ouverte), and font licences in the app.
- Commit in small steps with clear messages. Run `tests/sim.js` and a screenshot check before each push.
