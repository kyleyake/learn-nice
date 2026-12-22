// The model-railway kit (Kyle, 2026-12-21: "very realistic train model figures, felt bushes"): painted plastic people,
// foam trees and bushes, die-cast cars, street and beach things. Everything is our own, sculpted here in code after photos
// of real H0 (1:87) scenery, and baked into app/mock/railway.bin + railway.json (used by mock/railway.js and railwaylayer.js).
//   npm i --no-save --no-package-lock meshoptimizer   then   node pipeline/railway_kit.mjs
// People and plants are signed distance fields: soft shapes melted together, like figures from one mould, meshed with
// surface nets, simplified to a near and a far version. Each vertex carries five paint weights (four stored, the fifth is
// what is left) instead of a colour, so every copy can be painted differently; and how shut in it is (the dark wash in folds).
import fs from 'fs'; import os from 'os'; import { Worker, isMainThread, parentPort, workerData } from 'worker_threads';
import { MeshoptSimplifier as MS } from 'meshoptimizer';
await MS.ready;
const OUT = new URL('../app/mock/', import.meta.url).pathname;
const { sin, cos, abs, sqrt, min, max, floor, PI, hypot, round, exp } = Math, rad = d => d * PI / 180;
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, jit = a => (rnd() - .5) * 2 * a;

// every model is made on its own (its own random numbers), so the work is shared out between a few threads
const N_T = isMainThread ? 1 : workerData.n, MINE = isMainThread ? -1 : workerData.k; let turn = 0; const NAMES = [], ORDER = () => NAMES;
const want = name => { NAMES.push(name); seed = [...name].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 2147483647, 7) || 7; return turn++ % N_T === MINE };
// ---------- noise
const h3 = (x, y, z) => { const s = sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - floor(s) };
function noise(x, y, z) { const i = floor(x), j = floor(y), k = floor(z), f = t => t * t * (3 - 2 * t), u = f(x - i), v = f(y - j), w = f(z - k), L = (a, b, t) => a + (b - a) * t;
  return L(L(L(h3(i, j, k), h3(i + 1, j, k), u), L(h3(i, j + 1, k), h3(i + 1, j + 1, k), u), v), L(L(h3(i, j, k + 1), h3(i + 1, j, k + 1), u), L(h3(i, j + 1, k + 1), h3(i + 1, j + 1, k + 1), u), v), w) }

// ---------- shapes: { d(x,y,z), part, k (how softly it melts into the rest), box }
const cone = (a, b, ra, rb, part, k = .03) => { const [ax, ay, az] = a, bx = b[0] - ax, by = b[1] - ay, bz = b[2] - az, L = bx * bx + by * by + bz * bz || 1e-9;
  return { part, k, lo: [0, 1, 2].map(i => min(a[i] - ra, b[i] - rb)), hi: [0, 1, 2].map(i => max(a[i] + ra, b[i] + rb)),
    d: (x, y, z) => { const px = x - ax, py = y - ay, pz = z - az, t = max(0, min(1, (px * bx + py * by + pz * bz) / L)); return hypot(px - bx * t, py - by * t, pz - bz * t) - (ra + (rb - ra) * t) } } };
const ell = (c, r, part, k = .03) => ({ part, k, lo: c.map((v, i) => v - r[i]), hi: c.map((v, i) => v + r[i]),
  d: (x, y, z) => { const a = (x - c[0]) / r[0], b = (y - c[1]) / r[1], e = (z - c[2]) / r[2], q = hypot(a, b, e), g = hypot(a / r[0], b / r[1], e / r[2]); return g < 1e-9 ? -min(...r) : q * (q - 1) / g } });
const box = (c, h, r, part, k = .006, ry = 0) => { const cs = cos(ry), sn = sin(ry), R = hypot(h[0], h[2]) + r; return { part, k, lo: [c[0] - R, c[1] - h[1] - r, c[2] - R], hi: [c[0] + R, c[1] + h[1] + r, c[2] + R],
  d: (x, y, z) => { const X = x - c[0], Z = z - c[2], qx = abs(X * cs - Z * sn) - h[0], qy = abs(y - c[1]) - h[1], qz = abs(X * sn + Z * cs) - h[2]; return hypot(max(qx, 0), max(qy, 0), max(qz, 0)) + min(max(qx, qy, qz), 0) - r } } };

// ---------- surface nets: the solid's skin as a mesh
function field(P, bump) {
  return (x, y, z) => { let D = 1e9; for (const p of P) { const d = p.d(x, y, z), k = p.k, h = max(k - abs(D - d), 0) / k; D = min(D, d) - h * h * k * .25 } return bump ? D + bump(x, y, z, D) : D } }
function nets(F, lo, hi, s) {
  const n = lo.map((l, i) => Math.ceil((hi[i] - l) / s) + 3), o = lo.map(l => l - s), V = new Float32Array(n[0] * n[1] * n[2]), at = (i, j, k) => i + n[0] * (j + n[1] * k);
  for (let k = 0; k < n[2]; k++) for (let j = 0; j < n[1]; j++) for (let i = 0; i < n[0]; i++) V[at(i, j, k)] = F(o[0] + i * s, o[1] + j * s, o[2] + k * s);
  const id = new Int32Array(V.length).fill(-1), pos = [], ix = [];
  for (let k = 0; k < n[2] - 1; k++) for (let j = 0; j < n[1] - 1; j++) for (let i = 0; i < n[0] - 1; i++) { let c = 0, x = 0, y = 0, z = 0;
    for (const [a, b] of EDGES) { const va = V[at(i + (a & 1), j + (a >> 1 & 1), k + (a >> 2))], vb = V[at(i + (b & 1), j + (b >> 1 & 1), k + (b >> 2))]; if ((va < 0) === (vb < 0)) continue;
      const t = va / (va - vb); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; c++ }
    if (c) { id[at(i, j, k)] = pos.length / 3; pos.push(o[0] + (i + x / c) * s, o[1] + (j + y / c) * s, o[2] + (k + z / c) * s) } }
  for (let k = 1; k < n[2] - 1; k++) for (let j = 1; j < n[1] - 1; j++) for (let i = 1; i < n[0] - 1; i++) { const v = V[at(i, j, k)] < 0;
    const q = (a, b, c, d, f) => { if (f) ix.push(a, b, c, a, c, d); else ix.push(a, c, b, a, d, c) };
    if (v !== V[at(i + 1, j, k)] < 0) q(id[at(i, j - 1, k - 1)], id[at(i, j, k - 1)], id[at(i, j, k)], id[at(i, j - 1, k)], v);
    if (v !== V[at(i, j + 1, k)] < 0) q(id[at(i - 1, j, k - 1)], id[at(i - 1, j, k)], id[at(i, j, k)], id[at(i, j, k - 1)], v);
    if (v !== V[at(i, j, k + 1)] < 0) q(id[at(i - 1, j - 1, k)], id[at(i, j - 1, k)], id[at(i, j, k)], id[at(i - 1, j, k)], v) }
  return { pos: new Float32Array(pos), ix: new Uint32Array(ix) } }
const EDGES = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];

