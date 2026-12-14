// Paper map (Kyle, 2026-12-14: "a toggle in the real map to use this type of map or the original; test Musiciens"):
// the quartier's real buildings rebuilt as the paper catalog's façades, baked by pipeline/paper_facades.mjs (tiles)
// and pipeline/paper_bake.py (walls and roofs per footprint). Drawn with three.js in a MapLibre custom layer; the plain
// extrusions of the same buildings are hidden by matching their colour, roof colour and height. setPaper(map, true|false).
const QUARTIERS = ['musiciens'];
let THREE = null, state = null;

const VS = `
attribute float el; attribute vec2 auv; attribute vec4 info; attribute vec3 col;
uniform float uEx;
varying vec3 vN; varying vec2 vUV; varying vec4 vInfo; varying vec3 vCol; varying float vH;
void main() {
  vN = normal; vUV = auv; vInfo = info; vCol = col; vH = position.z;
  gl_Position = projectionMatrix * vec4(position.xy, position.z + el * uEx, 1.);
}`;
const FS = `
precision highp float;
uniform sampler2D uAtlas, uRelief; uniform float uNV, uCols; uniform vec3 uSun, uPaper;
varying vec3 vN; varying vec2 vUV; varying vec4 vInfo; varying vec3 vCol; varying float vH;
float hash(vec3 p) { return fract(sin(dot(p, vec3(12.9898, 78.233, 37.719))) * 43758.5453); }
void main() {
  float kind = floor(vInfo.w / 32. + .01), row = mod(vInfo.w, 32.);
  vec3 N = normalize(vN), base = vCol; float ao = 1.;
  if (kind < .5) {                                     // a façade: pick the storey's tile and one of three takes per bay
    float G = vInfo.x, F = vInfo.y, H = vInfo.z, v = max(vUV.y, 0.), n = max(1., floor((H - G) / F + .5));
    float r, ty, fi = 0.;
    if (v < G) { r = 0.; ty = v / G; }
    else { fi = floor((v - G) / F); ty = fract((v - G) / F); r = (fi >= n - 1. && n > 1.) ? 3. : fi < .5 ? 1. : 2.; if (fi > n - 1.) ty = 1.; }
    float bay = floor(vUV.x), alt = floor(hash(vec3(bay, fi, row + vInfo.z)) * 2.999);
    vec2 cell = vec2(r * 3. + alt, row), inC = clamp(vec2(fract(vUV.x), ty), .01, .99);
    vec2 uv = vec2((cell.x + inC.x) / uCols, 1. - (cell.y + 1. - inC.y) / uNV);
    vec2 gx = vec2(dFdx(vUV.x) / uCols, dFdx(vUV.y) / (uNV * F)) * 1.6, gy = vec2(dFdy(vUV.x) / uCols, dFdy(vUV.y) / (uNV * F)) * 1.6;   // a little softer from afar: windows blur instead of sparkling
    vec4 tc = texture2DGradEXT(uAtlas, uv, gx, gy), rl = texture2DGradEXT(uRelief, uv, gx, gy);
    float mask = step(.5, rl.b), depth = (rl.b - mask * .5) * 2.;
    vec2 nxy = rl.rg * 2. - 1.; vec3 T = vec3(-N.y, N.x, 0.);
    N = normalize(T * nxy.x + vec3(0., 0., 1.) * nxy.y + N * sqrt(max(0., 1. - dot(nxy, nxy))));
    ao = mix(.5, 1., smoothstep(.05, .4, depth));
    base = tc.rgb * mix(vec3(1.), vCol, mask);
    if (vUV.y < 0.) base = vCol * .8;                  // below the street: the plinth
  } else if (kind < 1.5) { base = vCol * .97; }       // a wall against a neighbour: blank
  else {                                                // roofs: rows of tiles, faint on terraces, fading out before they shimmer
    float t = kind > 2.5 ? .35 : 1., w = fwidth(vUV.y * 2.8), rows = smoothstep(.35, .65, fract(vUV.y * 2.8)) * (1. - smoothstep(.25, .6, w));
    base = vCol * (1. - t * .05 * rows); }
  float lit = .62 + .38 * max(dot(N, uSun), 0.) + .1 * N.z;
  vec3 c = base * lit * ao;
  c = mix(c, uPaper, .06);                              // a little of the paper in everything, as on the rest of the map
  gl_FragColor = vec4(c, 1.);
}`;

