// Paper buildings on the map (checkpoint 1: one building). A real footprint and height from the basemap is rebuilt as
// a handmade card model, the way app/mock/paper-house.html builds its house: walls of card in the building's own colour
// with a pale cut edge, windows with surrounds, sills and louvred shutters each a layer proud, floor bands, a tiled roof
// in overlapping scalloped rows. Drawn with three.js in a MapLibre custom layer; the plain extrusion is hidden there.
// Load with ?paper=house (optionally &at=lng,lat).
const THREE = await import('./mock/three.module.min.js');

const T = .035;                                  // card thickness, metres (the model is at true scale)
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, jit = a => (rnd() - .5) * 2 * a;

function fibreTex() {
  const n = 512, c = document.createElement('canvas'); c.width = c.height = n; const g = c.getContext('2d');
  g.fillStyle = '#f4f4f4'; g.fillRect(0, 0, n, n);
  for (let i = 0; i < 40; i++) { const x = rnd() * n, y = rnd() * n, r = 40 + rnd() * 120, gr = g.createRadialGradient(x, y, 0, x, y, r), v = rnd() < .5 ? 255 : 200;
    gr.addColorStop(0, `rgba(${v},${v},${v},.25)`); gr.addColorStop(1, `rgba(${v},${v},${v},0)`); g.fillStyle = gr; g.fillRect(0, 0, n, n) }
  for (let i = 0; i < n * n / 3; i++) { const v = rnd() < .5 ? 255 : 205; g.fillStyle = `rgba(${v},${v},${v},${.15 + rnd() * .2})`; g.fillRect(rnd() * n, rnd() * n, 1, 1) }
  for (let i = 0; i < 260; i++) { g.strokeStyle = `rgba(190,190,190,${.2 + rnd() * .3})`; g.lineWidth = .7; g.beginPath(); const x = rnd() * n, y = rnd() * n, a = rnd() * 6.3, l = 6 + rnd() * 18; g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + .7) * l / 2, y + Math.sin(a + .7) * l / 2, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke() }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(.6, .6); t.colorSpace = THREE.SRGBColorSpace; return t;
}
let FIB; const mats = {};
// Kyle's pick (2026-12-14): the handmade house with more contrast (mock ?s=hand&val&wash=.12, version E): colours softened toward the paper, strong light and shade
const tone = col => new THREE.Color(col).lerp(new THREE.Color('#efe3cc'), .12);
const face = (col, extra = {}) => mats[col + Object.keys(extra)] ||= new THREE.MeshStandardMaterial({ color: tone(col), map: FIB, bumpMap: FIB, bumpScale: 1.6, roughness: .95, metalness: 0, ...extra });
const edge = col => { const c = new THREE.Color(col).lerp(new THREE.Color('#fbf5e8'), .7); return face('#' + c.getHexString()) };
function card(shape, col, depth = T) {
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: 8 });
  g.translate(0, 0, -depth);
  const p = g.attributes.position;                // scissor wobble on every cut, the sheet bowing a little
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i);
    p.setXYZ(i, x + Math.sin(y * 9.1 + x * 2.3) * .014, y + Math.sin(x * 8.3 - y * 1.7) * .014, p.getZ(i) + Math.sin(x * .9 + 1) * Math.sin(y * .6) * .03) }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, [face(col), edge(col)]); m.castShadow = m.receiveShadow = true; m.rotation.z = jit(.02); return m;
}
const rect = (x, y, w, h) => { const s = new THREE.Shape(); s.moveTo(x, y); s.lineTo(x + w, y); s.lineTo(x + w, y + h); s.lineTo(x, y + h); s.closePath(); return s };
const hole = (x, y, w, h) => { const p = new THREE.Path(); p.moveTo(x, y); p.lineTo(x, y + h); p.lineTo(x + w, y + h); p.lineTo(x + w, y); p.closePath(); return p };
const archHole = (x, y, w, h) => { const p = new THREE.Path(), r = w / 2; p.moveTo(x, y); p.lineTo(x + w, y); p.lineTo(x + w, y + h - r); p.absarc(x + r, y + h - r, r, 0, Math.PI, false); p.lineTo(x, y); return p };
const ring = (x, y, w, h, b) => { const s = rect(x - b, y - b, w + 2 * b, h + 2 * b); s.holes.push(hole(x, y, w, h)); return s };
function scallops(L, h, r) {
  const s = new THREE.Shape(), n = Math.max(1, Math.round(L / (2 * r))), rr = L / n / 2;
  s.moveTo(0, h); s.lineTo(L, h); s.lineTo(L, rr);
  for (let i = n - 1; i >= 0; i--) s.absarc((2 * i + 1) * rr, rr, rr, 0, Math.PI, true);
  s.lineTo(0, h); return s;
}
const put = (parent, m, x = 0, y = 0, z = 0) => { m.position.set(x + jit(.025), y + jit(.025), z); parent.add(m); return m };
const C = { trim: '#f3e6c7', shut: '#5b8a5c', glass: '#3e4650', frame: '#f6f1e6', tile: '#c0603b', tile2: '#b05332', stone: '#b9a68a', iron: '#2f2b27', shop: '#f2c27c' };