// normals from the field, paint from the nearest shape, the wash from how soon the field closes in again above the surface
function sculpt(P, s, bump, paint, soft = 0) {
  const lo = [0, 1, 2].map(i => min(...P.map(p => p.lo[i])) - .04), hi = [0, 1, 2].map(i => max(...P.map(p => p.hi[i])) + .04), F = field(P, bump), m = nets(F, lo, hi, s), n = m.pos.length / 3, N = new Float32Array(n * 3), W = new Float32Array(n * 5), A = new Float32Array(n), e = s * .6;
  for (let i = 0; i < n; i++) { const x = m.pos[i * 3], y = m.pos[i * 3 + 1], z = m.pos[i * 3 + 2];
    let a = F(x + e, y, z) - F(x - e, y, z), b = F(x, y + e, z) - F(x, y - e, z), c = F(x, y, z + e) - F(x, y, z - e); const l = hypot(a, b, c) || 1; a /= l; b /= l; c /= l; N.set([a, b, c], i * 3);
    const near5 = [9, 9, 9, 9, 9]; let bp = 0; for (const p of P) { const d = p.d(x, y, z) - (p.over || 0); if (d < near5[p.part]) near5[p.part] = d } for (let q = 1; q < 5; q++) if (near5[q] < near5[bp]) bp = q;   // how far to each paint: the weights cross exactly on the border
    const q2 = paint ? paint(x, y, z, bp, a, b, c) ?? bp : bp; if (q2 !== bp || !soft) W[i * 5 + q2] = 1; else { let t = 0; const e5 = near5.map(d => { const v = exp(-(d - near5[bp]) / soft); t += v; return v }); e5.forEach((v, q) => W[i * 5 + q] = v / t) }
    let o = 0; for (const t of [1.5, 3.5, 7]) { const h = s * t; o += max(0, h - F(x + a * h, y + b * h, z + c * h)) / h / 3 } A[i] = 1 - min(1, o * 1.25) }
  return { pos: m.pos, ix: m.ix, N, W, A } }
function simplify(m, tris, err = 1, wn = .25) {
  const n = m.pos.length / 3, at = new Float32Array(n * 8); for (let i = 0; i < n; i++) { at.set(m.N.subarray(i * 3, i * 3 + 3), i * 8); at.set(m.W.subarray(i * 5, i * 5 + 5), i * 8 + 3) }
  const [ix] = MS.simplifyWithAttributes(m.ix, m.pos, 3, at, 8, [wn, wn, wn, .5, .5, .5, .5, .5], null, tris * 3, err, []);
  return pick(m, ix) }
function pick(m, ix) { const map = new Map(), out = { pos: [], N: [], W: [], A: [], ix: [] };
  for (const i of ix) { if (!map.has(i)) { map.set(i, map.size); out.pos.push(...m.pos.subarray(i * 3, i * 3 + 3)); out.N.push(...m.N.subarray(i * 3, i * 3 + 3)); out.W.push(...m.W.subarray(i * 5, i * 5 + 5)); out.A.push(m.A[i]) } out.ix.push(map.get(i)) }
  return typed(out) }
const typed = o => ({ pos: new Float32Array(o.pos), N: new Float32Array(o.N), W: new Float32Array(o.W), A: new Float32Array(o.A), ix: new Uint32Array(o.ix) });
function join(...ms) { const o = { pos: [], N: [], W: [], A: [], ix: [] }; for (const m of ms) { const b = o.pos.length / 3; for (const k of ['pos', 'N', 'W', 'A']) for (const v of m[k]) o[k].push(v); for (const i of m.ix) o.ix.push(i + b) } return typed(o) }

