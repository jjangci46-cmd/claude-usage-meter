// 소총: 모형과 구운 재질을 읽어 움직이는 부품으로 나눠 붙인다
import * as T from 'three'; import { lit, plain } from './lit.js';
const bin = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };

export async function loadParts(url) {
  const j = await (await fetch(url)).json(), B = await bin(j.gz), out = {}, at = (C, [o, n]) => new C(B, o, n);
  for (const k in j.mesh) {
    const m = j.mesh[k], g = new T.BufferGeometry(), p = at(Uint16Array, m.p), P = new Float32Array(p.length); for (let i = 0; i < P.length; i++) P[i] = (p[i] / 65535) * m.k + m.lo[i % 3];
    g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(at(Int16Array, m.n), 3, true)); g.setAttribute('tangent', new T.BufferAttribute(at(Int16Array, m.t), 4, true)); g.setAttribute('uv', new T.BufferAttribute(at(Uint16Array, m.uv), 2, true)); g.setAttribute('kind', new T.BufferAttribute(at(Uint8Array, m.kind), 1)); g.setIndex(new T.BufferAttribute(at(m.w === 2 ? Uint16Array : Uint32Array, m.ix), 1)); g.computeBoundingSphere(); out[k] = { g, pivot: new T.Vector3(...m.pivot), atlas: m.atlas };
  } return out;
}
// 그림은 한 번에 셋까지만 푼다. 그래픽카드로 올린 뒤에는 원본을 바로 버린다 (들고 있으면 수백 MB 를 먹는다)
let busy = 0; const line = [], turn = () => new Promise(r => (busy < 3 ? (busy++, r()) : line.push(r))), done = () => { const n = line.shift(); n ? n() : busy--; }; export const GL = { r: null };
export async function tex(url, srgb, aniso = 8, max = 0) {
  const blob = await (await fetch(url)).blob(); await turn();
  try { const o = { colorSpaceConversion: 'none', imageOrientation: 'none', premultiplyAlpha: 'none' }; let im = await createImageBitmap(blob, o); if (max && im.width > max) { const full = im; im = await createImageBitmap(full, { ...o, resizeWidth: max, resizeHeight: Math.round((full.height * max) / full.width), resizeQuality: 'high' }); full.close(); } const t = new T.Texture(im); t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.flipY = false; t.anisotropy = aniso; t.wrapS = t.wrapT = T.RepeatWrapping; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.needsUpdate = true; if (GL.r) { GL.r.initTexture(t); t.source.data = { width: im.width, height: im.height }; im.close(); } return t; } finally { done(); }
}

