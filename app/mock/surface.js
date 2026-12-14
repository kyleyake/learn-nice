// Surface texture for the paper model (Kyle, 2026-12-14: "like Blender": paper that reads as paper, paint, real wood grain).
// The cards carry no texture coordinates (and are merged across the city), so the texture is projected from three sides
// by world position ("triplanar"). It is a normal map: it tilts the surface a little at each point, so the lamp catches
// paper fibres, plus a faint colour mottle (A channel) and a little roughness change. ?tex=none for smooth cards.
import { THREE } from './kit.js';

// the texture is made ahead by pipeline/mock_textures.py (drawing it here took 35-50 s on a phone)
export function surfaceTexture(name) {
  const t = new THREE.TextureLoader().load('tex/' + encodeURIComponent(name) + '.png', () => window.__redraw?.());   // draw again once it arrives
  t.colorSpace = THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t;
}

// the paper without a visible tile (Kyle: "I hate repeated patterns"; the sea is one big flat card): a slow noise picks,
// patch by patch, a different shift of the texture, and neighbouring patches blend (Inigo Quilez, "texture repetition")
const NOREPEAT = `
float sHash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float sNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
  return mix(mix(sHash(i), sHash(i + vec2(1., 0.)), f.x), mix(sHash(i + vec2(0., 1.)), sHash(i + vec2(1., 1.)), f.x), f.y); }
vec4 surfT(vec2 p) { vec2 uv = p * uSurfScale, dx = dFdx(uv), dy = dFdy(uv);
  float l = sNoise(p * .15) * 8., ia = floor(l), f = fract(l);
  vec4 a = textureGrad(tSurf, uv + sin(vec2(3., 7.) * ia), dx, dy), b = textureGrad(tSurf, uv + sin(vec2(3., 7.) * (ia + 1.)), dx, dy);
  return mix(a, b, smoothstep(.2, .8, f - .1 * dot(a - b, vec4(1.)))); }
`;

