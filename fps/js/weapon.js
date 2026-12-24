// 총 조립: 부품을 자리에 끼우고, 조준기 유리와 점, 레이저, 손전등을 얹는다
import * as T from 'three'; import { tex, gunMaterial, GL } from './gun.js'; import { plain, LIT } from './lit.js'; import { ATT, stats, fill } from './armory.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), inflate = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
const cache = new Map(); // 같은 총을 두 번 읽지 않는다
export const DIR = 'data/w', TEX = { max: 4096, small: 2048 };
function geo(B, m, full) {
  const at = (C, [o, n]) => new C(B, o, n), g = new T.BufferGeometry(), p = at(Uint16Array, m.p), P = new Float32Array(p.length); for (let i = 0; i < P.length; i++) P[i] = (p[i] / 65535) * m.k + m.lo[i % 3];
  g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(at(Int16Array, m.n), 3, true)); g.setAttribute('uv', new T.BufferAttribute(at(Uint16Array, m.uv), 2, true)); if (full) { g.setAttribute('tangent', new T.BufferAttribute(at(Int16Array, m.t), 4, true)); g.setAttribute('kind', new T.BufferAttribute(at(Uint8Array, m.kind), 1)); } g.setIndex(new T.BufferAttribute(at(m.w === 2 ? Uint16Array : Uint32Array, m.ix), 1)); g.computeBoundingSphere(); return g;
}
// 모형과 그림을 읽는다
export function asset(id) {
  const k = id; if (cache.has(k)) return cache.get(k);
  const p = (async () => { const j = await (await fetch(`${DIR}/${id}.json`)).json(), B = await inflate(j.gz), big = id === 'attach' || id === 'nades' ? TEX.small : TEX.max, mx = big, [base, orm, normal] = await Promise.all(['base', 'orm', 'normal'].map(n => tex(`${DIR}/${id}_${n}.webp`, n === 'base', 8, n === 'base' ? mx : Math.min(mx, 2048)))), t = { base, orm, normal }; const a = { id, j, t, sock: {}, geo: {}, lo: j.lo ? geo(B, j.lo) : null, def: j.default }; for (const s in j.sockets) a.sock[s] = V(...j.sockets[s].slice(0, 3)); for (const m in j.mesh) a.geo[m] = { g: geo(B, j.mesh[m], true), pivot: V(...j.mesh[m].pivot) }; return a; })(); cache.set(k, p); p.catch(() => cache.delete(k)); return p;
}
export function forget(keep) { for (const [k, p] of cache) if (!keep.has(k)) { cache.delete(k); p.then(a => { for (const n in a.t) a.t[n].dispose(); for (const n in a.geo) a.geo[n].g.dispose(); a.lo?.dispose(); }).catch(() => {}); } }

// 조준 무늬: 눈과 조준기 축이 이루는 각도로 그린다. 그래서 눈을 움직여도 표적에 붙어 있다
const RET = { vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `uniform vec3 uEye; uniform float uOn, uType, uNight; uniform vec2 uR; varying vec3 vP;
  float ln(float d, float w){ return 1. - smoothstep(w * .6, w * 1.4, abs(d)); }
  void main(){ if (uR.y > 0. && (abs(vP.x) > uR.x || abs(vP.y) > uR.y)) discard; vec3 d = normalize(vP - uEye); vec2 a = d.xy / max(-d.z, .001); float r = length(a), c = 0., g = 0.;
    if (uType < .5) { c = smoothstep(.0020, .0010, r); g = exp(-r * r / 2.2e-5) * .30; }
    else { c = max(smoothstep(.0015, .0008, r), ln(r - .0088, .00080)); float t = step(.0088, r) * step(r, .0112); c = max(c, t * max(ln(a.x, .0005), ln(a.y, .0005))); g = exp(-pow((r - .0088) / .0022, 2.)) * .07 + exp(-r * r / 5e-6) * .1; }
    vec3 col = vec3(1., .035, .012) * (c * 24. + g * 5.) * uOn * mix(1., .28, uNight); gl_FragColor = vec4(col, clamp(c + g, 0., 1.) * uOn); }` };