const over = (p, v) => { p.over = v; return p };
// ---------- people. Paints: 0 top, 1 bottom, 2 skin, 3 hair, 4 the rest (shoes, bags, hats). Facing +z, 1.75 m
const TOP = 0, BOT = 1, SKIN = 2, HAIR = 3, ACC = 4;
function person(o = {}) {
  const P = [], fem = o.f, add = (...a) => P.push(...a), dir = (a, out, s) => [s * sin(rad(out)), -cos(rad(a)) * cos(rad(out)), sin(rad(a)) * cos(rad(out))], go = (p, d, l) => p.map((v, i) => v + d[i] * l);
  const lean = o.lean || 0, up = l => [0, cos(rad(lean)) * l, sin(rad(lean)) * l], hip = [0, .92, 0], T = l => hip.map((v, i) => v + up(l)[i]);
  let low = 1e9; const legs = o.legs || [[3, 2, 5], [-2, 2, 6]], bare = o.dress || o.shorts || o.bather;
  legs.forEach(([h, k, out = 3], i) => { const s = i ? -1 : 1, H = [s * .085, .90, 0], K = go(H, dir(h, out, s), .43), F = go(K, dir(h - k, out * .4, s), .42), fw = o.point ? [0, -.09, .1] : [s * .03, 0, .15];
    const th = o.bather || o.dress ? SKIN : BOT; add(cone(H, K, .098, .068, th, .04), cone(K, F, .066, bare ? .04 : .056, bare ? SKIN : BOT, .025));
    if (!bare) add(cone(go(K, dir(h - k, out * .4, s), .3), F, .056, .064, BOT, .02));
    add(cone([F[0], F[1] - .035, F[2] - .03], [F[0] + fw[0], F[1] - .045 + fw[1], F[2] + fw[2]], .058, .05, o.bather ? SKIN : ACC, .01)); low = min(low, F[1] - .09 + min(0, fw[1]));
    if (o.skirtlap) add(cone(H, go(H, dir(h, out, s), .4), .115, .1, BOT, .08)) });
  add(over(ell([0, .95, -.012], [.148, .118, .114], o.bather && fem ? TOP : BOT, .05), o.bather ? .012 : 0)); if (o.bather && !fem) legs.forEach(([h, k, out = 3], i) => { const s = i ? -1 : 1, H = [s * .085, .9, 0]; add(over(cone(H, go(H, dir(h, out, s), .2), .11, .098, BOT, .03), .012)) });
  if (o.dress && !o.skirtlap) { const L = o.long ? .62 : .43, ends = legs.map(([h, k, out = 3], q) => { const sd = q ? -1 : 1, H = [sd * .06, .93, 0], K = go(H, dir(h, out, sd), min(L, .43)); return o.long ? go(K, dir(h - k, out, sd), L - .43) : K });
    ends.forEach((E, q) => add(over(cone([q ? -.05 : .05, .96, 0], E, .12, .105, BOT, .1), .035))); [.33, .67].forEach(t => add(over(cone([0, .95, 0], ends[0].map((v, q) => v * t + ends[1][q] * (1 - t)), .12, .1, BOT, .12), .035))) }
  const tp = o.bather && !fem ? SKIN : TOP, w = fem ? .105 : .125;
  add(cone(T(.08), T(.2), fem ? .118 : .13, w, tp, .05), ell(T(.36), [fem ? .142 : .165, .15, .108], tp, .05), cone([.13, ...T(.47).slice(1)], [-.13, ...T(.47).slice(1)], .07, .07, tp, .05));
  if (fem) add(ell([.055, T(.35)[1], T(.35)[2] + .085], [.058, .055, .05], tp, .03), ell([-.055, T(.35)[1], T(.35)[2] + .085], [.058, .055, .05], tp, .03));
  if (o.jacket) add(cone(T(.2), T(-.1), .128, .152, TOP, .04), ell(T(-.06), [.165, .06, .13], TOP, .04));
  (o.arms || [[8, 9, 12], [-6, 9, 14]]).forEach(([a, out, el, inn = 0], i) => { const s = i ? -1 : 1, S = [s * .185, ...T(.455).slice(1)], E = go(S, dir(a, out, s), .27), H = go(E, dir(a + el, out - inn, s), .24), sl = o.bather ? SKIN : TOP, bareArm = o.bather || o.short;
    add(cone(S, E, .062, .05, sl, .035), cone(E, H, .048, .036, bareArm ? SKIN : TOP, .02), ell(go(H, dir(a + el, out - inn, s), .05), [.046, .062, .046], SKIN, .012)); (o.hands ||= []).push(go(H, dir(a + el, out - inn, s), .06)) });
  const nk = T(.53), hd = [0, T(.7)[1], T(.7)[2] + .015 + (o.nod || 0)];
  add(cone(nk, hd, .052, .05, SKIN, .02), ell(hd, [.094, .126, .108], SKIN, .02), ell([0, hd[1] + .03, hd[2] + .088], [.056, .013, .02], SKIN, .012), ell([0, hd[1] - .052, hd[2] + .096], [.026, .009, .013], SKIN, .008), ell([0, hd[1] - .015, hd[2] + .1], [.018, .032, .026], SKIN, .012), ell([0, hd[1] - .075, hd[2] + .055], [.045, .036, .045], SKIN, .03));
  [1, -1].forEach(s => add(ell([s * .097, hd[1] - .008, hd[2]], [.014, .03, .02], SKIN, .01)));
  if (o.bald !== 1) add(ell([0, hd[1] + .042, hd[2] - .026], [.108, .106, .112], HAIR, .006));
  if (o.hair === 'long') add(cone([0, hd[1], hd[2] - .06], [0, hd[1] - .2, hd[2] - .085], .085, .065, HAIR, .03));
  if (o.hair === 'bun') add(ell([0, hd[1] + .07, hd[2] - .115], [.05, .05, .05], HAIR, .012));
  if (o.beard) add(ell([0, hd[1] - .085, hd[2] + .06], [.055, .045, .045], HAIR, .01));
  if (o.hat) add(cone([0, hd[1] + .07, hd[2]], [0, hd[1] + .15, hd[2]], .1, .08, o.hatpart ?? ACC, .012), ell([0, hd[1] + .062, hd[2] + (o.hat === 'cap' ? .075 : 0)], o.hat === 'cap' ? [.075, .014, .09] : o.hat === 'sun' ? [.21, .018, .21] : [.155, .016, .16], o.hatpart ?? ACC, .012));
  const [hl, hr] = o.hands;
  if (o.bag) add(box([hr[0] - .03, hr[1] - .2, hr[2]], [.035, .1, .13], .02, ACC), cone(hr, [hr[0] - .03, hr[1] - .1, hr[2] + .07], .011, .011, ACC, .006), cone(hr, [hr[0] - .03, hr[1] - .1, hr[2] - .07], .011, .011, ACC, .006));
  if (o.pack) add(box(T(.33).map((v, i) => i === 2 ? v - .17 : v), [.1, .15, .045], .035, ACC));
  if (o.cane) add(cone(hl, [hl[0] + .03, low + .02, hl[2] + .08], .014, .013, ACC, .006));
  if (o.tray) add(ell([hl[0], hl[1] + .055, hl[2]], [.17, .014, .17], ACC, .006), cone([hl[0] + .04, hl[1] + .06, hl[2]], [hl[0] + .04, hl[1] + .16, hl[2]], .028, .022, HAIR, .004), cone([hl[0] - .06, hl[1] + .06, hl[2] + .03], [hl[0] - .06, hl[1] + .13, hl[2] + .03], .03, .034, TOP, .004));
  if (o.camera) add(box([0, hl[1] + .02, hl[2] + .03], [.065, .04, .03], .012, ACC), cone([0, hl[1] + .02, hl[2] + .05], [0, hl[1] + .02, hl[2] + .13], .034, .036, ACC, .005));
  if (o.accordion) add(box([0, 1.2, .24], [.15, .13, .07], .02, ACC), box([.17, 1.2, .24], [.02, .13, .07], .01, HAIR), box([-.17, 1.2, .24], [.02, .13, .07], .01, HAIR));
  if (o.ball) add(ell(hr.map((v, i) => i === 1 ? v - .05 : v), [.045, .045, .045], ACC, .004));
  if (o.apron) add(box([0, .84, .125], [.11, .2, .008], .012, HAIR, .02));
  // set it on the ground, or on its seat; lying down for the beach
  const y0 = o.seat ? .92 - .12 - o.seat : low, wrap = p => { const d = p.d; if (o.lie) { p.d = (x, y, z) => d(x, -z + .95, y - .125 + (o.prone ? 0 : 0)); const [a, b] = [p.lo, p.hi]; p.lo = [a[0], a[2] + .125, .95 - b[1]]; p.hi = [b[0], b[2] + .125, .95 - a[1]] } else { p.d = (x, y, z) => d(x, y + y0, z); p.lo = [p.lo[0], p.lo[1] - y0, p.lo[2]]; p.hi = [p.hi[0], p.hi[1] - y0, p.hi[2]] } return p };
  P.forEach(wrap);
  // folds in the cloth: long shallow creases, running down
  const bump = (x, y, z) => { const t = noise(x * 11 + 3, y * 4 + z * 5, z * 11), f = abs(noise(x * 9 + y * 9 + 5, y * 11 - x * 6, z * 9) - .5) * 2; return (o.bather ? .25 : 1) * ((t - .5) * .026 - (1 - min(1, f * 5)) * .008) };
  const shirt = o.shirt && ((x, y, z, p, nx, ny, nz) => p === TOP && nz > .45 && abs(x) < .055 * max(0, (y + y0 - 1.16) / .26) ? (abs(x) < .014 && o.tie ? ACC : HAIR) : p);
  return { P, bump, paint: shirt } }

