"""Paper buildings for one quartier (Kyle, 2026-12-14: "test making Musiciens with these", baked façades).

Every real footprint touching the quartier (the map hides the same ones by key: colour, roof colour and height) becomes walls and a roof. Each wall is cut into window bays of the building's catalog type and
storeys from its real height; the map's shader picks the tiles from the façade atlas (pipeline/paper_facades.mjs):
ground floor, first floor, middle floors, top floor, one of three takes per bay so long walls don't repeat. Walls
shared with a neighbour stay blank. Walls take the building's own colour ('c'), roofs the colour sampled from the
aerial photo ('rc'). Ground height per building from the DEM (lowest corner), walls sunk 2 m so slopes leave no gap.

Inputs: sources/layers/buildings.geojsonseq (build_osm.py + buildings.py), sources/dem, app/data/quartiers.json,
app/paper/facades.json. Writes app/paper/<quartier>.bin and .json.
Run: python3 pipeline/paper_bake.py [Musiciens]
"""
import json, math, sys, hashlib, struct
import numpy as np
from PIL import Image
from shapely.geometry import shape, Point, Polygon
from shapely.strtree import STRtree

QN = sys.argv[1] if len(sys.argv) > 1 else 'Musiciens'
SLUG = QN.lower().replace(' ', '-')
FAC = json.load(open('app/paper/facades.json'))
VARS = FAC['vars']
BYTYPE = {}
for v in VARS: BYTYPE.setdefault(v['t'], []).append(v)

def hsh(*a): return int(hashlib.md5('/'.join(map(str, a)).encode()).hexdigest()[:8], 16)

_dem = {}
def ground(lon, lat, z=13):
    n = 2 ** z; fx = (lon + 180) / 360 * n; fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n; x, y = int(fx), int(fy)
    if (x, y) not in _dem:
        a = np.asarray(Image.open(f'sources/dem/{z}/{x}/{y}.png').convert('RGB')).astype(np.float64); _dem[x, y] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    return float(_dem[x, y][int((fy - y) * 255.99), int((fx - x) * 255.99)])

q = [f for f in json.load(open('app/data/quartiers.json'))['features'] if f['properties']['n'] == QN][0]
QG = shape(q['geometry'])
lon0, lat0 = QG.centroid.x, QG.centroid.y
KX, KY = 111320 * math.cos(math.radians(lat0)), 110540
def loc(p): return ((p[0] - lon0) * KX, (p[1] - lat0) * KY)

# buildings in the quartier (and their neighbours, for party walls)
ALL = []
box = QG.buffer(.002)
for l in open('sources/layers/buildings.geojsonseq'):
    f = json.loads(l.strip().lstrip('\x1e'))
    if f['geometry']['type'] not in ('Polygon', 'MultiPolygon'): continue
    g = shape(f['geometry'])
    if not box.intersects(g): continue
    ALL.append((f['properties'], g))
GEOM = [Polygon([loc(p) for p in (g.geoms[0] if g.geom_type == 'MultiPolygon' else g).exterior.coords]).buffer(0) for _, g in ALL]
GEOM = [G.simplify(.5, preserve_topology=True) if G.geom_type == 'Polygon' else G for G in GEOM]   # survey outlines are jagged: merge near-straight runs so walls get whole bays
TREE = STRtree(GEOM)

def pick_type(h, area, k):
    if h < 7.5: return 'pavillon'
    if h < 12: return 'villa' if area < 300 else 'popular'
    if h > 28: return ['modern', 'contemporary'][k % 2]
    r = k % 100
    return 'belle' if r < 55 else 'popular' if r < 75 else 'deco' if r < 90 else 'modern'

def rgb(hx): hx = hx.lstrip('#'); return [int(hx[i:i + 2], 16) for i in (0, 2, 4)]

P, EL, N, UV, INFO, COL, IDX = [], [], [], [], [], [], []
def vert(p, el, n, uv, info, col):
    P.extend(p); EL.append(el); N.extend(n); UV.extend(uv); INFO.extend(info); COL.extend(col); return len(EL) - 1

def key(pr):                                                                  # the map hides the plain extrusion of each baked building by this key
    hs = str(pr.get('h')); hs = hs[:-2] if hs.endswith('.0') else hs
    return (pr.get('c') or '') + (pr.get('rc') or '') + hs
