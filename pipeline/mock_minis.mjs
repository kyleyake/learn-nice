// Miniatures for the paper mock (Kyle, 2026-12-14: people, cars, bushy trees and street things "like a model railway").
// Free CC0 models, baked here into one small file the phone loads at once (app/mock/minis.bin + minis.json):
//   Quaternius (quaternius.com, CC0): Ultimate Modular Men / Women (people), Ultimate Nature (trees, bushes, flowers),
//     Ultimate House Interior (round table), Street pack (sign); via github.com/trebeljahr/quaternius-showcase (public/glb)
//   KayKit City Builder Bits by Kay Lousberg (CC0): cars, bench, street light, bins, traffic light;
//     github.com/KayKit-Game-Assets/KayKit-City-Builder-Bits-1.0 (addons/kaykit_city_builder_bits/Assets/gltf)
// Put them in sources/minis/ (people in men/ and women/, KayKit .gltf/.bin/.png in kaykit/), then
//   npm i three@0.170.0 pngjs   (anywhere up the tree)   and   node pipeline/mock_minis.mjs
// Each model becomes one mesh with its colours in the vertices (KayKit's palette texture is sampled per vertex), is
// simplified (the people had 12,500 vertices each, fingers and all), stood on the origin. People are posed here:
// standing, walking and sitting, by turning their bones, then baked (the women's Adventurer breaks when posed: left out).
import fs from 'fs'; import path from 'path';
import * as THREE from 'three'; import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { SimplifyModifier } from 'three/examples/jsm/modifiers/SimplifyModifier.js';
import { mergeVertices, mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { PNG } from 'pngjs';

const SRC = 'sources/minis/', OUT = 'app/mock/';
globalThis.ProgressEvent ||= class extends Event { constructor(t, o = {}) { super(t); Object.assign(this, o) } };   // the loader reports progress; Node has no ProgressEvent
const loader = new GLTFLoader();
async function load(file) {
  if (file.endsWith('.glb')) { const b = fs.readFileSync(file); return new Promise((r, j) => loader.parse(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '', r, j)) }
  const j = JSON.parse(fs.readFileSync(file, 'utf8')), dir = path.dirname(file);   // .gltf: inline the buffers, leave the texture out (sampled by hand)
  j.buffers.forEach(b => b.uri = 'data:application/octet-stream;base64,' + fs.readFileSync(path.join(dir, b.uri)).toString('base64'));
  const tex = j.images?.[0] && PNG.sync.read(fs.readFileSync(path.join(dir, j.images[0].uri)));
  delete j.images; delete j.textures; delete j.samplers; (j.materials || []).forEach(m => { if (m.pbrMetallicRoughness) delete m.pbrMetallicRoughness.baseColorTexture });
  const g = await new Promise((r, x) => loader.parse(JSON.stringify(j), '', r, x)); g.tex = tex; return g;
}

// turn a bone so that, in world space, it is rotated by (axis, angle) from where it is now
const Q = new THREE.Quaternion(), WQ = new THREE.Quaternion(), PQ = new THREE.Quaternion();
function turn(root, name, axis, deg) {
  const b = root.getObjectByName(name); if (!b) return; root.updateMatrixWorld(true);
  b.getWorldQuaternion(WQ); b.parent.getWorldQuaternion(PQ);
  Q.setFromAxisAngle(new THREE.Vector3(...axis).normalize(), deg * Math.PI / 180);
  b.quaternion.copy(PQ.invert().multiply(Q.multiply(WQ))); root.updateMatrixWorld(true);
}
const X = [1, 0, 0], Z = [0, 0, 1];
const POSES = {
  stand: r => { turn(r, 'UpperArmL', Z, -72); turn(r, 'UpperArmR', Z, 72); turn(r, 'LowerArmL', X, -12); turn(r, 'LowerArmR', X, -12) },
  walk: r => { POSES.stand(r); turn(r, 'UpperArmL', X, 18); turn(r, 'UpperArmR', X, -18);
    turn(r, 'UpperLegL', X, -17); turn(r, 'UpperLegR', X, 14); turn(r, 'LowerLegR', X, 20) },
  sit: r => { turn(r, 'UpperArmL', Z, -70); turn(r, 'UpperArmR', Z, 70); turn(r, 'UpperArmL', X, -35); turn(r, 'UpperArmR', X, -35); turn(r, 'LowerArmL', X, -40); turn(r, 'LowerArmR', X, -40);
    turn(r, 'UpperLegL', X, -88); turn(r, 'UpperLegR', X, -84); turn(r, 'LowerLegL', X, 86); turn(r, 'LowerLegR', X, 80) },
};

const lin = c => c.clone().convertLinearToSRGB();
function bake(g, keep) {   // every mesh in its world place, posed, colours in the vertices, as one geometry
  g.scene.updateMatrixWorld(true); const parts = [], v = new THREE.Vector3();
  g.scene.traverse(o => { if (!o.isMesh) return;
    let geo = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(); o.geometry = geo; const p = geo.attributes.position, uv = geo.attributes.uv, n = p.count;
    const mats = [].concat(o.material), col = new Float32Array(n * 3), pos = new Float32Array(n * 3);
    const groups = geo.groups.length ? geo.groups : [{ start: 0, count: n, materialIndex: 0 }];
    for (const gr of groups) { const m = mats[gr.materialIndex] || mats[0], c = lin(m.color);
      for (let i = gr.start; i < gr.start + gr.count; i++) { let r = c.r, gg = c.g, b = c.b;
        if (g.tex && uv) { const t = g.tex, x = Math.min(t.width - 1, Math.max(0, Math.floor((uv.getX(i) % 1 + 1) % 1 * t.width))), y = Math.min(t.height - 1, Math.max(0, Math.floor((uv.getY(i) % 1 + 1) % 1 * t.height))), k = (y * t.width + x) * 4;
          r *= t.data[k] / 255; gg *= t.data[k + 1] / 255; b *= t.data[k + 2] / 255 }
        col.set([r, gg, b], i * 3) } }
    for (let i = 0; i < n; i++) { v.fromBufferAttribute(p, i); if (o.isSkinnedMesh) o.applyBoneTransform(i, v); v.applyMatrix4(o.matrixWorld); pos.set([v.x, v.y, v.z], i * 3) }
    const out = new THREE.BufferGeometry(); out.setAttribute('position', new THREE.BufferAttribute(pos, 3)); out.setAttribute('color', new THREE.BufferAttribute(col, 3)); parts.push(out) });
  let geo = mergeVertices(mergeGeometries(parts), 1e-4);
  if (keep && geo.attributes.position.count > keep) { for (const k of [keep, keep * 1.3, keep * 1.7, keep * 2.5]) {   // the simplifier now and then breaks a model: then keep more of it
      const s = mergeVertices(new SimplifyModifier().modify(geo, geo.attributes.position.count - Math.round(k)), 1e-4); if (!s.attributes.position.array.some(Number.isNaN)) { geo = s; break } } }
  geo.computeBoundingBox(); const bb = geo.boundingBox, c = bb.getCenter(new THREE.Vector3());
  geo.translate(-c.x, -bb.min.y, -c.z); geo.computeVertexNormals(); geo.computeBoundingBox();
  return geo;
}

const LIST = [];   // [name, file, keep vertices, pose]
for (const sex of ['men', 'women']) for (const f of fs.readdirSync(SRC + sex)) for (const pose of ['stand', 'walk', 'sit']) LIST.push([`${sex === 'men' ? 'm' : 'w'}_${f.replace('.glb', '')}_${pose}`.toLowerCase(), sex + '/' + f, 900, pose]);
['CommonTree_1', 'CommonTree_2', 'CommonTree_3', 'CommonTree_4'].forEach(n => LIST.push([n.toLowerCase(), n + '.glb', 1400]));
['Bush_1', 'Bush_2', 'BushBerries_1', 'Flowers', 'Table_RoundSmall', 'Sign_NoParking'].forEach(n => LIST.push([n.toLowerCase(), n + '.glb', 700]));
['car_hatchback', 'car_sedan', 'car_stationwagon', 'car_taxi', 'car_police', 'bench', 'streetlight', 'trash_A', 'trash_B', 'trafficlight_A', 'bush'].forEach(n => LIST.push(['k_' + n.toLowerCase(), 'kaykit/' + n + '.gltf', 1500]));

const bufs = [], meta = {}; let off = 0;
const push = a => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); const pad = (4 - (off % 4)) % 4; if (pad) { bufs.push(Buffer.alloc(pad)); off += pad } bufs.push(b); const o = off; off += b.length; return o };
for (const [name, file, keep, pose] of LIST) {
  const g = await load(SRC + file); if (pose) POSES[pose](g.scene);
  const geo = bake(g, keep), p = geo.attributes.position, n = geo.attributes.normal, c = geo.attributes.color, ix = geo.index.array;
  const nn = new Int8Array(p.count * 3), cc = new Uint8Array(p.count * 3);
  for (let i = 0; i < p.count * 3; i++) { nn[i] = Math.round(n.array[i] * 127); cc[i] = Math.round(Math.pow(Math.min(1, Math.max(0, c.array[i])), 1 / 2.2) * 255) }   // colours stored sRGB
  const big = p.count > 65535, s = geo.boundingBox.getSize(new THREE.Vector3());
  meta[name] = { n: p.count, i: ix.length, p: push(new Float32Array(p.array)), nr: push(nn), c: push(cc), ix: push(big ? new Uint32Array(ix) : new Uint16Array(ix)), big, size: s.toArray().map(v => +v.toFixed(3)) };
  console.log(name, p.count, 'verts', meta[name].size.join(' x '));
}
fs.writeFileSync(OUT + 'minis.bin', Buffer.concat(bufs)); fs.writeFileSync(OUT + 'minis.json', JSON.stringify(meta));
console.log('minis.bin', (off / 1024).toFixed(0), 'KB');