// 아주 고운 결. 구운 그림으로는 담을 수 없는 0.1mm 알갱이를 이어지는 무늬로 덧입힌다
let grainT;
const grain = () => { if (grainT) return grainT; const n = 256, d = new Uint8Array(n * n * 4), r = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })(), h = new Float32Array(n * n); for (let i = 0; i < n * n; i++) h[i] = r(); const at = (x, y) => h[((y + n) % n) * n + ((x + n) % n)]; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4, a = (at(x + 1, y) - at(x - 1, y) + (at(x + 1, y + 1) - at(x - 1, y + 1)) * 0.5) * 0.4, b = (at(x, y + 1) - at(x, y - 1) + (at(x + 1, y + 1) - at(x + 1, y - 1)) * 0.5) * 0.4; d[i] = 127.5 + a * 110; d[i + 1] = 127.5 + b * 110; d[i + 2] = h[y * n + x] * 255; d[i + 3] = 255; } grainT = new T.DataTexture(d, n, n, T.RGBAFormat); grainT.wrapS = grainT.wrapT = T.RepeatWrapping; grainT.generateMipmaps = true; grainT.minFilter = T.LinearMipmapLinearFilter; grainT.magFilter = T.LinearFilter; grainT.anisotropy = 8; grainT.needsUpdate = true; return grainT; };
export function gunMaterial(m, k = 1) {
  const q = new T.MeshPhysicalMaterial({ map: m.base, normalMap: m.normal, roughnessMap: m.orm, metalnessMap: m.orm, aoMap: m.orm, roughness: 1, metalness: 1, specularIntensity: 1, normalScale: new T.Vector2(1, 1) });
  q.userData.tint = { value: new T.Vector3() }; q.userData.tk = { value: 0 }; q.customProgramCacheKey = () => 'gun';
  q.onBeforeCompile = s => { lit(s); s.uniforms.uTint = q.userData.tint; s.uniforms.uTk = q.userData.tk; s.uniforms.uGrain = { value: grain() }; s.uniforms.uGk = { value: k };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float kind; varying float vKind; varying vec3 vOP, vON;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvKind = kind; vOP = position; vON = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTint; uniform float uTk; uniform sampler2D uGrain; uniform float uGk; varying float vKind; varying vec3 vOP, vON;\nvec3 gGr = vec3(0.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float f = vKind < .5 ? 640. : vKind < 1.5 ? 300. : vKind < 2.5 ? 260. : vKind < 3.5 ? 520. : 900.; float a = vKind < .5 ? .16 : vKind < 1.5 ? .24 : vKind < 2.5 ? .22 : vKind < 3.5 ? .20 : .05; vec3 w = pow(abs(vON), vec3(6.)); w /= w.x + w.y + w.z; vec3 p = vOP * f * .0625 * 4.;
        vec3 X = texture2D(uGrain, p.yz * .25).xyz - .5, Y = texture2D(uGrain, p.zx * .25).xyz - .5, Z = texture2D(uGrain, p.xy * .25).xyz - .5; gGr = vec3(X.z * w.x + Y.z * w.y + Z.z * w.z); vec3 b = vec3(0., X.x, X.y) * w.x + vec3(Y.y, 0., Y.x) * w.y + vec3(Z.x, Z.y, 0.) * w.z; normal = normalize(normal + (viewMatrix * vec4(mat3(modelMatrix2) * b, 0.)).xyz * a * uGk * 2.); }`).replace('mat3(modelMatrix2) * b', 'b');
    // 조준기 통 안쪽은 빛을 먹는 무광 검정
    s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\nif (uTk > .5 && vKind < 1.5) { float l = dot(diffuseColor.rgb, vec3(.3, .6, .1)); float w = 1. - smoothstep(.055, .16, l); diffuseColor.rgb = mix(diffuseColor.rgb, uTint * (.55 + l * 16.), w * .96); }\nvec2 gR = vOP.xy - vec2(0., .0693); float gIn = step(length(gR), .0186) * step(dot(vON.xy, gR), length(gR) * .25) * step(.3925, vOP.z) * step(vOP.z, .5185); diffuseColor.rgb *= 1. - .85 * gIn;').replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse *= 1. - .7 * gIn; reflectedLight.indirectSpecular *= 1. - .85 * gIn; reflectedLight.directDiffuse *= 1. - .9 * gIn; reflectedLight.directSpecular *= 1. - .92 * gIn;');
  }; return q;
}

// 빨간 점: 렌즈에 그린 점이 아니라, 총열과 나란한 시선에서만 보이는 점. 그래서 눈을 움직여도 조준점이 표적에 붙어 있다
const DOT = { vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `uniform vec3 uEye, uTint; uniform float uOn, uSize; varying vec3 vP; void main(){ vec3 d = normalize(vP - uEye); float a = length(d.xy / max(-d.z, .001) - vec2(0., 0.)); float c = smoothstep(uSize, uSize * .55, a), g = exp(-a * a / (uSize * uSize * 9.)) * .20; vec3 col = vec3(1., .035, .015) * (c * 26. + g * 5.) * uOn; gl_FragColor = vec4(col, clamp(c + g, 0., 1.) * uOn); }` };
const glass = (tint, op) => plain(new T.MeshPhysicalMaterial({ color: 0x000000, transparent: true, opacity: op, roughness: 0.02, metalness: 0, ior: 1.9, specularColor: new T.Color(tint), specularIntensity: 1, envMapIntensity: 1.2, depthWrite: false }));

export class Rifle extends T.Group {
  static async load(dir, max = 0) {
    const L = ['A', 'B'].flatMap(k => ['base', 'orm', 'normal'].map(n => tex(`${dir}/${k}_${n}.webp`, n === 'base', 8, n === 'base' ? max : Math.min(max || 2048, 2048)))), [P, ...t] = await Promise.all([loadParts(`${dir}/../m4.json`), ...L]); return new Rifle(P, { A: { base: t[0], orm: t[1], normal: t[2] }, B: { base: t[3], orm: t[4], normal: t[5] } });
  }
  constructor(P, M) {
    super(); this.mats = { A: gunMaterial(M.A), B: gunMaterial(M.B) }; this.part = {};
    for (const k in P) { if (k === 'case') { this.caseG = P[k].g; continue; } const o = new T.Mesh(P[k].g, this.mats[P[k].atlas]); o.position.copy(P[k].pivot); o.userData.home = P[k].pivot.clone(); this.part[k] = o; this.add(o); }
    this.part.far.renderOrder = 0; const y = 0.0693, C = (r, z, m) => { const o = new T.Mesh(new T.CircleGeometry(r, 48), m); o.position.set(0, y, z); this.add(o); return o; };
    this.front = C(0.0146, 0.400, glass('#ff6a4a', 0.10)); this.front.rotation.y = 0; this.rear = C(0.0131, 0.511, glass('#6ab8ff', 0.07));
    const tube = new T.Mesh(new T.CylinderGeometry(0.01235, 0.01235, 0.0708, 48, 1, true), new T.MeshBasicMaterial({ color: '#030303', side: T.DoubleSide })); tube.rotation.x = Math.PI / 2; tube.position.set(0, y, 0.4655); this.add(tube);
    this.dot = C(0.0131, 0.5105, new T.ShaderMaterial({ ...DOT, uniforms: { uEye: { value: new T.Vector3(0, 0, 1) }, uTint: { value: new T.Color() }, uOn: { value: 1 }, uSize: { value: 0.0011 } }, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor })); this.dot.renderOrder = 5; this.front.renderOrder = 3; this.rear.renderOrder = 4;
  }
  // 눈의 위치를 렌즈 기준으로 넘긴다
  eye(cam) { this.updateMatrixWorld(); const e = cam.getWorldPosition(new T.Vector3()); this.dot.worldToLocal(e); this.dot.material.uniforms.uEye.value.copy(e); }
}