function windowAt(f, cx, y, w, h, o = {}) {
  const x = cx - w / 2;
  put(f, card(rect(x, y, w, h), C.glass), 0, 0, -.09);
  const mul = rect(x, y, w, h); [[0, 0], [1, 0], [0, 1], [1, 1], [0, 2], [1, 2]].forEach(([i, j]) => mul.holes.push(hole(x + .07 + i * (w - .07) / 2, y + .07 + j * (h - .07) / 3, (w - .07) / 2 - .07, (h - .07) / 3 - .07)));
  put(f, card(mul, C.frame), 0, 0, -.045);
  put(f, card(ring(x, y, w, h, .16), C.trim), 0, 0, T);
  if (o.pediment) { put(f, card(rect(x - .3, y + h + .2, w + .6, .1), C.trim, .12), 0, 0, 2 * T + .1); put(f, card(rect(x - .22, y + h + .12, w + .44, .08), C.trim, .06), 0, 0, 2 * T + .05) }
  put(f, card(rect(x - .26, y - .26, w + .52, .1), C.trim, .16), 0, 0, 2 * T + .16);
  const leaf = (lx, open) => {
    const g = new THREE.Group(), lw = w / 2 + .02;
    put(g, card(rect(0, 0, lw, h), C.shut)); put(g, card(ring(.05, .05, lw - .1, h - .1, .05), C.shut), 0, 0, T);
    for (let k = 0; k < 12; k++) { const sl = card(rect(0, 0, lw - .2, .11), C.shut); sl.rotation.x = -.55; put(g, sl, .1, .12 + k * (h - .3) / 12, 2 * T + .03) }
    g.position.set(lx, y, open ? 2 * T : 3 * T); f.add(g);
  };
  if (o.closed) { leaf(x - .01, 0); leaf(cx + .01, 0) } else { leaf(x - .16 - w / 2 - .04, 1); leaf(x + w + .18, 1) }
}
function band(f, L, y, deep = .12) {
  put(f, card(rect(-.08, y, L + .16, .13), C.trim, deep), 0, 0, deep + T);
  put(f, card(rect(-.04, y - .08, L + .08, .08), C.trim, deep / 2), 0, 0, deep / 2 + T);
}
function balcony(f, cx, y, w) {
  put(f, card(rect(cx - w / 2, y - .1, w, .1), C.trim, .55), 0, 0, .55);
  const r = rect(cx - w / 2, y, w, .78), n = Math.round(w / .16);
  for (let i = 0; i < n - 1; i++) r.holes.push(hole(cx - w / 2 + .06 + i * (w - .06) / (n - 1), y + .08, (w - .06) / (n - 1) - .06, .6));
  put(f, card(r, C.iron), 0, 0, .52);
  [-1, 1].forEach(sd => { const s = card(rect(0, y, .5, .78), C.iron); s.rotation.y = Math.PI / 2; put(f, s, cx + sd * (w / 2 - .02), 0, .52) });
}