// 배율 조준경: 따로 좁은 화각으로 그린 세상을 접안 유리에 비춘다. 눈이 어긋나면 가장자리부터 까매진다
const SCOPE = { vertexShader: RET.vertexShader, fragmentShader: `uniform sampler2D uTex; uniform vec3 uEye; uniform float uRad, uOn, uType, uGain, uRelief; varying vec3 vP;
  float ln(float d, float w){ return 1. - smoothstep(w * .5, w * 1.5, abs(d)); }
  void main(){ vec2 p = vP.xy / uRad; float r = length(p); vec2 off = uEye.xy / uRad; float dz = abs(uEye.z - uRelief) * 14.; float sh = smoothstep(1.02 - dz * .3, .80 - dz * .5, length(p + off * 2.2)) * smoothstep(1., .965, r); vec3 c = texture2D(uTex, p * .5 + .5).rgb * uGain; float px = .0045, m = 0.; vec3 rc = vec3(0.);
    if (uType < 2.5) { vec2 q = p - vec2(0., 0.); float ch = max(ln(q.y + abs(q.x) * 1.35, .016) * step(abs(q.x), .062) * step(q.y, .004), 0.); float st = ln(q.x, .0045) * step(q.y, -.10) * step(-.62, q.y); for (int i = 1; i < 5; i++) st = max(st, ln(q.y + .10 + float(i) * .10, .0045) * step(abs(q.x), .085 - float(i) * .012)); m = max(ch, st); rc = mix(vec3(.01), vec3(9., .35, .12), ch); }
    else { float a = max(ln(p.x, px * .55), ln(p.y, px * .55)); float th = max(ln(p.x, px * 3.) * step(.55, abs(p.y)), ln(p.y, px * 3.) * step(.55, abs(p.x))); float dt = 0.; for (int i = 1; i < 6; i++) { float k = float(i) * .095; dt = max(dt, max(ln(abs(p.y) - k, px * .6) * step(abs(p.x), .016), ln(abs(p.x) - k, px * .6) * step(abs(p.y), .016))); } m = max(a, max(th, dt)); rc = mix(vec3(.004), vec3(7., .2, .08), smoothstep(.012, .006, r)); }
    c = mix(c, rc, m * .97); c *= sh; gl_FragColor = vec4(mix(vec3(.0015), c, uOn), 1.); }` };
const glass = (tint, op) => plain(new T.MeshPhysicalMaterial({ color: 0x000000, transparent: true, opacity: op, roughness: 0.02, metalness: 0, ior: 1.9, specularColor: new T.Color(tint), envMapIntensity: 1.1, depthWrite: false }));