const walk = [[22, 6, 2], [-18, 26, 2]], walk2 = [[-20, 24, 2], [24, 5, 2]], sit = [[84, 84, 5], [86, 82, 5]], swingA = [[-22, 7, 14], [20, 7, 24]], lap = [[34, 6, 38, 14], [34, 6, 38, 14]];
const FIG = {
  man_stand: { jacket: 1, shirt: 1 }, man_walk: { legs: walk, arms: swingA }, man_suit: { legs: walk2, arms: [[18, 6, 16], [-14, 6, 10]], jacket: 1, shirt: 1, tie: 1, bag: 1 }, man_hips: { arms: [[-14, 44, 74, 88], [-14, 44, 74, 88]], short: 1, legs: [[4, 2, 9], [-3, 2, 9]] },
  man_hat: { hat: 'brim', jacket: 1, cane: 1, lean: 5, legs: [[10, 6, 3], [-10, 12, 3]], arms: [[26, 10, 26], [-8, 8, 10]], beard: 1 }, man_pack: { legs: walk, arms: [[24, 10, 70], [20, 10, 72]], pack: 1, shorts: 1, short: 1, hat: 'cap' }, man_photo: { arms: [[38, 20, 98, 38], [38, 20, 98, 38]], camera: 1, nod: .01, short: 1, shorts: 1, legs: [[8, 6, 7], [-8, 3, 7]] },
  man_waiter: { legs: walk2, arms: [[42, 14, 74], [-10, 8, 20]], tray: 1, apron: 1 }, man_accordion: { arms: [[20, 34, 62, 40], [20, 34, 62, 40]], accordion: 1, hat: 'cap', hatpart: HAIR }, man_petanque: { legs: [[42, 62, 6], [30, 66, 6]], lean: 34, arms: [[-20, 10, 10], [40, 6, 10]], ball: 1, hat: 'cap', short: 1 },
  man_sit: { legs: sit, arms: lap, seat: .44 }, man_sit2: { legs: [[82, 70, 9], [80, 88, 9]], arms: [[46, 8, 72, 10], [18, 12, 60, 10]], seat: .44, jacket: 0, hat: 'cap', short: 1, lean: 8 },
  woman_dress: { f: 1, dress: 1, legs: walk, arms: swingA, hair: 'long', bag: 1, swing: .035, short: 1 }, woman_stand: { f: 1, dress: 1, hair: 'bun', arms: [[10, 9, 14], [22, 22, 96, 60]], short: 1 }, woman_walk: { f: 1, legs: walk2, arms: [[20, 7, 18], [-18, 7, 10]], hair: 'long' }, woman_hat: { f: 1, dress: 1, long: 1, hat: 'sun', arms: [[12, 10, 24], [18, 14, 84, 30]], hair: 'long', legs: walk, short: 1 }, woman_coat: { f: 1, jacket: 1, dress: 1, hair: 'bun', bag: 1, legs: walk2 },
  woman_sit: { f: 1, dress: 1, skirtlap: 1, legs: sit, arms: lap, seat: .44, hair: 'long', short: 1 }, child: { legs: walk, arms: [[30, 16, 40], [-24, 14, 20]], short: 1, shorts: 1, child: 1 },
  bather_lie: { bather: 1, lie: 1, legs: [[2, 2, 5], [16, 34, 5]], arms: [[8, 16, 8], [8, 150, 30]] }, bather_f_lie: { f: 1, bather: 1, lie: 1, legs: [[0, 0, 3], [0, 0, 3]], arms: [[4, 14, 6], [4, 14, 6]], hair: 'long' }, bather_stand: { bather: 1, arms: [[-14, 40, 74, 84], [6, 9, 12]], legs: [[5, 2, 6], [-4, 2, 6]] }, bather_f_stand: { f: 1, bather: 1, hair: 'bun', arms: [[6, 10, 10], [30, 24, 110, 40]] }, bather_f_sit: { f: 1, bather: 1, legs: [[96, 30, 4], [94, 40, 4]], arms: [[-34, 12, 4], [-34, 12, 4]], seat: .02, hair: 'long', lean: -14, hat: 'sun' },
};
const M = {};   // name -> { lods: [mesh, mesh], kind }
const put = (name, kind, ...lods) => { M[name] = { kind, lods }; console.log(name.padEnd(16), lods.map(l => l.ix.length / 3 + ' tris').join(', ')) };
const scale = (m, s) => { m.pos = m.pos.map(v => v * s); return m };
for (const [n, o] of Object.entries(FIG)) { if (!want(n)) continue; const { P, bump, paint } = person(o), full = sculpt(P, .012, bump, paint, .014); const k = o.child ? .66 : 1; put(n, 'figure', scale(simplify(full, 2300, .05), k), scale(simplify(full, 260, 1, .1), k)) }
if (want('dog')) { const P = [cone([0, .33, -.2], [0, .36, .16], .085, .1, 0, .05), cone([0, .4, .2], [0, .52, .28], .06, .055, 0, .04), ell([0, .55, .32], [.055, .055, .075], 0, .03), cone([0, .54, .36], [0, .525, .43], .035, .026, 0, .02), cone([0, .4, -.26], [0, .56, -.38], .022, .012, 0, .02),
    ...[[.055, .15], [-.055, .15], [.055, -.19], [-.055, -.19]].map(([x, z], i) => cone([x, .3, z], [x, .025, z + (i % 2 ? .05 : -.03)], .04, .024, 0, .03)), ell([.05, .57, .3], [.015, .045, .025], 3, .01), ell([-.05, .57, .3], [.015, .045, .025], 3, .01), cone([0, .47, .235], [0, .465, .245], .064, .064, 1, .004)];
  const f = sculpt(P, .012, (x, y, z) => (noise(x * 40, y * 40, z * 40) - .5) * .008, (x, y, z, p) => p === 0 && noise(x * 9 + 4, y * 9, z * 9) > .62 ? 4 : p); put('dog', 'figure', simplify(f, 700, .05), simplify(f, 120, 1, .1)) }

// ---------- foam and lichen. Paints: 0 mid green, 1 light tips, 2 trunk, 3 blossom, 4 deep shade
function plant(name, P, { s, tris, far, cr, crs, lump = 1, fl = 0, fibre = 0 }) {
  const bump = (x, y, z, D) => { const q = noise(x * 2.6 / lump, y * 2.6 / lump, z * 2.6 / lump), r = noise(x * 6.5 / lump + 9, y * 6.5 / lump, z * 6.5 / lump); return -(q - .5) * .42 * lump - (r - .5) * .2 * lump };
  const leaves = P.filter(p => p.part !== 2), wood = P.filter(p => p.part === 2);
  const L = sculpt(leaves, s, bump, (x, y, z, p, a, b) => { const q = noise(x * 5 / lump, y * 5 / lump, z * 5 / lump) + b * .22; return q > .5 ? 0 : 4 }), near = simplify(L, tris, .2, .1), fa = simplify(L, far, 1, .05);
  const W = wood.length ? sculpt(wood, .05, (x, y, z) => (noise(x * 18, y * 5, z * 18) - .5) * .03) : null;
  put(name, 'foam', join(near, ...(W ? [simplify(W, 260, .3)] : [])), join(fa, ...(W ? [simplify(W, 36, 1)] : []))); M[name].flock = { n: cr, s: crs, fl, fibre } }
const L0 = 0, WOOD = 2;
function tree(name, h, r, n, squash, opt) { if (!want(name)) return;   // plane tree: a twisted wire trunk, branches, foam clumps at their ends
  const P = [], base = h - r * squash * 1.05, y1 = h * .34; P.push(cone([0, -.05, 0], [jit(.05), y1, jit(.05)], .2, .125, WOOD, .05), cone([.12, -.03, .06], [0, .5, 0], .1, .07, WOOD, .08), cone([-.1, -.03, -.08], [0, .5, 0], .1, .07, WOOD, .08));
  for (let i = 0; i < n; i++) { const g = i * 2.39996, v = 1 - (i + .5) / n * 1.75, q = sqrt(max(0, 1 - v * v)), k = .62 + rnd() * .14, c = [cos(g) * q * r * k, base + v * r * squash * k, sin(g) * q * r * k], R = r * (.34 + rnd() * .15); P.push(ell(c, [R, R * .82, R], L0, .25));
    if (i % 3 === 0) P.push(cone([0, y1 * .92, 0], [c[0] * .75, c[1] - R * .2, c[2] * .75], .1, .035, WOOD, .06)) }
  P.push(ell([0, base, 0], [r * .55, r * squash * .55, r * .55], L0, .3)); plant(name, P, opt) }
