// Paper buildings: the engine and the catalog of generic Niçois building types (Kyle, 2026-12-14: built like the paper
// house, style E; "categorize the types of buildings in Nice, make a type of catalog with variant colors").
// building(spec) returns a THREE.Group centred on its footprint, front facing +z, in metres. TYPES[key] = { label, where,
// street, gap, vars: [spec...] } with four colourings each. Used by types.html (the catalog) and later by the map.
import { THREE, T, rnd, jit, card, rect, hole, archHole, archShape, disc, scallops, balustrade, put, face, edge, tone } from './kit.js';
export { THREE };

// ?glass=soft: paler glass, so the window grid is quieter from afar
const GLASS = new URLSearchParams(location.search).get('glass') === 'soft' ? '#8d9aa3' : '#3e4650', FRAME = '#f6f1e6', IRON = '#2f2b27', STONE = '#b9a68a', DARK = '#2a2624';
const mix = (a, b, k) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();
const ringS = (x, y, w, h, b, arch) => { const s = (arch ? archShape : rect)(x - b, y - b, w + 2 * b, h + 2 * b); s.holes.push((arch ? archHole : hole)(x, y, w, h)); return s };

// ---------- a window, as on the paper house
function leaf(f, s, lx, y, w, h, mode) {            // one louvred shutter leaf: board, frame, folded slats
  const g = new THREE.Group(), lw = w / 2 + .02;
  put(g, card(rect(0, 0, lw, h), s.shut));
  put(g, card(ringS(.05, .05, lw - .1, h - .1, .05), s.shut), 0, 0, T);
  for (let k = 0, NS = Math.round(h / (LITE ? .28 : .15)); k < NS; k++) { const sl = card(rect(0, 0, lw - .2, .11), s.shut); sl.rotation.x = -.55; put(g, sl, .1, .12 + k * (h - .3) / NS, 2 * T + .03) }
  g.position.set(lx, y, mode ? 2 * T : 3 * T); f.add(g); return g;
}
// ?face=v2 (Kyle's pick, 2026-12-14): shutters carry the colour (mostly closed or half-closed, three tints per building),
// openings set deep with shaded reveals, and life on the façades: flower boxes, pots on balconies, laundry, the odd lit room
export const V2 = new URLSearchParams(location.search).get('face') === 'v2';
const LAMP = new URLSearchParams(location.search).has('lamp');
// lite (phones, or ?lite): fewer tile rows, simpler railings, fewer stone blocks, so Safari can hold a whole district
const LITE = new URLSearchParams(location.search).has('lite') || matchMedia('(pointer: coarse)').matches && !new URLSearchParams(location.search).has('full');   // ?lamp: the model in a dark room, so more rooms are lit
const ROOM = '#4b423b', LIT = '#ffd98a', FLOWERS = ['#d8453b', '#e8739a', '#f2f0e6', '#e0a03a'];
const WAWN = ['#b8463a', '#3f7a4f', '#2f5d7c', '#d0742f', '#9b6b4a', '#b8463a'];
const CURTAIN = ['#f3eee2', '#efe6d0', '#e9dcc6'], BLIND = ['#e8e2d4', '#c9b79a', '#d9a77a', '#8fa6a3'];
function blankDecor(g, L, H, s) {                                   // an exposed party wall: edge strips, a band at each floor line, climbing plants
  const c = tint(s.side || s.wall || '#d9c7a5', -.05), tr = s.trim || '#f3e6c7';
  [-1, 1].forEach(sd => put(g, card(rect(sd * L / 2 - (sd > 0 ? .55 : 0), .5, .55, H - .5), tr, .08), 0, 0, T + .08));
  for (let y = (s.G || 3.6); y < H - 1; y += (s.F || 3) * 2) put(g, card(rect(-L / 2, y, L, .16), tr, .06), 0, 0, T + .06);
  if (rnd() < .55) { const x0 = jit(L / 3), top = H * (.35 + rnd() * .45);           // ivy or bougainvillea climbing from the ground
    const col = rnd() < .5 ? ['#4f7d3f', '#5f8f4a', '#3f6b35'] : ['#4f7d3f', '#c2407a', '#d95b94'];
    for (let k = 0; k < 40; k++) { const yy = rnd() * top, spread = 1 + (yy / top) * 2.2; put(g, card(disc(.3 + rnd() * .35), col[k % 3], .05), x0 + jit(spread), yy + .3, T + .1 + rnd() * .1) } }
  if (rnd() < .35) { const pw = Math.min(L * .5, 6), ph = 2.4, py = H * .5;            // a faded painted sign
    put(g, card(rect(-pw / 2, py, pw, ph), tint(c, -.08), .02), 0, 0, T + .03); put(g, card(ringS(-pw / 2 + .2, py + .2, pw - .4, ph - .4, .12), tint(c, .08), .02), 0, 0, T + .05) }
}
const GLOW = {}, glow = c => GLOW[c.getHexString()] ||= face('#' + c.getHexString(), { emissive: c.clone(), emissiveIntensity: .45 });
// ?face=v2 wall layers (Kyle, 2026-12-14: "layers are better than flat surfaces"): stone fronts are built of course strips
// and blocks cut from card, painted fronts show patches where the render has fallen away and the brick shows
const BOX = new THREE.BoxGeometry(1, 1, 1);
function blk(f, x0, x1, y0, y1, dz, col) { const m = new THREE.Mesh(BOX, face(col)); m.scale.set(x1 - x0, y1 - y0, dz); m.position.set((x0 + x1) / 2, (y0 + y1) / 2, T + dz / 2); m.castShadow = m.receiveShadow = true; f.add(m) }
function free(L, rs, y0, y1) {                                     // the parts of [-L/2, L/2] not covered by openings at this height
  let iv = [[-L / 2 + .05, L / 2 - .05]];
  rs.filter(r => r[2] < y1 && r[3] > y0).forEach(([a, b]) => { iv = iv.flatMap(([u, v]) => b <= u || a >= v ? [[u, v]] : [[u, a], [b, v]].filter(([p, q]) => q - p > .25)) });
  return iv;
}
function layers(f, L, H, s, o, xs, open, w, h, wy, wall) {
  const rs = open.map(([a, b]) => [a, b, 0, s.G - .1]), sk = s.surround || 'paint';
  xs.forEach((cx, j) => { for (let i = 0; i < s.n; i++) if (!s.skip?.(j, i, o.front)) rs.push([cx - w / 2 - .3, cx + w / 2 + .3, wy(i) - .65, wy(i) + h + .5]) });
  const tones = [tint(wall, .02), tint(wall, -.005), tint(wall, -.025)];
  if (sk === 'stone' || s.quoins && sk !== 'paint') {               // dressed stone: courses of blocks that butt end to end, each a touch
    for (let y = .5, k = 0; y < H - .4; k++) { const ground = y < s.G, ch = ground ? .55 : LITE ? 1 : .62, y1 = Math.min(y + ch, H - .2);   // proud of the next,
      free(L, rs, y, y1).forEach(([u, v]) => { let x = u + (k % 2 ? 0 : -.7), q = 0;                                         // a shallow joint between courses
        while (x < v) { const len = (ground ? 1.2 + rnd() * .4 : 1.8 + rnd() * 1.2) * (LITE ? 1.7 : 1), a = Math.max(x, u), b = Math.min(x + len, v); if (b - a > .2) blk(f, a, b, y + .04, y1 - .04, ground ? (q % 2 ? .08 : .1) : (q % 2 ? .035 : .05), tones[Math.floor(rnd() * 3)]); x += len; q++ } });
      y = y1 }
  } else if (sk === 'paint' && s.shut) {                             // painted render: a few patches fallen away, brick showing
    const n = Math.round(L * H / 40 * rnd());
    for (let q = 0; q < n; q++) { const px = -L / 2 + 1 + rnd() * (L - 2), py = 1 + rnd() * (H - 2), R = .5 + rnd() * .7;
      const brick = rnd() < .6 ? ['#b8653f', '#a95a39', '#c47450'] : ['#c9b89a', '#b9a888', '#d6c6a8'];
      if (rs.some(r => px + R > r[0] && px - R < r[1] && py + R > r[2] && py - R < r[3])) continue;
      for (let yy = -R; yy < R; yy += .2) { const half = Math.sqrt(Math.max(0, R * R - yy * yy)) * (.75 + rnd() * .3), row = Math.round(yy / .2);
        for (let xx = -half + (row % 2) * .14; xx < half - .1; xx += .3) blk(f, px + xx, px + Math.min(xx + .26, half), py + yy, py + yy + .16, .035, brick[Math.floor(rnd() * 3)]) } }
  }
  if (L > 4 && !o.noQuoins && !s.quoins) [-1, 1].forEach(sd => blk(f, sd > 0 ? L / 2 - .42 : -L / 2, sd > 0 ? L / 2 : -L / 2 + .42, .5, H, .12, tint(wall, .03)));   // a plain pilaster at each end hides the seam with the neighbour
  if (sk === 'none') {                                               // modern fronts: deep fins between the bays and a proud spandrel panel
    const sp = L / xs.length;                                        // under each row of windows, so the tower reads in layers too
    for (let j = 1; j < xs.length; j++) blk(f, -L / 2 + j * sp - .14, -L / 2 + j * sp + .14, s.G, H - .1, .45, tint(s.trim, -.02));
    for (let i = 0; i < s.n; i++) { const y0 = i ? wy(i - 1) + h + .08 : s.G + .05, y1 = wy(i) - .08; if (y1 - y0 > .3) free(L, [], y0, y1).forEach(([u, v]) => blk(f, u, v, y0, y1, .16, i % 2 ? tint(wall, .03) : tint(wall, .015))) }
    if (H - (wy(s.n - 1) + h) > .4) blk(f, -L / 2 + .05, L / 2 - .05, wy(s.n - 1) + h + .08, H - .05, .16, tint(wall, .03));
  }
}

const tint = (c, k) => '#' + new THREE.Color(c).offsetHSL(0, 0, k).getHexString();
// ?face=v2 railings (Kyle, 2026-12-14: bars "look like prison bars"): wrought iron cut as one card of frame, rings and scrolls
// (Belle Époque), or lozenges and fans (Art Deco, on deco fronts)
function band2(cx, cy, r, t, a0, a1) { const s = new THREE.Shape(); s.absarc(cx, cy, r, a0, a1, false); s.absarc(cx, cy, r - t, a1, a0, true); s.closePath(); return s }
function lozenge(cx, cy, hw, hh, t) { const s = new THREE.Shape(); s.moveTo(cx - hw, cy); s.lineTo(cx, cy + hh); s.lineTo(cx + hw, cy); s.lineTo(cx, cy - hh); s.closePath();
  const p = new THREE.Path(), k = t * 1.5; p.moveTo(cx - hw + k, cy); p.lineTo(cx, cy - hh + k); p.lineTo(cx + hw - k, cy); p.lineTo(cx, cy + hh - k); p.closePath(); s.holes.push(p); return s }