KEYS = set()
nb = 0; kinds = {}; wl = [0, 0]
for i, ((pr, g), G) in enumerate(zip(ALL, GEOM)):
    if not QG.intersects(g) or G.is_empty or G.geom_type != 'Polygon' or G.area < 12: continue
    h = float(pr.get('h') or 10); mh = float(pr.get('mh') or 0)
    KEYS.add(key(pr))
    k = hsh(QN, i); t = pick_type(h, G.area, k); vs = BYTYPE[t]; v = vs[(k >> 8) % len(vs)]
    kinds[t] = kinds.get(t, 0) + 1
    ring = list(G.exterior.coords)[:-1]
    if Polygon(ring).exterior.is_ccw is False: ring = ring[::-1]                 # counter-clockwise: outward normal is (dy, -dx)
    el = min(ground(lon0 + x / KX, lat0 + y / KY) for x, y in ring[::max(1, len(ring) // 8)])
    H = h - mh; base = mh if mh > 0 else -2.0
    Gf = min(v['G'], H * .45); n = max(1, round((H - Gf) / v['F'])); Fs = (H - Gf) / n   # storeys stretched to the real height
    wc = rgb(pr.get('c') or v['wall']); rc = rgb(pr.get('rc') or v['roofC'])
    near = [GEOM[j] for j in TREE.query(G.buffer(1.0)) if GEOM[j] is not G]
    for a in range(len(ring)):
        (x0, y0), (x1, y1) = ring[a], ring[(a + 1) % len(ring)]
        L = math.hypot(x1 - x0, y1 - y0)
        if L < .05: continue
        nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        mid = Point((x0 + x1) / 2 + nx * .8, (y0 + y1) / 2 + ny * .8)
        shared = any(o.contains(mid) for o in near)
        kind = 1 if shared or L < 2.2 else 0                                    # 0 façade, 1 blank side wall
        wl[kind] += L
        bays = max(1, round(L / v['per']))
        info = [Gf, Fs, H, v['row'] + 32 * kind]
        q0 = vert([x0, y0, base], el, [nx, ny, 0], [0, base], info, wc); vert([x1, y1, base], el, [nx, ny, 0], [bays, base], info, wc)
        vert([x1, y1, h], el, [nx, ny, 0], [bays, h - mh], info, wc); vert([x0, y0, h], el, [nx, ny, 0], [0, h - mh], info, wc)
        IDX.extend([q0, q0 + 1, q0 + 2, q0, q0 + 2, q0 + 3])
    # roof: pitched types get a hip (the footprint shrunk toward its middle), flat types a terrace
    cx, cy = G.representative_point().x, G.representative_point().y
    minw = min(G.minimum_rotated_rectangle.exterior.length / 4, math.sqrt(G.area))
    roof = v['roof']; convex = G.convex_hull.area / G.area < 1.15
    info = [Gf, Fs, H, 64 + 32 * (roof in ('flat',))]
    if roof in ('hip', 'mansard', 'gable', 'gableZ') and convex:
        rise, kk = (2.6, max(.45, 1 - 2.6 / max(minw, 3))) if roof == 'mansard' else (min(3.5, .32 * minw), .3)
        top = [(cx + (x - cx) * kk, cy + (y - cy) * kk) for x, y in ring]
        for a in range(len(ring)):
            (x0, y0), (x1, y1) = ring[a], ring[(a + 1) % len(ring)]; (u0, w0), (u1, w1) = top[a], top[(a + 1) % len(ring)]
            e = np.cross(np.array([x1 - x0, y1 - y0, 0]), np.array([u0 - x0, w0 - y0, rise])); e = e / (np.linalg.norm(e) or 1)
            q0 = vert([x0, y0, h], el, list(e), [x0, y0], info, rc); vert([x1, y1, h], el, list(e), [x1, y1], info, rc)
            vert([u1, w1, h + rise], el, list(e), [u1, w1], info, rc); vert([u0, w0, h + rise], el, list(e), [u0, w0], info, rc)
            IDX.extend([q0, q0 + 1, q0 + 2, q0, q0 + 2, q0 + 3])
        cap, zc = Polygon(top), h + rise
    else:
        cap, zc = G, h
    if cap.is_valid and cap.area > .5:
        from shapely.ops import triangulate
        for tri in triangulate(cap):
            if not cap.buffer(.01).contains(tri.representative_point()): continue
            c = list(tri.exterior.coords)[:3]
            if Polygon(c).exterior.is_ccw is False: c = c[::-1]
            q0 = len(EL)
            for x, y in c: vert([x, y, zc], el, [0, 0, 1], [x, y], info, rc)
            IDX.extend([q0, q0 + 1, q0 + 2])
    nb += 1

nv = len(EL)
out = bytearray(); lay = {}
def add(name, arr, dt):
    global out
    while len(out) % 4: out += b'\0'
    a = np.asarray(arr, dtype=dt); lay[name] = [len(out), a.size]; out += a.tobytes()
add('p', P, np.float32); add('el', EL, np.float32); add('n', np.round(np.asarray(N) * 127), np.int8); add('uv', UV, np.float32)
add('info', INFO, np.float32); add('c', COL, np.uint8); add('i', IDX, np.uint32)
open(f'app/paper/{SLUG}.bin', 'wb').write(out)
json.dump({'q': QN, 'origin': [lon0, lat0], 'verts': nv, 'tris': len(IDX) // 3, 'layout': lay, 'buildings': nb, 'types': kinds, 'keys': sorted(KEYS)}, open(f'app/paper/{SLUG}.json', 'w'))
clash = 0
for l in open('sources/layers/buildings.geojsonseq'):
    f = json.loads(l.strip().lstrip('\x1e'))
    if key(f['properties']) in KEYS and not QG.intersects(shape(f['geometry'])): clash += 1
print('keys', len(KEYS), 'buildings elsewhere with the same key (would vanish):', clash)
print('wall metres: windows', round(wl[0]), 'blank', round(wl[1]))
print(QN, 'buildings', nb, 'verts', nv, 'tris', len(IDX) // 3, 'bytes', len(out), kinds)