const TO = { s: .13, tris: 1500, far: 150, cr: 9500, crs: .1 };
tree('tree_a', 7, 2.5, 17, .82, TO); tree('tree_b', 7.4, 2.35, 15, 1, TO); tree('tree_c', 5.6, 2.1, 13, .78, { ...TO, cr: 7200 });
tree('tree_bloom', 4.6, 1.8, 12, .8, { ...TO, s: .11, cr: 7000, fl: .42, crs: .085 });
if (want('cypress')) { const P = [cone([0, -.05, 0], [0, .8, 0], .14, .12, WOOD, .05)]; for (let i = 0; i < 9; i++) { const t = i / 8; P.push(ell([jit(.08), .9 + t * 6.6, jit(.08)], [.62 * (1 - t * .8) * (t < .1 ? .8 : 1), .75, .62 * (1 - t * .8) * (t < .1 ? .8 : 1)], L0, .2)) } plant('cypress', P, { s: .1, tris: 900, far: 90, cr: 6000, crs: .08, lump: .6 }) }
if (want('pine')) { const P = [cone([0, -.05, 0], [.25, 4.6, .1], .22, .13, WOOD, .05)]; for (let i = 0; i < 14; i++) { const a = i * 2.4, q = sqrt(i / 14) * 2.7, R = .75 + rnd() * .25; P.push(ell([.25 + cos(a) * q, 5.6 + rnd() * .35 - q * .1, sin(a) * q], [R, R * .55, R], L0, .2)); if (i % 2) P.push(cone([.25, 4.4, .1], [.25 + cos(a) * q * .8, 5.4, sin(a) * q * .8], .08, .035, WOOD, .05)) } plant('pine', P, { ...TO, cr: 9000, crs: .095 }) }
const bush = (name, w, h, d, n, o) => { if (!want(name)) return; const P = []; for (let i = 0; i < n; i++) { const a = i * 2.4, q = sqrt((i + .3) / n); const R = .3 + rnd() * .16; P.push(ell([cos(a) * q * (w / 2 - R * .6), h * (.42 + (1 - q) * .2) + jit(.05), sin(a) * q * (d / 2 - R * .6)], [R, h * .5, R], L0, .15)) } plant(name, P, { s: .055, tris: 700, far: 70, cr: 3400, crs: .046, lump: .38, ...o }) };
bush('bush_a', 1.5, 1, 1.4, 8, {}); bush('bush_b', 2.1, .8, 1.3, 9, { fibre: 1, cr: 5200, crs: .09 }); bush('bush_flower', 1.4, .85, 1.3, 8, { fl: .36, cr: 3400 }); bush('lichen', 1.3, .7, 1.2, 9, { lump: .22, fibre: 1, cr: 4600, crs: .06 });
if (want('hedge')) plant('hedge', [box([0, .42, 0], [.92, .3, .24], .12, L0, .05)], { s: .06, tris: 420, far: 40, cr: 3600, crs: .042, lump: .2 });
if (want('flowers')) plant('flowers', [ell([0, .1, 0], [.48, .16, .48], L0, .1), ell([.25, .13, .2], [.25, .16, .25], L0, .1)], { s: .05, tris: 160, far: 24, cr: 900, crs: .04, lump: .25, fl: .72 });

// ---------- hard things: exact faces, each with its own paint, sharp where the angle is sharp
class Hard { constructor() { this.t = [] } tri(a, b, c, p) { this.t.push([a, b, c, p]) } quad(a, b, c, d, p) { this.tri(a, b, c, p); this.tri(a, c, d, p) }
  box(c, h, p, r = 0) { const cs = cos(r), sn = sin(r), v = [-1, 1].flatMap(x => [-1, 1].flatMap(y => [-1, 1].map(z => { const X = x * h[0], Z = z * h[2]; return [c[0] + X * cs + Z * sn, c[1] + y * h[1], c[2] - X * sn + Z * cs] }))); [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]].forEach(([a, b, d, e]) => this.quad(v[a], v[b], v[d], v[e], p)); return this }
  lathe(c, prof, n, axis, part, sx = 1) { const P = (r, y, a) => axis === 'x' ? [c[0] + y, c[1] + r * cos(a), c[2] + r * sin(a)] : [c[0] + r * cos(a) * sx, c[1] + y, c[2] - r * sin(a)]; for (let i = 0; i < prof.length - 1; i++) for (let j = 0; j < n; j++) { const a = j / n * 2 * PI, b = (j + 1) / n * 2 * PI, [r0, y0] = prof[i], [r1, y1] = prof[i + 1], p = typeof part === 'function' ? part(i, j) : part;
      if (r0 > 1e-6) this.tri(P(r0, y0, a), P(r0, y0, b), P(r1, y1, a), p); if (r1 > 1e-6) this.tri(P(r0, y0, b), P(r1, y1, b), P(r1, y1, a), p) } return this }
  rod(a, b, r, p, n = 6) { const d = b.map((v, i) => v - a[i]), l = hypot(...d), w = d.map(v => v / l), u0 = abs(w[1]) < .9 ? [w[2], 0, -w[0]] : [1, 0, 0], m = hypot(...u0), u = u0.map(v => v / m), v = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]], at = (q, k) => q.map((x, i) => x + (u[i] * cos(k) + v[i] * sin(k)) * r); for (let j = 0; j < n; j++) { const k = j / n * 2 * PI, e = (j + 1) / n * 2 * PI; this.quad(at(a, k), at(a, e), at(b, e), at(b, k), p) } return this }
  mesh(crease = 38) { const F = this.t.filter(([a, b, c]) => { const n = fn(a, b, c); return hypot(...n) > 1e-9 }), at = new Map(), key = p => p.map(v => round(v * 2000)).join(), N = F.map(([a, b, c]) => fn(a, b, c)); F.forEach((f, i) => f.slice(0, 3).forEach(p => { const k = key(p); at.has(k) ? at.get(k).push(i) : at.set(k, [i]) }));
    const o = { pos: [], N: [], W: [], A: [], ix: [] }, seen = new Map(), cc = cos(rad(crease)); F.forEach((f, i) => { const li = hypot(...N[i]); f.slice(0, 3).forEach(p => { let n = [0, 0, 0]; for (const j of at.get(key(p))) { const lj = hypot(...N[j]), dt = (N[i][0] * N[j][0] + N[i][1] * N[j][1] + N[i][2] * N[j][2]) / li / lj; if (dt > cc) n = n.map((v, q) => v + N[j][q]) } const l = hypot(...n) || 1; n = n.map(v => v / l);
      const k = key(p) + '|' + f[3] + '|' + n.map(v => round(v * 40)).join(); if (!seen.has(k)) { seen.set(k, seen.size); o.pos.push(...p); o.N.push(...n); const W = [0, 0, 0, 0, 0]; W[f[3]] = 1; o.W.push(...W); o.A.push(max(.35, min(1, .55 + p[1] * .9))) } o.ix.push(seen.get(k)) }) }); return typed(o) } }
const fn = (a, b, c) => { const u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]); return [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]] };

