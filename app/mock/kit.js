// Paper kit: the shared pieces for card models (Kyle's style E, 2026-12-14: handmade, colours a little softened toward
// the paper, strong light and shade). Every piece is card with a real thickness, a coloured face and a paler cut edge,
// cut a little unevenly and laid a layer proud of what is under it.
import * as THREE from './three.module.min.js';
export { THREE };
// ?pop: full colour, white cut edges, neutral tone mapping, a sky (the toy-diorama trial); ?pop=soft: the softer version Kyle is shaping
export const POP = new URLSearchParams(location.search).has('pop'), SOFT = POP && new URLSearchParams(location.search).get('pop') === 'soft';
export const PHONE = matchMedia('(pointer: coarse)').matches;   // phones: lighter settings so Safari keeps the page
export const T = SOFT ? .06 : .035;                // soft: chunkier card (Kyle, 2026-12-14: layering, chunkiness, imperfection)
let seed = 7; export const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; export const jit = a => (rnd() - .5) * 2 * a;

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
export const tone = col => new THREE.Color(col).lerp(new THREE.Color('#efe3cc'), SOFT ? .07 : POP ? 0 : .12).offsetHSL(0, SOFT ? -.06 : 0, 0);
export const face = (col, extra = {}) => mats[col + Object.keys(extra)] ||= new THREE.MeshStandardMaterial({ color: tone(col), ...(SOFT ? {} : { map: FIB ||= fibreTex(), bumpMap: FIB, bumpScale: 1.6 }), roughness: .95, metalness: 0, ...extra });
export const edge = col => { const c = new THREE.Color(col).lerp(new THREE.Color(POP && !SOFT ? '#ffffff' : '#fbf5e8'), POP && !SOFT ? .9 : .7); return face('#' + c.getHexString()) };

const WB = SOFT ? .022 : .014;                     // how unevenly each card is cut
export function card(shape, col, depth = T, wobble = 1) {
  let nE = 0; (Array.isArray(shape) ? shape : [shape]).forEach(sh => [sh, ...(sh.holes || [])].forEach(c => c.curves.forEach(k => k.isEllipseCurve && nE++)));
  const g = new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false, curveSegments: PHONE ? (nE > 6 ? 2 : 4) : nE > 40 ? 2 : nE > 6 ? 3 : 6 });   // arcs get points by how many there are: tile rows and railings were ~90M vertices and crashed the phone
  g.translate(0, 0, -depth);
  const p = g.attributes.position, hs = Math.sin(p.getX(0) * 12.9898 + p.getY(0) * 78.233 + p.count) * 43758.5453, tx = ((hs - Math.floor(hs)) - .5) * .008 * wobble, ty = ((hs * 7.1 - Math.floor(hs * 7.1)) - .5) * .008 * wobble;   /* not rnd(): that would reshuffle the town */   // the card tilts a little as a whole: a bend made its square faces crease along the diagonal (Kyle)
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i);
    p.setXYZ(i, x + Math.sin(y * 9.1 + x * 2.3) * WB * wobble, y + Math.sin(x * 8.3 - y * 1.7) * WB * wobble, p.getZ(i) + (x * tx + y * ty)) }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, [face(col), edge(col)]); m.castShadow = m.receiveShadow = true; m.rotation.z = jit((SOFT ? .014 : .006) * wobble); return m;
}
export const rect = (x, y, w, h) => { const s = new THREE.Shape(); s.moveTo(x, y); s.lineTo(x + w, y); s.lineTo(x + w, y + h); s.lineTo(x, y + h); s.closePath(); return s };
export const hole = (x, y, w, h) => { const p = new THREE.Path(); p.moveTo(x, y); p.lineTo(x, y + h); p.lineTo(x + w, y + h); p.lineTo(x + w, y); p.closePath(); return p };
export const archHole = (x, y, w, h) => { const p = new THREE.Path(), r = w / 2; p.moveTo(x, y); p.lineTo(x + w, y); p.lineTo(x + w, y + h - r); p.absarc(x + r, y + h - r, r, 0, Math.PI, false); p.lineTo(x, y); return p };
export const archShape = (x, y, w, h) => { const s = new THREE.Shape(), r = w / 2; s.moveTo(x, y); s.lineTo(x + w, y); s.lineTo(x + w, y + h - r); s.absarc(x + r, y + h - r, r, 0, Math.PI, false); s.lineTo(x, y); return s };
export const ring = (x, y, w, h, b) => { const s = rect(x - b, y - b, w + 2 * b, h + 2 * b); s.holes.push(hole(x, y, w, h)); return s };
export const disc = (r) => { const s = new THREE.Shape(); s.absarc(0, 0, r, 0, Math.PI * 2, false); return s };
export function scallops(L, h, r) {
  const s = new THREE.Shape(), n = Math.max(1, Math.round(L / (2 * r))), rr = L / n / 2;
  s.moveTo(0, h); s.lineTo(L, h); s.lineTo(L, rr);
  for (let i = n - 1; i >= 0; i--) s.absarc((2 * i + 1) * rr, rr, rr, 0, Math.PI, true);
  s.lineTo(0, h); return s;
}
// a balustrade: a strip with baluster-shaped gaps
export function balustrade(L, h) {
  const s = rect(0, 0, L, h), n = Math.floor(L / .28);
  for (let i = 0; i < n; i++) { const x = .14 + i * (L - .28) / n; s.holes.push(hole(x + .04, .12, .14, h - .26)) }
  return s;
}
export const put = (parent, m, x = 0, y = 0, z = 0) => { m.position.set(x + jit(SOFT ? .03 : .02), y + jit(SOFT ? .03 : .02), z); parent.add(m); return m };