function railing(x0, y, L, h, deco) {
  const t = .045, sh = [rect(x0, y, L, .07), rect(x0, y + h - .08, L, .08), rect(x0, y + .07, .06, h - .15), rect(x0 + L - .06, y + .07, .06, h - .15)];
  const n = Math.max(1, Math.round(L / (deco ? .62 : .5))), m = L / n;
  for (let i = 0; i < n; i++) { const a = x0 + i * m, c = a + m / 2;
    if (i) sh.push(rect(a - .025, y + .07, .05, h - .15));
    if (deco) { sh.push(lozenge(c, y + h * .5, m / 2 - .04, h / 2 - .1, t)); sh.push(rect(c - .02, y + .07, .04, h - .15));
      sh.push(band2(c, y + .07, m * .28, t, 0, Math.PI)) }
    else if (LITE) { const r = Math.min(m * .3, h * .26); sh.push(band2(c, y + h * .5, r, t, 0, Math.PI * 2)) }
    else { const r = Math.min(m * .26, h * .2); sh.push(band2(c, y + h * .66, r, t, 0, Math.PI * 2));
      [-1, 1].forEach(sd => { sh.push(band2(c + sd * m * .2, y + h * .3, m * .2, t, sd > 0 ? Math.PI * .5 : -Math.PI * .5, sd > 0 ? Math.PI * 1.5 : Math.PI * .5)) });   // a pair of C-scrolls back to back
      sh.push(rect(c - .02, y + h * .66 + r - .01, .04, h * .34 - r - .07)); sh.push(rect(c - .02, y + .07, .04, h * .66 - r - .06)) } }
  return sh;
}
function flowers(f, x, y, w, z) {                                  // a box of geraniums on a sill
  put(f, card(rect(x, y, w, .26), '#8a5a3c', .2), 0, 0, z);
  const fc = FLOWERS[Math.floor(rnd() * FLOWERS.length)];
  for (let k = 0, n = Math.max(2, Math.round(w / .3)); k < n; k++) { put(f, card(disc(.16 + rnd() * .06), '#4f7d3f', .05), x + (k + .5) * w / n + jit(.05), y + .34, z + .2); put(f, card(disc(.08 + rnd() * .04), fc, .05), x + (k + .5) * w / n + jit(.08), y + .42 + jit(.05), z + .26) }
}
function laundry(f, x0, x1, y, z) {                               // a line across the façade with a few things drying
  put(f, card(rect(x0, y, x1 - x0, .025), '#e8e2d6', .02), 0, 0, z);
  for (let x = x0 + .3 + rnd() * .3; x < x1 - .4; x += .45 + rnd() * .5) { const c = ['#f4f1ea', '#8fb3d9', '#e7b9b0', '#f1d98a', '#ffffff'][Math.floor(rnd() * 5)]; put(f, card(rect(x, y - .35 - rnd() * .25, .3 + rnd() * .2, .4 + rnd() * .2), c, .02), 0, 0, z + .02) }
}
function win(f, s, cx, y, w, h, o = {}) {
  const x = cx - w / 2, A = o.arch, sk = s.surround || 'paint';
  if (V2 && !s.shut && !A && sk === 'stone') {                  // Haussmann lining: a carved panel under the window,
    put(f, card(rect(x + .02, y - .6, w - .04, .32), s.trim, .07), 0, 0, T + .07); put(f, card(ringS(x + .14, y - .54, w - .28, .2, .04), tint(s.trim, -.07), .05), 0, 0, T + .12);
    const top = y + h + .2;                                       // a carved cartouche on the head with a little swag either side,
    const c = new THREE.Shape(); c.moveTo(cx - .16, top); c.lineTo(cx + .16, top); c.lineTo(cx + .16, top + .1); c.absarc(cx, top + .1, .16, 0, Math.PI, false); c.closePath();
    put(f, card(c, s.trim, .2), 0, 0, 2 * T + .34); put(f, card(disc(.08), tint(s.trim, -.1), .05), cx, top + .12, 2 * T + .4);
    [-1, 1].forEach(sd => { const g = new THREE.Shape(); g.moveTo(0, 0); g.quadraticCurveTo(sd * .22, -.28, sd * .45, 0); g.lineTo(sd * .45, -.07); g.quadraticCurveTo(sd * .22, -.36, 0, -.07); g.closePath(); put(f, card(g, s.trim, .08), cx + sd * .16, top + .1, 2 * T + .3) });
    [x - .3, x + w + .12].forEach(bx => put(f, card(rect(bx, y + h - .35, .18, .7), s.trim, .2), 0, 0, 2 * T + .22));   // and a console either side
    if (!o.balc && !o.iron && y > s.G) o = { ...o, iron: true } }  // every upper window gets a railing
  if (V2) {                                                        // deep opening: shaded reveals and a dark room behind
    const D = .24, lit = rnd() < (LAMP ? .2 : .05), rv = tint(s.wall || '#d9c7a5', -.22);
    put(f, card((A ? archShape : rect)(x, y, w, h), lit ? LIT : ROOM, .02), 0, 0, -D);
    if (lit) f.children.at(-1).material[0] = face(LIT, { emissive: new THREE.Color(LIT), emissiveIntensity: LAMP ? 1.2 : .5 });
    [[x, 0], [x + w, 0]].forEach(([px]) => { const m = card(rect(0, y, D, A ? h - w / 2 : h), rv, .02); m.rotation.y = Math.PI / 2; m.position.set(px, 0, 0); f.add(m) });
    if (!A) { const t = card(rect(x, -D, w, D), tint(s.wall || '#d9c7a5', -.3), .02); t.rotation.x = Math.PI / 2; t.position.set(0, y + h, 0); f.add(t) }
    if (!s.shut && !lit) { const k = rnd(), n0 = f.children.length;                       // curtains or a blind, so windows without shutters are not all dark holes
      if (k < .45) { const c = CURTAIN[Math.floor(rnd() * CURTAIN.length)]; put(f, card(rect(x, y + .05, w * (.25 + rnd() * .15), h - .1), c, .02), 0, 0, -D + .04); put(f, card(rect(x + w * (.62 + rnd() * .12), y + .05, w * .38, h - .1), c, .02), 0, 0, -D + .04) }
      else if (k < .7) put(f, card(rect(x, y + h * (.35 + rnd() * .5), w, h * .7), BLIND[Math.floor(rnd() * BLIND.length)], .02), 0, 0, -D + .05);
      f.children.slice(n0).forEach(m => { const c = m.material[0].color; m.material = [glow(c), m.material[1]] }) }   // lit from inside, so they stay pale in the opening's shade
  } else
  put(f, card((A ? archShape : rect)(x, y, w, h), GLASS), 0, 0, -.09);
  if (s.bars !== false && !V2) {                                                       // glazing bars
    if (A) { put(f, card(rect(cx - .035, y, .07, h - w / 2 + .1), FRAME), 0, 0, -.045); [.33, .66].forEach(k => put(f, card(rect(x, y + (h - w / 2) * k, w, .07), FRAME), 0, 0, -.045)); put(f, card(ringS(x + .06, y + .06, w - .12, h - .12, .06, true), FRAME), 0, 0, -.045) }
    else { const m = rect(x, y, w, h), nx = w > 1.5 ? 3 : 2, ny = h > 1.4 ? 3 : 2;
      for (let i = 0; i < nx; i++) for (let j = 0; j < ny; j++) m.holes.push(hole(x + .07 + i * (w - .07) / nx, y + .07 + j * (h - .07) / ny, (w - .07) / nx - .07, (h - .07) / ny - .07));
      put(f, card(m, FRAME), 0, 0, -.045) }
  }
  if (sk === 'paint') {                                                        // painted surround, one layer proud
    put(f, card(ringS(x, y, w, h, .16, A), s.trim), 0, 0, T);
    if (o.ped && !A) { put(f, card(rect(x - .3, y + h + .2, w + .6, .1), s.trim, .12), 0, 0, 2 * T + .1); put(f, card(rect(x - .22, y + h + .12, w + .44, .08), s.trim, .06), 0, 0, 2 * T + .05) }
  } else if (sk === 'stone') {                                                 // moulded stone: two rings, a cornice or a keystone
    put(f, card(ringS(x, y, w, h, .2, A), s.trim), 0, 0, T); put(f, card(ringS(x - .1, y - .1, w + .2, h + .2, .06, A), s.trim, .06), 0, 0, T + .06);
    if (A) put(f, card(rect(cx - .17, y + h - .08, .34, .4), s.trim, .14), 0, 0, 2 * T + .14);
    else { put(f, card(rect(x - .34, y + h + .26, w + .68, .14), s.trim, .18), 0, 0, 2 * T + .18); put(f, card(rect(x - .26, y + h + .18, w + .52, .09), s.trim, .1), 0, 0, 2 * T + .1);
      if (o.ped) { const p = new THREE.Shape(); p.moveTo(x - .36, y + h + .4); p.lineTo(x + w + .36, y + h + .4); p.lineTo(cx, y + h + .85); p.closePath(); put(f, card(p, s.trim, .12), 0, 0, 2 * T + .12) } }
  } else if (sk === 'deco') put(f, card(ringS(x, y, w, h, .1), s.trim, .12), 0, 0, .12);
  put(f, card(rect(x - .26, y - .26, w + .52, .1), s.trim, .16), 0, 0, 2 * T + .16);     // sill
  if (s.shut && !A && !o.noShut) {
    const r = rnd(), m = o.mode || (V2 ? (r < .4 ? 'closed' : r < .55 ? 'half' : r < .75 ? 'ajar' : 'open') : (r < .18 ? 'closed' : r < .32 ? 'ajar' : 'open'));
    if (V2) { const k = rnd(); s = { ...s, shut: k < .2 ? tint(s.shut, .07) : k < .35 ? tint(s.shut, -.06) : s.shut } }
    if (m === 'half') { leaf(f, s, x - .01, y, w, h, 0); const b = sk === 'paint' ? .16 : .2; leaf(f, s, x + w + b + .02, y, w, h, 1) }
    else if (m === 'closed') { leaf(f, s, x - .01, y, w, h, 0); leaf(f, s, cx + .01, y, w, h, 0) }
    else if (m === 'ajar') { const a = leaf(f, s, x, y, w, h, 0); a.rotation.y = -1.15; const b = leaf(f, s, x + w, y, w, h, 0); b.rotation.y = Math.PI + 1.15; b.position.z += .02 }
    else { const b = sk === 'paint' ? .16 : .2; leaf(f, s, x - b - w / 2 - .04, y, w, h, 1); leaf(f, s, x + w + b + .02, y, w, h, 1) }
  }
  if (V2 && s._wp && y > s.G && !A && rnd() < s._wp * (o.balc || o.long ? 2 : 1)) awning(f, x - .3, y + h + .12, w + .6, s._wa, o.balc || o.long ? 1.2 : .85);
  if (V2 && !o.balc && !o.iron && rnd() < .22) flowers(f, x - .1, y - .16, w + .2, 2 * T + .2);
  if (V2 && o.balc && rnd() < .5) for (let k = 0; k < 2; k++) { put(f, card(rect(-.16, 0, .32, .3), '#b0603e', .25), cx - w / 2 + .1 + k * (w - .2) + jit(.1), y + .1, .45); put(f, card(disc(.26), '#5b8a46', .1), cx - w / 2 + .1 + k * (w - .2), y + .55, .5) }
  if (o.balc) balcony(f, s, cx, y + .02, w + .4, .55);
  else if (o.iron) { if (V2) put(f, card(railing(x - .12, y, w + .24, .78, sk === 'deco'), IRON, .05, .3), 0, 0, .3); else { const r = rect(x - .12, y, w + .24, .72), n = Math.round((w + .24) / .14); for (let i = 0; i < n - 1; i++) r.holes.push(hole(x - .07 + i * (w + .14) / (n - 1), y + .07, (w + .14) / (n - 1) - .05, .56)); put(f, card(r, IRON), 0, 0, .3) } put(f, card(rect(x - .2, y - .08, w + .4, .08), s.trim, .34), 0, 0, .34) }
}
function balcony(f, s, cx, y, w, dp, solid) {
  if (V2 && dp >= .5 && !solid) for (let k = 0, n = Math.max(2, Math.round(w / 1.8) + 1); k < n; k++) {   // stone brackets under the slab
    const b = new THREE.Shape(); b.moveTo(0, 0); b.lineTo(dp - .05, 0); b.quadraticCurveTo(dp * .35, -.1, .05, -.55); b.lineTo(0, -.55); b.closePath();
    const c = card(b, s.trim, .14); c.rotation.y = -Math.PI / 2; put(f, c, cx - w / 2 + .15 + k * (w - .3) / (n - 1) - .07, y - .1, 0) }
  put(f, card(rect(cx - w / 2, y - .1, w, .1), s.trim, dp), 0, 0, dp);                                      // slab
  if (solid) put(f, card(rect(cx - w / 2, y, w, .95), solid, .06), 0, 0, dp - .02);
  else if (V2) put(f, card(railing(cx - w / 2, y, w, .85, s.surround === 'deco'), IRON, .05, .3), 0, 0, dp - .03);
  else { const r = rect(cx - w / 2, y, w, .78), n = Math.round(w / .16); for (let i = 0; i < n - 1; i++) r.holes.push(hole(cx - w / 2 + .06 + i * (w - .06) / (n - 1), y + .08, (w - .06) / (n - 1) - .06, .6)); put(f, card(r, IRON), 0, 0, dp - .03) }
  [-1, 1].forEach(sd => { const c = !solid && V2 ? card(railing(0, y, dp - .05, .85, s.surround === 'deco'), IRON, .05, .3) : card(rect(0, y, dp - .05, solid ? .95 : .78), solid || IRON); c.rotation.y = Math.PI / 2; put(f, c, cx + sd * (w / 2 - .02), 0, dp - .03) });
}
function band(f, s, x0, L, y, deep = .12) {
  put(f, card(rect(x0 - .08, y, L + .16, .13), s.trim, deep), 0, 0, deep + T);
  put(f, card(rect(x0 - .04, y - .08, L + .08, .08), s.trim, deep / 2), 0, 0, deep / 2 + T);
}
function quoins(f, s, xEdge, dir, H) { for (let k = 0, y = .5; y < H - .3; k++, y += .42) put(f, card(rect(dir > 0 ? xEdge : xEdge - (k % 2 ? .45 : .7), y, k % 2 ? .45 : .7, .36), s.trim), 0, 0, T) }
function awning(f, x0, y, w, col, out = 1.1) {                  // striped sheet folded out, a scalloped flap hanging from it
  const n = Math.max(2, Math.round(w / .5)), sw = w / n, aw = new THREE.Group(); aw.position.set(x0, y, T + .05); aw.rotation.x = -.95; f.add(aw);
  put(aw, card(rect(0, -out, w, out), '#f7f1e3'));
  for (let i = 0; i < n; i += 2) put(aw, card(rect(i * sw, -out, sw, out), col), 0, 0, T);
  const fl = new THREE.Group(); fl.position.set(0, -out, 2 * T); fl.rotation.x = .95; aw.add(fl);
  for (let i = 0; i < n; i++) put(fl, card(scallops(sw, .32, sw / 4), i % 2 ? '#f7f1e3' : col), i * sw, -.32, 0);
}
function door(f, s, cx, w, h, col) {
  put(f, card(archShape(cx - w / 2, .5, w, h), mix(col, DARK, .3)), 0, 0, -.16);
  [0, 1].forEach(i => put(f, card(rect(cx - w / 2 + .05 + i * w / 2, .6, w / 2 - .1, h - w / 2 - .2), col), 0, 0, -.12));
  put(f, card(ringS(cx - w / 2, .5, w, h, .14, true), s.trim), 0, 0, T);
}
function shop(f, s, x, w, h, awn) {
  const m = card(rect(x, .5, w, h), '#f2c27c'); m.material = [face('#f2c27c', { emissive: new THREE.Color('#e9a64f'), emissiveIntensity: .35 }), edge('#f2c27c')]; put(f, m, 0, 0, -.125);
  for (let gx = x + .35; gx < x + w - .5; gx += .7 + rnd() * .4) put(f, card(rect(gx, .5, .5, .4 + rnd() * .6), ['#7a4b8a', '#3f6c8f', '#a8443a', '#3f7a4f'][Math.floor(rnd() * 4)]), 0, 0, -.08);   // things in the window
  put(f, card(rect(x, .5, w, .14), FRAME), 0, 0, -.05);
  put(f, card(ringS(x, .5, w, h, .12), s.shopC || s.trim), 0, 0, T);
  if (awn) awning(f, x - .2, .5 + h + .15, w + .4, awn);
}

