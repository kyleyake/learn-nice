// ?sketch (Kyle, 2026-12-14, after photos of paper models with hand-drawn details): buildings as plain card boxes with the
// windows, shutters, balconies and tiles drawn on in ink over a watercolour wash; kraft-board streets, torn paper
// sidewalks, cut-out trees and people. Textures are drawn once per look and reused.
import { THREE } from './kit.js';

let seed = 11; const r = () => (seed = (seed * 16807) % 2147483647) / 2147483647, j = a => (r() - .5) * 2 * a;
const PX = 24, INK = '#3b3029';
const mats = new Map(), texs = new Map();
const paper = (c, k = .45) => '#' + new THREE.Color(c).lerp(new THREE.Color('#f1e8d8'), k).getHexString();
const shade = (c, k) => '#' + new THREE.Color(c).offsetHSL(0, 0, k).getHexString();

function canvas(w, h) { const c = document.createElement('canvas'); c.width = Math.max(16, Math.round(w)); c.height = Math.max(16, Math.round(h)); return [c, c.getContext('2d')] }
function tex(c, rep) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep) } return t }
// a watercolour wash: the colour, darker blooms, a darker rim where the paint pooled
function wash(g, W, H, col) {
  g.fillStyle = col; g.fillRect(0, 0, W, H);
  for (let i = 0; i < 10 + W * H / 40000; i++) { const x = r() * W, y = r() * H, R = 30 + r() * W / 4, gr = g.createRadialGradient(x, y, 0, x, y, R);
    gr.addColorStop(0, shade(col, -.06 * r()) + '55'); gr.addColorStop(1, shade(col, 0) + '00'); g.fillStyle = gr; g.fillRect(0, 0, W, H) }
  g.strokeStyle = shade(col, -.12) + '40'; g.lineWidth = 6; g.strokeRect(3, 3, W - 6, H - 6);
}
// a pencil line: drawn twice, a little off, overshooting the ends now and then
function line(g, x0, y0, x1, y1, w = 1.3, a = .85) {
  g.strokeStyle = INK; g.lineCap = 'round';
  for (let k = 0; k < 2; k++) { g.globalAlpha = a * (k ? .45 : 1); g.lineWidth = w * (k ? .7 : 1); g.beginPath();
    const o = r() < .3 ? 3 : 0, dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1;
    g.moveTo(x0 - dx / L * o + j(.8), y0 - dy / L * o + j(.8)); g.quadraticCurveTo((x0 + x1) / 2 + j(1.2), (y0 + y1) / 2 + j(1.2), x1 + dx / L * o + j(.8), y1 + dy / L * o + j(.8)); g.stroke() }
  g.globalAlpha = 1;
}
const box = (g, x, y, w, h, lw) => { line(g, x, y, x + w, y, lw); line(g, x + w, y, x + w, y + h, lw); line(g, x + w, y + h, x, y + h, lw); line(g, x, y + h, x, y, lw) };
function fillW(g, x, y, w, h, col, a = .85) { g.globalAlpha = a; g.fillStyle = col; g.fillRect(x + j(1), y + j(1), w, h); g.globalAlpha = 1 }

