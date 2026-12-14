// Miniatures (Kyle, 2026-12-14: "like a model railway"): free CC0 people, cars, trees and street things by Quaternius
// and KayKit (Kay Lousberg), baked by pipeline/mock_minis.mjs into minis.bin / minis.json: one mesh per model with its
// colours in the vertices. Every copy of a model is drawn in one go (instancing), painted matte like a hand-painted figure.
import { THREE } from './kit.js';

export async function loadMinis(base = '', file = 'minis') {
  const [meta, buf] = await Promise.all([fetch(base + file + '.json').then(r => r.json()), fetch(base + file + '.bin').then(r => r.arrayBuffer())]);
  const G = {};
  for (const [name, m] of Object.entries(meta)) {
    const g = new THREE.BufferGeometry(), c8 = new Uint8Array(buf, m.c, m.n * 3), col = new Float32Array(m.n * 3);
    for (let i = 0; i < col.length; i++) col[i] = Math.pow(c8[i] / 255, 2.2);   // stored sRGB; three wants linear
    g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(buf, m.p, m.n * 3), 3));
    g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(buf, m.nr, m.n * 3), 3, true));
    g.setAttribute('color', new THREE.BufferAttribute(col, 3));
    g.setIndex(new THREE.BufferAttribute(m.big ? new Uint32Array(buf, m.ix, m.i) : new Uint16Array(buf, m.ix, m.i), 1));
    g.userData.size = m.size; G[name] = g;
  }
  return G;
}

// place: { name: [[x, y, z, rotY, scale], ...] } -> a group of instanced meshes
export function placeMinis(G, place, { gloss = {} } = {}) {
  const grp = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  for (const [name, list] of Object.entries(place)) {
    if (!list.length || !G[name]) continue;
    const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: gloss[name] ?? .78, metalness: 0 });
    const im = new THREE.InstancedMesh(G[name], mat, list.length); im.castShadow = im.receiveShadow = true;
    list.forEach(([x, y, z, ry, s = 1], i) => { q.setFromAxisAngle(up, ry); m4.compose(new THREE.Vector3(x, y, z), q, new THREE.Vector3(s, s, s)); im.setMatrixAt(i, m4) });
    im.computeBoundingSphere(); im.userData.minis = name; grp.add(im);
  }
  return grp;
}