// a standard scene: renderer with soft shadows, warm key light from the upper left, sky fill
export function stage({ bg = '#efe6d6', shadowSize = 60 } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, PHONE ? 1.5 : 2)); renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = POP ? THREE.NeutralToneMapping : THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = SOFT ? 1 : POP ? 1 : 1.05;
  document.body.appendChild(renderer.domElement);
  const scene = new THREE.Scene(); scene.background = new THREE.Color(SOFT ? '#cfe4ec' : POP ? '#a9dcf3' : bg);
  const camera = new THREE.PerspectiveCamera(38, innerWidth / innerHeight, .5, 2000);
  scene.add(SOFT ? new THREE.HemisphereLight('#cfe0f5', '#d6c09c', .55) : new THREE.HemisphereLight('#dfe9f2', '#c7ae8c', POP ? .8 : .5));
  const key = new THREE.DirectionalLight(SOFT ? '#fff4ea' : '#ffe2bd', SOFT ? 3.1 : POP ? 2.8 : 3.6); key.castShadow = true;
  Object.assign(key.shadow.camera, { left: -shadowSize, right: shadowSize, top: shadowSize, bottom: -shadowSize, near: 1, far: shadowSize * 6 });
  key.shadow.mapSize.set(PHONE ? 2048 : 4096, PHONE ? 2048 : 4096); key.shadow.bias = SOFT ? -.0006 : -.0003; key.shadow.normalBias = SOFT ? .09 : .03;   // soft: no striped acne on the ground and thin layers key.shadow.radius = SOFT ? 2.5 : 4;
  scene.add(key, key.target);
  addEventListener('resize', () => { camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); renderer.setSize(innerWidth, innerHeight) });
  return { renderer, scene, camera, key };
}