function window_(g, x, y, w, h, s, o) {                      // a window: dark glass with panes, shutters washed in, a sill, maybe a railing
  fillW(g, x, y, w, h, '#5b6670', .55); fillW(g, x + w * .1, y + h * .08, w * .35, h * .5, '#c7d3db', .35);
  box(g, x, y, w, h, 1.4); line(g, x + w / 2, y, x + w / 2, y + h, 1); for (let k = 1; k < 3; k++) line(g, x, y + h * k / 3, x + w, y + h * k / 3, .8);
  line(g, x - 4, y + h + 3, x + w + 4, y + h + 3, 1.6);
  if (s.shut && r() < .85) { const sc = paper(s.shut, .15), open = r() < .5;
    [[x - w / 2 - 3, open], [x + w + 3, open]].forEach(([sx, op]) => { const sw = op ? w / 2 : w / 2; const xx = op ? sx : (sx < x ? x : x + w / 2);
      fillW(g, xx, y, sw, h, sc, .9); box(g, xx, y, sw, h, 1.1); for (let yy = y + 5; yy < y + h - 2; yy += 5) line(g, xx + 2, yy, xx + sw - 2, yy, .6, .5) }) }
  if (o.balc) { const bx = x - 8, bw = w + 16, by = y + h * .55; line(g, bx, by, bx + bw, by, 1.3); line(g, bx, y + h + 6, bx + bw, y + h + 6, 2.2);
    for (let xx = bx + 3; xx < bx + bw; xx += 6) { g.globalAlpha = .7; g.beginPath(); g.ellipse(xx, by + (y + h - by) / 2 + 2, 2.2, (y + h - by) / 2 - 2, 0, 0, Math.PI * 2); g.strokeStyle = INK; g.lineWidth = .8; g.stroke(); g.globalAlpha = 1 } }
  else if (o.iron) { line(g, x - 3, y + h * .62, x + w + 3, y + h * .62, 1.1); for (let xx = x; xx <= x + w; xx += 5) line(g, xx, y + h * .62, xx, y + h, .6, .6) }
  if (o.pot && r() < .3) { g.fillStyle = '#b8653f'; g.fillRect(x + w * .2, y + h - 6, w * .6, 6); for (let k = 0; k < 4; k++) { g.fillStyle = ['#5f8f4f', '#d8453b', '#e8739a'][k % 3]; g.beginPath(); g.arc(x + w * (.25 + k * .17), y + h - 8, 4, 0, 7); g.fill() } }
}
function door(g, x, y, w, h, col, arch) {
  fillW(g, x, y, w, h, col, .9); if (arch) { g.beginPath(); g.arc(x + w / 2, y + 2, w / 2, Math.PI, 0); g.fillStyle = col; g.fill(); g.strokeStyle = INK; g.lineWidth = 1.3; g.stroke() }
  box(g, x, y, w, h, 1.4); line(g, x + w / 2, y, x + w / 2, y + h, 1); box(g, x + 5, y + 8, w / 2 - 9, h / 2 - 10, .7); box(g, x + w / 2 + 4, y + 8, w / 2 - 9, h / 2 - 10, .7);
}
function awning(g, x, y, w, col) {                             // a striped awning drawn in elevation
  const n = Math.max(3, Math.round(w / 10)); for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? '#f4efe4' : col; g.beginPath(); g.moveTo(x + i * w / n, y); g.lineTo(x + (i + 1) * w / n, y); g.lineTo(x + (i + 1) * w / n + 2, y + 16); g.lineTo(x + i * w / n + 2, y + 16); g.fill() }
  line(g, x, y, x + w, y, 1.3); for (let i = 0; i < n; i++) { g.beginPath(); g.arc(x + (i + .5) * w / n + 2, y + 16, w / n / 2, 0, Math.PI); g.fillStyle = i % 2 ? '#f4efe4' : col; g.fill(); g.strokeStyle = INK; g.lineWidth = .8; g.stroke() }
}
const AWN = ['#c44a3a', '#3f7a4f', '#2f5d7c', '#d0742f'];
// one face of a building, drawn: L wide, H high (metres); blank faces get a few stones and the fold line
export function facadeTex(s, L, H, kind) {
  const key = [s.wall, s.shut, L.toFixed(1), H.toFixed(1), s.n, s.bays, kind, s.ground, s.surround].join();
  if (texs.has(key)) return texs.get(key);
  const W = L * PX, Hh = H * PX, [c, g] = canvas(W, Hh), wall = paper(s.wall || '#e9d7b8', .35);
  wash(g, W, Hh, wall);
  const Y = m => Hh - m * PX;                                  // metres up to canvas y
  for (let k = 0; k < L * H / 10; k++) { const x = r() * W, y = r() * Hh, w = 5 + r() * 6; g.globalAlpha = .55; g.strokeStyle = INK; g.lineWidth = .9; g.beginPath(); g.ellipse(x, y, w / 2, w / 4, 0, 0, 7); g.stroke(); g.globalAlpha = 1 }   // loose stones drawn in
  for (let y = 0; y < Hh; y += 14) { g.globalAlpha = .5; line(g, 2, y, 2, y + 7, 1, .5); line(g, W - 2, y, W - 2, y + 7, 1, .5) }       // the fold lines at the corners
  if (kind !== 'blank') {
    const nb = kind === 'front' ? Math.max(1, Math.round(s.bays * L / s.w)) : Math.max(1, Math.round(L / (s.w / s.bays))), sp = L / nb, G = s.G || 3.6, F = s.F || 3, n = s.n || 3;
    const ww = Math.min(sp * .5, (s.ww || 1) * 1.05), wh = (s.wh || 1.8);
    line(g, 0, Y(G), W, Y(G), 2); if (s.cornice || s.surround === 'stone') { line(g, 0, Y(H) + 6, W, Y(H) + 6, 2.2); line(g, 0, Y(H) + 11, W, Y(H) + 11, 1) }
    for (let i = 1; i < n; i++) line(g, 0, Y(G + i * F) + 2, W, Y(G + i * F) + 2, .8, .5);
    for (let b = 0; b < nb; b++) { const cx = (b + .5) * sp;
      for (let i = 0; i < n; i++) { const wy = G + (F - wh) * .52 + i * F; window_(g, (cx - ww / 2) * PX, Y(wy + wh), ww * PX, wh * PX, s, { balc: s.balc?.includes(i) || s.long?.includes(i), iron: s.iron?.includes(i), pot: true }) }
      if (kind === 'front' && (s.ground === 'shop' || s.ground === 'glass') && b !== (s.doorAt ?? 0)) { const gw = Math.min(sp * .8, 2.4); fillW(g, (cx - gw / 2) * PX, Y(G - .5), gw * PX, (G - 1.1) * PX, '#e9b867', .8); box(g, (cx - gw / 2) * PX, Y(G - .5), gw * PX, (G - 1.1) * PX, 1.5); if (r() < .7) awning(g, (cx - gw / 2 - .2) * PX, Y(G - .3), (gw + .4) * PX, AWN[b % 4]) }
      else if (kind === 'front' && (b === (s.doorAt ?? 0) || s.ground === 'door' && b === Math.floor(nb / 2))) door(g, (cx - .6) * PX, Y(2.9), 1.2 * PX, 2.4 * PX, '#5c3d2d', true);
      else if (s.ground === 'arches' || s.ground === 'arcade') door(g, (cx - .8) * PX, Y(G - .5), 1.6 * PX, (G - 1) * PX, '#4a5560', true);
      else window_(g, (cx - ww / 2) * PX, Y(G - .5), ww * PX, Math.min(wh, G - 1.4) * PX, { ...s, shut: s.shut }, {}) }
  }
  line(g, 0, Y(.5), W, Y(.5), 1.4); fillW(g, 0, Y(.5), W, .5 * PX, shade(wall, -.1), .5);
  const t = tex(c); texs.set(key, t); return t;
}
function roofTex(col, L, D, kind) {                            // tiles as rows of drawn scallops over a wash, or zinc seams
  const key = [col, L.toFixed(0), D.toFixed(0), kind].join(); if (texs.has(key)) return texs.get(key);
  const W = L * PX * .8, Hh = D * PX * .8, [c, g] = canvas(W, Hh); wash(g, W, Hh, paper(col, .3));
  if (kind === 'tile') for (let y = 6; y < Hh; y += 9) { g.strokeStyle = INK; g.lineWidth = .9; g.globalAlpha = .6; g.beginPath(); for (let x = (y / 9 % 2) * 5; x < W; x += 10) { g.moveTo(x + 10, y); g.arc(x + 5, y, 5, 0, Math.PI) } g.stroke(); g.globalAlpha = 1 }
  else for (let x = 6; x < W; x += 10) line(g, x, 0, x, Hh, .8, .5);
  const t = tex(c); texs.set(key, t); return t;
}
const mat = (t, col) => new THREE.MeshStandardMaterial({ map: t, color: col || '#ffffff', roughness: .95 });
const plain = c => mats.get(c) || (mats.set(c, new THREE.MeshStandardMaterial({ color: paper(c, .35), roughness: .95 })), mats.get(c));

