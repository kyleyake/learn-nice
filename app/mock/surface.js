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

// patch every material under root: triplanar normal from the paper, colour mottle, a touch of roughness change.
// One paper on everything (Kyle, 2026-12-14); only how much of it each part shows varies. Each part of a building has a
// role (buildings.js tagRoles): wall, ground (floor), trim, shut (shutters, woodwork), roof; everything else is 'other'.
// amount = { wall: 1, roof: .3, ... }. The relief fades out where one screen pixel covers several texels of the paper
// (far away, or seen edge-on): there it can only flicker as the view moves, so the faces stay calm when zoomed out.
export function applySurface(root, name, amount, { scale = .3, strength = .65, mottle = .08 } = {}) {
  const G = { tSurf: { value: surfaceTexture(name) }, uSurfScale: { value: scale }, uSurfStr: { value: strength }, uSurfMot: { value: mottle } };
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
      sh.fragmentShader = 'uniform sampler2D tSurf; uniform float uSurfScale, uSurfStr, uSurfMot, uSurfK; varying vec3 vSWP; varying vec3 vSWN;\n' + sh.fragmentShader
        .replace('#include <color_fragment>', `#include <color_fragment>
          vec3 sN = normalize(vSWN) * (gl_FrontFacing ? 1. : -1.), sB = pow(abs(sN), vec3(4.)); sB /= sB.x + sB.y + sB.z;
          // two samples at unrelated sizes, so the paper never shows a repeating tile (Kyle: no repeated patterns)
          #define SURF2(p) (texture2D(tSurf, (p) * uSurfScale) * .55 + texture2D(tSurf, mat2(.8, -.6, .6, .8) * (p) * uSurfScale * .41 + .29) * .45)
          vec4 sX = SURF2(vSWP.zy), sY = SURF2(vSWP.xz + .37), sZ = SURF2(vSWP.xy + .71);
          float sM = sX.a * sB.x + sY.a * sB.y + sZ.a * sB.z;
          float sFoot = length(fwidth(vSWP)) * uSurfScale * 512.;           // paper texels under one screen pixel
          float sAmt = uSurfK * (1. - smoothstep(3., 12., sFoot));
          diffuseColor.rgb *= 1. + (sM - .5) * 2. * uSurfMot * uSurfK;`)
        .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n roughnessFactor = clamp(roughnessFactor + (sM - .5) * .25 * uSurfK, .05, 1.);')
        .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
          if (sAmt > .001) { float k = uSurfStr * sAmt;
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