// ---------- a façade: x along the wall (centred), y up, z out. peak: the gable rising over it
function facade(L, s, o) {
  if (V2 && s._wp === undefined) s = { ...s, _wa: WAWN[Math.floor(rnd() * WAWN.length)], _wp: rnd() < .3 ? 0 : .1 + rnd() * .25 };   // striped awnings over some windows (Kyle's building has them over its balconies)
  const f = new THREE.Group(), H = s.G + s.n * s.F, nb = o.bays, sp = L / nb, xs = Array.from({ length: nb }, (_, i) => -L / 2 + (i + .5) * sp);
  const w = s.ww, h = s.wh, wy = i => s.G + (s.F - h) * .52 + i * s.F, gk = o.gk || (o.front ? s.ground : (s.sideGround || 'win'));
  const wall = o.front ? s.wall : (s.side || s.wall);
  const sh = new THREE.Shape(); sh.moveTo(-L / 2, 0); sh.lineTo(L / 2, 0); sh.lineTo(L / 2, H); if (o.peak) sh.lineTo(0, H + o.peak); sh.lineTo(-L / 2, H); sh.closePath();
  const gw = Math.min(sp - .7, s.gw || 2.4), gh = s.G - .9, door0 = o.front ? (s.doorAt ?? 0) : -1, open = [];
  xs.forEach((cx, j) => {
    if (gk === 'shop' || gk === 'glass') { if (j === door0 && gk === 'shop') { sh.holes.push(archHole(cx - .6, .5, 1.2, 2.5)); open.push([cx - .74, cx + .74]) } else { sh.holes.push(hole(cx - gw / 2, .5, gw, gh)); open.push([cx - gw / 2 - .12, cx + gw / 2 + .12]) } }
    else if (gk === 'arcade' || gk === 'arches') { sh.holes.push(archHole(cx - gw / 2, gk === 'arcade' ? 0 : .5, gw, gk === 'arcade' ? s.G - .45 : gh)); open.push([cx - gw / 2 - .14, cx + gw / 2 + .14]) }
    else if (gk === 'door' && j === Math.floor(nb / 2)) { sh.holes.push(archHole(cx - (s.doorW || 1.3) / 2, .5, s.doorW || 1.3, s.doorH || 2.6)); open.push([cx - (s.doorW || 1.3) / 2 - .14, cx + (s.doorW || 1.3) / 2 + .14]) }
    else if (gk !== 'none' && !(o.front && s.doorOnly)) { sh.holes.push((s.arch?.(-1) ? archHole : hole)(cx - w / 2, s.G - h - .55, w, h)); open.push([cx - w / 2 - .2, cx + w / 2 + .2]) }
    for (let i = 0; i < s.n; i++) if (!s.skip?.(j, i, o.front)) sh.holes.push((s.arch?.(i) ? archHole : hole)(cx - w / 2, wy(i), w, h));
  });
  if (o.peak && s.oculus) sh.holes.push((() => { const p = new THREE.Path(); p.absarc(0, H + o.peak * .4, .45, 0, Math.PI * 2, true); return p })());
  put(f, card(sh, wall));
  if (V2) layers(f, L, H, s, o, xs, open, w, h, wy, wall);
  if (o.peak && s.oculus) { put(f, card(disc(.45), GLASS), 0, H + o.peak * .4, -.09); const r = new THREE.Shape(); r.absarc(0, 0, .62, 0, Math.PI * 2, false); const hh = new THREE.Path(); hh.absarc(0, 0, .45, 0, Math.PI * 2, true); r.holes.push(hh); put(f, card(r, s.trim), 0, H + o.peak * .4, T) }
  if (!s.noPlinth) put(f, card(rect(-L / 2, 0, L, .5), s.plinth || STONE, .1), 0, 0, .1);
  if (s.rustic) for (let k = 0; k < 6; k++) { const y = .62 + k * .52; if (y > s.G - .45) break;       // rusticated courses between the openings
    let x0 = -L / 2 + .3; [...open.sort((a, b) => a[0] - b[0]), [L / 2 - .3, 1e9]].forEach(([a, b]) => { if (a - x0 > .2) put(f, card(rect(x0, y, a - x0, .44), mix(wall, '#ffffff', .12), .03), 0, 0, T + .03); x0 = Math.max(x0, b) }) }
  // ground floor
  xs.forEach((cx, j) => {
    if (gk === 'shop') { if (j === door0) door(f, s, cx, 1.2, 2.5, s.doorC || '#5c3d2d'); else shop(f, s, cx - gw / 2, gw, gh, s.awn && rnd() < .75 ? s.awn[j % s.awn.length] : null) }
    else if (gk === 'glass') shop(f, s, cx - gw / 2, gw, gh, s.awn && rnd() < .6 ? s.awn[j % s.awn.length] : null);
    else if (gk === 'arcade') put(f, card(ringS(cx - gw / 2, 0, gw, s.G - .45, .14, true), s.trim), 0, 0, T);
    else if (gk === 'arches') { door(f, s, cx, gw, gh, s.doorC || '#5b4632'); put(f, card(archShape(cx - gw / 2 + .1, .5 + gh - gw / 2 - .1, gw - .2, gw / 2), GLASS), 0, 0, -.1) }
    else if (gk === 'door' && j === Math.floor(nb / 2)) door(f, s, cx, s.doorW || 1.3, s.doorH || 2.6, s.doorC || '#5c3d2d');
    else if (gk !== 'none' && !(o.front && s.doorOnly)) win(f, s, cx, s.G - h - .55, w, h, { arch: s.arch?.(-1), mode: 'closed' });
    for (let i = 0; i < s.n; i++) if (!s.skip?.(j, i, o.front)) win(f, s, cx, wy(i), w, h, { arch: s.arch?.(i), ped: i === 0, balc: s.balc?.includes(i) && !s.long?.includes(i), iron: s.iron?.includes(i), long: s.long?.includes(i) });
  });
  (s.long || []).forEach(i => balcony(f, s, 0, wy(i) + .02, L - .4, s.longDepth || .7, s.solid));
  if (V2 && (s.surround || 'paint') === 'paint' && s.shut && xs.length > 1 && s.n > 1 && rnd() < .35) { const j = Math.floor(rnd() * (xs.length - 1)), i = Math.floor(rnd() * (s.n - 1)); laundry(f, xs[j], xs[j + 1], wy(i + 1) - .25, .5) }
  if (s.bands !== false) { band(f, s, -L / 2, L, s.G - .02, .16); for (let i = 1; i < s.n; i++) band(f, s, -L / 2, L, s.G + i * s.F - .02, .08) }
  if (s.quoins && !o.noQuoins) { quoins(f, s, -L / 2, 1, H); quoins(f, s, L / 2, -1, H) }
  if (s.pil) for (let k = 0; k <= nb; k++) { const px = Math.min(L / 2 - .3, Math.max(-L / 2 + .3, -L / 2 + k * sp)); put(f, card(rect(px - .3, s.pil0 ? .5 : s.G, .6, H - (s.pil0 ? .5 : s.G) - .3), s.trim, s.pilD || T), 0, 0, (s.pilD || T) + T) }
  if (s.genoise && !o.peak) for (let k = 0; k < 3; k++) put(f, card(scallops(L + .2 + k * .2, .26, .11), k % 2 ? s.roof2 : s.roofC, .08 + k * .1), -L / 2 - .1 - k * .1, H - .78 + k * .26, .12 + k * .12);
  if (s.cornice) [.18, .36, .6].forEach((d, k) => put(f, card(rect(-L / 2 - .1 - k * .08, H - .5 + k * .17, L + .2 + k * .16, .2), s.trim, d), 0, 0, d));
  if (s.brackets && !o.peak) for (let x = -L / 2 + .3; x < L / 2; x += .9) put(f, card(rect(x, H - .5, .16, .45), s.trim, .5), 0, 0, .5);
  if (s.roof === 'flat') {
    if (s.parapet === 'balus') { put(f, card(rect(-L / 2 - .1, H, L + .2, .16), s.trim, .25), 0, 0, .1); put(f, card(balustrade(L, .95), s.trim, .07), -L / 2, H + .16, -.05) }
    else { put(f, card(rect(-L / 2, H, L, .9), wall, .12)); put(f, card(rect(-L / 2 - .1, H + .9, L + .2, .14), s.trim, .25), 0, 0, .1) }
  }
  if (o.front && s.extra) s.extra(f, L, xs, H, s);
  return f;
}