// ?pop=soft lighting: a soft room environment for varied ambient light, and ground-truth ambient occlusion
// (contact shadows in corners, under cornices and inside openings), so the card does not look flat
export async function polish(renderer, scene, camera, opt = {}) {
  if (!SOFT) return () => renderer.render(scene, camera);
  const [{ RoomEnvironment }, { EffectComposer }, { RenderPass }, { GTAOPass }, { OutputPass }] = await Promise.all([
    import('./addons/environments/RoomEnvironment.js'), import('./addons/postprocessing/EffectComposer.js'), import('./addons/postprocessing/RenderPass.js'),
    import('./addons/postprocessing/GTAOPass.js'), import('./addons/postprocessing/OutputPass.js')]);
  const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .35;
  const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(innerWidth * renderer.getPixelRatio(), innerHeight * renderer.getPixelRatio(), { samples: PHONE ? 2 : 4, type: THREE.HalfFloatType }));   // keep antialiasing through the passes
  comp.addPass(new RenderPass(scene, camera));
  const ao = new GTAOPass(scene, camera, innerWidth, innerHeight); ao.updateGtaoMaterial({ radius: .9, distanceExponent: 1.5, thickness: 1.2, scale: 1, samples: 16 }); ao.updatePdMaterial({ radius: 8, rings: 3, samples: 16 }); ao.blendIntensity = .85; if (opt.grade) { ao.updateGtaoMaterial({ radius: 1.8, distanceExponent: 1.5, thickness: 2, scale: 1.2, samples: 16 }); ao.updatePdMaterial({ radius: 14, rings: 4, samples: 24, lumaPhi: 10, depthPhi: 2, normalPhi: 3 }); ao.blendIntensity = .9 }   /* smoothed wider: its speckle crawled along the creases as the view moved */   /* lamp: deeper darkening in recesses and corners, so faces in shade still show their shape */   // gentler, smoother: no speckled black lines in thin joints
  window.__ao = ao; window.__polish = opt;   // the Settings sliders change the shading and the blur (opt.dof) live
  if (PHONE) { const ss = ao.setSize.bind(ao); ao.setSize = (w, h) => ss(Math.ceil(w / 2), Math.ceil(h / 2)) }   // half-size shading pass on the phone (it's soft anyway)
  comp.addPass(ao);
  let bokeh = null;                                                // ?dio: depth of field focused on what you look at, like a macro photo of a model
  if (opt.dof) { const { BokehPass } = await import('./addons/postprocessing/BokehPass.js'); bokeh = new BokehPass(scene, camera, { focus: 100, aperture: .0001, maxblur: .006 }); // the blur reads the depth the shading pass already drew, instead of drawing the whole city again for it
    bokeh.materialBokeh.defines.DEPTH_PACKING = 0;
    // autofocus (Kyle: what I look at is blurry): focus on what is at the middle of the screen, read from the
    // depth right here on the GPU, not on the orbit point (often the ground behind the buildings facing you); falls back to it on empty sky.
    // The blur also eases off as that distance grows, so the whole model stays readable from afar
    bokeh.materialBokeh.fragmentShader = bokeh.materialBokeh.fragmentShader.replace('float factor = ( focus + viewZ );', `
      float fs = 0., fn = 0.;   // the middle of the screen: the average of four points close round the exact centre
      for (int i = 0; i < 4; i++) { vec2 o = vec2(float(i % 2) * 2. - 1., float(i / 2) * 2. - 1.) * vec2(.012, .008);
        float d = getDepth(vec2(.5, .5) + o); if (d < .9999) { fs += -getViewZ(d); fn += 1.; } }
      float F = fn > 0. ? fs / fn : focus;
      float ap = aperture / F * clamp(70. / F, .12, 1.);
      float factor = ( F + viewZ ) * ap / max(aperture, 1e-6);`);
    bokeh.materialBokeh.needsUpdate = true; bokeh.uniforms.tDepth.value = ao.normalRenderTarget.depthTexture;
    bokeh.render = function (renderer, writeBuffer, readBuffer) { this.uniforms.tColor.value = readBuffer.texture; this.uniforms.nearClip.value = this.camera.near; this.uniforms.farClip.value = this.camera.far;
      renderer.setRenderTarget(this.renderToScreen ? null : writeBuffer); if (!this.renderToScreen) renderer.clear(); this.fsQuad.render(renderer) };
    comp.addPass(bokeh) }
  comp.addPass(new OutputPass());
  if (opt.grade) {                                                 // ?lamp: a model photographed under one lamp: warm, a little muted, contrast, the corners falling to black
    const { ShaderPass } = await import('./addons/postprocessing/ShaderPass.js');
    // every setting is a uniform, so the Settings sliders can change it live (Kyle, 2026-12-14)
    const gp = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uSat: { value: 1.08 }, uCon: { value: 1 }, uS: { value: .3 }, uWarm: { value: 0 }, uTint: { value: 0 }, uVig: { value: .55 }, uLift: { value: 0 } },
      vertexShader: 'varying vec2 vUv; void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: `uniform sampler2D tDiffuse; uniform float uSat, uCon, uS, uWarm, uTint, uVig, uLift; varying vec2 vUv;
        void main() { vec3 c = texture2D(tDiffuse, vUv).rgb; float l = dot(c, vec3(.299, .587, .114));
          c = mix(vec3(l), c, uSat) * vec3(1.04 + uWarm * .12, 1. + uTint * .08, .92 - uWarm * .16);   /* warm: more red, less blue; tint: green or magenta */
          c = mix(c, c * c * (3. - 2. * c), uS);                                                     /* a gentle S: deeper shade, no clipped highlights */
          c = clamp((c - .5) * uCon + .5, 0., 1.); c = c + uLift * (1. - c);                         /* contrast round the middle; lift the blacks */
          vec2 d = (vUv - vec2(.5, .52)) * vec2(1., 1.25); c *= mix(1. - uVig, 1., smoothstep(.95, .3, length(d))); gl_FragColor = vec4(c, 1.); }` });
    comp.addPass(gp); window.__grade = gp.uniforms;
  }
  addEventListener('resize', () => comp.setSize(innerWidth, innerHeight));
  return (target) => { if (opt.grade && ao && target) ao.updateGtaoMaterial({ radius: Math.min(6, Math.max(1.8, camera.position.distanceTo(target) * .02)) });   /* lamp: the darkening between buildings grows as you pull back, so it still shows from afar */
    if (bokeh && target) { const d = camera.position.distanceTo(target); bokeh.uniforms.focus.value = d; bokeh.uniforms.aperture.value = opt.dof /* scaled in the shader by the focus distance */ } comp.render() };
}