// one wall of card along an edge, seen from outside: local x runs along the edge, y up, z out of the building
function wall(L, H, G, floors, col, o) {
  const f = new THREE.Group(), F = (H - G) / floors, n = Math.max(0, Math.floor((L - 1.2) / 2.4)), sp = n ? Math.min(2.9, (L - 1.2) / n) : 0;
  const xs = Array.from({ length: n }, (_, i) => L / 2 + (i - (n - 1) / 2) * sp), open = sp >= 2.15;
  const s = rect(0, 0, L, H);
  xs.forEach(cx => { for (let i = 0; i < floors; i++) s.holes.push(hole(cx - .45, G + .5 + i * F, .9, Math.min(1.75, F - 1))) });
  const shop = o.street && L > 5;
  if (shop) { s.holes.push(archHole(L / 2 - 1.7, .5, 3.4, Math.min(2.7, G - .6))); if (L > 8) s.holes.push(archHole(.9, .5, 1.1, Math.min(2.5, G - .7))) }
  put(f, card(s, col));
  put(f, card(rect(0, 0, L, .5), C.stone, .1), 0, 0, .1);
  if (shop) {
    put(f, card(rect(L / 2 - 1.7, .5, 3.4, 2.7), C.shop), 0, 0, -.125);
    [[-1.2, .5], [-.2, .9], [.9, .6]].forEach(([x, h], i) => put(f, card(rect(L / 2 + x, .5, .55, h), ['#7a4b8a', '#3f6c8f', '#a8443a'][i]), 0, 0, -.08));
    if (L > 8) put(f, card(rect(.9, .5, 1.1, 2.5), '#4b3226'), 0, 0, -.12);
    const aw = new THREE.Group(); aw.position.set(L / 2 - 1.9, Math.min(3.1, G - .2), T + .05); aw.rotation.x = -.95; f.add(aw);
    put(aw, card(rect(0, -1.1, 3.8, 1.1), '#f7f1e3')); for (let i = 0; i < 8; i += 2) put(aw, card(rect(i * .475, -1.1, .475, 1.1), '#b8362f'), 0, 0, T);
    const flap = new THREE.Group(); flap.position.set(0, -1.1, 2 * T); flap.rotation.x = .95; aw.add(flap);
    for (let i = 0; i < 8; i++) put(flap, card(scallops(.475, .32, .12), i % 2 ? '#f7f1e3' : '#b8362f'), i * .475, -.32, 0);
  }
  band(f, L, G - .02, .16);
  for (let i = 1; i < floors; i++) band(f, L, G + i * F - .02, .08);
  xs.forEach((cx, j) => { for (let i = 0; i < floors; i++) windowAt(f, cx, G + .5 + i * F, .9, Math.min(1.75, F - 1), { pediment: i === 0, closed: !open || (i + j) % 3 === 2 }) });
  if (o.street && floors > 1) xs.forEach(cx => balcony(f, cx, G + .52, 1.3));
  for (let k = 0, y = .5; y < H - .3; k++, y += .42) { const w = k % 2 ? .45 : .7; put(f, card(rect(0, y, w, .36), C.trim), 0, 0, T); put(f, card(rect(L - w, y, w, .36), C.trim), 0, 0, T) }
  if (o.eave) for (let k = 0; k < 3; k++) put(f, card(scallops(L + .2 + k * .2, .26, .11), k % 2 ? C.tile2 : C.tile, .08 + k * .1), -.1 - k * .1, H - .78 + k * .26, .12 + k * .12);
  return f;
}