// ---------- roofs
// a row of tiles: a strip with a scalloped lower edge, wb wide at the bottom, wt at the top
function tileRow(wb, wt, h, r) {
  const s = new THREE.Shape(), n = Math.max(1, Math.round(wb / (2 * r))), rr = wb / n / 2;
  s.moveTo(-wt / 2, h); s.lineTo(wt / 2, h); s.lineTo(wb / 2, rr);
  for (let i = n - 1; i >= 0; i--) s.absarc(-wb / 2 + (2 * i + 1) * rr, rr, rr, 0, Math.PI, true);
  s.lineTo(-wt / 2, h); return s;
}
// a sloping plane of tile rows (eave length Ls, ridge length top, slant up the slope); each row lies over the one below
function slopePlane(par, Ls, top, slant, s, r = .17) {
  if (LITE) r *= 1.6;
  const ROWS = Math.max(3, Math.round(slant / (LITE ? .6 : .38))), step = slant / ROWS, LIFT = T * 1.05;
  for (let i = 0; i < ROWS; i++) {
    const y0 = i * step, y1 = Math.min(slant, y0 + step * 1.7), wb = Ls - (Ls - top) * y0 / slant, wt = Ls - (Ls - top) * y1 / slant;
    if (wb < .25) break;
    put(par, card(tileRow(wb, Math.max(.05, wt), y1 - y0, r), i % 4 === 2 ? s.roof2 : s.roofC, T, .6), 0, y0, (i + 1) * LIFT + .04);
  }
  put(par, card(rect(-Ls / 2, -.18, Ls, .2), s.roof2, .06), 0, 0, .02);
  return ROWS * LIFT;
}
function gable(B, w, d, H, s, along = 'x') {          // ridge along x (eaves front and back) or along z (gables front and back)
  const g = new THREE.Group(); B.add(g); if (along === 'z') { g.rotation.y = Math.PI / 2;[w, d] = [d, w] }
  const RISE = s.rise ?? d * .27, th = Math.atan(RISE / (d / 2)), OV = s.over ?? .55, slant = (d / 2 + OV) / Math.cos(th);
  let lift = 0;
  [1, -1].forEach(sd => { const p = new THREE.Group(); p.position.set(0, H - OV * Math.tan(th), sd * (d / 2 + OV)); p.rotation.y = sd > 0 ? 0 : Math.PI; const q = new THREE.Group(); q.rotation.x = -(Math.PI / 2 - th); p.add(q); g.add(p); lift = slopePlane(q, w + .8, w + .8, slant, s) });
  const ridge = card(rect(-w / 2 - .45, -.17, w + .9, .34), s.roof2, .1); ridge.rotation.x = -Math.PI / 2; ridge.position.set(0, H + RISE + lift / Math.cos(th) + .1, 0); g.add(ridge);
}
function hip(B, w, d, H, s) {
  const g = new THREE.Group(); B.add(g); const p = s.pitch ?? .5, o = s.over ?? .6, m = Math.min(w, d), r = m / 2 + o, slant = r / Math.cos(p);
  [[w, d, 0], [d, w, Math.PI / 2], [w, d, Math.PI], [d, w, -Math.PI / 2]].forEach(([Ls, Lp, ry]) => {
    const side = new THREE.Group(); side.rotation.y = ry; g.add(side);
    const pl = new THREE.Group(); pl.position.set(0, H - o * Math.tan(p), Lp / 2 + o); pl.rotation.x = -(Math.PI / 2 - p); side.add(pl);
    slopePlane(pl, Ls + 2 * o, Math.max(0, Ls - m), slant, s);
    if (s.eaveC) put(side, card(rect(-Ls / 2 - o, -.3, Ls + 2 * o, .3), s.eaveC, .1, .3), 0, H - o * Math.tan(p), Lp / 2 + o + .05);
  });
  if (w !== d) { const L = Math.abs(w - d), rg = card(rect(-L / 2 - .2, -.17, L + .4, .34), s.roof2, .1); rg.rotation.x = -Math.PI / 2; if (d > w) rg.rotation.z = Math.PI / 2; rg.position.y = H + (m / 2) * Math.tan(p) + .25; g.add(rg) }
}
function mansard(B, w, d, H, s, bays) {
  const g = new THREE.Group(); B.add(g); const mh = s.mh ?? 3, back = 1.2, a = Math.atan(back / mh), slant = Math.hypot(mh, back);
  [[w, d, 0, bays[0]], [d, w, Math.PI / 2, bays[1]], [w, d, Math.PI, bays[0]], [d, w, -Math.PI / 2, bays[1]]].forEach(([Ls, Lp, ry, nb]) => {
    const side = new THREE.Group(); side.rotation.y = ry; g.add(side);
    const pl = new THREE.Group(); pl.position.set(0, H + .1, Lp / 2 - .05); pl.rotation.x = -a; side.add(pl);
    slopePlane(pl, Ls + .1, Ls - 2 * back, slant, s, .12);
    for (let j = 0; j < nb; j++) {                                                     // dormers: a framed window, a pediment or a hood, cheeks
      const cx = -Ls / 2 + (j + .5) * Ls / nb; if (Math.abs(cx) > Ls / 2 - back - .5) continue;
      const dg = new THREE.Group(); dg.position.set(cx, H + .3, Lp / 2 - .35); side.add(dg); const dh = 1.9, dw = 1.3;
      const fr = (s.dormArch ? archShape : rect)(-dw / 2, 0, dw, dh); fr.holes.push((s.dormArch ? archHole : hole)(-.4, .25, .8, dh - .55)); put(dg, card(fr, s.trim));
      put(dg, card((s.dormArch ? archShape : rect)(-.4, .25, .8, dh - .55), GLASS), 0, 0, -.1); put(dg, card(rect(-.035, .25, .07, dh - .7), FRAME), 0, 0, -.05);
      if (!s.dormArch) { const tri = new THREE.Shape(); tri.moveTo(-dw / 2 - .15, dh); tri.lineTo(dw / 2 + .15, dh); tri.lineTo(0, dh + .5); tri.closePath(); put(dg, card(tri, s.trim, .12), 0, 0, .1) }
      else put(dg, card(disc(.14), s.trim, .1), 0, dh + .12, .12);
      [-1, 1].forEach(sd => { const tri = new THREE.Shape(); tri.moveTo(0, 0); tri.lineTo(0, dh); tri.lineTo(-dh * back / mh - .4, dh); tri.closePath(); const c = card(tri, s.roofC); c.rotation.y = -Math.PI / 2; c.position.set(sd * dw / 2, 0, 0); dg.add(c) });
    }
    put(side, card(rect(-Ls / 2 + back, -.12, Ls - 2 * back, .24), s.ridgeC || s.roof2, .1), 0, H + mh + .15, Lp / 2 - back);
  });
  const lid = card(rect(-w / 2 + back, -d / 2 + back, w - 2 * back, d - 2 * back), s.roof2, .1); lid.rotation.x = -Math.PI / 2; lid.position.set(0, H + mh + .1, 0); g.add(lid);
  if (V2) zinc(g, -w / 2 + back, -d / 2 + back, w - 2 * back, d - 2 * back, H + mh + .1, s.roof2);
}
// ?face=v2 roofs that are not tile (Kyle, 2026-12-14: "push the layering on all the roofs that don't have tile"): flat roofs are
// paved in two tones of slab with a raised walkway, vents and a stair hut; mansard tops are zinc with standing seams and a skylight
function bx(par, x, y, z, sx, sy, sz, col) { const m = new THREE.Mesh(BOX, face(col)); m.scale.set(sx, sy, sz); m.position.set(x + jit(.02), y + sy / 2, z + jit(.02)); m.castShadow = m.receiveShadow = true; par.add(m); return m }
function roofDeck(B, w, d, H, col, R, s) {
  const P = 1.5, y = H + .03, a = tint(col, .03), b = tint(col, -.035);
  for (let x = -w / 2 + .45; x < w / 2 - .5; x += P) for (let z = -d / 2 + .45; z < d / 2 - .5; z += P) {
    const sx = Math.min(P - .12, w / 2 - .45 - x), sz = Math.min(P - .12, d / 2 - .45 - z); if (sx < .3 || sz < .3) continue;
    if (R && x + sx > w / 2 - R && z + sz > d / 2 - R && Math.hypot(x + sx - (w / 2 - R), z + sz - (d / 2 - R)) > R - .5) continue;
    bx(B, x + sx / 2, y, z + sz / 2, sx, .07 + rnd() * .03, sz, (Math.round(x / P) + Math.round(z / P)) % 2 ? a : b) }
  if (w * d > 50) { const hx = -w / 2 + 2.2, hz = -d / 2 + 2;                                   // the stair hut: walls, a proud cap, a door
    bx(B, hx, y, hz, 2.6, 2.3, 2.4, s.trim || '#efe9dd'); bx(B, hx, y + 2.3, hz, 3, .18, 2.8, tint(s.trim || '#efe9dd', -.06)); bx(B, hx + .3, y, hz + 1.21, .9, 1.9, .06, '#6b6159') }
  for (let k = 0, n = Math.round(w * d / 40); k < n; k++) { const vx = jit(w / 2 - 1.5), vz = jit(d / 2 - 1.5);   // vents and boxes
    if (rnd() < .5) { bx(B, vx, y, vz, .9, .5, .7, '#d9d5cd'); bx(B, vx, y + .5, vz, 1, .07, .8, '#c4bfb6') } else { bx(B, vx, y, vz, .4, .7, .4, '#b8b2a8'); bx(B, vx, y + .7, vz, .6, .08, .6, '#cfc9bf') } }
}
function zinc(B, x0, z0, W, D, y, col) {                           // a zinc deck: a pale sheet, standing seams, an edge roll and a skylight
  for (let x = x0 + .3; x < x0 + W - .2; x += .55) bx(B, x, y, z0 + D / 2, .06, .09, D - .2, tint(col, .07));
  [z0 + .05, z0 + D - .05].forEach(z => bx(B, x0 + W / 2, y, z, W, .14, .14, tint(col, -.06)));
  if (W > 4 && D > 3) { bx(B, x0 + W * .3, y, z0 + D / 2, 1.8, .35, 1.2, tint(col, .1)); bx(B, x0 + W * .3, y + .35, z0 + D / 2, 1.5, .06, .9, GLASS) }
}
function chimney(B, x, y, z, s, h = 1.9) {
  const c = new THREE.Mesh(new THREE.BoxGeometry(.6, h, .6), face(s.side || s.wall)); c.castShadow = c.receiveShadow = true; c.position.set(x, y + h / 2, z); B.add(c);
  const cap = new THREE.Mesh(new THREE.BoxGeometry(.8, .1, .8), face(s.trim)); cap.castShadow = true; cap.position.set(x, y + h + .05, z); B.add(cap);
}