// a building as a card box with drawn faces and a simple roof
export function sketchBuilding(s) {
  const B = new THREE.Group(), w = s.w, d = s.d, H = (s.G || 3.6) + (s.n || 3) * (s.F || 3), sides = s.sides || [1, 1, 0, 1];
  const kinds = [sides[1] ? 'side' : 'blank', sides[3] ? 'side' : 'blank', null, null, 'front', sides[2] ? 'side' : 'blank'];
  const dims = [[d, H], [d, H], 0, 0, [w, H], [w, H]];
  const ms = kinds.map((k, i) => k ? mat(facadeTex(s, dims[i][0], H, k)) : plain(s.terrace || '#d8cdb8'));
  const body = new THREE.Mesh(new THREE.BoxGeometry(w, H, d), ms); body.position.y = H / 2; body.castShadow = body.receiveShadow = true; B.add(body);
  const tile = /^#[cb][0-9]/.test(s.roofC || '') || s.roofC === '#eda89a';
  if (s.roof === 'flat' || !s.roof) { const p = new THREE.Mesh(new THREE.BoxGeometry(w + .2, .5, d + .2), plain(s.trim || '#f1e8d8')); p.position.y = H + .1; p.castShadow = true; B.add(p);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(w - .6, d - .6), mat(roofTex(s.terrace || '#d8cdb8', w, d, 'zinc'))); top.rotation.x = -Math.PI / 2; top.position.y = H + .36; top.receiveShadow = true; B.add(top) }
  else {                                                       // a pitched roof (gable along the front), mansards a steeper grey version
    const mans = s.roof === 'mansard', rise = mans ? (s.mh || 3) : (s.rise ?? Math.min(w, d) * .27), ov = mans ? 0 : .5, slant = Math.hypot(d / 2 + ov, rise);
    const m = mat(roofTex(s.roofC || '#c0603b', w + 2 * ov, slant, mans ? 'zinc' : 'tile'));
    const th = Math.atan2(rise, d / 2);
    [0, Math.PI].forEach(ry => { const gr = new THREE.Group(); gr.rotation.y = ry; B.add(gr); const pl = new THREE.Mesh(new THREE.PlaneGeometry(w + 2 * ov, slant), m);
      pl.rotation.x = -(Math.PI / 2 - th); pl.position.set(0, H + rise / 2 - ov * Math.tan(th) / 2, (d / 2 + ov) / 2); pl.castShadow = pl.receiveShadow = true; gr.add(pl) });
    const tri = new THREE.Shape(); tri.moveTo(-d / 2, 0); tri.lineTo(d / 2, 0); tri.lineTo(0, rise); tri.closePath();
    [-1, 1].forEach(sd => { const t = new THREE.Mesh(new THREE.ShapeGeometry(tri), plain(s.side || s.wall || '#e9d7b8')); t.material.side = THREE.DoubleSide; t.rotation.y = Math.PI / 2; t.position.set(sd * w / 2, H, 0); t.castShadow = true; B.add(t) });
  }
  (s.chimneys || []).forEach(([x, z, y = 0]) => { const c = new THREE.Mesh(new THREE.BoxGeometry(.7, 2, .7), plain(s.side || s.wall)); c.position.set(x * w / 2, H + y + 1, z * d / 2); c.castShadow = true; B.add(c) });
  return B;
}
// the ground as kraft board with drawn cobbles, sidewalks as torn white paper
export function kraftTex(rep) {
  const [c, g] = canvas(512, 512); g.fillStyle = '#c8a678'; g.fillRect(0, 0, 512, 512);
  for (let i = 0; i < 4000; i++) { g.fillStyle = r() < .5 ? '#b8956a55' : '#d9bb8f55'; g.fillRect(r() * 512, r() * 512, 1 + r() * 3, 1) }
  for (let i = 0; i < 26; i++) { g.globalAlpha = .55; g.strokeStyle = '#5a4532'; g.lineWidth = 1.2; g.beginPath(); g.ellipse(r() * 512, r() * 512, 6 + r() * 6, 4 + r() * 3, j(.4), 0, 7); g.stroke() } g.globalAlpha = 1;
  return tex(c, rep);
}
export function torn(w, d) {                                   // a sheet with ragged edges, in plan (x, -z)
  const s = new THREE.Shape(), st = 1.2, pts = [];
  for (let x = 0; x <= w; x += st) pts.push([x, j(.25)]); for (let y = 0; y <= d; y += st) pts.push([w + j(.25), y]);
  for (let x = w; x >= 0; x -= st) pts.push([x, d + j(.25)]); for (let y = d; y >= 0; y -= st) pts.push([j(.25), y]);
  pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); return s;
}
// a cut-out: a drawing on card with a white margin, standing on its own
function cutTex(kind, h) {
  const key = 'cut' + kind + (r() * 4 | 0); if (texs.has(key)) return texs.get(key);
  const [c, g] = canvas(256, kind === 'tree' ? 320 : 256);
  const W = c.width, Hh = c.height;
  if (kind === 'tree') {
    const blob = (pad, col) => { g.fillStyle = col; g.beginPath(); for (let i = 0; i <= 24; i++) { const a = i / 24 * Math.PI * 2, R = (W / 2 - pad) * (.85 + .15 * Math.sin(i * 2.3 + seed % 7)); g.lineTo(W / 2 + Math.cos(a) * R, Hh * .4 + Math.sin(a) * R * .85) } g.fill() };
    blob(4, '#fbf8f1'); g.fillStyle = '#fbf8f1'; g.fillRect(W / 2 - 16, Hh * .5, 32, Hh * .5);
    g.fillStyle = '#7a5a3e'; g.fillRect(W / 2 - 8, Hh * .55, 16, Hh * .45 - 4); line(g, W / 2 - 8, Hh * .55, W / 2 - 8, Hh - 4); line(g, W / 2 + 8, Hh * .55, W / 2 + 8, Hh - 4);
    blob(14, '#6f9a52'); for (let i = 0; i < 140; i++) { const a = r() * 7, R = r() * (W / 2 - 26); g.fillStyle = ['#557f46', '#86ad63', '#4a6f3d'][i % 3] + 'cc'; g.beginPath(); g.ellipse(W / 2 + Math.cos(a) * R, Hh * .4 + Math.sin(a) * R * .8, 6, 3.5, r() * 3, 0, 7); g.fill() }
    for (let i = 0; i < 50; i++) { const a = r() * 7, R = r() * (W / 2 - 30), x = W / 2 + Math.cos(a) * R, y = Hh * .4 + Math.sin(a) * R * .8; line(g, x, y, x + j(6), y + j(5), .7, .5) }
  } else {
    const col = ['#2f5d7c', '#c44a3a', '#3f7a4f', '#d0a13a', '#7a4b8a', '#5b6670'][r() * 6 | 0], skin = ['#e8c4a0', '#b9875f', '#7a5236'][r() * 3 | 0];
    g.fillStyle = '#fbf8f1'; g.beginPath(); g.roundRect(W * .3, 6, W * .4, Hh - 10, 40); g.fill();
    g.fillStyle = skin; g.beginPath(); g.arc(W / 2, 40, 20, 0, 7); g.fill(); g.fillStyle = col; g.fillRect(W / 2 - 24, 62, 48, 90); g.fillStyle = r() < .5 ? '#3b4a5a' : '#6b5a48'; g.fillRect(W / 2 - 20, 150, 18, 90); g.fillRect(W / 2 + 2, 150, 18, 90);
    box(g, W / 2 - 24, 62, 48, 90, 1.2); line(g, W / 2, 150, W / 2, 240); g.strokeStyle = INK; g.lineWidth = 1.3; g.beginPath(); g.arc(W / 2, 40, 20, 0, 7); g.stroke();
  }
  const t = tex(c); texs.set(key, t); return t;
}
export function cutout(par, x, z, kind, h) {
  const t = cutTex(kind, h), w = h * (kind === 'tree' ? .8 : .5), m = new THREE.MeshStandardMaterial({ map: t, alphaTest: .5, side: THREE.DoubleSide, roughness: .95 });
  const g = new THREE.Group(); g.position.set(x, 0, z); par.add(g);
  (kind === 'tree' ? [0, Math.PI / 2] : [0]).forEach(a => { const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), m); p.position.y = h / 2; p.rotation.y = a; p.castShadow = true; p.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: .5 }); g.add(p) });
  if (kind !== 'tree') g.rotation.y = r() * 6.3;
  return g;
}
