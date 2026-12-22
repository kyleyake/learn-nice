// The model-railway kit on screen (Kyle, 2026-12-21): loads railway.bin (sculpted by pipeline/railway_kit.mjs), paints each
// copy with its own five colours, and draws near copies in full and far ones simplified. Also the ground of a layout:
// static grass (real fibres), asphalt, gravel, pebbles and a poured-resin sea.
import * as THREE from './three.module.min.js';

// flock: thousands of loose flakes (or upright fibres) glued all over a foam clump, light ones on top, dark ones underneath
function strew(g, { n, s, fl, fibre }) {
  const p = g.attributes.position.array, q = g.attributes.normal.data.array, w = g.attributes.aPaint.array, ix = g.index.array, R0 = g.userData.R, T = ix.length / 3, cum = new Float32Array(T); let tot = 0, S = 9; const r = () => (S = (S * 16807) % 2147483647) / 2147483647;
  for (let t = 0; t < T; t++) { const a = ix[t * 3] * 3, b = ix[t * 3 + 1] * 3, c = ix[t * 3 + 2] * 3, k = R0 / 32767, ux = (p[b] - p[a]) * k, uy = (p[b + 1] - p[a + 1]) * k, uz = (p[b + 2] - p[a + 2]) * k, vx = (p[c] - p[a]) * k, vy = (p[c + 1] - p[a + 1]) * k, vz = (p[c + 2] - p[a + 2]) * k; if (w[ix[t * 3] * 4 + 2] < 128) tot += Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx); cum[t] = tot }
  const V = p.length / 3, N = V + n * 3, P = new Int16Array(N * 3), Q = new Int8Array(N * 4), W = new Uint8Array(N * 4), I = new Uint16Array(ix.length + n * 3), RR = R0 * 1.12, cl = v => Math.max(-32767, Math.min(32767, Math.round(v / RR * 32767)));
  for (let i = 0; i < p.length; i++) P[i] = p[i] / 1.12; Q.set(q); W.set(w); I.set(ix);
  for (let f = 0; f < n; f++) { const x = r() * tot; let lo = 0, hi = T - 1; while (lo < hi) { const m = lo + hi >> 1; cum[m] < x ? lo = m + 1 : hi = m } let u = r(), v = r(); if (u + v > 1) { u = 1 - u; v = 1 - v } const A = [0, 1, 2].map(j => ix[lo * 3 + j]), mix = (a, st, d) => a[A[0] * st + d] * (1 - u - v) + a[A[1] * st + d] * u + a[A[2] * st + d] * v;
    const c = [0, 1, 2].map(d => mix(p, 3, d) * R0 / 32767), nn = [0, 1, 2].map(d => mix(q, 4, d) / 127), ao = mix(q, 4, 3), z = s * (.55 + r() * .9), out = fibre ? 0 : z * (r() * 1.3 - .1), e = V + f * 3, a = [r() - .5, r() - .5, r() - .5], b = [r() - .5, r() - .5, r() - .5], la = Math.hypot(...a), lb = Math.hypot(...b), t = r();
    const tone = fl && t < fl && nn[1] > -.3 ? 3 : t > .9 - nn[1] * .06 ? 4 : t > .56 - nn[1] * .24 ? 1 : 0;
    for (let j = 0; j < 3; j++) { for (let d = 0; d < 3; d++) { const o = fibre ? (j === 2 ? nn[d] * z * 1.6 + a[d] / la * z * .7 : (j ? 1 : -1) * a[d] / la * z * .14) : j === 0 ? a[d] / la * z * .75 : j === 1 ? b[d] / lb * z * .75 : -(a[d] / la + b[d] / lb) * z * .5; P[(e + j) * 3 + d] = cl(c[d] + nn[d] * out + o); Q[(e + j) * 4 + d] = Math.max(-127, Math.min(127, (nn[d] * .85 + a[d] / la * .4) * 110)) }
      Q[(e + j) * 4 + 3] = Math.min(127, fibre ? (j === 2 ? ao * 1.25 + 12 : ao * .5) : ao * (.75 + out / s * .4)); if (tone < 4) W[(e + j) * 4 + tone] = 255; I[ix.length + f * 3 + j] = e + j } }
  const o = new THREE.BufferGeometry(), qb = new THREE.InterleavedBuffer(Q, 4); o.setAttribute('position', new THREE.BufferAttribute(P, 3, true)); o.setAttribute('normal', new THREE.InterleavedBufferAttribute(qb, 3, 0, true)); o.setAttribute('aWash', new THREE.InterleavedBufferAttribute(qb, 1, 3, true)); o.setAttribute('aPaint', new THREE.BufferAttribute(W, 4, true)); o.setIndex(new THREE.BufferAttribute(I, 1)); o.userData.R = RR; return o;
}
// dense: how much of the flock to glue on (phones use less)
export async function loadRailway(base = '', dense = 1) {
  const [meta, buf] = await Promise.all([fetch(base + 'railway.json').then(r => r.json()), fetch(base + 'railway.bin').then(r => r.arrayBuffer())]), K = {};
  for (const [name, { kind, lods, flock }] of Object.entries(meta)) K[name] = { kind, geos: lods.map((m, l) => { const g = new THREE.BufferGeometry(), q = new THREE.InterleavedBuffer(new Int8Array(buf, m.q, m.n * 4), 4);
    g.setAttribute('position', new THREE.BufferAttribute(new Int16Array(buf, m.p, m.n * 3), 3, true)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(q, 3, 0, true)); g.setAttribute('aWash', new THREE.InterleavedBufferAttribute(q, 1, 3, true));
    g.setAttribute('aPaint', new THREE.BufferAttribute(new Uint8Array(buf, m.w, m.n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(buf, m.x, m.i), 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.8); g.userData.R = m.R; return flock ? strew(g, l ? { ...flock, n: Math.round(flock.n * .07), s: flock.s * 3 } : { ...flock, n: Math.round(flock.n * dense) }) : g }) };
  return K;
}
// ---------- paints. Hobby enamels: strong but a little chalky, as in a box of hand-painted H0 figures
const C = s => s.split(' ').map(h => parseInt(h, 16));
export const PAINT = {
  top: C('b8322c e9e2d2 2f5f8e d9a534 47704a 7d3440 e7d9b8 5b86a8 c9663a 2f3a4e f0ede4 8a9a5b d8879a 3d7f83 b9aa8c 6b4f7a'), bottom: C('39455c 6d6250 2d3038 b5a17c 5a6b7c 4b3b30 8b8778 3f5340 cfc3a4'), dress: C('c8413a e8b83e 3f78a8 e9e3d4 d57a94 4f8a68 7b4a7e e07a3c 2f4a70 b9d0d8'),
  skin: C('e2a884 d99b76 e8b795 c98a63 9a6444 6f452f dba27d'), hair: C('2c211b 4a3222 7a5230 b98a4a d6b36c 8d8a86 cfcac2 6e3a22'), acc: C('2a2422 5a3a26 7a2a26 e6dcc6 34424f 8a6a44'), swim: C('c8322e 2f6fa8 e8b43a 2c8c86 e27a90 f0ebe0 34465e'),
  car: C('b3211f e9e7df 24507c d9a02e 2c3138 8aa9bd 3f6a50 c9c3b4 a9b0b5 e6dfcc 7a1f2a 5f97a8'), foam: [C('5f7c34 8da24a 5a4632 e8e2d4 364d22'), C('6f8a3e a0b159 5e4a36 e8e2d4 42592a'), C('4f7038 7b9850 54402e e8e2d4 2d4522'), C('7f8d42 b0b464 5e4a36 e8e2d4 4d5a2c')],
};
let sd = 77; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647, pk = a => a[Math.floor(R() * a.length)];
export const seedKit = s => { sd = s };
export function paintFor(name, kind) {
  if (kind === 'foam') { const f = name === 'cypress' ? C('3f5a30 5b7540 54402e e8e2d4 263a1e') : name === 'pine' ? C('4c6a34 71884a 7a4e34 e8e2d4 2c4422') : name === 'lichen' ? pk([C('8b9a54 b9bd7c 5a4632 e8e2d4 5b6a38'), C('9a8f4e c4b572 5a4632 e8e2d4 6a6234')]) : [...pk(PAINT.foam)]; if (/bloom|flower/.test(name)) f[3] = pk(C('d4487c e06a9c e8e2d8 c73a4e e9b83c b066b0')); return f }
  if (kind === 'car') return name === 'bus' ? C('e8e4d8 1c2329 23211f 9a9ea1 2f7fa6') : name === 'scooter' ? [pk(C('b3211f 8fc0b4 e9e7df 2c3138 d9a02e 24507c')), 0x222222, 0x201e1c, 0xc9ccce, 0x4a2f22] : [name === 'car_van' ? pk(C('e9e7df e9e7df 24507c c9a24a 8aa9bd')) : pk(PAINT.car), 0x161c22, 0x1d1b1a, 0x9a9ea1, 0xa81d18];
  if (name === 'dog') { const c = pk(C('8a5a34 d9b98a 2b2623 e6ddcc')); return [c, pk(C('b3322c 2f5f8e')), 0, 0x181412, pk(C('e8e0d0 5a3a24'))] }
  if (/bather/.test(name)) { const s = pk(PAINT.swim); return [s, s, pk(PAINT.skin), pk(PAINT.hair), pk(C('e6d3a0 e9e2d2'))] }
  if (/waiter/.test(name)) return C('f0ede4 23252b dba27d 2c211b 8c8f92'); if (/suit/.test(name)) { const c = pk(C('39455c 2d3038 6d6250 7a7468')); return [c, c, pk(PAINT.skin), pk(PAINT.hair), pk(PAINT.acc)] }
  if (/woman_(dress|stand|hat|sit)/.test(name)) { const d = pk(PAINT.dress); return [R() < .7 ? d : 0xf0ede4, d, pk(PAINT.skin), pk(PAINT.hair), name === 'woman_hat' ? 0xe6d3a0 : pk(PAINT.acc)] }
  return [pk(PAINT.top), pk(PAINT.bottom), pk(PAINT.skin), pk(PAINT.hair), pk(PAINT.acc)];
}
const FIXED = { chair_blue: C('2a68ad 2a68ad 2a68ad 2a68ad 2a68ad'), bistro: C('e4ddd0 2f3a36 f0ede4 3f6a3c b3322c'), bistro_chair: C('2f3a36 b0402e 0 0 0'), bench: C('4a7350 26332c 0 0 0'), lamp: C('2a4337 fbeec4 0 0 0'), palm: C('5d7f38 8a9c4c 7d6248 a8914e 57402c'), sailboat: C('f1ede2 f6f2e6 b98a58 d6cfc0 0') };
const CLOTH = [C('2f6fb3 f2ede0 d8cdb4 0 0'), C('f2ede0 e2b33c d8cdb4 0 0'), C('c23a34 f2ede0 d8cdb4 0 0'), C('f2ede0 3c8f8a d8cdb4 0 0')];

const NOISE = `
float rh(vec3 p) { p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float rn(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f);
  return mix(mix(mix(rh(i), rh(i + vec3(1,0,0)), f.x), mix(rh(i + vec3(0,1,0)), rh(i + vec3(1,1,0)), f.x), f.y), mix(mix(rh(i + vec3(0,0,1)), rh(i + vec3(1,0,1)), f.x), mix(rh(i + vec3(0,1,1)), rh(i + vec3(1,1,1)), f.x), f.y), f.z); }
`;
// five paints from the packed colours; the border between two paints is sharpened to a brush edge
export const PAINT_VS = 'attribute vec4 aPaint; attribute float aWash; attribute vec4 iPack; attribute vec2 iPack2; varying vec4 vPaint; varying vec4 vLoc; flat varying vec4 vPack; flat varying vec2 vPack2;\n';
export const PAINT_FS = 'varying vec4 vPaint; varying vec4 vLoc; flat varying vec4 vPack; flat varying vec2 vPack2;\n' + NOISE + `
vec3 unp(float v) { vec3 c = vec3(floor(v / 65536.), floor(mod(v, 65536.) / 256.), mod(v, 256.)) / 255.; return c * c * (c * .3 + .7); }
float W5[5];
vec3 paint() { W5[0] = vPaint.x; W5[1] = vPaint.y; W5[2] = vPaint.z; W5[3] = vPaint.w; W5[4] = max(0., 1. - vPaint.x - vPaint.y - vPaint.z - vPaint.w); float s = 0.; for (int i = 0; i < 5; i++) { W5[i] *= W5[i]; W5[i] *= W5[i]; W5[i] *= W5[i]; W5[i] *= W5[i]; s += W5[i]; } for (int i = 0; i < 5; i++) W5[i] /= max(s, 1e-12);
  return unp(vPack.x) * W5[0] + unp(vPack.y) * W5[1] + unp(vPack.z) * W5[2] + unp(vPack.w) * W5[3] + unp(vPack2.x) * W5[4]; }
`;
const LOOK = {   // what each kind of thing is made of: colour work, gloss
  figure: `float nz = rn(vLoc.xyz * 26.) * .6 + rn(vLoc.xyz * 70.) * .4; c *= .93 + nz * .14; c *= mix(vec3(.36, .3, .27), vec3(1.), smoothstep(.12, .85, vLoc.w)); c *= 1. + .16 * smoothstep(.9, 1., vLoc.w); rough = .42 + nz * .16 - W5[4] * .12 + W5[2] * .06;`,
  foam: `float fw = length(fwidth(vLoc.xyz)), a = rn(vLoc.xyz * 24. + vPack2.y * 9.), k = 1. - smoothstep(.02, .07, fw); c *= mix(1., .55 + a * .85, k * (1. - W5[2] * .5)); c *= .84 + rn(vLoc.xyz * 1.7 + vPack2.y * 30.) * .32; c *= mix(vec3(.4, .46, .36), vec3(1.), smoothstep(.05, .8, vLoc.w)); rough = 1.;`,
  car: `float dl = min(abs(vLoc.z - .04), min(abs(vLoc.z - .98), abs(vLoc.z + .92))); c *= 1. - .75 * W5[0] * (1. - smoothstep(.006, .006 + fwidth(vLoc.z) + .004, dl)) * step(.34, vLoc.y) * step(vLoc.y, .9); c *= mix(.45, 1., smoothstep(.3, .75, vLoc.w)); rough = W5[0] * .24 + W5[1] * .07 + W5[2] * .8 + W5[3] * .2 + W5[4] * .3; metal = W5[3] * .85;`,
  cloth: `c *= .92 + rn(vLoc.xyz * vec3(60., 20., 60.)) * .16; rough = .85;`,
  metal: `c *= .92 + rn(vLoc.xyz * 18.) * .14; rough = .42;`,
  palm: `float fw = length(fwidth(vLoc.xyz)); c *= .8 + rn(vLoc.xyz * 5.) * .4; c *= gl_FrontFacing ? 1. : .8; rough = .7;`,
};
function material(kind, env) {
  const m = new THREE.MeshStandardMaterial({ roughness: .6, side: kind === 'palm' || kind === 'cloth' || kind === 'foam' ? THREE.DoubleSide : THREE.FrontSide }); if (env) { m.envMap = env; m.envMapIntensity = kind === 'car' ? 1.1 : kind === 'metal' ? .4 : .14 }
  m.customProgramCacheKey = () => 'rail-' + kind; m.userData.rail = true;
  m.onBeforeCompile = sh => { sh.vertexShader = PAINT_VS + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vPaint = aPaint; vPack = iPack; vPack2 = iPack2; vLoc = vec4(position * length(instanceMatrix[0].xyz), aWash);');
    sh.fragmentShader = PAINT_FS + sh.fragmentShader.replace('#include <color_fragment>', `float rough = .6, metal = 0.; { vec3 c = paint(); ${LOOK[kind]} diffuseColor.rgb = c; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rough;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metal;') + '';
    if (kind === 'foam') sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
    if (kind === 'foam' || kind === 'palm') sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n reflectedLight.directDiffuse += diffuseColor.rgb * .035;');   // a little light through the leaves
    if (kind === 'metal') sh.fragmentShader = sh.fragmentShader.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n if (unp(vPack.y).r > .9 && unp(vPack.y).b < .75) totalEmissiveRadiance += unp(vPack.y) * W5[1] * 1.8;') };
  return m;
}

// ---------- copies: add(), then build(); update() sorts them into near (full) and far (simple) when the view has moved
const REACH = { figure: 42, foam: 78, car: 60, cloth: 40, metal: 34, palm: 80 };
export class Railway {
  constructor(kit, { env = null, reach = 1 } = {}) { this.kit = kit; this.env = env; this.reach = reach; this.items = {}; this.group = new THREE.Group(); this.mats = {}; this.last = null }
  add(name, x, y, z, ry = 0, s = 1, paint) { const k = this.kit[name]; if (!k) throw new Error('no model ' + name); (this.items[name] ||= []).push([x, y, z, ry, s, paint || FIXED[name] || (k.kind === 'cloth' ? pk(CLOTH) : paintFor(name, k.kind)), R()]); return this }
  get count() { return Object.values(this.items).reduce((a, l) => a + l.length, 0) }
  build() {
    this.sets = Object.entries(this.items).map(([name, list]) => { const { kind, geos } = this.kit[name], mat = this.mats[kind] ||= material(kind, this.env), n = list.length;
      const M = new Float32Array(n * 16), P = new Float32Array(n * 4), P2 = new Float32Array(n * 2); list.forEach(([x, y, z, ry, s, c, r], i) => { M.set([Math.cos(ry) * s, 0, -Math.sin(ry) * s, 0, 0, s, 0, 0, Math.sin(ry) * s, 0, Math.cos(ry) * s, 0, x, y, z, 1], i * 16); P.set([c[0], c[1], c[2], c[3]], i * 4); P2.set([c[4], r], i * 2) });
      const lods = geos.map(g0 => { const g = new THREE.BufferGeometry(); for (const k in g0.attributes) g.setAttribute(k, g0.attributes[k]); g.setIndex(g0.index); const Rr = g0.userData.R; g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1.8); g.boundingBox = new THREE.Box3(new THREE.Vector3(-1, -1, -1), new THREE.Vector3(1, 1, 1));
        const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), b = new THREE.InstancedBufferAttribute(new Float32Array(n * 2), 2); g.setAttribute('iPack', a); g.setAttribute('iPack2', b);
        const im = new THREE.InstancedMesh(g, mat, n); im.count = 0; im.frustumCulled = false; im.castShadow = im.receiveShadow = true; im.userData.minis = name; im.userData.R = Rr; this.group.add(im); return im });
      return { name, kind, list, M, P, P2, lods } }); return this.group }
  // call with the camera's place; true if anything changed
  update(cam, force) { if (!force && this.last && this.last.distanceTo(cam) < Math.max(1.5, this.last.y * .06)) return false; this.last = (this.last || new THREE.Vector3()).copy(cam);
    for (const s of this.sets) { const d2 = (REACH[s.kind] * this.reach) ** 2, c = [0, 0]; s.list.forEach(([x, y, z], i) => { const l = (x - cam.x) ** 2 + (y - cam.y) ** 2 + (z - cam.z) ** 2 < d2 ? 0 : 1, im = s.lods[l], j = c[l]++, A = im.instanceMatrix.array, r = im.userData.R; for (let q = 0; q < 16; q++) A[j * 16 + q] = s.M[i * 16 + q] * (q < 12 ? r : 1); im.geometry.attributes.iPack.array.set(s.P.subarray(i * 4, i * 4 + 4), j * 4); im.geometry.attributes.iPack2.array.set(s.P2.subarray(i * 2, i * 2 + 2), j * 2) });
      s.lods.forEach((im, l) => { im.count = c[l]; im.visible = c[l] > 0; im.instanceMatrix.needsUpdate = im.geometry.attributes.iPack.needsUpdate = im.geometry.attributes.iPack2.needsUpdate = true }) }
    return true }
}

// ---------- static grass: patches of upright fibres, three greens and some straw, laid over a lawn (x, z, w, d, y)
export function staticGrass(lawns, { density = 260, reach = 95, phone = false } = {}) {
  const S = 1.5, n = Math.round(density * S * S * (phone ? .5 : 1)), p = new Float32Array(n * 9), t = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) { const x = (R() - .5) * S, z = (R() - .5) * S, a = R() * 6.3, h = .1 + R() * .13, w = phone ? .016 : .011, lx = (R() - .5) * .14, lz = (R() - .5) * .14, r = R(); p.set([x - Math.cos(a) * w, 0, z - Math.sin(a) * w, x + Math.cos(a) * w, 0, z + Math.sin(a) * w, x + lx, h, z + lz], i * 9); t.set([0, r, 0, r, 1, r], i * 6) }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 9).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setAttribute('aT', new THREE.BufferAttribute(t, 2));
  const places = []; lawns.forEach(([x, z, w, d, y]) => { const nx = Math.ceil(w / S), nz = Math.ceil(d / S), sx = w / nx / S, sz = d / nz / S; for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) places.push([x + (i + .5) * w / nx, y, z + (j + .5) * d / nz, sx, sz, Math.floor(R() * 4) * Math.PI / 2]) });
  const m = new THREE.MeshStandardMaterial({ roughness: 1, side: THREE.DoubleSide }); m.customProgramCacheKey = () => 'rail-grass';
  m.onBeforeCompile = sh => { sh.vertexShader = 'attribute vec2 aT; varying vec2 vT; varying vec3 vG;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vT = aT; vG = (instanceMatrix * vec4(position, 1.)).xyz;');
    sh.fragmentShader = 'varying vec2 vT; varying vec3 vG;\n' + NOISE + sh.fragmentShader.replace('#include <color_fragment>', GRASSCOL + ' diffuseColor.rgb = grass(vG, vT.y) * mix(.42, 1.18, vT.x);').replace('void main() {', GRASSFN + 'void main() {').replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;') };
  const im = new THREE.InstancedMesh(g, m, places.length), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), M4 = new THREE.Matrix4(); im.receiveShadow = true; im.castShadow = false; im.frustumCulled = false; im.userData.minis = 'grass';
  im.userData.update = cam => { let k = 0; for (const [x, y, z, sx, sz, r] of places) { const d = Math.hypot(x - cam.x, y - cam.y, z - cam.z); if (d > reach) continue; const f = Math.max(.02, Math.min(1, (reach - d) / 25)), odd = Math.round(r / Math.PI * 2) % 2; q.setFromAxisAngle(up, r); im.setMatrixAt(k++, M4.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(odd ? sz : sx, f, odd ? sx : sz))) } im.count = k; im.visible = k > 0; im.instanceMatrix.needsUpdate = true };
  return im;
}
const GRASSCOL = '', GRASSFN = `vec3 grass(vec3 p, float r) { float a = rn(vec3(p.x * .45, 1.7, p.z * .45)), b = rn(vec3(p.x * 1.6, 8.3, p.z * 1.6)); vec3 c = mix(vec3(.095, .15, .035), vec3(.21, .27, .075), clamp(a * .7 + b * .5 - .1 + (r - .5) * .7, 0., 1.)); c = mix(c, vec3(.36, .31, .13), step(.86, r) * .75 + smoothstep(.62, .85, a) * .28); return c; }\n`;

// ---------- the ground, all worked out from where a point is on the table: no tiles, no repeats
const GROUND = {
  asphalt: `float g = rn(P * 30.) * .6 + rn(P * 61.) * .4, s = rn(P * .09) * .55 + rn(P * .31 + 4.) * .3 + rn(P * 1.3) * .15; c = mix(vec3(.105, .105, .108), vec3(.2, .195, .188), s); c *= 1. + (g - .5) * .9 * fine; h = g; rough = .93;`,
  prom: `float g = rn(P * 30.) * .6 + rn(P * 61.) * .4, s = rn(P * .07 + 9.) * .6 + rn(P * .4) * .4; c = mix(vec3(.3, .2, .175), vec3(.41, .29, .25), s); c *= 1. + (g - .5) * .6 * fine; h = g; rough = .9;`,
  gravel: `float g = rn(P * 21.) * .65 + rn(P * 47.) * .35, s = rn(P * .3) * .6 + rn(P * 1.7) * .4; c = mix(vec3(.38, .31, .2), vec3(.56, .48, .34), s); c *= .82 + mix(.5, g, fine) * .5; h = g * 2.; rough = 1.;`,
  soil: `float g = rn(P * 18.), a = rn(P * vec3(.45, 1., .45) + vec3(0., 1.7, 0.)); c = mix(vec3(.09, .135, .035), vec3(.19, .235, .075), a * .8 + rn(P * 1.6) * .3); c = mix(c, vec3(.17, .125, .07), .18); c *= .75 + mix(.5, g, fine) * .5; h = g; rough = 1.;`,
  beach: `vec2 b = P.xz * 3.1; vec2 ib = floor(b), fb = fract(b); float d1 = 9., d2 = 9.; vec2 id; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = vec2(float(x), float(y)); vec2 r = o + vec2(rh(vec3(ib + o, 1.)), rh(vec3(ib + o, 2.))) * .8 + .1 - fb; float d = dot(r, r); if (d < d1) { d2 = d1; d1 = d; id = ib + o; } else if (d < d2) d2 = d; }
    float e = sqrt(d2) - sqrt(d1), t = rh(vec3(id, 5.)), k = 1. - smoothstep(.08, .3, fw); vec3 st = mix(vec3(.27, .27, .27), vec3(.62, .6, .55), t); st = mix(st, vec3(.42, .33, .26), step(.86, t)); float wet = smoothstep(uShore - 5.5, uShore - .5, P.z + rn(P * .25) * 3.); vec3 av = mix(vec3(.4, .39, .365), vec3(.5, .485, .45), rn(P * .16)); c = mix(av, st * (.35 + .65 * smoothstep(0., .22, e)), k); c *= 1. - wet * .5; h = min(e, .4) * 3. * k; rough = mix(.85, .3, wet);`,
  sea: `float z = P.z - uShore, wob = (rn(vec3(P.x * .09, 0., 3.)) - .5) * 5. + (rn(vec3(P.x * .4, 0., 7.)) - .5) * 1.2, dp = z + wob; c = mix(vec3(.2, .47, .46), vec3(.03, .235, .36), smoothstep(-1., 14., dp)); c = mix(c, vec3(.012, .075, .19), smoothstep(10., 40., dp)); c *= .9 + rn(P * .12) * .2;
    float w1 = rn(vec3(P.x * .55 + rn(P * .2) * 3., 0., P.z * 1.5)) + .5 * rn(vec3(P.x * 1.6, 3., P.z * 3.6)); h = w1 * 2.2 * (1. - smoothstep(.15, .6, fw)); float lace = rn(vec3(P.x * 1.4, 0., P.z * 2.2)) * .6 + rn(P * 4.5) * .4; float f1 = smoothstep(1.7, .3, abs(dp - .2)) , f2 = smoothstep(1., 0., abs(dp - 5. - rn(vec3(P.x * .15, 0., 0.)) * 3.)) * .7, f3 = smoothstep(.9, 0., abs(dp - 11. - rn(vec3(P.x * .1, 4., 0.)) * 5.)) * .45; float foam = smoothstep(.42, .7, lace + max(f1 * .55, max(f2, f3) * .42) - .12) * step(.01, f1 + f2 + f3) * max(f1, max(f2, f3)); c = mix(c, vec3(.82, .86, .86), clamp(foam * 1.2, 0., .92)); rough = mix(.09, .7, foam);`,
};
export function groundMaterial(kind, { env, shore = 0 } = {}) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1 }); if (env) { m.envMap = env; m.envMapIntensity = kind === 'sea' ? .9 : .12 } m.customProgramCacheKey = () => 'rail-ground-' + kind; m.userData.rail = true;
  m.onBeforeCompile = sh => { sh.uniforms.uShore = { value: shore }; sh.vertexShader = 'varying vec3 vP;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n vP = (modelMatrix * vec4(transformed, 1.)).xyz;');
    sh.fragmentShader = 'varying vec3 vP; uniform float uShore;\n' + NOISE + sh.fragmentShader.replace('#include <color_fragment>', `float rough = 1., h = 0.; { vec3 P = vP, c; float fw = length(fwidth(vP.xz)), fine = 1. - smoothstep(.02, .09, fw); ${GROUND[kind]} diffuseColor.rgb = c; }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rough;')
      .replace('#include <normal_fragment_maps>', `{ vec3 dx = dFdx(-vViewPosition), dy = dFdy(-vViewPosition); float hx = dFdx(h) * ${kind === 'sea' ? '.11' : '.012'}, hy = dFdy(h) * ${kind === 'sea' ? '.11' : '.012'}; vec3 r1 = cross(dy, normal), r2 = cross(normal, dx); float det = dot(dx, r1); normal = normalize(abs(det) * normal - sign(det) * (hx * r1 + hy * r2)); }`) };
  return m;
}