// ---------- a building on w x d, centred, front facing +z
// a footprint with its front-right corner rounded (radius R), in plan coordinates (x, -z) for cards laid flat
function plan(w, d, R) {
  const s = new THREE.Shape(); s.moveTo(-w / 2, -d / 2); s.lineTo(w / 2 - (R ? R : 0), -d / 2);
  if (R) s.absarc(w / 2 - R, -d / 2 + R, R, -Math.PI / 2, 0, false); s.lineTo(w / 2, d / 2); s.lineTo(-w / 2, d / 2); s.closePath(); return s;
}
function slabFromPlan(shape, h, col) { const g = new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false, curveSegments: 8 }); g.rotateX(-Math.PI / 2); const m = new THREE.Mesh(g, face(col)); m.castShadow = m.receiveShadow = true; return m }
// a dome as a paper globe: gores, each a column of tile rows following the curve; a lantern and a finial on top
function pavilion(par, x, y, h, W, s, z = 0) {                          // the square tower a dome stands on, rising through the mansard
  const g = new THREE.Group(); g.position.set(x, y, z); par.add(g);
  const core = new THREE.Mesh(new THREE.BoxGeometry(W - .2, h, W - .2), face(s.wall)); core.position.y = h / 2; core.castShadow = core.receiveShadow = true; g.add(core);
  for (let k = 0; k < 4; k++) { const f = new THREE.Group(); f.rotation.y = k * Math.PI / 2; g.add(f); const fr = new THREE.Group(); fr.position.z = W / 2; f.add(fr);
    const sh = rect(-W / 2, 0, W, h); sh.holes.push(archHole(-.55, .5, 1.1, 1.8)); put(fr, card(sh, s.wall));
    put(fr, card(archShape(-.55, .5, 1.1, 1.8), '#4b423b', .02), 0, 0, -.2); put(fr, card(ringS(-.55, .5, 1.1, 1.8, .14, true), s.trim, .08), 0, 0, T + .08);
    put(fr, card(rect(-W / 2 - .15, h - .35, W + .3, .35), s.trim, .25), 0, 0, .3); [-1, 1].forEach(sd => put(fr, card(rect(sd * W / 2 - (sd > 0 ? .4 : 0), 0, .4, h - .35), s.trim, .12), 0, 0, T + .12)) }
}
function dome(par, x, y, z, R, h, c = {}) {
  const dm = new THREE.Group(); dm.position.set(x, y, z); par.add(dm); const N = c.n || 10, K = 5;
  const drum = new THREE.Mesh(new THREE.CylinderGeometry(R + .1, R + .1, c.drum ?? .6, 16), face(c.drumC || '#f6f1e6')); drum.position.y = (c.drum ?? .6) / 2; drum.castShadow = drum.receiveShadow = true; dm.add(drum);
  const y0 = c.drum ?? .6, prof = Array.from({ length: K + 1 }, (_, k) => { const a = k / K * Math.PI / 2 * .92; return [R * Math.cos(a), y0 + h * Math.sin(a) / Math.sin(Math.PI / 2 * .92)] });
  for (let i = 0; i < N; i++) { const g = new THREE.Group(); g.rotation.y = (i + .5) / N * Math.PI * 2; dm.add(g); const hf = Math.PI / N;
    for (let k = 0; k < K; k++) { const [r0, a0] = prof[k], [r1, a1] = prof[k + 1], ap0 = r0 * Math.cos(hf), ap1 = r1 * Math.cos(hf), w0 = r0 * Math.sin(hf), w1 = r1 * Math.sin(hf), Lg = Math.hypot(ap0 - ap1, a1 - a0);
      const m = card(tileRow(2 * w0 + .02, 2 * w1 + .02, Lg + .02, .1), i % 2 ? (c.a || '#8f979e') : (c.b || '#7f878e'), .04, .3); m.position.set(0, a0, ap0); m.rotation.x = -Math.atan2(ap0 - ap1, a1 - a0); g.add(m) } }
  const top = prof[K][1], ln = new THREE.Mesh(new THREE.CylinderGeometry(R * .22, R * .26, R * .5, 8), face(c.lantern || '#f6f1e6')); ln.position.y = top + R * .2; ln.castShadow = true; dm.add(ln);
  const cp = new THREE.Mesh(new THREE.ConeGeometry(R * .28, R * .4, 8), face(c.a || '#8f979e')); cp.position.y = top + R * .6; cp.castShadow = true; dm.add(cp);
  const fin = new THREE.Mesh(new THREE.SphereGeometry(.12, 8, 6), face('#c9a54a')); fin.position.y = top + R * .85; dm.add(fin);
  return dm;
}
// what each part of a building is, from its colour, so each can carry its own paper or paint (Kyle, 2026-12-14):
// walls painted, the ground floor like stone, trim crisp card, shutters and woodwork brushed, roofs rough
const ROLE_KEYS = [['trim', ['trim', 'surround', 'pilD', 'eaveC', 'dormArch']], ['shut', ['shut', 'wood', 'shopC']], ['roof', ['roofC', 'roof2', 'ridgeC', 'terrace']], ['wall', ['wall', 'side']]];
function tagRoles(B, s) {
  const by = new Map(); ROLE_KEYS.forEach(([role, keys]) => keys.forEach(k => { if (typeof s[k] === 'string' && s[k][0] === '#') by.set(tone(s[k]).getHex(), role) }));
  if (s.terrace === undefined) by.set(tone('#d8cdb8').getHex(), 'roof');
  B.updateMatrixWorld(true); const v = new THREE.Vector3();
  B.traverse(o => { if (!o.isMesh) return; const m0 = Array.isArray(o.material) ? o.material[0] : o.material; if (!m0?.color) return; let r = by.get(m0.color.getHex());
    if (!r) { let best = .03; by.forEach((role, hex) => { const c = new THREE.Color(hex), d = (c.r - m0.color.r) ** 2 + (c.g - m0.color.g) ** 2 + (c.b - m0.color.b) ** 2; if (d < best) { best = d; r = role } }) }   // shades of a colour (stone courses, panels) count as it
    if (!r) return;
    if (r === 'wall') { const g = o.geometry; if (!g.boundingBox) g.computeBoundingBox(); g.boundingBox.getCenter(v); v.applyMatrix4(o.matrixWorld); if (v.y < s.G) r = 'ground' }
    o.userData.role = r });
}
export function building(s) {
  const B = new THREE.Group(), { w, d } = s, H = s.G + s.n * s.F, sb = s.sbays ?? Math.max(1, Math.round(s.bays * d / w));
  const R = s.corner || 0;
  const ci = V2 ? .6 : .3, core = R ? slabFromPlan(plan(w - ci, d - ci, R - ci / 2), H, DARK) : new THREE.Mesh(new THREE.BoxGeometry(w - ci, H, d - ci), face(DARK));   // v2 openings are deeper, so the core sits further back if (!R) core.position.y = H / 2; B.add(core);
  if (s.ground === 'arcade') {                                                      // the arcade: the shop wall set back, a shaded ceiling
    core.scale.y = (H - s.G) / H; core.position.y = s.G + (H - s.G) / 2;
    const low = new THREE.Mesh(new THREE.BoxGeometry(w - .3, s.G, d - 2.9), face(DARK)); low.position.set(0, s.G / 2, -1.3); B.add(low);
    const bw = new THREE.Group(); bw.position.z = d / 2 - 2.6; B.add(bw); put(bw, card(rect(-w / 2 + .1, 0, w - .2, s.G), mix(s.wall, DARK, .3)));
    for (let k = 0; k < s.bays; k++) { const cx = -w / 2 + (k + .5) * w / s.bays; shop(bw, s, cx - .8, 1.6, 2.3, null) }
    const ceil = card(rect(-w / 2, 0, w, 2.6), mix(s.wall, DARK, .4)); ceil.rotation.x = Math.PI / 2; ceil.position.set(0, s.G - .05, d / 2 - 2.6); B.add(ceil);
  }
  const ridgeZ = s.roof === 'gableZ', peakF = ridgeZ ? (s.rise ?? w * .27) : 0, peakS = s.roof === 'gable' ? (s.rise ?? d * .27) : 0;
  const sides = s.sides || [1, 1, 0, 1];
  [[w - R, s.bays, 0, -R / 2, d / 2, peakF], [d - R, sb, Math.PI / 2, w / 2, -R / 2, peakS], [w, s.bays, Math.PI, 0, -d / 2, peakF], [d, sb, -Math.PI / 2, -w / 2, 0, peakS]].forEach(([L, n, ry, x, z, pk], i) => {
    let g;
    if (sides[i]) g = facade(L, s, { bays: n, front: i === 0, peak: pk });
    else { g = new THREE.Group(); const sh = new THREE.Shape(); sh.moveTo(-L / 2, 0); sh.lineTo(L / 2, 0); sh.lineTo(L / 2, H); if (pk) sh.lineTo(0, H + pk); sh.lineTo(-L / 2, H); sh.closePath(); put(g, card(sh, mix(s.side || s.wall, DARK, .06))); put(g, card(rect(-L / 2, 0, L, .5), STONE, .1), 0, 0, .1) }
    if (V2 && !sides[i] && H > 6) blankDecor(g, L, H, s);
    g.rotation.y = ry; g.position.set(x, 0, z); B.add(g);
  });
  if (R) {                                                                          // the rounded corner: flat facets, one window wide
    const N = s.cornerN || 3, da = Math.PI / 2 / N, fw = 2 * R * Math.sin(da / 2) + .02, ap = R * Math.cos(da / 2);
    for (let i = 0; i < N; i++) { const phi = (i + .5) * da, g = facade(fw, { ...s, bw: null, skip: null, long: (s.long || []).filter(k => s.cornerLong) }, { bays: 1, front: false, gk: s.cornerGround || 'win', noQuoins: true });
      g.position.set(w / 2 - R + ap * Math.cos(phi), 0, d / 2 - R + ap * Math.sin(phi)); g.rotation.y = Math.atan2(Math.cos(phi), Math.sin(phi)); B.add(g) }
    if (s.cornerDome) { const cx = w / 2 - R, cz = d / 2 - R, rh = 2.4;                // a rotunda carries the rounded corner up through the roof, the dome on it
      const rt = new THREE.Mesh(new THREE.CylinderGeometry(R - .05, R - .05, rh, 24, 1, false, 0, Math.PI * 2), face(s.wall)); rt.position.set(cx, H + rh / 2, cz); rt.castShadow = rt.receiveShadow = true; B.add(rt);
      for (let k = 0; k < 6; k++) { const a = -Math.PI * .05 + k * Math.PI * .55 / 5 + Math.PI * .02, wn = card(archShape(-.35, 0, .7, 1.4), '#4b423b', .02); wn.position.set(cx + Math.sin(a) * (R + .01), H + .5, cz + Math.cos(a) * (R + .01)); wn.rotation.y = a; B.add(wn) }
      [[0, .3], [rh - .3, .3]].forEach(([y, hh]) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(R + .15, R + .15, hh, 24), face(s.trim)); m.position.set(cx, H + y + hh / 2, cz); m.castShadow = m.receiveShadow = true; B.add(m) });
      dome(B, cx, H + rh, cz, R * .92, R * 1.05, { ...s.cornerDome, drum: .3, drumC: s.trim }) }
  }
  if (s.roof === 'gable') gable(B, w, d, H, s);
  if (ridgeZ) gable(B, w, d, H, s, 'z');
  if (s.roof === 'hip') hip(B, w, d, H, s);
  if (s.roof === 'mansard') mansard(B, w, d, H, s, [s.bays, sb]);
  if (s.roof === 'flat') { const r = card(R ? plan(w, d, R) : rect(-w / 2, -d / 2, w, d), s.terrace || '#d8cdb8', .1); r.rotation.x = -Math.PI / 2; r.position.set(0, H + .02, 0); B.add(r) }
  if (s.roof === 'flat' && V2) roofDeck(B, w, d, H, s.terrace || '#d8cdb8', R, s);
  (s.chimneys || []).forEach(([x, z, y = 0]) => chimney(B, x * w / 2, H + y, z * d / 2, s));
  if (s.after) s.after(B, H, s);
  tagRoles(B, s);
  return B;
}