// die-cast cars, front at +z. Paints: 0 body, 1 glass, 2 tyres and black trim, 3 chrome and lamps, 4 second colour (roof, tail lamps)
function car(name, { st, w, wt, wheels, wr = .31, duo, plate = 1 }) { if (!want(name)) return;   // st: stations back to front [z, sill, belt, top, width factor, glass on the side after it?, glass on top after it?]
  const make = far => { const H = new Hard(), S = far ? st : st.flatMap((a, i) => { const b = st[i + 1]; if (!b || b[0] - a[0] < .3) return [a]; const m = a.map((v, j) => j < 5 ? (v + b[j]) / 2 : v); if (abs(a[3] - b[3]) < .12) m[3] += .012; return [a, m] });
    const ring = ([z, y0, yb, yt, k]) => { const W = w * k, cab = yt - yb > .1, Wt = cab ? wt * (.55 + .45 * k) : W * .93, yr = yt - (cab ? .07 : .045); return [[0, y0, z], [W * .86, y0, z], [W * .97, y0 + .09, z], [W, y0 + (yb - y0) * .55, z], [W * .975, yb - .03, z], [W * .955, yb, z], [cab ? Wt : W * .92, max(yb + .004, yr), z], [Wt * .8, yt - .012, z], [0, yt, z]] };
    const R = S.map(ring); for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < 8; j++) { const part = j === 0 ? 2 : j === 1 ? 2 : j === 5 && S[i][5] ? 1 : j >= 6 && S[i][6] ? 1 : duo && j >= 6 && S[i][3] > duo && S[i + 1][3] > duo ? 4 : 0;
      const [a, b, c, d] = [R[i][j], R[i][j + 1], R[i + 1][j + 1], R[i + 1][j]]; H.quad(a, b, c, d, part); const m = p => [-p[0], p[1], p[2]]; H.quad(m(d), m(c), m(b), m(a), part) }
    [[R[0], 1], [R[R.length - 1], -1]].forEach(([r, s]) => { for (let j = 1; j < 8; j++) { const m = p => [-p[0], p[1], p[2]], a = r[0], b = r[j], c = r[j + 1]; if (s > 0) { H.tri(a, c, b, 0); H.tri(a, m(b), m(c), 0) } else { H.tri(a, b, c, 0); H.tri(a, m(c), m(b), 0) } } });
    wheels.forEach(z => [1, -1].forEach(s => { const x = s * w; H.lathe([x - s * .13, wr, z], s > 0 ? [[0, 0], [wr + .055, 0], [wr + .055, .134], [wr, .134]] : [[wr, -.134], [wr + .055, -.134], [wr + .055, 0], [0, 0]], far ? 8 : 18, 'x', 2); H.lathe([x - s * .1, wr, z], s > 0 ? [[wr, 0], [wr, .125], [wr * .93, .14], [wr * .66, .14], [wr * .62, .115], [0, .135]] : [[0, -.135], [wr * .62, -.115], [wr * .66, -.14], [wr * .93, -.14], [wr, -.125], [wr, 0]], far ? 8 : 18, 'x', i => (s > 0 ? i >= 3 : i <= 1) ? 3 : 2) }));
    const F = st[st.length - 1], B = st[0], yl = (F[1] + F[2]) / 2 + .1, yb = (B[1] + B[2]) / 2 + .12, wf = w * F[4], wb = w * B[4];
    [1, -1].forEach(s => { H.box([s * wf * .7, yl, F[0] - .005], [wf * .17, .055, .03], 3); H.box([s * wb * .84, yb, B[0] + .01], [wb * .09, .09, .03], 4) });
    if (!far) { H.box([0, F[1] + .1, F[0]], [wf * .96, .055, .045], 2); H.box([0, B[1] + .1, B[0]], [wb * .96, .055, .045], 2); H.box([0, yl - .01, F[0]], [wf * .42, .035, .02], 2); if (plate) { H.box([0, F[1] + .12, F[0] + .05], [.2, .045, .006], 3); H.box([0, yb - .1, B[0] - .03], [.2, .045, .006], 3) }
      const zi = st.findIndex(q => q[6] && q[3] - st[st.length - 1][3] > .2); [1, -1].forEach(s => H.box([s * (w + .07), st[st.length - 3][2] + .06, st[st.length - 3][0] - .42], [.06, .05, .035], 0)) }
    return H.mesh(34) };
  put(name, 'car', make(0), make(1)) }
car('car_mini', { w: .8, wt: .6, wheels: [-1.12, 1.1], st: [[-1.72, .3, .82, .86, .84, 0, 0], [-1.66, .24, .86, .93, .93, 0, 1], [-1.4, .2, .88, 1.36, .98, 1, 0], [-1.02, .2, .88, 1.46, 1, 0, 0], [-.96, .2, .88, 1.47, 1, 1, 0], [.02, .2, .87, 1.47, 1, 0, 0], [.08, .2, .87, 1.46, 1, 1, 0], [.36, .2, .87, 1.4, 1, 1, 1], [.92, .2, .86, .95, .99, 0, 0], [1.45, .22, .78, .82, .94, 0, 0], [1.72, .28, .66, .69, .84, 0, 0]] });
car('car_hatch', { w: .87, wt: .66, wheels: [-1.28, 1.26], st: [[-1.98, .32, .84, .9, .86, 0, 0], [-1.92, .24, .88, .98, .95, 0, 1], [-1.55, .2, .9, 1.4, .99, 1, 0], [-1.12, .2, .9, 1.47, 1, 0, 0], [-1.05, .2, .9, 1.475, 1, 1, 0], [-.14, .2, .89, 1.48, 1, 0, 0], [-.07, .2, .89, 1.475, 1, 1, 0], [.3, .2, .88, 1.41, 1, 1, 1], [.98, .2, .87, .96, .99, 0, 0], [1.6, .22, .78, .84, .95, 0, 0], [1.98, .28, .64, .68, .84, 0, 0]] });
car('car_sedan', { w: .89, wt: .65, wheels: [-1.38, 1.38], st: [[-2.26, .34, .84, .9, .86, 0, 0], [-2.18, .26, .88, .94, .95, 0, 0], [-1.6, .2, .9, .97, .99, 0, 1], [-1.02, .2, .9, 1.38, 1, 1, 0], [-.75, .2, .9, 1.43, 1, 0, 0], [-.68, .2, .9, 1.435, 1, 1, 0], [.02, .2, .89, 1.44, 1, 0, 0], [.09, .2, .89, 1.435, 1, 1, 0], [.4, .2, .88, 1.37, 1, 1, 1], [1.08, .2, .87, .95, .99, 0, 0], [1.85, .22, .78, .83, .95, 0, 0], [2.26, .28, .64, .68, .84, 0, 0]] });
car('car_van', { w: .95, wt: .86, wheels: [-1.45, 1.5], wr: .33, st: [[-2.4, .34, 1.1, 1.94, .96, 0, 0], [-2.34, .26, 1.1, 2.02, .99, 0, 0], [.55, .22, 1.1, 2.04, 1, 0, 0], [.62, .22, 1.1, 2.03, 1, 1, 0], [1.15, .22, 1.08, 1.94, 1, 1, 1], [1.72, .22, 1.02, 1.13, .98, 0, 0], [2.2, .24, .88, .93, .93, 0, 0], [2.4, .3, .72, .76, .86, 0, 0]] });
car('bus', { w: 1.2, wt: 1.14, wheels: [-3, 3.4], wr: .44, duo: 2.5, plate: 0, st: [[-5.9, .36, 1.2, 2.72, .95, 0, 0], [-5.8, .3, 1.2, 2.84, 1, 0, 0], ...[-5.2, -3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9].flatMap(z => [[z, .28, 1.2, 2.86, 1, 1, 0], [z + 1.2, .28, 1.2, 2.86, 1, 0, 0]]), [5.5, .28, 1.1, 2.84, 1, 1, 0], [5.72, .3, 1.05, 2.72, .98, 1, 1], [5.95, .34, 1, 1.12, .94, 0, 0]] });
if (want('scooter')) { // scooter with its rider left out: parked along the kerbs of Nice
  const P = [cone([0, .42, -.45], [0, .5, -.05], .13, .13, 0, .06), cone([0, .3, -.1], [0, .28, .32], .09, .1, 0, .06), cone([0, .32, .36], [0, .86, .5], .1, .075, 0, .06), cone([0, .62, -.5], [0, .66, -.02], .1, .09, 4, .02), ell([0, .92, .5], [.09, .09, .08], 0, .03), ell([0, .92, .575], [.05, .05, .03], 3, .004), cone([-.27, .98, .42], [.27, .98, .42], .022, .022, 2, .01), ell([0, .66, .62], [.05, .1, .04], 0, .03)];
  [[-.5], [.62]].forEach(([z]) => { const R = .2; for (let i = 0; i < 14; i++) { const a = i / 14 * 2 * PI, b = (i + 1) / 14 * 2 * PI; P.push(cone([0, R + .04 + cos(a) * .17, z + sin(a) * .17], [0, R + .04 + cos(b) * .17, z + sin(b) * .17], .052, .052, 2, .004)) } P.push(ell([0, R + .04, z], [.05, .11, .11], 3, .004)) });
  const f = sculpt(P, .02); put('scooter', 'car', simplify(f, 1100, .05), simplify(f, 160, 1, .1)) }

