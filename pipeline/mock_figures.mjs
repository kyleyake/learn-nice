// Painted figures for the paper mock (Kyle, 2026-12-14: "real miniature figures, not low-poly digital"): people from the
// Microsoft Rocketbox avatar library (MIT licence, github.com/microsoft/Microsoft-Rocketbox), posed and baked like a
// hand-painted HO figure: the paint taken from their texture images into the vertices (flat areas of colour, no photo),
// simplified to a few thousand vertices. Writes app/mock/figures.bin + figures.json (the format minis.js reads).
// Inputs in sources/minis/rocketbox/<Name>/: <Name>.fbx (Assets/Avatars/Adults/<Name>/Export) and body.png, head.png,
// opacity.png (its Textures/*_color.tga made PNG, 512 px). Needs three@0.170.0 and pngjs: node pipeline/mock_figures.mjs
import fs from 'fs';
import * as THREE from 'three'; import { FBXLoader } from 'three/examples/jsm/loaders/FBXLoader.js';
import { SimplifyModifier } from 'three/examples/jsm/modifiers/SimplifyModifier.js';
import { mergeVertices } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { PNG } from 'pngjs';
THREE.TextureLoader.prototype.load = function () { return new THREE.Texture() };   // textures are read by hand below
const SRC = 'sources/minis/rocketbox/', OUT = 'app/mock/', KEEP = +(process.env.KEEP || 2600);

const Q = new THREE.Quaternion(), WQ = new THREE.Quaternion(), PQ = new THREE.Quaternion();
function turn(root, name, axis, deg) {   // turn a bone by (axis, angle) in world space
  const b = root.getObjectByName(name); if (!b) throw new Error('no bone ' + name); root.updateMatrixWorld(true);
  b.getWorldQuaternion(WQ); b.parent.getWorldQuaternion(PQ);
  Q.setFromAxisAngle(new THREE.Vector3(...axis).normalize(), deg * Math.PI / 180);
  b.quaternion.copy(PQ.invert().multiply(Q.multiply(WQ))); root.updateMatrixWorld(true);
}
const X = [1, 0, 0], Z = [0, 0, 1], B = s => 'Bip01_' + s;
const arms = (r, d = 32) => { turn(r, B('L_UpperArm'), Z, -d); turn(r, B('R_UpperArm'), Z, d) };   // from their A-pose to arms hanging
const POSES = {
  stand: r => { arms(r); turn(r, B('L_Forearm'), X, -8); turn(r, B('R_Forearm'), X, -8) },
  walk: r => { arms(r, 30); turn(r, B('L_UpperArm'), X, 16); turn(r, B('R_UpperArm'), X, -16); turn(r, B('L_Forearm'), X, -14); turn(r, B('R_Forearm'), X, -14);
    turn(r, B('L_Thigh'), X, -16); turn(r, B('R_Thigh'), X, 13); turn(r, B('R_Calf'), X, 18) },
  sit: r => { arms(r, 28); turn(r, B('L_UpperArm'), X, -30); turn(r, B('R_UpperArm'), X, -30); turn(r, B('L_Forearm'), X, -45); turn(r, B('R_Forearm'), X, -45);
    turn(r, B('L_Thigh'), X, -86); turn(r, B('R_Thigh'), X, -82); turn(r, B('L_Calf'), X, 84); turn(r, B('R_Calf'), X, 78) },
};

