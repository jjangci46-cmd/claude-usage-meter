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
// 소품과 재질 그림은 몇 장씩 한 파일로 묶여 있다 (art/pak.py). 묶음이 없으면 낱개로 받는다
let IX; const PK = new Map();
export async function pull(url) { IX ||= fetch('data/pak.json').then(r => (r.ok ? r.json() : {})).catch(() => ({})); const e = /^data\/(stage|tile)\//.test(url) && (await IX)[url.slice(5)]; if (!e) return (await fetch(url)).blob(); let p = PK.get(e[0]); if (!p) { p = fetch(`data/pak/${e[0]}.webp`).then(r => (r.ok ? r.blob() : null)).catch(() => null); PK.set(e[0], p); setTimeout(() => PK.delete(e[0]), 40000); } p = await p; return p && p.size >= e[1] + e[2] ? p.slice(e[1], e[1] + e[2], 'image/webp') : (await fetch(url)).blob(); }
export async function tex(url, srgb, aniso = 8, max = 0) {
  const blob = await pull(url); await turn();
  try { const o = { colorSpaceConversion: 'none', imageOrientation: 'none', premultiplyAlpha: 'none' }; let im = await createImageBitmap(blob, o); if (max && im.width > max) { const full = im; im = await createImageBitmap(full, { ...o, resizeWidth: max, resizeHeight: Math.round((full.height * max) / full.width), resizeQuality: 'high' }); full.close(); } const t = new T.Texture(im); t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.flipY = false; t.anisotropy = aniso; t.wrapS = t.wrapT = T.RepeatWrapping; const lm = /data\/map\//.test(url); t.generateMipmaps = !lm; t.minFilter = lm ? T.LinearFilter : T.LinearMipmapLinearFilter; t.needsUpdate = true; /* 구운 빛은 축소본을 쓰면 옆 벽의 빛이 섞인다 */ if (GL.r) { GL.r.initTexture(t); t.source.data = { width: im.width, height: im.height }; im.close(); } return t; } finally { done(); }
}

// 아주 고운 결. 구운 그림으로는 담을 수 없는 0.1mm 알갱이를 이어지는 무늬로 덧입힌다
let grainT;
const grain = () => { if (grainT) return grainT; const n = 256, d = new Uint8Array(n * n * 4), r = (() => { let s = 7; return () => ((s = (s * 16807) % 2147483647) / 2147483647); })(), h = new Float32Array(n * n); for (let i = 0; i < n * n; i++) h[i] = r(); const at = (x, y) => h[((y + n) % n) * n + ((x + n) % n)]; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = (y * n + x) * 4, a = (at(x + 1, y) - at(x - 1, y) + (at(x + 1, y + 1) - at(x - 1, y + 1)) * 0.5) * 0.4, b = (at(x, y + 1) - at(x, y - 1) + (at(x + 1, y + 1) - at(x + 1, y - 1)) * 0.5) * 0.4; d[i] = 127.5 + a * 110; d[i + 1] = 127.5 + b * 110; d[i + 2] = h[y * n + x] * 255; d[i + 3] = 255; } grainT = new T.DataTexture(d, n, n, T.RGBAFormat); grainT.wrapS = grainT.wrapT = T.RepeatWrapping; grainT.generateMipmaps = true; grainT.minFilter = T.LinearMipmapLinearFilter; grainT.magFilter = T.LinearFilter; grainT.anisotropy = 8; grainT.needsUpdate = true; return grainT; };
export function gunMaterial(m, k = 1) {
  const q = new T.MeshPhysicalMaterial({ map: m.base, normalMap: m.normal, roughnessMap: m.orm, metalnessMap: m.orm, aoMap: m.orm, roughness: 1, metalness: 1, specularIntensity: 1, normalScale: new T.Vector2(1, 1) });
  q.userData.tint = { value: new T.Vector3() }; q.userData.tk = { value: 0 }; q.userData.pat = { value: 0 }; q.userData.bo = { value: new T.Vector4(9, 0, 0, 0) }; q.userData.af = { value: 0 }; q.customProgramCacheKey = () => 'gun';
  q.onBeforeCompile = s => { lit(s); s.uniforms.uTint = q.userData.tint; s.uniforms.uTk = q.userData.tk; s.uniforms.uGrain = { value: grain() }; s.uniforms.uGk = { value: k };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float kind; varying float vKind; varying vec3 vOP, vON;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvKind = kind; vOP = position; vON = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTint; uniform float uTk; uniform sampler2D uGrain; uniform float uGk; varying float vKind; varying vec3 vOP, vON;\nvec3 gGr = vec3(0.);')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      { float f = vKind < .5 ? 640. : vKind < 1.5 ? 300. : vKind < 2.5 ? 260. : vKind < 3.5 ? 520. : 900.; float a = vKind < .5 ? .16 : vKind < 1.5 ? .24 : vKind < 2.5 ? .22 : vKind < 3.5 ? .20 : .05; vec3 w = pow(abs(vON), vec3(6.)); w /= w.x + w.y + w.z; vec3 p = vOP * f * .0625 * 4.;
        vec3 X = texture2D(uGrain, p.yz * .25).xyz - .5, Y = texture2D(uGrain, p.zx * .25).xyz - .5, Z = texture2D(uGrain, p.xy * .25).xyz - .5; gGr = vec3(X.z * w.x + Y.z * w.y + Z.z * w.z); vec3 b = vec3(0., X.x, X.y) * w.x + vec3(Y.y, 0., Y.x) * w.y + vec3(Z.x, Z.y, 0.) * w.z; normal = normalize(normal + (viewMatrix * vec4(mat3(modelMatrix2) * b, 0.)).xyz * a * uGk * 2.); }`).replace('mat3(modelMatrix2) * b', 'b');
    // 색과 무늬. 어두운 금속과 플라스틱에만 입히고, 놋쇠와 유리는 그대로 둔다
    s.fragmentShader = s.fragmentShader.replace('vec3 gGr = vec3(0.);', `vec3 gGr = vec3(0.); uniform float uPat; uniform vec4 uBo; float gTw = 0., gIn = 0.;
      float hs(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); } float ns(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hs(i), hs(i + vec3(1,0,0)), f.x), mix(hs(i + vec3(0,1,0)), hs(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs(i + vec3(0,0,1)), hs(i + vec3(1,0,1)), f.x), mix(hs(i + vec3(0,1,1)), hs(i + 1.), f.x), f.y), f.z); } float nb(vec3 p){ return ns(p) * .6 + ns(p * 2.1 + 7.) * .28 + ns(p * 4.3 + 3.) * .12; }
      vec3 paint(vec3 p){ if (uPat < .5) return uTint; if (uPat < 1.5) { float a = nb(p * 26.), b = nb(p * 26. + 31.), c = nb(p * 30. + 77.); vec3 q = vec3(.085, .095, .045); q = mix(q, vec3(.030, .042, .020), step(.54, a)); q = mix(q, vec3(.115, .080, .045), step(.57, b)); return mix(q, vec3(.012), step(.62, c)); }
        if (uPat < 2.5) { float a = nb(p * 24.), b = nb(p * 24. + 41.); vec3 q = vec3(.33, .25, .155); q = mix(q, vec3(.22, .155, .085), step(.53, a)); return mix(q, vec3(.10, .068, .036), step(.60, b)); }
        if (uPat < 3.5) { vec3 g = floor(p * 190.) / 190.; float a = nb(g * 28.), b = nb(g * 34. + 23.); vec3 q = vec3(.20, .21, .22); q = mix(q, vec3(.075, .08, .085), step(.52, a)); q = mix(q, vec3(.42, .43, .44), step(.62, b)); return mix(q, vec3(.018), step(.66, nb(g * 30. + 70.))); }
        if (uPat < 4.5) { float a = nb(p * 22.), b = nb(p * 40. + 23.); vec3 q = vec3(.60, .62, .64); q = mix(q, vec3(.36, .38, .41), step(.56, a)); return mix(q, vec3(.12, .13, .14), step(.665, b)); }
        if (uPat < 5.5) { float w = sin(p.z * 165. + nb(p * vec3(26., 26., 9.)) * 15. + abs(p.y) * 34.); return mix(vec3(.40, .115, .014), vec3(.012, .010, .009), smoothstep(.30, .48, w + nb(p * 70.) * .7 - .35)); }
        if (uPat > 9.5) { vec2 g = vec2(p.z, p.y + p.x) * 420.; vec2 c = floor(g), f = fract(g); float t = mod(c.x + c.y, 4.) < 2. ? 1. : 0., e = t > .5 ? abs(f.y - .5) : abs(f.x - .5); return mix(vec3(.010, .0105, .012), vec3(.046, .048, .052), t * .75 + .25) * (1. - e * .7); }
        return uTint; }`)
      .replace('#include <map_fragment>', '#include <map_fragment>\n{ vec2 r = vOP.xy - vec2(0., uBo.x); float l = length(r); gIn = (uBo.y < 0. ? step(max(abs(r.x), abs(r.y) * 1.28), -uBo.y) : step(l, uBo.y * 1.14)) * step(dot(vON.xy, r), -.2 * l) * step(uBo.z, vOP.z) * step(vOP.z, uBo.w); { float mx = max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)), mn = min(diffuseColor.r, min(diffuseColor.g, diffuseColor.b)), l0 = dot(diffuseColor.rgb, vec3(.3, .6, .1)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(l0) * vec3(1.02, .99, .95) * .70, (1. - smoothstep(.20, .42, (mx - mn) / max(mx, .001))) * (1. - smoothstep(.10, .26, l0))); } diffuseColor.rgb *= 1. - .8 * gIn; }\nif (uTk > .5 && (vKind < 1.5 || (vKind > 2.5 && vKind < 3.5) || (uPat > .5 && vKind > 5.5))) { float l = dot(diffuseColor.rgb, vec3(.3, .6, .1)), k0 = vKind > 5.5 ? .16 : 1.; gTw = (vKind > 5.5 || uTk > 1.5 ? 1. : 1. - smoothstep(.055, .16, l)) * .97; if (uTk > 1.5) l *= .28; diffuseColor.rgb = mix(diffuseColor.rgb, paint(vOP) * (.62 + min(l, .12) * 11. * k0), gTw); }')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nif (uPat > 5.5) roughnessFactor = mix(roughnessFactor, uPat < 6.5 ? .20 + roughnessFactor * .22 : uPat < 7.5 ? .30 + roughnessFactor * .2 : .10 + roughnessFactor * .16, gTw);').replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nif (uPat > 5.5) metalnessFactor = mix(metalnessFactor, uPat < 7.5 ? 1. : .35, gTw);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif (uPat > 8.5 && uPat < 9.5) { vec3 p = vOP * 58.; float a = abs(sin(p.z + sin(p.y * 1.7) * 1.4)), b = abs(sin(p.y * 1.3 + p.x + sin(p.z * .7))); float g = smoothstep(.07, .0, a) + smoothstep(.06, .0, b); totalEmissiveRadiance += vec3(.02, .85, .75) * g * gTw * .55; }'); s.uniforms.uPat = q.userData.pat; s.uniforms.uBo = q.userData.bo; s.uniforms.uAF = q.userData.af; s.fragmentShader = s.fragmentShader.replace('vec3 gGr = vec3(0.);', 'vec3 gGr = vec3(0.); uniform float uAF;').replace('#include <aomap_fragment>', T.ShaderChunk.aomap_fragment.replace(/(float ambientOcclusion[^;]*;)/, '$1 ambientOcclusion = max(ambientOcclusion, uAF * smoothstep(-.15, .45, vON.y));') + '\nif (gIn > .5) { reflectedLight.indirectDiffuse *= .35; reflectedLight.indirectSpecular *= .12; reflectedLight.directDiffuse *= .15; reflectedLight.directSpecular *= .1; }');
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