// street and beach things. Paints depend on the thing; railway.js gives each its colours
const T1 = (name, kind, f) => want(name) && put(name, kind, f(0), f(1));
T1('parasol', 'cloth', far => { const H = new Hard(), n = 8, R = 1.25; for (let j = 0; j < n; j++) { const at = (r, a, y) => [r * cos(a), y, r * sin(a)], a = j / n * 2 * PI, b = (j + 1) / n * 2 * PI, m = (a + b) / 2, q = j % 2, seg = far ? [[0, 2.55], [R, 2.12]] : [[0, 2.56], [.45, 2.47], [.9, 2.32], [R, 2.12]];
    for (let i = 0; i < seg.length - 1; i++) { const [r0, y0] = seg[i], [r1, y1] = seg[i + 1], sg = r1 * .012; if (r0) { H.tri(at(r0, a, y0), at(r1 * .965, m, y1 - .03), at(r1, a, y1), q); H.tri(at(r0, a, y0), at(r0, b, y0), at(r1 * .965, m, y1 - .03), q); H.tri(at(r0, b, y0), at(r1, b, y1), at(r1 * .965, m, y1 - .03), q) } else { H.tri(at(0, 0, y0), at(r1 * .965, m, y1 - .01), at(r1, a, y1), q); H.tri(at(0, 0, y0), at(r1, b, y1), at(r1 * .965, m, y1 - .01), q) } }
    if (!far) { H.quad(at(R, a, 2.12), at(R * .965, m, 2.09), at(R * .965, m, 1.95), at(R, a, 1.99), q); H.quad(at(R * .965, m, 2.09), at(R, b, 2.12), at(R, b, 1.99), at(R * .965, m, 1.95), q) } } H.rod([0, 0, 0], [0, 2.62, 0], .028, 2, far ? 3 : 7); return H.mesh(20) });
T1('lounger', 'cloth', far => { const H = new Hard(); H.box([0, .3, .3], [.3, .045, .68], 0); const c = cos(.75), s = sin(.75); const L = .62, a = [-.3, .3], z0 = -.38; [[0, .045]].forEach(([, t]) => { const p = (x, l, h) => [x, .3 + l * s + h * c, z0 - l * c + h * s]; H.quad(p(-.3, 0, t), p(.3, 0, t), p(.3, L, t), p(-.3, L, t), 0); H.quad(p(.3, 0, -t), p(-.3, 0, -t), p(-.3, L, -t), p(.3, L, -t), 0); H.quad(p(.3, 0, t), p(.3, 0, -t), p(.3, L, -t), p(.3, L, t), 1); H.quad(p(-.3, 0, -t), p(-.3, 0, t), p(-.3, L, t), p(-.3, L, -t), 1); H.quad(p(-.3, L, t), p(.3, L, t), p(.3, L, -t), p(-.3, L, -t), 1) }); if (!far) [[.27, .9], [-.27, .9], [.27, -.3], [-.27, -.3]].forEach(([x, z]) => H.box([x, .13, z], [.025, .13, .025], 1)); return H.mesh() });
T1('chair_blue', 'metal', far => { const H = new Hard(), r = far ? .024 : .016, n = far ? 3 : 5; [-.29, .29].forEach(x => { H.rod([x, 0, .27], [x, .44, .22], r, 0, n).rod([x, 0, -.3], [x, .44, -.2], r, 0, n).rod([x, .44, .24], [x, .42, -.22], r, 0, n).rod([x, .42, -.2], [x, .98, -.42], r, 0, n).rod([x, .66, .2], [x, .68, -.3], r * 1.3, 0, n).rod([x, .44, .22], [x, .66, .2], r, 0, n) }); for (let i = 0; i < (far ? 2 : 6); i++) { const k = far ? 3 : 1; H.box([0, .445 - i * .004, .2 - i * .078 * k], [.29, .01, .028 * k], 0); H.box([0, .54 + i * .085 * k, -.255 - i * .033 * k], [.29, .03 * k, .009], 0) } return H.mesh() });
T1('bistro', 'metal', far => { const H = new Hard(), n = far ? 8 : 20; H.lathe([0, 0, 0], [[0, .74], [.36, .74], [.36, .71], [0, .71]].reverse(), n, 'y', 0); H.rod([0, .02, 0], [0, .71, 0], .025, 1); H.lathe([0, 0, 0], [[.2, 0], [.2, .02], [0, .035]], n, 'y', 1); if (!far) { H.lathe([.14, .74, .05], [[.035, 0], [.045, .09], [0, .085]], 8, 'y', 2); H.lathe([-.12, .74, -.08], [[.035, 0], [.045, .09], [0, .085]], 8, 'y', 2); H.lathe([.02, .74, -.16], [[.03, 0], [.03, .15], [.012, .19], [.012, .24], [0, .24]], 8, 'y', 3) } return H.mesh() });
T1('bistro_chair', 'metal', far => { const H = new Hard(), r = .015, n = far ? 3 : 5; H.box([0, .45, 0], [.2, .016, .19], 1); [[-.18, -.17], [.18, -.17], [-.18, .17], [.18, .17]].forEach(([x, z]) => H.rod([x * 1.1, 0, z * 1.15], [x, .45, z], r, 0, n)); [-.18, .18].forEach(x => H.rod([x, .45, -.17], [x * .95, .88, -.24], r, 0, n)); H.box([0, .8, -.225], [.18, .06, .012], 1); return H.mesh() });
T1('bench', 'metal', far => { const H = new Hard(); for (let i = 0; i < (far ? 1 : 4); i++) { H.box([0, .45, .2 - i * .12 - (far ? .18 : 0)], [.9, .018, far ? .23 : .05], 0) } for (let i = 0; i < (far ? 1 : 3); i++) H.box([0, .6 + i * .12 + (far ? .12 : 0), -.25 - i * .03], [.9, far ? .16 : .048, .016], 0); [-.75, .75].forEach(x => { H.box([x, .22, .17], [.025, .22, .025], 1).box([x, .42, -.24], [.025, .42, .03], 1).box([x, .42, 0], [.022, .02, .24], 1) }); return H.mesh() });
T1('lamp', 'metal', far => { const H = new Hard(), n = far ? 5 : 10; H.lathe([0, 0, 0], [[.17, 0], [.17, .12], [.12, .2], [.12, .55], [.075, .7], [.055, 3.7], [.085, 3.78], [.085, 3.86], [.03, 3.95]], n, 'y', 0); [-1, 1].forEach(s => { H.rod([0, 3.7, 0], [s * .42, 3.86, 0], .028, 0, far ? 3 : 6); H.lathe([s * .45, 3.84, 0], [[.02, 0], [.09, .06], [.14, .36], [0, .36]], far ? 5 : 8, 'y', 1); H.lathe([s * .45, 4.2, 0], [[.17, 0], [.06, .13], [.02, .22], [0, .22]], far ? 5 : 8, 'y', 0) }); return H.mesh() });
T1('palm', 'palm', far => { const H = new Hard(), h = 7.6, bend = y => .5 * (y / h) ** 2, seg = far ? 4 : 15, prof = []; const n = far ? 5 : 9; let last = null; const ringAt = (r, y) => Array.from({ length: n }, (_, j) => { const a = j / n * 2 * PI; return [bend(y) + r * cos(a), y, -r * sin(a)] });
  for (let i = 0; i < seg; i++) { const y0 = i * h / seg - .05, y1 = (i + 1) * h / seg - .05, r = .27 - .1 * i / seg + (i < 1 ? .06 : 0), A = ringAt(r * .86, y0), B = ringAt(r * 1.1, y1); for (let j = 0; j < n; j++) { const k = (j + 1) % n; H.quad(A[j], A[k], B[k], B[j], 2); if (!far) H.tri(B[j], B[k], [bend(y1), y1 + .02, 0], 4) } }
  H.lathe([bend(h), h - .35, 0], [[.12, 0], [.3, .25], [.26, .55], [0, .7]], n, 'y', 2); const N = far ? 11 : 24; for (let i = 0; i < N; i++) { const a = i * 2.39996, up = 1.15 - 1.75 * i / N, L = 2.5 + rnd() * .5, m = far ? 4 : 11; let p = [0, 0], th = up; const pts = [[0, 0]]; for (let k = 0; k < m; k++) { th -= (far ? .37 : .135) * (1 + k * .06); p = [p[0] + cos(th) * L / m, p[1] + sin(th) * L / m]; pts.push(p) }
    const W = (r, y, s) => [bend(h) + cos(a) * r - sin(a) * s, h + .22 + y, sin(a) * r + cos(a) * s]; for (let k = 0; k < m; k++) { const [r0, y0] = pts[k], [r1, y1] = pts[k + 1], t = (k + .5) / m, wd = .46 * sin(PI * min(1, .16 + t * .82)) + .05, c = i % 3 === 0 ? 1 : i > N * .82 ? 3 : 0; [1, -1].forEach(s => { if (far) { H.tri(W(r0, y0, 0), W(r1, y1, 0), W((r0 + r1) / 2 + .15, (y0 + y1) / 2 - .12, s * wd * 1.1), c) } else for (let q = 0; q < 2; q++) { const f = q / 2, g = f + .34, X = [r0 + (r1 - r0) * f, y0 + (y1 - y0) * f], Y = [r0 + (r1 - r0) * g, y0 + (y1 - y0) * g]; H.tri(W(...X, 0), W(...Y, 0), W(X[0] + .26, X[1] - .13 - rnd() * .06, s * wd), c) } }); if (!far) H.quad(W(r0, y0 + .012, -.018), W(r1, y1 + .012, -.014), W(r1, y1 + .012, .014), W(r0, y0 + .012, .018), 1) } }
  if (!far) for (let i = 0; i < 5; i++) { const a = i * 1.3, x = bend(h) + cos(a) * .3, z = sin(a) * .3; H.lathe([x, h - .35 - rnd() * .15, z], [[0, 0], [.09, .08], [.07, .28], [0, .34]], 5, 'y', 3) } return H.mesh(50) });