// the building: pts are [x east, n north] metres around the origin; returns a group with y up and z = south
function building(pts, H, col) {
  const g = new THREE.Group();
  if (pts.length > 2 && pts[0][0] === pts.at(-1)[0] && pts[0][1] === pts.at(-1)[1]) pts = pts.slice(0, -1);
  const cx = pts.reduce((a, p) => a + p[0], 0) / pts.length, cn = pts.reduce((a, p) => a + p[1], 0) / pts.length;
  // drop very short edges
  pts = pts.filter((p, i) => { const q = pts[(i + 1) % pts.length]; return Math.hypot(q[0] - p[0], q[1] - p[1]) > .8 });
  const edges = pts.map((p, i) => [p, pts[(i + 1) % pts.length]]);
  const long = edges.reduce((a, e) => Math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1]) > Math.hypot(a[1][0] - a[0][0], a[1][1] - a[0][1]) ? e : a);
  const ax = [long[1][0] - long[0][0], long[1][1] - long[0][1]], al = Math.hypot(...ax); ax[0] /= al; ax[1] /= al;
  const longest = edges.map(e => Math.hypot(e[1][0] - e[0][0], e[1][1] - e[0][1])), street = longest.indexOf(Math.max(...longest));
  const G = 3.6, floors = Math.max(1, Math.round((H - G - .6) / 3)), WH = H - .6;
  // dark core so every opening has depth
  const sh = new THREE.Shape(); const inset = pts.map(p => [cx + (p[0] - cx) * .94, cn + (p[1] - cn) * .94]);
  sh.moveTo(...inset[0]); inset.slice(1).forEach(p => sh.lineTo(...p)); sh.closePath();
  const core = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: WH, bevelEnabled: false }).rotateX(-Math.PI / 2), face('#2a2624')); g.add(core);
  const ccw = pts.reduce((acc, p, i) => { const q = pts[(i + 1) % pts.length]; return acc + p[0] * q[1] - q[0] * p[1] }, 0) > 0;
  edges.forEach(([a, b], i) => {
    let p0 = a, p1 = b; const mid = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
    let d = [p1[0] - p0[0], p1[1] - p0[1]]; const L = Math.hypot(...d); d = [d[0] / L, d[1] / L];
    // outward normal in (east, north); flip the edge if it points inwards
    if (!ccw) { [p0, p1] = [p1, p0]; d = [-d[0], -d[1]] }   // walk every edge counter-clockwise, so the outside is on its right
    const par = Math.abs(d[0] * ax[0] + d[1] * ax[1]) > .9;
    const w = wall(L, WH, G, floors, col, { street: i === street, eave: par });
    // local x -> (d east, d north) in world (x east, z south); local z -> outward
    w.position.set(p0[0], 0, -p0[1]);
    w.rotation.y = Math.atan2(d[1], d[0]);
    g.add(w);
  });
  // roof: a low hipped roof for any footprint, built as stacked layers of terracotta card, each the footprint shrunk a
  // step toward the middle and laid on the one below (the stepped edges read as rows of tiles, and cast their own shadows)
  const bx = [-ax[1], ax[0]];
  let bmin = 1e9, bmax = -1e9; pts.forEach(p => { const b = (p[0] - cx) * bx[0] + (p[1] - cn) * bx[1]; bmin = Math.min(bmin, b); bmax = Math.max(bmax, b) });
  const half = (bmax - bmin) / 2, RISE = Math.min(2.2, half * .28), N = Math.max(6, Math.round(half / .7)), OV = .45;
  const big = pts.map(p => { const dx = p[0] - cx, dn = p[1] - cn, r = Math.hypot(dx, dn) || 1; return [p[0] + dx / r * OV, p[1] + dn / r * OV] });
  for (let k = 0; k < N; k++) {
    const f = 1 - k / N * .92, shp = new THREE.Shape();
    big.forEach((p, i) => { const q = [cx + (p[0] - cx) * f, cn + (p[1] - cn) * f]; i ? shp.lineTo(...q) : shp.moveTo(...q) }); shp.closePath();
    const m = card(shp, k % 3 === 1 ? C.tile2 : C.tile, RISE / N + .02); m.rotation.set(-Math.PI / 2, 0, 0); m.position.set(0, WH + (k + 1) * RISE / N - .1, 0); g.add(m);
  }
  return g;
}