const NONE = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: T.DoubleSide });
export class Weapon extends T.Group {
  static async load(id, build) { const b = fill(id, build), need = await Promise.all([asset(id), asset('attach').catch(() => null)]); return new Weapon(id, b, need[0], need[1]); }
  constructor(id, build, A, X) {
    super(); this.gid = id; this.A = A; this.X = X; this.st = stats(id, build); this.build = this.st.build; this.part = {}; this.sock = {}; this.mat = gunMaterial(A.t); this.xmat = X && gunMaterial(X.t); this.skin(this.build.skin); this.assemble();
  }
  skin(s) { const c = ATT.skin[s]?.c; this.mat.userData.pat.value = ATT.skin[s]?.pat || 0; for (const m of [this.mat, this.xmat]) if (m) { m.userData.tint.value.set(...(c || [0, 0, 0])); m.userData.tk.value = c ? (m === this.xmat ? 0.0 : this.gid === 'scar' ? 2 : 1) : 0; } }
  s(name) { return this.sock[name] || this.sock[`front/${this.build.front}:${name}`] || this.sock[`stock/${this.build.stock}:${name}`] || null; }
  put(key, g, mat, parent = this) { const o = new T.Mesh(g.g, mat); o.position.copy(g.pivot); o.userData.home = g.pivot.clone(); o.userData.key = key; o.receiveShadow = true; parent.add(o); return o; }
  assemble() {
    const { A, X, build: b, st } = this, id0 = this.gid, on = new Set(['body', `front/${b.front}`, `stock/${b.stock}`, `mag/${b.mag}`]); for (const k in A.sock) this.sock[k] = A.sock[k].clone(); const irons = b.optic === 'none'; on.add(irons && A.geo['iron/up|main'] ? 'iron/up' : 'iron/std');
    for (const k in A.geo) { const [mod, part] = k.split('|'); if (!on.has(mod)) continue; if (part === 'rounds') { this.caseG = A.geo[k].g; continue; } if (irons && /sidemount|topmount|optplate/.test(part)) continue; const o = this.put(k, A.geo[k], this.mat); if (mod.startsWith('mag/')) { const t = this.s('tube'); if (t && !this.st.act.includes('mag') && this.gid === 'm870') o.position.add(t), o.userData.home.copy(o.position); this.part.mag ||= o; if (part !== 'main') this.part['mag_' + part] = o; } else if (mod === 'body' || !/^main$/.test(part)) this.part[part] = o; else this.part[mod.split('/')[0]] = o; }
    // 부착물
    this.att = {}; const add = (slot, key, at, rot = 0) => { if (!X || !at || !X.geo[key + '|main']) return null; const g = new T.Group(); g.position.copy(at); g.rotation.z = rot; for (const k in X.geo) if (k.startsWith(key + '|')) { const o = this.put(k, X.geo[k], this.xmat, g); g.userData[k.split('|')[1]] = o; } this.add(g); this.att[slot] = g; return g; };
    if (b.optic !== 'none') { const g = add('optic', `optic/${ATT.optic[b.optic].geo || b.optic}`, this.s('optic')); if (g && this.part.bolt && A.geo['body|optplate']) { this.remove(g); this.part.bolt.add(g); g.position.sub(this.part.bolt.position); this.onSlide = true; if (this.part.optplate) { this.remove(this.part.optplate); this.part.bolt.add(this.part.optplate); this.part.optplate.position.sub(this.part.bolt.position); } } }
    if (this.part.cover && this.att.optic && !this.onSlide) { const g = this.att.optic; this.remove(g); this.part.cover.add(g); g.position.sub(this.part.cover.position); } if (b.muzzle !== 'none') add('muzzle', `muzzle/${b.muzzle}`, this.s('muzzle')); if (b.under !== 'none') add('under', `under/${b.under}`, this.s('under')); const L = this.s('left') || (this.st.side ? this.s('under') : null); if (b.left !== 'none') { const g = add('left', `left/${b.left}`, L, this.s('left') ? Math.PI / 2 : Math.PI); if (g && this.st.side) g.scale.setScalar(0.72); } if (b.right !== 'none') add('right', `right/${b.right}`, this.s('right'), -Math.PI / 2); if (this.part.pump) for (const k of ['under', 'left', 'right']) { const g = this.att[k]; if (g) { this.remove(g); this.part.pump.add(g); g.position.sub(this.part.pump.position); } }
    const mz = this.s('muzzle') || V(); this.muzzleZ = mz.clone(); this.muzzleZ.z -= { a2: 0.047, brake: 0.060, comp: 0.055, supp: 0.170, mini: 0.105 }[b.muzzle] || 0.012; this.eject = this.s('eject') || V(0.015, 0, 0.45);
    // 눈높이: 조준기가 있으면 유리 가운데, 없으면 가늠자
    const S = st.sight, O = this.att.optic; this.sight = null; if (S && O) { this.xmat.userData.bo.value.set(S.h, S.rect ? 0 : S.r, S.z[1] - 0.012, S.z[0] + 0.012); const c = this.s('optic').clone(); c.y += S.h; this.eyeAt = V(0, c.y, c.z + S.z[0] + (S.relief || (S.type === 1 ? 0.135 : st.side ? 0.36 : 0.088))); const host = O, mk = (z, m, r = S.r) => { const o = new T.Mesh(S.rect && r === S.r ? new T.PlaneGeometry(S.rect[0] * 2, S.rect[1] * 2) : new T.CircleGeometry(r, 48), m); o.position.set(0, S.h, z); host.add(o); return o; };
      if (S.mag) { this.scope = mk(S.z[0] - 0.0005, new T.ShaderMaterial({ ...SCOPE, uniforms: { uTex: { value: null }, uEye: { value: V(0, 0, 1) }, uRad: { value: S.r }, uOn: { value: 0 }, uType: { value: S.type }, uGain: { value: 1 }, uRelief: { value: S.relief } } })); const f = mk(S.z[1] + 0.001, glass('#7a5cff', 0.25), S.type === 3 ? 0.0225 : 0.0150); f.rotation.y = Math.PI; f.material.side = T.DoubleSide; f.material.opacity = 0.9; } else { const f = mk(S.z[1], glass('#ff6a4a', 0.09)), r = mk(S.z[0], glass('#6ab8ff', 0.05)); f.renderOrder = 3; r.renderOrder = 4; this.dot = mk(S.z[0] - 0.0006, new T.ShaderMaterial({ ...RET, uniforms: { uEye: { value: V(0, 0, 1) }, uOn: { value: 1 }, uType: { value: S.type }, uNight: LIT.uNight, uR: { value: new T.Vector2(...(S.rect || [0, 0])) } }, transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor })); this.dot.renderOrder = 5; } this.sight = S; }
    else { const i = this.s('irons') || V(0, 0.05, 0.5); this.eyeAt = V(0, i.y, i.z + (st.side ? 0.40 : { ak: 0.235, svd: 0.235, mp5: 0.15, m870: 0.12, m1014: 0.21, m249: 0.10 }[id0] ?? 0.075)); }
    if (A.lo) { const o = new T.Mesh(A.lo, NONE); o.castShadow = true; o.userData.shade = 1; this.add(o); } this.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); this.grip = this.s('grip') || V(0, -0.055, 0.55); this.lo = A.lo; this.magHome = this.part.mag ? this.part.mag.position.clone() : V(); if (this.part.sidemount && irons) this.part.sidemount.visible = false; if (st.act === 'rev') for (const k in this.part) if (k === 'mag' || k.startsWith('mag_')) this.part[k].visible = false;
  }
  // 눈의 위치를 유리 기준으로 넘긴다
  eye(cam) { const d = this.dot || this.scope; if (!d) return; d.updateWorldMatrix(true, false); const e = cam.getWorldPosition(V()); d.worldToLocal(e); d.material.uniforms.uEye.value.copy(e); }
  beam(k) { const g = this.att[k]; if (!g) return null; const s = this.X.sock[`${k}/${this.build[k]}:beam`] || V(0, 0.02, -0.05); return g.localToWorld(s.clone()); }
  dispose() { this.mat.dispose(); this.xmat?.dispose(); this.traverse(o => { if (o.material && o.material !== NONE && o.material !== this.mat && o.material !== this.xmat) { o.material.dispose?.(); o.geometry.dispose(); } }); }
}
// 가벼운 총 (적이 든다)
const lites = new Map();
export function lite(id) { if (!lites.has(id)) lites.set(id, (async () => { const j = await (await fetch(`${DIR}/${id}_lo.json`)).json(), B = await inflate(j.gz), [base, orm, normal] = await Promise.all(['base', 'orm', 'normal'].map(n => tex(`${DIR}/${id}_lo_${n}.webp`, n === 'base', 4, 1024))), sock = {}; for (const s in j.sockets) sock[s] = V(...j.sockets[s].slice(0, 3)); return { g: geo(B, j.lo), t: { base, orm, normal }, sock, id, def: j.default }; })()); return lites.get(id); }