// ---------- the types: compact, like the paper house; three colourings each
const TILE = { roofC: '#c0603b', roof2: '#b05332' }, SLATE = { roofC: '#8f979e', roof2: '#7a8289' };
const GREEN = '#5b8a5c', SAGE = '#8ea36a', GREYB = '#9fb0b5', BLUEG = '#6f8f9e';
const V = (base, list) => list.map(o => ({ ...base, ...o }));
export function palm(par, x, z, h) {               // a Canary palm in card: a ringed trunk that leans a little, a full crown of arching, serrated fronds
  const p = new THREE.Group(); p.position.set(x, 0, z); p.rotation.y = rnd() * 6; par.add(p);
  const lean = jit(.35), segs = Math.round(h / .45);
  for (let k = 0; k < segs; k++) { const t = k / segs, r = .32 - t * .1, y = k * h / segs, c = k % 2 ? '#8b6a47' : '#7a5c3d';     // stacked rings, a scale for each leaf scar
    const m = new THREE.Mesh(new THREE.CylinderGeometry(r * .92, r, h / segs * 1.05, 9), face(c)); m.position.set(lean * t * t * h * .15, y + h / segs / 2, 0); m.castShadow = m.receiveShadow = true; p.add(m) }
  const top = new THREE.Vector3(lean * h * .15, h, 0), N = 13;
  const frond = (len, droop, wd) => { const sh = new THREE.Shape(), n = 9, pts = [];             // a feather of soft, rounded leaflets
    for (let i = 0; i <= n; i++) { const t = i / n; pts.push([t * len, Math.sin(t * Math.PI * .8) * len * .2 - t * t * droop]) }
    sh.moveTo(0, .04);
    for (let i = 1; i <= n; i++) { const [px, py] = pts[i], [qx, qy] = pts[i - 1], w = wd * Math.sin(i / n * Math.PI * .95) + .06; sh.quadraticCurveTo((px + qx) / 2 - .1, (py + qy) / 2 + w * 1.15, px, py + .04) }
    for (let i = n; i >= 1; i--) { const [px, py] = pts[i - 1], [qx, qy] = pts[i], w = wd * .85 * Math.sin(i / n * Math.PI * .95) + .05; sh.quadraticCurveTo((px + qx) / 2 - .1, (py + qy) / 2 - w * 1.15, px, py - .04) }
    sh.closePath(); return sh };
  for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2 + jit(.2), up = i % 3 === 0, g = new THREE.Group(); g.position.copy(top); g.rotation.y = a; p.add(g);
    const len = 2.6 + rnd() * .8, dr = up ? .6 : 1.8;
    const m = card(frond(len, dr, .55), ['#4f8a42', '#5a9449', '#477f3c'][i % 3], .05, .5); m.rotation.z = up ? .5 : .05; g.add(m);          // a darker underlayer,
    const m2 = card(frond(len * .9, dr * .9, .36), ['#6fab56', '#7cb862', '#66a350'][i % 3], .04, .5); m2.rotation.z = m.rotation.z; m2.position.set(.08, .04, .07); g.add(m2) }   // a lighter one on top
  const crown = new THREE.Mesh(new THREE.SphereGeometry(.42, 10, 8), face('#6d8a3f')); crown.position.copy(top); p.add(crown);
  for (let k = 0; k < 3; k++) { const d = new THREE.Mesh(new THREE.SphereGeometry(.16, 6, 5), face('#d98a2b')); d.position.set(top.x + jit(.3), h - .35 - rnd() * .2, jit(.3)); p.add(d) }   // dates
}
export const TYPES = {
  vieux: { gap: 0, label: 'Vieux-Nice house', street: 'RUE DROITE', vars: V({ w: 7, d: 5, G: 3.4, F: 2.8, n: 3, bays: 3, sbays: 2, ww: .9, wh: 1.75, trim: '#f3e6c7', shut: GREEN, ground: 'shop', rustic: true, quoins: true, roof: 'gable', rise: 1.25, ...TILE, balc: [0] }, [
    { wall: '#e3a14c', side: '#dc9846', awn: ['#b8362f'], chimneys: [[.5, -.25]] },
    { wall: '#c8553d', side: '#bd4f39', trim: '#f1d6b0', shut: SAGE, n: 4, awn: ['#2f6f8f'], doorAt: 2, balc: [1], chimneys: [[-.4, .2]] },
    { wall: '#e8c25a', side: '#ddb752', trim: '#fbf1d6', ground: 'door', balc: [], iron: [0], chimneys: [[.3, -.2]] },
  ]) },
  sarde: { gap: 0, label: 'Arcaded block (port, Garibaldi)', street: 'PLACE GARIBALDI', vars: V({ w: 10, d: 7, G: 4.2, F: 2.9, n: 3, bays: 4, sbays: 3, ww: .9, wh: 1.7, shut: GREEN, ground: 'arcade', gw: 2, pil: true, genoise: true, roof: 'hip', pitch: .42, over: .5, ...TILE, iron: [0] }, [
    { wall: '#e0a64a', trim: '#f3dcaa', chimneys: [[.4, 0]] },
    { wall: '#e6b862', trim: '#f8e8c4', shut: SAGE, chimneys: [[-.4, .1]] },
    { wall: '#e49478', trim: '#f8ddc8', chimneys: [[.2, -.2]] },
  ]) },
  belle: { gap: 3, label: 'Belle Époque block', street: 'AVENUE JEAN MÉDECIN', vars: V({ w: 10, d: 8, G: 3.8, F: 2.9, n: 4, bays: 4, sbays: 3, ww: 1, wh: 1.9, surround: 'stone', shut: GREYB, ground: 'shop', gw: 1.9, rustic: true, long: [0, 3], longDepth: .6, iron: [1, 2], cornice: true, roof: 'mansard', ...SLATE }, [
    { wall: '#efe5cf', trim: '#fbf6ea', awn: ['#2f5d7c', '#8a3b30'], chimneys: [[.6, .3, 3]] },
    { wall: '#f1dea8', trim: '#fbf3dc', shut: '#b9b3a6', awn: ['#a8472f'], dormArch: true, chimneys: [[-.6, .3, 3]] },
    { wall: '#efbfac', trim: '#fbeee6', shut: '#d9d4c8', awn: ['#3f6b4a'], chimneys: [[.6, -.3, 3]] },
  ]) },
  deco: { gap: 3, label: 'Art Deco block', street: 'BOULEVARD VICTOR HUGO', vars: [0, 1, 2].map(v => ({ w: 9, d: 7, G: 3.8, F: 2.8, n: 5, bays: 3, sbays: 2, ww: 1.2, wh: 1.6, surround: 'deco', ground: 'glass', gw: 2.2, roof: 'flat', parapet: 'plain', iron: [1, 2, 3, 4], wall: ['#efe4cc', '#e9d3b0', '#f6f4ee'][v], trim: ['#f8f1e2', '#f6e8cf', '#ffffff'][v], awn: [['#c0582e'], ['#2f6f73'], ['#9b3a3a']][v],
    skip: (j, i, front) => front && j === 1,
    extra: (f, L, xs, H, s) => {                                      // the bow window: five flat facets, a cap, a stepped crown, flutes
      const R = 1.7, N = 5, y0 = 3.8, col = s.wall, tr = s.trim;
      for (let i = 0; i < N; i++) { const phi = Math.PI - (i + .5) * Math.PI / N, fw = 2 * R * Math.sin(Math.PI / N / 2) + .04, ap = R * Math.cos(Math.PI / N / 2), g = new THREE.Group();
        g.position.set(ap * Math.cos(phi), 0, ap * Math.sin(phi)); g.rotation.y = Math.atan2(Math.cos(phi), Math.sin(phi)); f.add(g);
        const s = rect(-fw / 2, y0, fw, H - y0); for (let k = 0; k < 5; k++) s.holes.push(hole(-fw / 2 + .15, y0 + .55 + k * 2.8, fw - .3, 1.6)); put(g, card(s, col));
        for (let k = 0; k < 5; k++) { put(g, card(rect(-fw / 2 + .15, y0 + .55 + k * 2.8, fw - .3, 1.6), GLASS), 0, 0, -.1); put(g, card(rect(-.03, y0 + .55 + k * 2.8, .06, 1.6), FRAME), 0, 0, -.05); put(g, card(rect(-fw / 2, y0 + .3 + k * 2.8, fw, .14), tr, .1), 0, 0, .1) } }
      const cap = new THREE.Shape(); cap.absarc(0, 0, R + .25, 0, Math.PI, false); cap.closePath(); const c = card(cap, tr, .25); c.rotation.x = -Math.PI / 2; c.position.set(0, H + .25, 0); f.add(c);
      [[4.2, 1.5], [3, 2.3], [1.8, 3]].forEach(([w, h], k) => put(f, card(rect(-w / 2, H, w, h), tr, .25), 0, 0, -.1 - k * .3));
      [-1, 1].forEach(sd => { for (let k = 0; k < 3; k++) put(f, card(rect(sd * (R + .45 + k * .28) - .07, 4.4, .14, H - 4.9), tr, .1), 0, 0, .12) });
    } })) },
  modern: { gap: 3, label: 'Modern block (1960-80)', street: 'AVENUE DE LA CALIFORNIE', vars: [0, 1, 2].map(v => ({ w: 12, d: 8, G: 3.4, F: 2.7, n: 6, bays: 4, sbays: 3, ww: 2, wh: 1.6, surround: 'none', ground: 'glass', gw: 2.4, roof: 'flat', parapet: 'plain', bands: false, long: [1, 2, 3, 4, 5], longDepth: 1.2, solid: ['#f7f5f0', '#f4f2ec', '#fbf6ea'][v], wall: ['#e8e2d6', '#d9d4ca', '#efe2c4'][v], trim: '#f7f5f0', plinth: '#a9a39a', terrace: '#cfc8bc', awn: [['#d0742f', '#2f6f8f'], ['#3f7a4f'], ['#b23a30', '#e0a73a']][v],
    extra: (f, L, xs, H, s) => { const A = s.awn; for (let i = 1; i < 6; i++) xs.forEach((cx, j) => { if (rnd() < .4) awning(f, cx - 1.2, 3.4 + i * 2.7 + 2.45, 2.4, A[(i + j) % A.length], .9) }) } })) },
  villa: { gap: 5, label: 'Villa (Cimiez, Mont Boron)', street: 'BOULEVARD DE CIMIEZ', vars: [0, 1, 2].map(v => ({ w: 9, d: 8, G: 3.6, F: 3.2, n: 2, bays: 3, sbays: 3, ww: .95, wh: 1.9, surround: 'stone', shut: [GREEN, '#a7b7a0', BLUEG][v], wall: ['#f6f3ea', '#f3e3b8', '#f2cdbd'][v], trim: '#ffffff', ground: 'door', doorC: ['#4f6b45', '#6a4a32', '#4d6470'][v], arch: i => i === 0, iron: [0], roof: 'hip', pitch: .45, over: 1, eaveC: '#fbf8f1', brackets: true, quoins: true, ...TILE, chimneys: [[.4, .2, 1]],
    after: (B, H) => {                                                 // a terrace in front with a balustrade and steps, palms
      const tz = card(rect(-4.5, 0, 9, 2.6), '#e6dccb', .5); tz.rotation.x = -Math.PI / 2; tz.position.set(0, .5, 4 + 2.6); B.add(tz);
      put(B, card(balustrade(3.3, .9), '#ffffff', .07), -4.5, .5, 6.6); put(B, card(balustrade(3.3, .9), '#ffffff', .07), 1.2, .5, 6.6);
      for (let k = 0; k < 3; k++) { const st = card(rect(-1.2, 0, 2.4, .35), '#ece4d6', .17); st.rotation.x = -Math.PI / 2; st.position.set(0, .5 - (k + 1) * .17, 6.6 + .35 * (k + 1)); B.add(st) }
      palm(B, -6, 5, 7 + v); palm(B, 6.2, 3, 8 - v);
    } })) },
  terrace: { gap: 2, label: 'Low terrace (Ponchettes)', street: 'QUAI DES ÉTATS-UNIS', vars: [0, 1, 2].map(v => ({ w: 12, d: 6, G: 3.8, F: 2.9, n: 1, bays: 5, sbays: 2, ww: .85, wh: 1.6, wall: ['#e8c25a', '#e0a64a', '#d9b48a'][v], trim: '#f8ecd0', shut: [GREEN, GREEN, SAGE][v], ground: 'arches', gw: 1.7, doorC: ['#5b4632', '#3f5a3a', '#4a3a2c'][v], roof: 'flat', parapet: 'balus', terrace: '#dccfb8' })) },
  chapel: { gap: 4, label: 'Chapel', street: 'RUE DE LA PRÉFECTURE', vars: [0, 1, 2].map(v => ({ w: 9, d: 13, G: 6.5, F: 4.5, n: 1, bays: 3, sbays: 4, ww: 1.3, wh: 2.8, surround: 'stone', wall: ['#ecc777', '#e9b4a0', '#f1e6cf'][v], trim: ['#fbf0d6', '#fbe6dc', '#ffffff'][v], ground: 'door', doorOnly: true, doorW: 2, doorH: 3.8, doorC: '#5a3f2c', sideGround: 'none', arch: () => true, roof: 'gableZ', rise: 3, over: .3, oculus: true, pil: true, pil0: true, pilD: .22, cornice: true, ...TILE,
    after: (B, H, s) => {
      const tr = s.trim, wl = s.wall;
      const fr = new THREE.Group(); fr.position.z = 6.5; B.add(fr);                              // raking cornices, a cross, a portal
      const R = 3, half = 4.8;
      [-1, 1].forEach(sd => { const m = card(rect(0, -.12, Math.hypot(half, R) + .1, .3), tr, .3); m.position.set(sd * half, H, .3); m.rotation.z = sd > 0 ? Math.PI - Math.atan2(R, half) : Math.atan2(R, half); fr.add(m) });
      put(fr, card(rect(-.06, H + R + .1, .12, 1.3), IRON, .1), 0, 0, .1); put(fr, card(rect(-.4, H + R + .85, .8, .12), IRON, .1), 0, 0, .1);
      [-1, 1].forEach(sd => put(fr, card(rect(sd * 1.35 - .22, .5, .44, 4.2), tr, .3), 0, 0, .3)); put(fr, card(rect(-1.8, 4.7, 3.6, .4), tr, .4), 0, 0, .4);
      [-1, 1].forEach(sd => { const pd = new THREE.Shape(); pd.moveTo(0, 0); pd.lineTo(sd * 1.5, 0); pd.lineTo(sd * .4, .7); pd.lineTo(0, .7); pd.closePath(); put(fr, card(pd, tr, .3), sd * .4, 5.1, .32) });
      const bt = new THREE.Group(); bt.position.set(3.2, 0, -5); B.add(bt); const th = H + 6.5;          // bell tower with a tiled dome
      const tw = new THREE.Mesh(new THREE.BoxGeometry(3, th, 3), face(wl)); tw.position.y = th / 2; tw.castShadow = tw.receiveShadow = true; bt.add(tw);
      for (let k = 0; k < 4; k++) { const fc = new THREE.Group(); fc.rotation.y = k * Math.PI / 2; bt.add(fc); const q = new THREE.Group(); q.position.z = 1.52; fc.add(q);
        const s = rect(-1.55, th - 3.2, 3.1, 3.2); s.holes.push(archHole(-.6, th - 2.7, 1.2, 2.2)); put(q, card(s, wl), 0, 0, .04); put(q, card(archShape(-.6, th - 2.7, 1.2, 2.2), DARK), 0, 0, -.15);
        put(q, card(ringS(-.6, th - 2.7, 1.2, 2.2, .14, true), tr), 0, 0, .08); put(q, card(rect(-1.7, th - .3, 3.4, .3), tr, .3), 0, 0, .33); put(q, card(rect(-1.65, th - 3.5, 3.3, .25), tr, .2), 0, 0, .26);
        quoins(q, { trim: tr }, -1.55, 1, th - 3.6); quoins(q, { trim: tr }, 1.55, -1, th - 3.6) }
      const dm = new THREE.Group(); dm.position.set(0, th, 0); bt.add(dm);
      const N = 8, prof = [[1.9, 0], [1.8, .7], [1.5, 1.35], [1.05, 1.8], [.45, 2.05]];
      for (let i = 0; i < N; i++) { const g = new THREE.Group(); g.rotation.y = (i + .5) / N * Math.PI * 2; dm.add(g); const hf = Math.PI / N;
        for (let k = 0; k < prof.length - 1; k++) { const [r0, y0] = prof[k], [r1, y1] = prof[k + 1], ap0 = r0 * Math.cos(hf), ap1 = r1 * Math.cos(hf), w0 = r0 * Math.sin(hf), w1 = r1 * Math.sin(hf), Lg = Math.hypot(ap0 - ap1, y1 - y0);
          const m = card(tileRow(2 * w0 + .02, 2 * w1 + .02, Lg + .02, .12), i % 2 ? '#c0603b' : '#cf7350', .04, .3); m.position.set(0, y0, ap0); m.rotation.x = -Math.atan2(ap0 - ap1, y1 - y0); g.add(m) } }
      const ln = new THREE.Mesh(new THREE.CylinderGeometry(.4, .45, .9, 8), face(tr)); ln.position.y = 2.45; ln.castShadow = true; dm.add(ln);
      const cr = new THREE.Group(); cr.position.y = 2.9; dm.add(cr); put(cr, card(rect(-.05, 0, .1, 1.2), IRON, .1)); put(cr, card(rect(-.32, .75, .64, .1), IRON, .1));
    } })) },
};