export async function addPaperBuilding(map, at) {
  FIB ||= fibreTex();
  // the building under the point, from the loaded tiles; until they are loaded, try again whenever the map settles
  const inside = (r, [x, y]) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > y) !== (r[j][1] > y) && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c };
  const f = map.getSource('base') && map.querySourceFeatures('base', { sourceLayer: 'buildings' }).find(h => h.geometry.type === 'Polygon' && inside(h.geometry.coordinates[0], at));
  if (!f) { map.once('idle', () => addPaperBuilding(map, at)); return }
  if (map.getLayer('paperbld')) return;
  const ringLL = f.geometry.coordinates[0], o = ringLL.reduce((a, p) => [a[0] + p[0] / ringLL.length, a[1] + p[1] / ringLL.length], [0, 0]);
  const kx = 111320 * Math.cos(o[1] * Math.PI / 180), ky = 110540;
  const pts = ringLL.map(p => [(p[0] - o[0]) * kx, (p[1] - o[1]) * ky]);
  const H = f.properties.h || 15, col = f.properties.c || '#e3a14c';
  // hide the plain extrusion of this one building
  const pad = 1.5 / kx, ys = ringLL.map(p => p[1]), xs = ringLL.map(p => p[0]);
  const box = { type: 'Polygon', coordinates: [[[Math.min(...xs) - pad, Math.min(...ys) - pad], [Math.max(...xs) + pad, Math.min(...ys) - pad], [Math.max(...xs) + pad, Math.max(...ys) + pad], [Math.min(...xs) - pad, Math.max(...ys) + pad], [Math.min(...xs) - pad, Math.min(...ys) - pad]]] };
  ['bld', 'roof'].forEach(id => { const old = map.getFilter(id); map.setFilter(id, old ? ['all', old, ['!', ['within', box]]] : ['!', ['within', box]]) });

  const scene = new THREE.Scene(), camera = new THREE.Camera();
  const model = building(pts, H, col); scene.add(model);
  scene.add(new THREE.HemisphereLight('#dfe9f2', '#c7ae8c', .5));
  const key = new THREE.DirectionalLight('#ffe2bd', 3.6); key.position.set(-30, 45, 25); key.target.position.set(0, 0, 0); key.castShadow = true;
  Object.assign(key.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 140 }); key.shadow.mapSize.set(2048, 2048); key.shadow.bias = -.0004; key.shadow.normalBias = .03; key.shadow.radius = 4;
  scene.add(key, key.target);
  const catcher = new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .32, color: '#5a3010' })); catcher.position.y = .05; catcher.receiveShadow = true; scene.add(catcher);

  let renderer;
  const mc = maplibregl.MercatorCoordinate.fromLngLat(o, 0), s = mc.meterInMercatorCoordinateUnits();
  map.addLayer({
    id: 'paperbld', type: 'custom', renderingMode: '3d',
    onAdd(m, gl) { renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: true }); renderer.autoClear = false; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace },
    render(gl, args) {
      const el = (map.getTerrain && map.getTerrain() && map.queryTerrainElevation) ? (map.queryTerrainElevation(o) || 0) : 0;
      const z = maplibregl.MercatorCoordinate.fromLngLat(o, el).z;
      const l = new THREE.Matrix4().makeTranslation(mc.x, mc.y, z).scale(new THREE.Vector3(s, -s, s)).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2));
      const M = new THREE.Matrix4().fromArray(args.defaultProjectionData ? args.defaultProjectionData.mainMatrix : args);
      camera.projectionMatrix = M.multiply(l);
      renderer.resetState(); renderer.render(scene, camera);
    }
  }, 'bld');
  window.__paperbld = { pts, H, col, n: model.children.length };
  return window.__paperbld;
}
