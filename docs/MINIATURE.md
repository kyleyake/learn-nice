# The miniature town: where it stands and how to carry on (2026-12-22)

Goal: Nice as a handmade model under one lamp in a dark room, used first for a small route game, later for the whole map, fast on phone and tablet.
Branch `claude/railway-minis`. `main` publishes the site: don't merge there until Kyle says so.

## How to work with Kyle on this
- Small samples first, judged by a reviewer agent, then shown to Kyle; Kyle picks. **Never rebuild the whole district without that.**
- Always send close-ups. Compare with photos of real miniature models before showing. Questions as multiple choice.

## The look (decided)
- A normal, careful, imperfect model that is only *slightly* off. Not horror, not a perfect kit. It must read as a toy, never so real that "I might as well be using Google Maps".
- People: still, neutral poses, colourful timeless clothes, blank faces, **no eyes**.
- Houses: plaster and card, painted. Raw wood rarely, never on signs or trim. No visible repurposed household objects.
- One strong day lamp in the dark; small wall lamps are fine in alleys. No dusk, no many-lights version. A little under-exposed (`EXP` -.55).
- Trees: leaf flakes. Awnings: striped, lively. Signs: properly painted. Cars: crisp plastic or metal, few of them, mixed with bikes, scooters and motorbikes.
- Ghost-town feel, but with some people and things about. Lens blur light.
- Roofs matter (the town is seen from above): tiles and hanging washing are good.

## Latest pictures: `pipeline/blender/streets/pictures/v4`
Three real streets: Boulevard Victor Hugo, Rue de Rivoli, Rue du Congrès. Building gaps come from real footprints. Kerbs were set by eye; Victor Hugo was too wide and is now 8.8 m kerb to kerb (IGN lists 4-5 m of carriageway, 4 for Rivoli, 3-4 for Congrès).

## The game idea (Kyle's; nothing coded yet)
A threat tries to catch you, so you need the right route to somewhere safe. It must fit the miniature and must not become a 3D runner.
Proposed loop: **study table** (whole map and note cards, no clock) -> a destination -> **go out**, no map -> at each corner choose the next street -> right keeps your lead, wrong lets them come closer -> a lit doorway is safe; caught = back at the table with the missed streets as cards.

| Threat | Pictures | View |
|---|---|---|
| The figures: only move between your turns, never seen moving | v4 3, 4, 5 | recommended |
| The lamp closes in, streets go dark | v4 6 | good as the pressure signal next to the figures |
| The maker's hand: its shadow over the roofs | v4 7 | rare event at most |

**Kyle has not picked yet: ask first.** Then build one short rough escape for a phone (3-4 corners, still pictures). Lost tourist already has the route logic: `routeStart`, `routeStep`, `routeCheck` in `app/index.html`.

## Open
- Streets and neighbourhoods look too alike. Idea: keep the real layout, exaggerate the look: one main colour or material per quartier, one oversized landmark per street.
- Only seven figures. No sound. How a safe place looks. Speed on a phone is untested.
- Flaws: in v4 picture 5 the woman in red stands partly inside the car; the model board's corner shows at the lower right of picture 6.
- Tests (2026-12-22): `sim`, `sync` and `shots_home2` pass. `shots`, `shots6` and `shots_rewards` stop on hidden or missing home-screen buttons, and did so before this work too (same on commit cbe7533): the scripts need updating to the folded home screen. `shots_games` does all its checks without errors but never exits. The screenshot tests need `playwright`, which `tests/run.sh` doesn't install.
- `app/mock/railway*` and `pipeline/railway_kit.mjs` are the first, rejected plastic look. Kept for reference; not linked from the app.
- Plan for scale: far away = simple painted blocks; neighbourhood = façades photographed from the Blender models (`app/paperlayer.js` + `pipeline/paper_bake.py` already do this with paper ones); street = light real 3D near you.

## Making pictures
Pictures need Blender 5.3 on a computer with a graphics card. The pictures, the game and the app need none of this.
```
sh pipeline/blender/get-models.sh              # once: 427 MB from the branch miniature-models
cd pipeline/blender/workshop/verdi && mkdir -p mini
sh go1.sh "rivoli_close hugo_eye" .25          # one at a time; go2p.sh = 2, go3.sh = 3; last number = quality (.1 rough, .4+ good)
MODE=cat3 sh go1.sh rivoli_chase .4            # cat1-3 = the figures' turns, hand = the maker's hand; EXP = exposure, PCT = size
```
- Set `BLENDER=/path/to/blender` when it isn't in the Mac's Applications folder. Running a script directly also needs `export MINI=<.../pipeline/blender/workshop>`.
- `scene3.py` is the scene. Placed by hand per street: vehicles `KEEP` / `ROW`, people `PEO`, things `THG`. Views: `VW` and `shots.json`. Results go to `mini/`.
- Victor Hugo is heavy (trees): two at a time at most on 16 GB.
- `st/<street>/build.py` makes the houses (all: `mk2.sh`), `cars.py`, `twos.py` (two-wheelers), `things.py`, `trees.py`. Rebuilding houses needs the Mac's Futura and Didot fonts; rendering doesn't. After a rebuild the new `.blend` files are ignored here: commit them to `miniature-models`.
- Not in git, only on Kyle's Mac in `sources/blender-work/`: raw scans, textures for early samples, reference photos, older versions.
- `pipeline/blender/{lib,street,berlioz}` and the scripts beside them are earlier stages, kept for reading; they still hold old temporary paths.
- Figure sources and licences: `pipeline/blender/CREDITS.md`.