// ---------- the rest of the catalog, and a fourth colouring for the first eight
const push = (k, o) => TYPES[k].vars.push({ ...TYPES[k].vars[0], ...o });
push('vieux', { wall: '#e9b49c', side: '#e0aa92', trim: '#fbeee0', shut: GREEN, n: 3, awn: ['#3f7a4f'], doorAt: 1, ground: 'shop', balc: [0], iron: [], chimneys: [[-.3, .2]] });
push('sarde', { wall: '#c4543a', trim: '#f4e9d8', shut: GREEN, chimneys: [[.3, .1]] });                   // the red of Place Masséna
push('belle', { wall: '#e6dccb', trim: '#f7f2e8', shut: '#c9c2b4', awn: ['#7a3b5a'], dormArch: true });
push('deco', { wall: '#f1dcc0', trim: '#fbf0e0', awn: ['#2f5d7c'] });
push('modern', { wall: '#e3e6e4', solid: '#f8f8f6', awn: ['#2f6f8f', '#e0a73a'] });
push('villa', { wall: '#f2e8c6', shut: SAGE, doorC: '#5a4a3a' });
push('terrace', { wall: '#e9a98e', shut: GREEN, doorC: '#4b3b30' });
push('chapel', { wall: '#f3d9a2', trim: '#fdf5e2' });
const where = { vieux: 'Vieux-Nice and the port slopes: narrow, tall, painted', sarde: 'Place Garibaldi, Place Masséna, the port, Rue de la République', belle: 'Jean Médecin, Victor Hugo, the Musiciens, Libération', deco: 'Carabacel, Victor Hugo, the Promenade, 1925-1939', modern: 'everywhere from 1960: Magnan, Saint-Roch, Riquier, the Promenade', villa: 'Cimiez, Mont Boron, Fabron, the Baumettes', terrace: 'Les Ponchettes, the Cours Saleya, low old rows', chapel: 'chapels and small churches' };
Object.entries(where).forEach(([k, v]) => TYPES[k].where = v);
const H4 = (k, base, list, more) => (TYPES[k] = { ...more, vars: V(base, list) });
// plain 19th-century blocks: painted, shutters, a hip roof with a génoise; the commonest building in Nice
H4('popular', { w: 9, d: 8, G: 3.5, F: 2.8, n: 4, bays: 3, sbays: 3, ww: .9, wh: 1.7, shut: GREEN, ground: 'shop', roof: 'hip', pitch: .4, over: .45, genoise: true, ...TILE, iron: [0, 1], doorAt: 1 }, [
  { wall: '#e7b07a', trim: '#f6e6c8', awn: ['#b8362f'], chimneys: [[.4, .2]] },
  { wall: '#e9a08a', trim: '#f8e0d4', awn: ['#2f6f8f'], chimneys: [[-.4, .2]] },
  { wall: '#efd9a0', trim: '#fbf2da', shut: SAGE, ground: 'door', chimneys: [[.3, -.2]] },
  { wall: '#d9c7b0', trim: '#f3ebdf', shut: BLUEG, awn: ['#3f7a4f'], chimneys: [[.4, .3]] },
], { gap: 0, label: 'Plain 19th-century block', street: 'RUE DE LA LIBÉRATION', where: 'Saint-Roch, Riquier, Libération, the port: the commonest building in Nice' });
// avenue corner blocks: the corner rounded, a dome on it, long balconies, a balustrade
H4('corner', { w: 12, d: 12, corner: 4, cornerN: 3, G: 4, F: 3, n: 5, bays: 3, sbays: 3, ww: 1, wh: 1.9, surround: 'stone', shut: GREYB, closed: .2, ground: 'shop', gw: 2, cornerGround: 'win', long: [0, 4], longDepth: .6, cornerLong: true, iron: [1, 2, 3], cornice: true, rustic: true, roof: 'flat', parapet: 'balus', terrace: '#cfc6b8' }, [
  { wall: '#efe5cf', trim: '#fbf6ea', awn: ['#2f5d7c'], cornerDome: { a: '#8f979e', b: '#7f878e' } },
  { wall: '#f1dea8', trim: '#fbf3dc', shut: '#b9b3a6', awn: ['#a8472f'], cornerDome: { a: '#5fae9c', b: '#4f9a89' } },
  { wall: '#efbfac', trim: '#fbeee6', shut: '#d9d4c8', awn: ['#3f6b4a'], cornerDome: { a: '#c0603b', b: '#b05332' } },
  { wall: '#f6f3ec', trim: '#ffffff', awn: ['#8a3b30'], cornerDome: { a: '#8f979e', b: '#7f878e' } },
], { gap: 4, label: 'Rounded-corner block', street: 'BOULEVARD VICTOR HUGO', where: 'corners on Jean Médecin, Victor Hugo, Gambetta, Dubouchage' });
// the palace hotels of the Promenade: long white fronts, glazed arches, a long balcony, a mansard with two domes, palms
H4('palace', { w: 22, d: 12, G: 5, F: 3.2, n: 5, bays: 7, sbays: 4, ww: 1.1, wh: 2.1, surround: 'stone', ground: 'arches', gw: 2, doorC: '#4a5560', long: [0], longDepth: 1, iron: [1, 2, 3], cornice: true, quoins: true, roof: 'mansard', mh: 3.2, ...SLATE,
  after: (B, H, s) => { [-1, 1].forEach(sd => { const ph = (s.mh ?? 3) + 2, px = sd * (s.w / 2 - 2.75), pz = s.d / 2 - 2.75; pavilion(B, px, H, ph, 5.5, s, pz); dome(B, px, H + ph, pz, 2.3, 2.7, { ...s.domeC, drum: .5, drumC: s.trim }) }); /* the domes stand on corner pavilions that carry the front up through the roof */ const mq = card(rect(-2.5, 0, 5, 2.2), IRON, .1); mq.rotation.x = -Math.PI / 2 + .1; mq.position.set(0, 4.6, s.d / 2 + 2.3); B.add(mq); [-8, 0, 8].forEach((x, i) => palm(B, x + 3, s.d / 2 + 3.5, 8 + i)) } }, [
  { wall: '#f7f5ef', trim: '#ffffff', domeC: { a: '#8f979e', b: '#7f878e' } },
  { wall: '#f1e7d2', trim: '#fbf6ea', roofC: '#eda89a', roof2: '#e39a8b', domeC: { a: '#eda89a', b: '#e39a8b' } },
  { wall: '#f0d2c4', trim: '#fbf0ea', domeC: { a: '#5fae9c', b: '#4f9a89' } },
  { wall: '#f2e2b0', trim: '#fbf4dc', domeC: { a: '#8f979e', b: '#7f878e' } },
], { gap: 4, label: 'Palace hotel (Promenade)', street: 'PROMENADE DES ANGLAIS', where: 'the Promenade des Anglais, Cimiez (the old palaces)' });
// taller blocks and offices: ribbons of windows, white bands, a plant room on the roof
H4('tower', { w: 14, d: 12, G: 4.2, F: 3, n: 11, bays: 5, sbays: 4, ww: 2.2, wh: 1.8, surround: 'none', ground: 'glass', gw: 2.3, roof: 'flat', parapet: 'plain', plinth: '#a9a39a',
  after: (B, H, s) => { const h = new THREE.Mesh(new THREE.BoxGeometry(5, 2.6, 4), face(s.trim)); h.position.set(-2, H + 1.3, -2); h.castShadow = h.receiveShadow = true; B.add(h);
    if (V2) { bx(B, -2, H + 2.6, -2, 5.6, .22, 4.6, tint(s.trim, -.07)); for (let k = 0; k < 5; k++) bx(B, -3.6 + k * .8, H + .9, .03, .5, 1.1, .08, tint(s.trim, -.18)) } } }, [
  { wall: '#e6e4df', trim: '#f7f6f2', terrace: '#cfc8bc' },
  { wall: '#c9d2d6', trim: '#eef1f2', terrace: '#c8c9c6' },
  { wall: '#e3d6bf', trim: '#f5eee0', terrace: '#d2c8b6' },
  { wall: '#cf9a7a', trim: '#f2e7dc', terrace: '#cdbfae' },
], { gap: 4, label: 'Tower and offices', street: 'BOULEVARD RENÉ CASSIN', where: 'Arenas, Nice Ouest, Saint-Isidore, the Palais de Justice side of the Paillon' });
// recent blocks: white render, glass balconies, timber panels, a set-back top floor
H4('contemporary', { w: 12, d: 10, G: 3.6, F: 3, n: 4, bays: 3, sbays: 3, ww: 2.2, wh: 2.1, surround: 'none', ground: 'glass', gw: 2.6, roof: 'flat', parapet: 'plain', bands: false, long: [0, 1, 2, 3], longDepth: 1.4, solid: '#bcd4d8',
  extra: (f, L, xs, H, s) => xs.forEach((cx, j) => { if (j % 2 === 0) for (let i = 0; i < s.n; i++) put(f, card(rect(cx + 1.25, s.G + i * s.F + .2, .7, 2.5), s.wood, .08), 0, 0, .1) }),
  after: (B, H, s) => { const p = building({ ...s, w: s.w - 4, d: s.d - 4, G: .3, n: 1, bays: 2, sbays: 2, ground: 'none', sideGround: 'none', noPlinth: true, long: [], extra: null, after: null }); p.position.set(-1, H, -1); B.add(p) } }, [
  { wall: '#f5f3ee', trim: '#ffffff', wood: '#b98a5a', terrace: '#d6d0c6' },
  { wall: '#e4e2dd', trim: '#f7f6f3', wood: '#a8774a', terrace: '#cbc6be' },
  { wall: '#ecdcc0', trim: '#faf3e6', wood: '#8f6a48', terrace: '#d2c6b2' },
  { wall: '#f5f3ee', trim: '#ffffff', wood: '#c9674a', terrace: '#d6d0c6' },
], { gap: 4, label: 'Contemporary block (2000-)', street: 'BOULEVARD DU MERCANTOUR', where: 'Nice Méridia, Arenas, Pasteur, new streets of the plain of the Var' });
// small houses: one storey over the ground, a hip roof, a garden wall with a gate and a tree
H4('pavillon', { w: 8, d: 7, G: 3.3, F: 3, n: 1, bays: 3, sbays: 2, ww: .9, wh: 1.6, shut: GREEN, ground: 'door', roof: 'hip', pitch: .45, over: .6, genoise: true, ...TILE, chimneys: [[.4, -.2]],
  after: (B, H, s) => {
    const wl = new THREE.Group(); wl.position.z = s.d / 2 + 2.4; B.add(wl);
    [[-s.w / 2 - 1, -1.1], [1.1, s.w / 2 + 1]].forEach(([a, b]) => { put(wl, card(rect(a, 0, b - a, 1.2), s.wall, .18), 0, 0, .09); put(wl, card(rect(a - .05, 1.2, b - a + .1, .12), s.trim, .26), 0, 0, .13) });
    [-1.1, 1.1].forEach(x => { put(wl, card(rect(x - .25, 0, .5, 1.8), s.trim, .5), 0, 0, .25) });
    const gate = rect(-.85, .1, 1.7, 1.3), n = 9; for (let i = 0; i < n; i++) gate.holes.push(hole(-.78 + i * 1.6 / n, .2, 1.6 / n - .06, 1.1)); put(wl, card(gate, IRON, .04));
    [-1, 1].forEach(sd => { const w = card(rect(0, 0, 2.3, 1.2), s.wall, .18); w.rotation.y = Math.PI / 2; w.position.set(sd * (s.w / 2 + 1), 0, 0); wl.add(w) });
    const tr = new THREE.Group(); tr.position.set(-s.w / 2 + .3, 0, s.d / 2 + 1.2); B.add(tr); put(tr, card(rect(-.1, 0, .2, 2.2), '#7a5a3a', .1));
    [[0, 2.9, 1.1, '#5f8f4f'], [-.5, 2.5, .8, '#6e9d5a'], [.5, 2.6, .8, '#557f46']].forEach(([x, y, r, c]) => put(tr, card(disc(r), c, .08), x, y, .06 + rnd() * .1));
  } }, [
  { wall: '#eeb7a2', trim: '#fbe9e0' },
  { wall: '#efd48a', trim: '#fbf2d6', shut: SAGE },
  { wall: '#e3a85c', trim: '#f6e2bf' },
  { wall: '#d3d9b0', trim: '#f4f4e2', shut: BLUEG },
], { gap: 5, label: 'Small house (pavillon)', street: 'AVENUE DE GAIRAUT', where: 'the hills: Saint-Pierre-de-Féric, Gairaut, Saint-Roman, parts of Riquier and the Madeleine' });
// port warehouses and sheds: big arched doors, a low tiled gable, quoins
H4('shed', { w: 16, d: 9, G: 5.5, F: 3, n: 0, bays: 4, sbays: 2, ww: .9, wh: 1.2, ground: 'arches', gw: 2.8, sideGround: 'win', roof: 'gable', rise: 1.6, over: .4, ...TILE, bands: false, quoins: true, shut: false }, [
  { wall: '#d9a35e', trim: '#efdcb8', doorC: '#5b4632' },
  { wall: '#d6cbb5', trim: '#eee6d6', doorC: '#4f6b5a' },
  { wall: '#c66e55', trim: '#efd2c2', doorC: '#3f4a52' },
  { wall: '#e0c48a', trim: '#f5e8c8', doorC: '#6a3b2e' },
], { gap: 3, label: 'Port warehouse and shed', street: 'QUAI DU COMMERCE', where: 'the port quays, the railway yards, Saint-Roch and the Var plain' });
// public buildings: schools, post offices, town halls: symmetrical, a pediment with a clock, a flag
H4('public', { w: 18, d: 12, G: 4.4, F: 3.8, n: 2, bays: 7, sbays: 4, ww: 1.2, wh: 2.3, surround: 'stone', ground: 'door', doorW: 1.8, doorH: 3.2, rustic: true, quoins: true, cornice: true, roof: 'hip', pitch: .35, over: .4, ...TILE, shut: false,
  after: (B, H, s) => {
    const f = new THREE.Group(); f.position.z = s.d / 2 + .5; B.add(f);
    const p = new THREE.Shape(); p.moveTo(-4, H - .1); p.lineTo(4, H - .1); p.lineTo(0, H + 2.4); p.closePath(); put(f, card(p, s.trim, .3));
    put(f, card(disc(.8), s.trim, .12), 0, H + .8, .14); put(f, card(disc(.65), '#f8f4ea', .05), 0, H + .8, .2);
    [[0, .5], [Math.PI / 3, .4]].forEach(([a, l]) => { const h = card(rect(-.04, 0, .08, l), IRON, .03); h.rotation.z = -a; h.position.set(0, H + .8, .24); f.add(h) });
    put(f, card(rect(-.05, H + 2.3, .1, 2.6), '#e8e4dc', .1), 0, 0, .1);
    ['#2a4aa0', '#f4f1ea', '#c8282e'].forEach((c, i) => put(f, card(rect(.05 + i * .45, H + 3.8, .45, 1), c, .02), 0, 0, .1));
    put(f, card(rect(-3, s.G - 1.1, 6, .6), s.trim, .1), 0, 0, -.35);
  } }, [
  { wall: '#efe2c4', trim: '#fbf5e6' },
  { wall: '#e3b26a', trim: '#f6e6c4' },
  { wall: '#f1dc9e', trim: '#fbf3d8', ...SLATE },
  { wall: '#e9bfa8', trim: '#fbeee4' },
], { gap: 4, label: 'Public building (school, post office)', street: 'RUE GIOFFREDO', where: 'schools, post offices, mairies annexes, barracks, across the city' });
export const ORDER = ['vieux', 'sarde', 'popular', 'belle', 'corner', 'palace', 'deco', 'modern', 'tower', 'contemporary', 'villa', 'pavillon', 'terrace', 'shed', 'public', 'chapel'];