// patch every material under root: triplanar normal from the paper, colour mottle, a touch of roughness change.
// One paper on everything (Kyle, 2026-12-14); only how much of it each part shows varies. Each part of a building has a
// role (buildings.js tagRoles): wall, ground (floor), trim, shut (shutters, woodwork), roof; everything else is 'other'.
// amount = { wall: 1, roof: .3, ... }. The relief fades out where one screen pixel covers several texels of the paper
// (far away, or seen edge-on): there it can only flicker as the view moves, so the faces stay calm when zoomed out.
export function applySurface(root, name, amount, { scale = .3, strength = .65, mottle = .08 } = {}) {
  const G = { tSurf: { value: surfaceTexture(name) }, uSurfScale: { value: scale }, uSurfStr: { value: strength }, uSurfMot: { value: mottle },
    uWash: { value: 1 }, uFleck: { value: 1 }, uFelt: { value: 1 } };   // watercolour wash, flecks, felt grass (Kyle, 2026-12-14): 0 = off
  const K = {}; Object.entries(amount).forEach(([r, v]) => K[r] = { value: v });
  window.__surf = { G, K };   // lets the Surface buttons and tests change the strength without reloading
  const owner = new Map();
  root.traverse(o => { if (!o.isMesh || o.userData.table || !o.material.isMeshStandardMaterial) return;
    const role = K[o.userData.role] ? o.userData.role : 'other'; if (!K[role]) return;
    if (owner.has(o.material)) { if (owner.get(o.material) === role) return; o.material = o.material.clone() }   // a material shared by two roles: split it
    const m = o.material; owner.set(m, role); const U = { ...G, uSurfK: K[role] };
    m.customProgramCacheKey = () => 'surf';
    m.onBeforeCompile = sh => { Object.assign(sh.uniforms, U);
      sh.vertexShader = 'varying vec3 vSWP; varying vec3 vSWN;\n' + sh.vertexShader.replace('#include <project_vertex>',
        '#include <project_vertex>\n vSWP = (modelMatrix * vec4(transformed, 1.)).xyz; vSWN = normalize(mat3(modelMatrix) * objectNormal);');
      sh.fragmentShader = 'uniform sampler2D tSurf; uniform float uSurfScale, uSurfStr, uSurfMot, uSurfK, uWash, uFleck, uFelt; varying vec3 vSWP; varying vec3 vSWN;\n' + NOREPEAT + sh.fragmentShader
        .replace('#include <color_fragment>', `#include <color_fragment>
          vec3 sN = normalize(vSWN) * (gl_FrontFacing ? 1. : -1.), sB = pow(abs(sN), vec3(4.)); sB /= sB.x + sB.y + sB.z;
          vec4 sX = surfT(vSWP.zy), sY = surfT(vSWP.xz + .37), sZ = surfT(vSWP.xy + .71);
          float sM = sX.a * sB.x + sY.a * sB.y + sZ.a * sB.z;
          float sFoot = length(fwidth(vSWP)) * uSurfScale * 512.;           // paper texels under one screen pixel
          float sAmt = uSurfK * (1. - smoothstep(3., 12., sFoot));
          diffuseColor.rgb *= 1. + (sM - .5) * 2. * uSurfMot * uSurfK;
          // what still reads when the fibres are smaller than a pixel: the paint and the paper's own specks
          vec2 sQ = sB.y > .5 ? vSWP.xz : (sB.x > sB.z ? vSWP.zy : vSWP.xy);   // the face's own plane
          float sG = dot(diffuseColor.rgb, vec3(.3, .59, .11)), sFelt = uFelt * float(diffuseColor.g > diffuseColor.r * 1.12 && diffuseColor.g > diffuseColor.b * 1.12) * uSurfK;
          { // watercolour wash: the colour laid on unevenly in soft blooms, a little darker where it pooled and dried (tide lines)
            float n = sNoise(sQ * .022 + 3.1) * .6 + sNoise(sQ * .07 + 7.7) * .3 + sNoise(sQ * .2) * .1, w = fwidth(n);
            float tide = 1. - smoothstep(0., .015 + w, abs(n - .56));
            diffuseColor.rgb *= 1. + uWash * uSurfK * ((n - .5) * .32 - tide * .09 * (1. - smoothstep(.02, .06, w)));
            diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.03, 1., .95), uWash * uSurfK * smoothstep(.35, .7, n)); }
          { // flecks in the paper: a few dark fibres and pale specks, small ones and rarer bigger ones, softened to nothing when smaller than a pixel
            for (int i = 0; i < 2; i++) { float cs = i == 0 ? .6 : 2.4, r = i == 0 ? .045 : .13;
              vec2 id = floor(sQ / cs), q = sQ / cs - id; float h = sHash(id + float(i) * 17.);
              if (h > .82) { vec2 c = vec2(sHash(id + 3.3), sHash(id + 5.9)) * .6 + .2; float d = length((q - c) * cs), fw = fwidth(d);
                float cov = (1. - smoothstep(r - fw, r + fw, d)) * smoothstep(3. * r, r, fw);
                diffuseColor.rgb = mix(diffuseColor.rgb, h > .95 ? diffuseColor.rgb * 1.25 + .06 : diffuseColor.rgb * .55, cov * .7 * uFleck * uSurfK * (1. - sFelt)); } } }
          if (sFelt > 0.) { // felt (flock) on the lawns and trees: soft clumpy colour, velvet that brightens at a glancing view
            // like static grass and foam on a model railway: yellow-green and dark-green tufts mixed, clumps big enough to see from afar
            float c = sNoise(sQ * .35) * .45 + sNoise(sQ * 1.3) * .35 + sNoise(sQ * 4.) * .2, fw = fwidth(sQ.x * 4.);
            float speck = mix(sHash(floor(sQ * 9.)), .5, smoothstep(.3, 1., fw * 2.25));   // fine tufts, evened out when smaller than a pixel
            vec3 tuft = mix(diffuseColor.rgb * vec3(.84, .9, .8), diffuseColor.rgb * vec3(1.14, 1.1, .82), smoothstep(.25, .75, c));   // the dark tufts lighter (Kyle: too strong)
            tuft *= .85 + speck * .3;
            vec3 gN = normalize(mat3(viewMatrix) * sN); float rim = pow(1. - abs(dot(gN, normalize(vViewPosition))), 2.);
            diffuseColor.rgb = mix(diffuseColor.rgb, tuft * (.95 + rim * .5), sFelt); }`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = mix(clamp(roughnessFactor + (sM - .5) * .25 * uSurfK, .05, 1.), 1., sFelt);')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          if (sAmt > .001) { float k = uSurfStr * sAmt * (1. - .7 * sFelt);
            vec3 tx = (sX.xyz * 2. - 1.) * vec3(k, k, 1.), ty = (sY.xyz * 2. - 1.) * vec3(k, k, 1.), tz = (sZ.xyz * 2. - 1.) * vec3(k, k, 1.);
            tx = vec3(tx.xy + sN.zy, abs(tx.z) * sN.x); ty = vec3(ty.xy + sN.xz, abs(ty.z) * sN.y); tz = vec3(tz.xy + sN.xy, abs(tz.z) * sN.z);   // "whiteout" blend
            vec3 wN = normalize(tx.zyx * sB.x + ty.xzy * sB.y + tz.xyz * sB.z);
            normal = normalize(mat3(viewMatrix) * wN); }`) } });
}

// the table: real wood grain (long dark-oak boards made by pipeline/mock_textures.py), its height map as bump, its roughness map
export function woodTable(mesh, repeat = [2, 3]) {
  const L = new THREE.TextureLoader(), tx = (f, srgb) => { const t = L.load('tex/' + f); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat); t.anisotropy = 8; return t };
  mesh.material = new THREE.MeshStandardMaterial({ map: tx('wood.jpg', true), bumpMap: tx('wood_bump.jpg'), bumpScale: 1.2, roughnessMap: tx('wood_rough.jpg'), roughness: 1, metalness: 0, envMapIntensity: 0 });
}