function bake(o, tex) {
  o.updateMatrixWorld(true); const pos = [], col = [], v = new THREE.Vector3();
  o.traverse(m => { if (!m.isMesh) return;
    const g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry; m.geometry = g; const p = g.attributes.position, uv = g.attributes.uv, mats = [].concat(m.material);
    for (const gr of (g.groups.length ? g.groups : [{ start: 0, count: p.count, materialIndex: 0 }])) {
      const name = mats[gr.materialIndex].name, t = tex[/head/.test(name) ? 'head' : /opacity/.test(name) ? 'opacity' : 'body'];
      for (let i = gr.start; i < gr.start + gr.count; i += 3) {   // a triangle at a time; hair and lashes cards are kept only where they are opaque
        const cs = []; let a = 0;
        for (let k = 0; k < 3; k++) { const u = ((uv.getX(i + k) % 1) + 1) % 1, w = ((uv.getY(i + k) % 1) + 1) % 1, x = Math.min(t.width - 1, Math.floor(u * t.width)), y = Math.min(t.height - 1, Math.floor((1 - w) * t.height)), j = (y * t.width + x) * 4;
          cs.push([t.data[j], t.data[j + 1], t.data[j + 2]]); a += t.data[j + 3] }
        if (a / 3 < 140) continue;
        for (let k = 0; k < 3; k++) { v.fromBufferAttribute(p, i + k); if (m.isSkinnedMesh) m.applyBoneTransform(i + k, v); v.applyMatrix4(m.matrixWorld); pos.push(v.x, v.y, v.z);
          col.push(...cs[k].map(c => Math.pow(c / 255, 2.2))) } } } });
  let geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo = mergeVertices(geo, 1e-3);
  for (const k of [KEEP, KEEP * 1.4, KEEP * 2]) { const s = mergeVertices(new SimplifyModifier().modify(geo, geo.attributes.position.count - Math.round(k)), 1e-3); if (!s.attributes.position.array.some(Number.isNaN)) { geo = s; break } }
  geo.computeBoundingBox(); const bb = geo.boundingBox, c = bb.getCenter(new THREE.Vector3()), sc = 1.75 / H;   // metres: everyone 1.75 m tall standing
  geo.translate(-c.x, -bb.min.y, -c.z); geo.scale(sc, sc, sc); geo.computeVertexNormals(); geo.computeBoundingBox(); return geo;
}

let H = 1, POSE = 'stand'; const bufs = [], meta = {}; let off = 0;
const push = a => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength), pad = (4 - (off % 4)) % 4; if (pad) { bufs.push(Buffer.alloc(pad)); off += pad } bufs.push(b); const o = off; off += b.length; return o };
for (const name of fs.readdirSync(SRC)) {
  const tex = Object.fromEntries(['body', 'head', 'opacity'].map(k => { const t = PNG.sync.read(fs.readFileSync(`${SRC}${name}/${k}.png`)); return [k, t] }));
  for (const pose of ['stand', 'walk', 'sit']) {
    const b = fs.readFileSync(`${SRC}${name}/${name}.fbx`), o = new FBXLoader().parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '');
    o.updateMatrixWorld(true); H = new THREE.Box3().setFromObject(o).getSize(new THREE.Vector3()).y; POSE = pose; POSES[pose](o);
    const geo = bake(o, tex), p = geo.attributes.position, n = geo.attributes.normal, c = geo.attributes.color, ix = geo.index.array;
    const nn = new Int8Array(p.count * 3), cc = new Uint8Array(p.count * 3);
    for (let i = 0; i < p.count * 3; i++) { nn[i] = Math.round(n.array[i] * 127); cc[i] = Math.round(Math.pow(Math.min(1, Math.max(0, c.array[i])), 1 / 2.2) * 255) }
    const key = (name.startsWith('F') ? 'f_' : 'm_') + name.replace(/\D/g, '').replace(/^0+/, '') + '_' + pose, s = geo.boundingBox.getSize(new THREE.Vector3());
    meta[key] = { n: p.count, i: ix.length, p: push(new Float32Array(p.array)), nr: push(nn), c: push(cc), ix: push(new Uint16Array(ix)), big: false, size: s.toArray().map(v => +v.toFixed(3)) };
    console.log(key, p.count, 'verts', meta[key].size.join(' x '));
  }
}
fs.writeFileSync(OUT + 'figures.bin', Buffer.concat(bufs)); fs.writeFileSync(OUT + 'figures.json', JSON.stringify(meta));
console.log('figures.bin', (off / 1024).toFixed(0), 'KB');