// bake a group of card models into one mesh per material: every piece keeps its place, the iPhone draws a few big meshes
// move n vertices (positions and normals) by a matrix straight in the arrays: several times faster than three's per-vertex helpers
function xform(p, q, m4, nm, P, N, k, n) { const e = m4.elements, f = nm.elements;
  for (let i = 0, j = k * 3; i < n * 3; i += 3, j += 3) { const x = p[i], y = p[i + 1], z = p[i + 2];
    P[j] = e[0] * x + e[4] * y + e[8] * z + e[12]; P[j + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; P[j + 2] = e[2] * x + e[6] * y + e[10] * z + e[14];
    const a = q[i], b = q[i + 1], c = q[i + 2]; let nx = f[0] * a + f[3] * b + f[6] * c, ny = f[1] * a + f[4] * b + f[7] * c, nz = f[2] * a + f[5] * b + f[8] * c;
    const l = Math.hypot(nx, ny, nz) || 1; N[j] = nx / l; N[j + 1] = ny / l; N[j + 2] = nz / l } }
export function bake(root) {                                     // merge every mesh under root into one mesh per material, in typed arrays
  root.updateMatrixWorld(true); const inv = root.matrixWorld.clone().invert(), m4 = new THREE.Matrix4(), nm = new THREE.Matrix3(), v = new THREE.Vector3(), items = [], size = new Map();
  root.traverse(o => { if (!o.isMesh) return; const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, mats = Array.isArray(o.material) ? o.material : [o.material];
    const groups = g.groups.length ? g.groups : [{ start: 0, count: g.attributes.position.count, materialIndex: 0 }];
    groups.forEach(gr => { const mat = mats[gr.materialIndex] || mats[0], key = mat.uuid + '|' + (o.userData.role || ''); if (!size.has(key)) size.set(key, { mat, role: o.userData.role || '', n: 0 }); size.get(key).n += gr.count; items.push([o, g, gr, key]) }) });   // one mesh per material and role (wall, trim, roof...)
  const buf = new Map(); size.forEach(({ mat, role, n }, key) => buf.set(key, { mat, role, p: new Float32Array(n * 3), n: new Float32Array(n * 3), u: mat.map ? new Float32Array(n * 2) : null, k: 0 }));
  items.forEach(([o, g, gr, key]) => { m4.multiplyMatrices(inv, o.matrixWorld); nm.getNormalMatrix(m4); const P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, b = buf.get(key);
    if (N && !P.isInterleavedBufferAttribute && !N.isInterleavedBufferAttribute) { xform(P.array.subarray(gr.start * 3), N.array.subarray(gr.start * 3), m4, nm, b.p, b.n, b.k, gr.count);
      if (b.u && U) b.u.set(U.array.subarray(gr.start * 2, (gr.start + gr.count) * 2), b.k * 2); b.k += gr.count; return }
    for (let i = gr.start; i < gr.start + gr.count; i++, b.k++) { v.fromBufferAttribute(P, i).applyMatrix4(m4); b.p.set([v.x, v.y, v.z], b.k * 3);
      if (N) { v.fromBufferAttribute(N, i).applyMatrix3(nm).normalize(); b.n.set([v.x, v.y, v.z], b.k * 3) } else b.n[b.k * 3 + 1] = 1;
      if (b.u && U) { b.u[b.k * 2] = U.getX(i); b.u[b.k * 2 + 1] = U.getY(i) } } });
  const out = new THREE.Group();
  buf.forEach(b => { const mat = b.mat, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(b.p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(b.n, 3)); if (b.u) g.setAttribute('uv', new THREE.BufferAttribute(b.u, 2));
    const m = new THREE.Mesh(g, mat); m.castShadow = m.receiveShadow = true; if (b.role) m.userData.role = b.role; out.add(m) });
  return out;
}

// one mesh per look for the whole city (Kyle: laggy). Materials made per building often match: same colour, roughness, texture...
// those are merged, so the phone sends a few hundred draw calls a pass, not thousands. Sources are freed as each look is merged.
export function mergeAll(root, cell = 60) {
  root.updateMatrixWorld(true); const v0 = new THREE.Vector3();
  const custom = m => m.onBeforeCompile && m.onBeforeCompile.toString() !== THREE.Material.prototype.onBeforeCompile.toString();
  // colour is left out of the key: it goes into a per-vertex colour, so buildings that differ only in colour share one mesh
  const key = m => custom(m) || m.vertexColors ? m.uuid
    : [m.type, m.emissive?.getHexString(), m.emissiveIntensity, Math.round(m.roughness * 20), Math.round(m.metalness * 20), m.map?.uuid, m.side, m.transparent, m.opacity, m.flatShading, m.alphaTest, m.depthWrite].join('|');
  const groups = new Map(), keep = [];
  root.traverse(o => { if (!o.isMesh) return; const g = o.geometry; if (!o.visible || o.userData.table || g.index || Array.isArray(o.material) || !g.attributes.normal) { keep.push(o); return }
    if (!g.boundingSphere) g.computeBoundingSphere(); v0.copy(g.boundingSphere.center).applyMatrix4(o.matrixWorld);   // and by block of the city, so what's off screen (or outside a shadow) is skipped
    const k = key(o.material) + '|' + (o.userData.role || '') + (g.attributes.uv ? '|uv' : '') + '|' + Math.floor(v0.x / cell) + ',' + Math.floor(v0.z / cell); if (!groups.has(k)) groups.set(k, []); groups.get(k).push(o) });
  const out = new THREE.Group(), v = new THREE.Vector3(), nm = new THREE.Matrix3();
  groups.forEach(list => {
    if (list.length === 1) { keep.push(list[0]); return }
    const c0 = list[0].material.color, tint = c0 && list.some(o => !o.material.color.equals(c0));
    let n = 0; list.forEach(o => n += o.geometry.attributes.position.count);
    const P = new Float32Array(n * 3), N = new Float32Array(n * 3), uv = list[0].geometry.attributes.uv ? new Float32Array(n * 2) : null, C = tint ? new Uint16Array(n * 3) : null; let k = 0;
    list.forEach(o => { const g = o.geometry, p = g.attributes.position, q = g.attributes.normal, u = g.attributes.uv, m = o.matrixWorld, col = o.material.color; nm.getNormalMatrix(m);
      const cr = tint ? Math.round(Math.min(1, col.r) * 65535) : 0, cg = tint ? Math.round(Math.min(1, col.g) * 65535) : 0, cb = tint ? Math.round(Math.min(1, col.b) * 65535) : 0;
      xform(p.array, q.array, m, nm, P, N, k, p.count); if (uv) uv.set(u.array.subarray(0, p.count * 2), k * 2);
      if (C) for (let i = k * 3, e = (k + p.count) * 3; i < e; i += 3) { C[i] = cr; C[i + 1] = cg; C[i + 2] = cb }
      k += p.count;
      g.dispose(); o.parent && o.parent.remove(o) });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); if (uv) g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    let mat = list[0].material.clone(); if (C) { g.setAttribute('color', new THREE.BufferAttribute(C, 3, true)); mat.vertexColors = true; mat.color.set(1, 1, 1) }
    g.computeBoundingSphere(); const mesh = new THREE.Mesh(g, mat); if (list[0].userData.role) mesh.userData.role = list[0].userData.role; mesh.castShadow = list.some(o => o.castShadow); mesh.receiveShadow = list.some(o => o.receiveShadow); out.add(mesh) });
  return { merged: out, kept: keep.length };
}