T1('towel', 'cloth', far => { const H = new Hard(); for (let i = 0; i < 6; i++) H.box([0, .02, -.8 + i * .32], [.42, .018, .16], i % 2); return H.mesh() });
T1('sailboat', 'metal', far => { const H = new Hard(), S = [[-2, .5], [-1.2, .74], [0, .82], [1.2, .6], [2.2, .06]]; for (let i = 0; i < 4; i++) { const [z0, a] = S[i], [z1, b] = S[i + 1]; [1, -1].forEach(s => { const A = [s * a, .55, z0], B = [s * b, .6, z1], C = [s * b * .35, -.1, z1], D = [s * a * .45, -.1, z0]; H.quad(A, D, C, B, 0); H.quad(A, B, C, D, 0); const m = .1; }); H.quad([a, .55, z0], [b, .6, z1], [-b, .6, z1], [-a, .55, z0], 2) } H.quad([-.5, .55, -2], [.5, .55, -2], [.22, -.1, -2], [-.22, -.1, -2], 0); H.rod([0, .5, .35], [0, 6.2, .35], .04, 3, far ? 3 : 6); H.rod([0, 1.15, .35], [0, 1.1, -1.9], .03, 3, far ? 3 : 5);
  const sail = (A, B, C, bow) => { const n = far ? 2 : 6, at = (u, v) => { const p = A.map((x, i) => x + (B[i] - x) * u + (C[i] - x) * v); p[0] += bow * 4 * u * v + bow * 1.6 * (u + v) * (1 - u - v); return p }; for (let i = 0; i < n; i++) for (let j = 0; j < n - i; j++) { const q = [at(i / n, j / n), at((i + 1) / n, j / n), at(i / n, (j + 1) / n)]; [q, [q[0], q[2], q[1]]].forEach(t => H.tri(...t, 1)); if (j < n - i - 1) { const w = [at((i + 1) / n, j / n), at((i + 1) / n, (j + 1) / n), at(i / n, (j + 1) / n)]; [w, [w[0], w[2], w[1]]].forEach(t => H.tri(...t, 1)) } } }; sail([0, 1.2, .3], [0, 6, .3], [0, 1.15, -1.85], .22); sail([0, 1, 2.05], [0, 5.3, .42], [0, 1.05, .5], .16); return H.mesh(50) });

// ---------- write: positions as 16-bit steps, normal + wash, paint weights
if (!isMainThread) parentPort.postMessage(M);
else {
  const n = Math.max(2, Math.min(6, os.cpus().length - 2)), order = ORDER(); (await Promise.all(Array.from({ length: n }, (_, k) => new Promise((r, j) => new Worker(new URL(import.meta.url), { workerData: { k, n } }).on('message', r).on('error', j))))).forEach(m => Object.assign(M, m));
const bufs = [], meta = {}; let off = 0; const push = a => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength), pad = (4 - off % 4) % 4; if (pad) { bufs.push(Buffer.alloc(pad)); off += pad } const o = off; bufs.push(b); off += b.length; return o };
for (const [name, { kind, lods, flock }] of order.map(k => [k, M[k]])) meta[name] = { kind, ...(flock && { flock }), lods: lods.map(m => { const n = m.pos.length / 3; let R = 0; for (const v of m.pos) R = max(R, abs(v)); const p = new Int16Array(n * 3), q = new Int8Array(n * 4), w = new Uint8Array(n * 4);
  for (let i = 0; i < n; i++) { for (let j = 0; j < 3; j++) { p[i * 3 + j] = round(m.pos[i * 3 + j] / R * 32767); q[i * 4 + j] = round(m.N[i * 3 + j] * 127) } q[i * 4 + 3] = round(max(0, min(1, m.A[i])) * 127); for (let j = 0; j < 4; j++) w[i * 4 + j] = round(m.W[i * 5 + j] * 255) }
  return { n, i: m.ix.length, R: +R.toFixed(5), p: push(p), q: push(q), w: push(w), x: push(new Uint16Array(m.ix)) } }) };
fs.writeFileSync(OUT + 'railway.bin', Buffer.concat(bufs)); fs.writeFileSync(OUT + 'railway.json', JSON.stringify(meta)); console.log('railway.bin', (off / 1024).toFixed(0), 'KB,', Object.keys(M).length, 'models');
}
