// 장갑 낀 손: 자세 사이를 부드럽게 잇고, 손끝을 총에 붙여 둔다
import * as T from 'three'; import { tex } from './gun.js'; import { lit } from './lit.js';
const at = (B, C, [o, n]) => new C(B, o, n), bin = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
let D; // 결 무늬 네 장
export const detail = async () => { if (D) return D; const im = await createImageBitmap(await (await fetch('data/detail.webp')).blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(512, 2048), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0); D = new T.DataArrayTexture(new Uint8Array(x.getImageData(0, 0, 512, 2048).data.buffer), 512, 512, 4); D.format = T.RGBAFormat; D.wrapS = D.wrapT = T.RepeatWrapping; D.minFilter = T.LinearMipmapLinearFilter; D.magFilter = T.LinearFilter; D.generateMipmaps = true; D.anisotropy = 8; D.needsUpdate = true; return D; };

// 뼈에 붙는 비율의 합을 정확히 1로 맞춘다. 조금만 어긋나도 원점에서 먼 곳에서는 옷이 찢어진다
export function whole(a) { a = a.slice(); for (let i = 0; i < a.length; i += 4) { let k = i; for (let j = 1; j < 4; j++) if (a[i + j] > a[k]) k = i + j; a[k] += 255 - (a[i] + a[i + 1] + a[i + 2] + a[i + 3]); } return a; }
function geo(B, m, mirror) {
  const g = new T.BufferGeometry(), p = at(B, Uint16Array, m.p), P = new Float32Array(p.length), n = at(B, Int16Array, m.n).slice(), t = at(B, Int16Array, m.t).slice(), uv = at(B, Uint16Array, m.uv), U = new Float32Array(uv.length); let ix = at(B, m.w === 2 ? Uint16Array : Uint32Array, m.ix);
  for (let i = 0; i < P.length; i++) P[i] = (p[i] / 65535) * m.k + m.lo[i % 3]; for (let i = 0; i < U.length; i++) U[i] = (uv[i] / 65535) * m.us[i & 1];
  // 오른손은 왼손을 거울로 뒤집은 것 (원래 좌표의 x = 게임 좌표의 -z)
  if (mirror) { for (let i = 2; i < P.length; i += 3) { P[i] *= -1; n[i] *= -1; } for (let i = 0; i < t.length; i += 4) { t[i + 2] *= -1; t[i + 3] *= -1; } ix = ix.slice(); for (let i = 0; i < ix.length; i += 3) { const a = ix[i + 1]; ix[i + 1] = ix[i + 2]; ix[i + 2] = a; } }
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(n, 3, true)); g.setAttribute('tangent', new T.BufferAttribute(t, 4, true)); g.setAttribute('uv', new T.BufferAttribute(U, 2)); g.setAttribute('skinIndex', new T.BufferAttribute(at(B, Uint8Array, m.b), 4)); g.setAttribute('skinWeight', new T.BufferAttribute(whole(at(B, Uint8Array, m.bw)), 4, true)); if (m.ao) g.setAttribute('ao', new T.BufferAttribute(at(B, Uint8Array, m.ao), 1, true)); g.setIndex(new T.BufferAttribute(ix, 1)); return g;
}
const TRI = `uniform mediump sampler2DArray uDet; varying vec3 vRP, vRN;
vec3 detN(float layer, float f, out float lum) { vec3 w = pow(abs(vRN), vec3(5.)); w /= w.x + w.y + w.z; vec3 p = vRP * f; vec3 X = texture(uDet, vec3(p.zy, layer)).xyz - .5, Y = texture(uDet, vec3(p.xz, layer)).xyz - .5, Z = texture(uDet, vec3(p.xy, layer)).xyz - .5; lum = X.z * w.x + Y.z * w.y + Z.z * w.z; return vec3(0., X.y, X.x) * w.x + vec3(Y.x, 0., Y.y) * w.y + vec3(Z.x, Z.y, 0.) * w.z; }`;
const VS = s => s.replace('#include <common>', '#include <common>\nvarying vec3 vRP, vRN; varying mat3 vRM; varying float vAo;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRP = position; vRN = normal;').replace('#include <skinnormal_vertex>', '#include <skinnormal_vertex>\nvRM = mat3(modelViewMatrix) * mat3(skinMatrix);');
export const COL = { mesh: '#2f302b', leather: '#3a352b', rubber: '#151616', strap: '#262722', cloth: '#454634' };
export function gloveMaterial(t, det) {
  const m = new T.MeshPhysicalMaterial({ normalMap: t.normal, roughness: 1, metalness: 0, sheen: 0.10, sheenRoughness: 0.55, sheenColor: new T.Color('#5a564a') });
  m.onBeforeCompile = s => { lit(s); Object.assign(s.uniforms, { uDet: { value: det }, uMask: { value: t.mask }, uAo: { value: t.ao } }); for (const k in COL) s.uniforms['c_' + k] = { value: new T.Color(COL[k]) };
    s.vertexShader = VS(s.vertexShader); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${TRI}\nvarying mat3 vRM; uniform sampler2D uMask, uAo; uniform vec3 c_mesh, c_leather, c_rubber, c_strap; vec4 gK; vec3 gA; float gL;`)
      .replace('#include <map_fragment>', `gK.yzw = texture2D(uMask, vNormalMapUv).rgb; gK.x = clamp(1. - gK.y - gK.z - gK.w, 0., 1.); gA = texture2D(uAo, vNormalMapUv).rgb; vec3 c = c_mesh * gK.x + c_leather * gK.y + c_rubber * gK.z + c_strap * gK.w; float wear = smoothstep(.80, 1., gA.g) * .25; diffuseColor.rgb = c * (.86 + wear) * mix(.52, 1., gA.g);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = .92 * gK.x + .66 * gK.y + .52 * gK.z + .80 * gK.w;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{ float a, b, d; vec3 n0 = detN(0., 34., a) * .75 * gK.x, n1 = detN(1., 26., b) * 1.35 * gK.y, n2 = detN(2., 30., d) * .8 * gK.w; normal = normalize(normal + normalize(vRM[0]) * (n0 + n1 + n2).x + normalize(vRM[1]) * (n0 + n1 + n2).y + normalize(vRM[2]) * (n0 + n1 + n2).z); gL = a * gK.x + b * gK.y * 1.4 + d * gK.w; diffuseColor.rgb *= 1. + gL * 1.6; }`)
      .replace('#include <aomap_fragment>', `float ambientOcclusion = mix(.35, 1., gA.r) * mix(.6, 1., gA.g); reflectedLight.indirectDiffuse *= ambientOcclusion; reflectedLight.indirectSpecular *= ambientOcclusion * ambientOcclusion;\nsheenSpecularIndirect *= ambientOcclusion;`);
  }; return m;
}
export function sleeveMaterial(det) {
  const m = new T.MeshPhysicalMaterial({ roughness: 0.94, metalness: 0, sheen: 0.12, sheenRoughness: 0.6, sheenColor: new T.Color('#5e5b4a'), side: T.DoubleSide });
  m.onBeforeCompile = s => { lit(s); s.uniforms.uDet = { value: det }; s.uniforms.c_cloth = { value: new T.Color(COL.cloth) }; s.vertexShader = VS(s.vertexShader).replace('#include <common>', 'attribute float ao; varying vec2 vU;\n#include <common>').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAo = ao; vU = uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${TRI}\nvarying mat3 vRM; varying float vAo; varying vec2 vU; uniform vec3 c_cloth; vec3 gD; float n21(vec2 p){ return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(n21(i), n21(i + vec2(1, 0)), f.x), mix(n21(i + vec2(0, 1)), n21(i + 1.), f.x), f.y); }`)
      .replace('#include <map_fragment>', `gD = texture(uDet, vec3(vU / 22., 2.)).xyz - .5; float hem = smoothstep(17., 18., vU.y) * 0.; float dirt = vn(vU * .045) * .6 + vn(vU * .16) * .4; float st = 0.; { float y = vU.y - 36.; float d = min(abs(y), abs(y - 4.)); st = (1. - smoothstep(.25, .5, d)) * step(.35, fract(vU.x / 2.6)); } diffuseColor.rgb = c_cloth * (.78 + dirt * .40) * (1. + gD.z * 1.7) * mix(.42, 1., smoothstep(.1, .85, vAo)) * (1. + st * .28);`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n{ vec3 T1 = dFdx(-vViewPosition), T2 = dFdy(-vViewPosition); vec2 a = dFdx(vU), b = dFdy(vU); float dt = a.x * b.y - b.x * a.y; vec3 tu = normalize((T1 * b.y - T2 * a.y) * sign(dt)), tv = normalize((T2 * a.x - T1 * b.x) * sign(dt)); normal = normalize(normal + (tu * gD.x - tv * gD.y) * 1.5); }`)
      .replace('#include <aomap_fragment>', 'float ambientOcclusion = mix(.18, 1., vAo); reflectedLight.indirectDiffuse *= ambientOcclusion; reflectedLight.indirectSpecular *= ambientOcclusion;\nsheenSpecularIndirect *= ambientOcclusion;');
  }; return m;
}

const q1 = new T.Quaternion(), m1 = new T.Matrix4(), v1 = new T.Vector3();
export class Hand extends T.Group {
  constructor(j, B, side, gm, sm) {
    super(); this.side = side; this.names = j.bones; this.par = j.par; const mir = side === 'R'; this.head = j.head.map(h => new T.Vector3(h[0], h[1], mir ? -h[2] : h[2])); this.wrist = j.bones.indexOf('wrist'); this.order = [this.wrist, 0, ...j.bones.map((b, i) => i).filter(i => i && i !== this.wrist)];
    this.pose = {}; for (const k in j.pose[side]) this.addPose(k, j.pose[side][k]);
    this.bones = j.bones.map(() => { const b = new T.Bone(); b.matrixAutoUpdate = false; b.matrixWorldAutoUpdate = false; return b; }); this.sk = new T.Skeleton(this.bones, j.bones.map(() => new T.Matrix4())); this.G = j.bones.map(() => ({ q: new T.Quaternion(), t: new T.Vector3() }));
    for (const [k, m] of [['glove', gm], ['sleeve', sm]]) { const o = new T.SkinnedMesh(geo(B, j.mesh[k], mir), m); o.bindMode = T.DetachedBindMode; o.bind(this.sk, new T.Matrix4()); o.frustumCulled = false; this.add(o); this[k] = o; }
    this.cur = { at: new T.Vector3(), q: j.bones.map(() => new T.Quaternion()) }; this.set(Object.keys(this.pose)[0]);
  }
  static async load() {
    const [j, det, n, m, a] = await Promise.all([fetch('data/glove.json').then(r => r.json()), detail(), tex('data/glove/normal.webp', false), tex('data/glove/mask.webp', false, 4, 1024), tex('data/glove/ao.webp', false, 4, 1024)]), B = await bin(j.gz), gm = gloveMaterial({ normal: n, mask: m, ao: a }, det), sm = sleeveMaterial(det); return { L: new Hand(j, B, 'L', gm, sm), R: new Hand(j, B, 'R', gm, sm) };
  }
  addPose(k, p) { this.pose[k] = { at: new T.Vector3(...p.at), obj: p.obj, q: p.loc.map(r => new T.Quaternion().setFromRotationMatrix(m1.set(r[0], r[1], r[2], 0, r[3], r[4], r[5], 0, r[6], r[7], r[8], 0, 0, 0, 0, 1))) }; }
  // 자리(off)가 붙은 자세 a 에서 b 로. back 이면 거꾸로
  mixTo(a, b, k, off, back) { if (back) k = 1 - k; const A = this.pose[a], C = this.pose[b]; this.cur.at.copy(A.at).add(off).lerp(C.at, k).sub(off); this.cur.q.forEach((q, i) => q.slerpQuaternions(A.q[i], C.q[i], k)); }
  set(a, b = a, k = 0) { const A = this.pose[a], C = this.pose[b]; this.cur.at.lerpVectors(A.at, C.at, k); this.cur.q.forEach((q, i) => q.slerpQuaternions(A.q[i], C.q[i], k)); return this; }
  // 손목을 원점으로 한 옮김과 돌림을 더한 뒤 뼈를 갱신한다 (총 좌표계)
  update(off, rot, elbow, ek = 0) { // elbow: 손목에서 팔꿈치로 가는 쪽. ek 만큼 아래팔을 그쪽으로 튼다
    const G = this.G; for (const i of this.order) { const g = G[i], h = this.head[i ? i : this.wrist]; if (i === this.wrist) { g.q.copy(this.cur.q[i]); if (rot) g.q.premultiply(rot); g.t.copy(h).applyQuaternion(g.q).negate().add(this.cur.at); if (off) g.t.add(off); } else { const p = G[this.par[i]]; g.q.copy(p.q).multiply(this.cur.q[i]); if (!i && ek > 0.01) { v1.copy(this.head[0]).sub(this.head[this.wrist]).applyQuaternion(g.q).normalize(); g.q.premultiply(q1.setFromUnitVectors(v1, elbow).slerp(QI, 1 - ek)); } g.t.copy(h).applyQuaternion(p.q).add(p.t).sub(v1.copy(h).applyQuaternion(g.q)); } }
    this.bones.forEach((b, i) => b.matrixWorld.compose(G[i].t, G[i].q, ONE)); this.sk.update();
  }
}
const ONE = new T.Vector3(1, 1, 1), QI = new T.Quaternion();