async function load(slug) {
  const [meta, buf] = await Promise.all([fetch(`paper/${slug}.json`).then(r => r.json()), fetch(`paper/${slug}.bin`).then(r => r.arrayBuffer())]);
  const L = meta.layout, g = new THREE.BufferGeometry(), a = (k, T) => new T(buf, L[k][0], L[k][1]);
  g.setAttribute('position', new THREE.BufferAttribute(a('p', Float32Array), 3));
  g.setAttribute('el', new THREE.BufferAttribute(a('el', Float32Array), 1));
  g.setAttribute('normal', new THREE.BufferAttribute(a('n', Int8Array), 3, true));
  g.setAttribute('auv', new THREE.BufferAttribute(a('uv', Float32Array), 2));
  g.setAttribute('info', new THREE.BufferAttribute(a('info', Float32Array), 4));
  g.setAttribute('col', new THREE.BufferAttribute(a('c', Uint8Array), 3, true));
  g.setIndex(new THREE.BufferAttribute(a('i', Uint32Array), 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e9);
  return { meta, g };
}

async function build(map) {
  THREE = THREE || await import('./mock/three.module.min.js');
  const fac = await fetch('paper/facades.json').then(r => r.json());
  const tl = new THREE.TextureLoader(), tex = f => new Promise(res => tl.load(f, t => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; res(t) }));
  const [atlas, relief] = await Promise.all([tex('paper/facades.png'), tex('paper/facades_n.png')]);
  const paper = map.getPaintProperty('bg', 'background-color') || '#f5eee0', pc = new THREE.Color(paper);
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide,
    uniforms: { uAtlas: { value: atlas }, uRelief: { value: relief }, uNV: { value: fac.vars.length }, uCols: { value: fac.rows.length * fac.alt }, uEx: { value: 0 },
      uSun: { value: new THREE.Vector3(-.45, .55, .7).normalize() }, uPaper: { value: new THREE.Vector3(pc.r, pc.g, pc.b) } } });
  const parts = await Promise.all(QUARTIERS.map(load));
  const scenes = parts.map(({ meta, g }) => { const s = new THREE.Scene(), m = new THREE.Mesh(g, mat); m.frustumCulled = false; s.add(m);
    const mc = maplibregl.MercatorCoordinate.fromLngLat(meta.origin, 0); return { s, mc, k: mc.meterInMercatorCoordinateUnits() } });
  const cam = new THREE.Camera(); let renderer;
  const layer = { id: 'paperq', type: 'custom', renderingMode: '3d',
    onAdd(m, gl) { renderer = new THREE.WebGLRenderer({ canvas: m.getCanvas(), context: gl, antialias: true }); renderer.autoClear = false },
    render(gl, args) {
      const t = map.getTerrain && map.getTerrain(); mat.uniforms.uEx.value = t ? (t.exaggeration || 1) : 0;
      const M = new THREE.Matrix4().fromArray(args.defaultProjectionData ? args.defaultProjectionData.mainMatrix : args);
      for (const { s, mc, k } of scenes) {
        cam.projectionMatrix = M.clone().multiply(new THREE.Matrix4().makeTranslation(mc.x, mc.y, 0).scale(new THREE.Vector3(k, -k, k)));
        renderer.resetState(); renderer.render(s, cam);
      }
    } };
  // MapLibre's 'within' and 'distance' don't test polygons, so each baked building is matched by its own colour, roof colour and height
  // (paper_bake.py checks the key is unique: one building elsewhere in Nice shares a Musiciens key)
  const K = ['concat', ['coalesce', ['get', 'c'], ''], ['coalesce', ['get', 'rc'], ''], ['to-string', ['get', 'h']]];
  const hide = parts.map(({ meta }) => ['in', K, ['literal', meta.keys]]);
  return { layer, hide, mat };
}

window.setPaper = async function setPaper(map, on) {
  if (!on) { if (map.getLayer('paperq')) map.removeLayer('paperq'); if (state) ['bld', 'roof', 'bldcut'].forEach(id => map.getLayer(id) && map.setFilter(id, state.old[id] || null)); state = state && { ...state, old: {} }; return false }
  if (map.getLayer('paperq')) return true;
  if (!state || !state.layer) state = { ...(await build(map)), old: {} };
  ['bld', 'roof', 'bldcut'].forEach(id => { if (!map.getLayer(id)) return; const old = map.getFilter(id); state.old[id] = old; const out = ['!', ['any', ...state.hide]]; map.setFilter(id, old ? ['all', old, out] : out) });
  map.addLayer(state.layer, map.getLayer('roof') ? 'roof' : undefined);
  return true;
};
