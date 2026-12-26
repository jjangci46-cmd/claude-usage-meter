// 이야기 모드의 탈것과 장비: 수송 헬기, 회전 기관총, 기관총 단 픽업, 박격포, 정찰 드론, 손목 되감기 장치.
import * as T from 'three'; import { patch } from './world.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), TAU = Math.PI * 2;
const inflate = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
const FILES = new Map();
// 자료는 한 번만 받는다. 모양은 여럿이 함께 쓰고, 버릴 때도 자료는 남긴다
function load(name) {
  let p = FILES.get(name); if (p) return p;
  p = (async () => {
    const j = await (await fetch(`data/craft/${name}.json`)).json(), B = await inflate(j.gz), geo = {}, at = (C, [o, n]) => new C(B, o, n);
    for (const k in j.mesh) {
      const m = j.mesh[k], g = new T.BufferGeometry(), q = at(Uint16Array, m.p), P = new Float32Array(q.length); for (let i = 0; i < P.length; i++) P[i] = (q[i] / 65535) * m.k + m.lo[i % 3];
      g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(at(Int8Array, m.nn), 4, true)); g.setAttribute('ck', new T.BufferAttribute(at(Uint8Array, m.c), 4)); g.setAttribute('ta', new T.BufferAttribute(at(Uint8Array, m.a), 4, true)); g.setAttribute('tb', new T.BufferAttribute(at(Uint8Array, m.b), 4, true));
      if (m.uv) g.setAttribute('uv', new T.BufferAttribute(at(Uint16Array, m.uv), 2, true)); g.setIndex(new T.BufferAttribute(at(m.w === 2 ? Uint16Array : Uint32Array, m.ix), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); geo[k] = g;
    } return { geo, node: j.node, j };
  })(); FILES.set(name, p); p.catch(() => FILES.delete(name)); return p;
}

// 재질. 꼭짓점에 구워 둔 여섯 방향의 트임(ta, tb)에 그 자리의 둘레 빛을 곱한다. 둘레 빛은 물체의 방향으로 돌려서 넘기므로 기울거나 돌아도 맞다
const PARS = `uniform vec3 uAC[6]; uniform vec4 uCab, uCabC; uniform float uRef, uK, uBurn, uGlow, uWear; varying vec3 vCl, vOP, vON, vTa, vTb; varying vec2 vRM; flat varying float vKd; flat varying vec3 vNx, vNy, vNz; vec3 gG = vec3(0.); float gCav = 0.;
float hs3(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); } float ns3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hs3(i), hs3(i + vec3(1,0,0)), f.x), mix(hs3(i + vec3(0,1,0)), hs3(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs3(i + vec3(0,0,1)), hs3(i + vec3(1,0,1)), f.x), mix(hs3(i + vec3(0,1,1)), hs3(i + 1.), f.x), f.y), f.z); } float fb3(vec3 p){ return ns3(p) * .55 + ns3(p * 2.13 + 7.) * .29 + ns3(p * 4.4 + 3.) * .16; }
bool kd(float k){ return abs(vKd - k) < .5; }
float hgt(vec2 p){ if (vKd < 2.5) return vno(p * 900.) * .5 + vno(p * 260.) * .5;
  if (vKd < 3.5) { vec2 q = p * 620.; float a = sin(q.x * 3.1416) * .5 + .5, b = sin(q.y * 3.1416) * .5 + .5; return mix(a, b, step(.5, fract((floor(q.x) + floor(q.y)) * .5))); }
  if (vKd < 4.5) return pow(vno(p * 420.), 2.) + vno(p * 170.) * .5;
  if (vKd < 5.5) { vec2 q = vec2(p.x + p.y, p.x - p.y) * 7.6, f = abs(fract(q) - .5); float d = .5 - max(f.x, f.y); return 1. - exp(-d * 11.); }
  if (vKd < 9.5) return vno(p * 2600.) * .7 + vno(p * 700.) * .3;
  return vno(p * 700.) * .6 + vno(p * 190.) * .4; }
`;
const BUMP = `metalnessFactor = mix(vRM.y, .25, uBurn);
{ vec3 aN = abs(vON); bool X = aN.x > aN.y && aN.x > aN.z, Y = !X && aN.y > aN.z; vec2 p = X ? vOP.zy : Y ? vOP.xz : vOP.xy; vec3 e1 = X ? vec3(0., 0., 1.) : vec3(1., 0., 0.), e2 = Y ? vec3(0., 0., 1.) : vec3(0., 1., 0.);
  float px = length(fwidth(p)), k = vKd < .5 ? .10 : vKd < 1.5 ? .12 : vKd < 2.5 ? .16 : vKd < 3.5 ? .42 : vKd < 4.5 ? .95 : vKd < 5.5 ? .030 : vKd < 6.5 ? .10 : vKd < 7.5 ? 0. : vKd < 8.5 ? 0. : .12, fq = vKd < 2.5 ? 900. : vKd < 3.5 ? 1240. : vKd < 4.5 ? 420. : vKd < 5.5 ? 12. : vKd < 9.5 ? 2600. : 700., fd = 1. - smoothstep(.35, 1.1, px * fq);
  if (k * fd > .001) { float e = .22 / fq, h = hgt(p); vec2 g = (vec2(hgt(p + vec2(e, 0.)), hgt(p + vec2(0., e))) - h) / (e * fq); if (kd(5.)) g *= fq; gG = -(e1 * g.x + e2 * g.y) * k * fd * (kd(5.) ? 1. : 3.); }
  if (kd(3.) || kd(10.)) { float e = .004; vec3 q = vOP * 9.; float h = fb3(q); gG -= vec3(fb3(q + vec3(e * 9., 0., 0.)) - h, fb3(q + vec3(0., e * 9., 0.)) - h, fb3(q + vec3(0., 0., e * 9.)) - h) / e * .045; }
  gG -= vON * dot(gG, vON); normal = normalize(normal + (vNx * gG.x + vNy * gG.y + vNz * gG.z) * faceDirection); }`;
const COLOR = `{ vec3 c = pow(vCl, vec3(2.2)); float d = fb3(vOP * 2.3 + 3.), s = fb3(vOP * vec3(17., 5., 17.)), g = fb3(vOP * 60.), up = max(vON.y, 0.);
  if (vKd < 1.5 || kd(8.)) { c *= mix(1., mix(.80, 1.12, d) * mix(.93, 1.05, g), uWear); }
  if (kd(3.)) c *= mix(.72, 1.10, fb3(vOP * 7.)) * (1. - .30 * (1. - hgt(abs(vON.x) > .6 ? vOP.zy : abs(vON.y) > .6 ? vOP.xz : vOP.xy)) * (1. - smoothstep(.0003, .0011, length(fwidth(vOP)))));
  if (kd(4.)) { float w = smoothstep(.45, .72, fb3(vOP * vec3(3.1, 1., 2.3) + 9.)); c = mix(c * mix(.72, 1.05, g), c * 1.5 + .03, w * .45); c = mix(c, vec3(.16, .125, .085), smoothstep(.52, .80, fb3(vOP * 5. + 20.)) * .5); }
  if (kd(5.)) c *= mix(.62, 1.05, hgt(abs(vON.x) > .6 ? vOP.zy : abs(vON.y) > .6 ? vOP.xz : vOP.xy)) * mix(.8, 1.1, d);
  if (kd(9.)) { float r = fb3(vOP * vec3(60., 12., 60.)); c *= mix(.55, 1.25, r); }
  float cv = length(fwidth(vON)) / max(length(fwidth(vOP)), 1e-6), ed = smoothstep(90., 420., cv) * smoothstep(.46, .60, fb3(vOP * 70. + 11.)) * uWear; if (kd(0.) || kd(8.)) c = mix(c, vec3(.33, .325, .31), ed * .55); if (kd(6.) || kd(1.)) c = mix(c, vec3(.36, .355, .34), ed * .5); gCav = ed;
  c = mix(c, c * vec3(.62, .56, .48) + vec3(.012, .010, .007), smoothstep(.50, .78, s * .5 + d * .5) * .55 * uWear * float(vKd < 2.5 || kd(8.)));
  if (uBurn > 0.) { float r = fb3(vOP * 6.), q = fb3(vOP * 31. + 5.); vec3 b = mix(vec3(.012, .011, .010), vec3(.045, .043, .040), smoothstep(.35, .7, q)); b = mix(b, vec3(.12, .050, .022), smoothstep(.52, .70, r * .6 + q * .4) * .8); b = mix(b, vec3(.30, .29, .27), smoothstep(.74, .84, q) * .35 * max(vON.y, .2)); c = mix(c, b, uBurn * smoothstep(-.1, .25, r - (1. - uBurn))); }
  diffuseColor.rgb = c; }`;
const ROUGH = 'roughnessFactor = clamp(mix(vRM.x + (fb3(vOP * 9.) - .5) * .20 * step(.12, vRM.x) - gCav * .18, .96, uBurn), .04, 1.);';
const BAKED = `{ vec3 a = vTa * vTa, b = vTb * vTb; bakedIrr = (uAC[0] * a.x + uAC[1] * a.y + uAC[2] * a.z + uAC[3] * b.x + uAC[4] * b.y + uAC[5] * b.z) * uK; bakedIrr += uRef * .012; if (uCab.w > 0.) { vec3 L = uCab.xyz - vOP; float d2 = dot(L, L); bakedIrr += uCabC.rgb * uCab.w * (max(dot(vON, L) / sqrt(d2), 0.) * .8 + .2) / (d2 + .25) * smoothstep(3.4, 2.6, abs(vOP.z - uCab.z)); } bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .01, 1.8); if (kd(7.)) { totalEmissiveRadiance += pow(vCl, vec3(2.2)) * vRM.x * 8. * uGlow * (1. - uBurn); } }`;
// 객실 안의 햇빛: 그림자 그림이 닿지 않는 하늘에서도 맞게, 문과 창으로 들어오는 만큼만 받는다. uSl: 해가 있는 쪽(물체 기준)
const SUNIN = n => `uniform vec3 uSl; uniform vec4 uHo[${n}]; uniform vec2 uWx; uniform mat4 uHM; float sunIn(vec3 p){ if (abs(uSl.x) < .02) return 0.; float w = uWx.x * sign(uSl.x), t = (w - p.x) / uSl.x; if (t < 0.) return 1.; vec2 q = (p + uSl * t).zy; float a = 0.; for (int i = 0; i < ${n}; i++) { vec2 d = abs(q - uHo[i].xy) - uHo[i].zw + .10; float s = length(max(d, 0.)) - .10; a = max(a, 1. - smoothstep(-.012, .012, s)); } return a; }\n`;
// 헬기 겉판 그림: r 색의 밝기(128 이 그대로), g 거칠기, b 높이(판 이음, 못). 좌우가 같은 그림을 쓴다
const SKINP = 'uniform sampler2D uSkin; varying vec2 vSk; vec3 gSk = vec3(.5);', SKINC = '\nif (kd(8.)) { gSk = texture2D(uSkin, vSk).rgb; float k = gSk.r * 2.; diffuseColor.rgb *= mix(k, 1., uBurn * .7); }', SKINR = '\nif (kd(8.)) roughnessFactor = clamp(roughnessFactor + (gSk.g - .5) * .8, .2, 1.);',
  SKINN = '\nif (kd(8.)) { vec2 t = vec2(textureSize(uSkin, 0)), dx = dFdx(vSk), dy = dFdy(vSk); vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition); float hx = texture2D(uSkin, vSk + dx * .5).b - texture2D(uSkin, vSk - dx * .5).b, hy = texture2D(uSkin, vSk + dy * .5).b - texture2D(uSkin, vSk - dy * .5).b; vec3 r1 = cross(py, normal), r2 = cross(normal, px); float d = dot(px, r1) * faceDirection; vec3 g = sign(d) * (hx * r1 + hy * r2) * .010; normal = normalize(max(abs(d), 1e-9) * normal - g * smoothstep(.02, .004, length(px))); }';
function skin(u, o = {}) {
  const U = { uK: { value: 1 }, uBurn: { value: 0 }, uGlow: { value: 1 }, uWear: { value: 1 }, uCab: { value: new T.Vector4() }, uCabC: { value: new T.Vector4() }, ...u }, m = new T.MeshStandardMaterial({ roughness: 1, metalness: 1, side: o.side ?? T.FrontSide }); if (o.map) { m.userData.maps = 1; }
  patch(m, { key: 'craft' + (o.holes || '') + (o.map ? 'm' : '') + (o.key || ''), uniforms: U, vPars: 'attribute vec4 ck, ta, tb; varying vec3 vCl, vOP, vON, vTa, vTb; varying vec2 vRM; flat varying float vKd; flat varying vec3 vNx, vNy, vNz;' + (o.map ? 'varying vec2 vSk;' : ''), vMain: '\nvCl = ck.rgb / 255.; vKd = ck.a; vOP = position; vON = normal; vTa = ta.xyz; vTb = tb.xyz; vRM = vec2(ta.w, tb.w); vNx = normalMatrix[0]; vNy = normalMatrix[1]; vNz = normalMatrix[2];\n#ifdef USE_INSTANCING\n{ vec3 nn = normalize(mat3(instanceMatrix) * normal), s = nn * nn * .8; vON = nn; vTa = sqrt(vec3(max(nn.x, 0.) > 0. ? s.x : 0., nn.x < 0. ? s.x : 0., nn.y > 0. ? s.y : 0.)); vTb = sqrt(vec3(nn.y < 0. ? s.y : 0., nn.z > 0. ? s.z : 0., nn.z < 0. ? s.z : 0.)); }\n#endif\n' + (o.map ? ' vSk = uv;' : ''),
    pars: PARS + (o.map ? SKINP : '') + (o.holes ? SUNIN(o.holes) : '') + (o.pars || ''), color: COLOR + (o.map ? SKINC : '') + (o.color || ''), rough: ROUGH + (o.map ? SKINR : '') + (o.rough || ''), normal: BUMP + (o.map ? SKINN : '') + (o.normal || ''), baked: BAKED, heat: o.heat,
    more: o.holes ? s => { const k = '#if UNROLLED_LOOP_INDEX == 0 && NUM_DIR_LIGHT_SHADOWS > 1'; if (!s.fragmentShader.includes(k)) throw Error('셰이더에서 못 찾음: 해'); s.fragmentShader = s.fragmentShader.replace(k, 'directLight.color *= sunIn((uHM * vec4(vOP, 1.)).xyz);\n\t\t' + k); } : null }); m.userData.u = U; return m;
}
// 유리: 비치는 것은 하늘, 뒤는 조금 어둡게
function glass(col = '#0a0f0e', op = 0.34, rough = 0.05) { return patch(new T.MeshStandardMaterial({ color: col, roughness: rough, metalness: 0, transparent: true, opacity: op, side: T.DoubleSide, depthWrite: false }), { key: 'craftglass', pars: 'uniform float uRef;', color: '{ float d = fbm(vWP.zy * 3. + vWP.x) * .6 + fbm(vWP.zy * 11.) * .4; diffuseColor.a *= mix(.8, 1.35, smoothstep(.4, .75, d)); }', baked: 'bakedIrr = vec3(uRef) * .5; bakedSpec = 1.;' }); }

const A6 = () => Array.from({ length: 6 }, () => new T.Color()), q0 = new T.Quaternion(), AX = [V(1, 0, 0), V(-1, 0, 0), V(0, 1, 0), V(0, -1, 0), V(0, 0, 1), V(0, 0, -1)], v0 = V(), v1 = V();
// 둘레 빛을 재서 물체의 방향으로 돌려 담는다. 움직이는 마디(기관총)는 저마다 제 방향이 있다
class Amb {
  constructor(world) { this.w = world; this.raw = A6(); this.tmp = A6(); this.L = []; this.t = 0; this.first = true; }
  add(node, k = 1) { const u = { uAC: { value: A6() } }; this.L.push([node, u.uAC.value, k]); return u; }
  // p: 재는 자리(세상 좌표)
  measure(p) { this.w.ambient(p, this.tmp); const a = this.first ? 1 : 0.45; this.first = false; this.raw.forEach((c, i) => c.lerp(this.tmp[i], a)); this.turn(); }
  turn() { const C = this.raw; for (const [o, L, k] of this.L) { o.getWorldQuaternion(q0); for (let i = 0; i < 6; i++) { const n = v0.copy(AX[i]).applyQuaternion(q0), x = n.x * n.x, y = n.y * n.y, z = n.z * n.z, a = C[n.x < 0 ? 1 : 0], b = C[n.y < 0 ? 3 : 2], c = C[n.z < 0 ? 5 : 4]; L[i].setRGB((a.r * x + b.r * y + c.r * z) * k, (a.g * x + b.g * y + c.g * z) * k, (a.b * x + b.b * y + c.b * z) * k); } } }
  tick(dt, p, every = 0.3) { if ((this.t -= dt) <= 0) { this.t = every; this.measure(p); } }
}
class Craft extends T.Group {
  constructor(world, D) { super(); this.world = world; this.D = D; this.amb = new Amb(world); this.mats = []; this.seen = 0; }
  // 이름 있는 마디를 만든다. 부모가 적혀 있으면 그 밑에 단다
  nodes() { const N = this.D.node; for (const k in N) { const o = new T.Group(); o.name = k; o.position.set(N[k][0], N[k][1], N[k][2]); this[k] = o; } for (const k in N) (this[N[k][3]] || this).add(this[k]); }
  mesh(key, mat, parent = this, cast = true) { const o = new T.Mesh(this.D.geo[key], mat); o.name = 'g_' + key; o.castShadow = cast; o.receiveShadow = true; parent.add(o); if (!this.mats.includes(mat)) this.mats.push(mat); return o; }
  burn(k = 1) { this.burnt = k; for (const m of this.mats) if (m.userData.u) m.userData.u.uBurn.value = k; }
  dispose() { this.removeFromParent(); for (const m of this.mats) m.dispose(); for (const g of this.own || []) g.dispose(); }
}
// 여섯 총열 회전 기관총. yaw → pitch → barrels 로 이어진다. aim(좌우, 위아래) 은 라디안, 앞(+z)이 0
const M4 = new T.Matrix4();
class Minigun extends Craft {
  constructor(world, D, o = {}) {
    super(world, D); this.nodes(); const H = o.heli, A = this.amb, sk = (u, q) => skin(u, { ...q, ...(H && { holes: H.length }) }), u = n => { const h = H && { uSl: (this.sl ||= { value: V() }), uHo: (this.ho ||= { value: H.map(h => new T.Vector4(...h)) }), uWx: { value: new T.Vector2(1.15, 0) }, uHM: { value: new T.Matrix4() } }; if (h) (this.hm ||= []).push([n, h.uHM.value]); return { ...A.add(n), uK: { value: o.k ?? 1 }, ...h }; }; this.spin = 0; this.speed = 0; this.ang = 0; this.lo = o.lo || [-1.2, -1.05]; this.hi = o.hi || [1.2, 0.55];
    this.mB = sk(u(this.barrels)); this.mesh('pitch', sk(u(this.pitch)), this.pitch); this.mesh('yaw', sk(u(this.yaw)), this.yaw); this.gB = this.mesh('barrels', this.mB, this.barrels); this.mP = sk(u(this)); this.mesh('post', this.mP, this.post); this.mesh('can', this.mP, this.can);
    // 빨리 돌 때 보이는 흐린 다발
    const blur = new T.LatheGeometry([[0.0405, 0.13], [0.0405, 0.20], [0.0395, 0.215], [0.0395, 0.345], [0.046, 0.347], [0.046, 0.363], [0.0395, 0.365], [0.0395, 0.548], [0.046, 0.55], [0.046, 0.598], [0.0405, 0.60], [0.0405, 0.675], [0.024, 0.677]].map(([r, z]) => new T.Vector2(r, z)), 40).rotateX(Math.PI / 2); this.own = [blur]; this.bm = patch(new T.MeshStandardMaterial({ color: '#2c2e31', roughness: 0.5, metalness: 0.75, transparent: true, opacity: 0, depthWrite: false }), { key: 'craftblur', uniforms: A.add(this.barrels), pars: 'uniform vec3 uAC[6]; uniform float uRef; varying vec3 vOP;', vPars: 'varying vec3 vOP;', vMain: ' vOP = position;', color: '{ float a = atan(vOP.y, vOP.x), s = vno(vec2(a * 3., vOP.z * 90.)); diffuseColor.rgb *= mix(.7, 1.25, s); diffuseColor.a *= vOP.z > .13 && vOP.z < .68 ? 1. : 0.; }', baked: 'bakedIrr = (uAC[0] + uAC[1] + uAC[2] + uAC[3] + uAC[4] + uAC[5]) / 6.; bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 1.6);' }); this.gX = new T.Mesh(blur, this.bm); this.gX.visible = false; this.barrels.add(this.gX); this.mats.push(this.bm);
    // 탄띠 관: 마디를 곡선에 늘어놓는다. 총을 돌리면 따라 휜다
    const n = (this.nL = o.links || 64), lm = sk({ ...u(this), uK: { value: 0.75 } }, { key: 'i' }); this.links = new T.InstancedMesh(D.geo.link, lm, n); this.links.castShadow = true; this.links.receiveShadow = true; this.links.frustumCulled = false; this.add(this.links); this.mats.push(lm); this.key = '';
    this.can.position.set(...(o.can || [-0.42, -0.476, -0.26])); this.can.rotation.y = o.canYaw || 0; this.aim(0, 0); this.chute();
  }
  aim(y, p) { this.yaw.rotation.y = clamp(y, this.lo[0], this.hi[0]); this.pitch.rotation.x = -clamp(p, this.lo[1], this.hi[1]); }
  // 헬기 안에 있을 때: 부품마다 헬기 좌표로 옮기는 행렬과 해의 방향
  inside(h) { M4.copy(h.matrixWorld).invert(); for (const [n, m] of this.hm) m.multiplyMatrices(M4, n.matrixWorld); this.sl.value.copy(h.sl.value); }
  // 총구의 자리와 방향(세상 좌표)
  shot(pos, dir) { this.muzzle.getWorldPosition(pos); this.muzzle.getWorldDirection(dir); return pos; }
  chute() {
    const k = `${this.yaw.rotation.y.toFixed(3)},${this.pitch.rotation.x.toFixed(3)}`; if (k === this.key) return; this.key = k; this.updateMatrixWorld(true); const inv = new T.Matrix4().copy(this.matrixWorld).invert(), a = this.worldToLocal(this.chute0.getWorldPosition(V())), b = this.worldToLocal(this.chute1.getWorldPosition(V())), da = V(-1, 0.05, -0.05).transformDirection(this.chute0.matrixWorld).transformDirection(inv), db = V(0, 1, 0).transformDirection(this.chute1.matrixWorld).transformDirection(inv), l = a.distanceTo(b), c = new T.CubicBezierCurve3(a, a.clone().addScaledVector(da, l * 0.55), b.clone().addScaledVector(db, l * 0.75), b), L = c.getLength(), M = new T.Matrix4(), z = V(), x = V(0, 0, 1).transformDirection(this.chute0.matrixWorld).transformDirection(inv), y = V(), p = V(), n = Math.min(this.nL, Math.ceil(L / 0.0135));
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; c.getPointAt(t, p); c.getTangentAt(t, z); y.crossVectors(z, x).normalize(); x.crossVectors(y, z).normalize(); M.makeBasis(x, y, z).setPosition(p); this.links.setMatrixAt(i, M); } this.links.count = n; this.links.instanceMatrix.needsUpdate = true;
  }
  // s.fire: 방아쇠를 당기고 있는가. spin 이 1 이면 다 돈 것
  update(dt, s = {}) {
    this.spin = damp(this.spin, s.fire ? 1 : 0, s.fire ? 7 : 1.8, dt); const w = this.spin * 95; this.ang = (this.ang + Math.min(w * dt, 0.62 + 0.13 * Math.sin(this.ang * 7))) % TAU; this.barrels.rotation.z = this.ang; const b = clamp((this.spin - 0.35) / 0.4, 0, 1); this.bm.opacity = b * 0.72; this.gX.visible = b > 0.01; this.chute(); this.amb.tick(dt, this.getWorldPosition(v1)); this.amb.turn();
  }
}
export async function minigun(world, o) { const g = new Minigun(world, await load('minigun'), o); g.amb.measure(g.getWorldPosition(V())); return g; }
// 수송 헬기. 원점은 바퀴가 닿는 땅, 앞이 +z, 왼쪽이 +x
const HOLES = [[0.10, 1.7175, 1.06, 0.7525], [1.91, 2.04, 0.45, 0.38], [3.06, 2.03, 0.46, 0.38], [-1.45, 2.03, 0.29, 0.37]], pic = url => new T.TextureLoader().loadAsync(url).then(t => { t.flipY = false; t.colorSpace = T.NoColorSpace; t.anisotropy = 8; t.wrapS = T.ClampToEdgeWrapping; return t; });
const bent = (m, k) => { const f = m.onBeforeCompile, u = (m.userData.bend = { value: 0 }); m.onBeforeCompile = s => { f(s); s.uniforms.uBend = u; s.vertexShader = 'uniform float uBend;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y += uBend * pow(max(position.x - 1., 0.) / 7.2, 2.);'); }; m.customProgramCacheKey = () => k; return m; };
// 빨리 도는 날개: 날개가 지나간 자리의 흐린 자국. uA 는 날개의 각도, uW 는 한 장면 동안 도는 각
const DISC = (R0, R1, ch, n, u) => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: u, vertexShader: 'varying vec2 p; varying float vF; uniform float uCone; void main(){ p = position.xz; vec3 q = position; float r = length(p); q.y += uCone * r; vec4 m = modelViewMatrix * vec4(q, 1.); vF = -m.z; gl_Position = projectionMatrix * m; }',
  fragmentShader: `varying vec2 p; varying float vF; uniform float uA, uW, uK; uniform vec3 uCol; void main(){ float r = length(p), a = atan(-p.y, p.x) - uA, s = 6.28318 / ${n.toFixed(1)}; a = mod(a, s); float w = ${ch.toFixed(3)} / r, d = smoothstep(0., w + .02, a) * (1. - smoothstep(uW, uW + w + .02, a)) * w / max(uW, w), h = ${(ch * n).toFixed(3)} / (6.28318 * r); float al = (d * .75 + h * .40) * smoothstep(${R0.toFixed(2)}, ${(R0 * 1.25).toFixed(2)}, r) * (1. - smoothstep(${(R1 - 0.12).toFixed(2)}, ${R1.toFixed(2)}, r)); vec3 c = uCol * (r > ${(R1 * 0.965).toFixed(2)} ? 1.7 : 1.); gl_FragColor = vec4(c, clamp(al, 0., .85) * uK); }` });
class Heli extends Craft {
  constructor(world, D, tx, guns) {
    super(world, D); this.nodes(); const A = this.amb, day = Math.min(1, (world.ref || 1.8) / 1.8), sl = (this.sl = { value: V(0, 1, 0) }), ho = { uSl: sl, uHo: { value: HOLES.map(h => new T.Vector4(...h)) }, uWx: { value: new T.Vector2(1.15, 0) }, uHM: { value: new T.Matrix4() } }; this.day = day; this.own = []; this.tx = tx; this.rpm = 1; this.ang = 0; this.ta = 0; this.lift = 1;
    this.cab = { uCab: { value: new T.Vector4(0, 2.42, 0.1, 0) }, uCabC: { value: new T.Vector4(0.30, 1.0, 0.52, 0) } }; const gl = { value: Math.pow(day, 0.75) };
    this.hullM = skin({ ...A.add(this), uSkin: { value: tx }, uGlow: gl }, { map: 1, heat: '.10 + .30 * clamp(dot(diffuseColor.rgb, vec3(.3, .6, .1)), 0., .5) + .55 * smoothstep(1.4, .0, length(vec3(abs(vOP.x) - .95, vOP.y - 2.98, (vOP.z + 1.2) * .8)))' }); this.gHull = this.mesh('hull', this.hullM); this.cabM = skin({ ...A.add(this), ...ho, ...this.cab, uGlow: gl }, { holes: HOLES.length }); this.gCab = this.mesh('cabin', this.cabM);
    this.glass = glass(); this.chin = glass('#0b0e0f', 0.86, 0.07); for (const [k, m] of [['glass', this.glass], ['chinglass', this.chin]]) { const o = this.mesh(k, m, this, false); o.receiveShadow = false; o.renderOrder = 2; }
    const ro = skin(A.add(this.rotor)), bm = (this.bm = bent(skin(A.add(this.rotor), {}), 'craftblade')); bm.transparent = true; this.mesh('rotor', ro, this.rotor); this.blades = [0, 1, 2, 3].map(i => { const g = new T.Group(); g.rotation.order = 'YXZ'; g.rotation.y = (i * Math.PI) / 2; this.rotor.add(g); this.mesh('blade', bm, g); return g; });
    this.tail.rotation.z = -0.35; this.tr = new T.Group(); this.tail.add(this.tr); this.tm = skin(A.add(this.tr)); this.tm.transparent = true; this.mesh('tail', this.tm, this.tr);
    const ring = (a, b, s) => new T.RingGeometry(a, b, s, 6).rotateX(-Math.PI / 2), g1 = ring(0.9, 8.18, 72), g2 = ring(0.15, 1.68, 40); this.own.push(g1, g2); this.uD = { uA: { value: 0 }, uW: { value: 0.3 }, uK: { value: 0 }, uCone: { value: 0.05 }, uCol: { value: new T.Color() } }; this.uT = { uA: { value: 0 }, uW: { value: 1.5 }, uK: { value: 0 }, uCone: { value: 0 }, uCol: { value: new T.Color() } }; this.disc = new T.Mesh(g1, DISC(0.95, 8.18, 0.53, 4, this.uD)); this.rotor.parent.add(this.disc); this.disc.position.copy(this.rotor.position); this.disc.renderOrder = 3; this.tdisc = new T.Mesh(g2, DISC(0.2, 1.68, 0.245, 4, this.uT)); this.tdisc.rotation.z = -Math.PI / 2; this.tail.add(this.tdisc); this.tdisc.renderOrder = 3; this.mats.push(this.disc.material, this.tdisc.material); this.guns = guns; for (const [k, g] of Object.entries(guns)) { g.rotation.y = k === 'R' ? -Math.PI / 2 : Math.PI / 2; this['gun' + k].add(g); } this.gun = guns.R || guns.L || null; this.cabinLight(world.night ? 1 : 0); this.update(0);
  }
  // 객실 등. k 0~1, 색을 바꾸려면 둘째 값에 T.Color (기본은 초록빛)
  cabinLight(k, col) { this.cab.uCab.value.w = k * (this.world.ref || 1.8) * 0.85; if (col) this.cab.uCabC.value.set(col.r, col.g, col.b, 0); }
  // s.rpm: 날개 빠르기 0(멈춤)~1(뜰 때). s.lift: 날개가 들어 올리는 힘 0~1(생략하면 빠르기를 따른다)
  update(dt, s = {}) {
    if (s.rpm !== undefined) this.rpm = s.rpm; const r = this.rpm, w = r * 27; this.lift = damp(this.lift, s.lift ?? r * r, 1.5, dt); this.ang = (this.ang + w * dt) % TAU; this.ta = (this.ta + r * 125 * dt) % TAU; this.rotor.rotation.y = this.ang; const b = clamp((r - 0.22) / 0.35, 0, 1), L = this.lift; this.blades.forEach((g, i) => { g.rotation.z = -0.022 + 0.062 * L + 0.012 * L * Math.sin(this.ang + (i * Math.PI) / 2); }); this.bm.userData.bend.value = -0.42 + 0.62 * L; this.bm.opacity = 1 - 0.55 * b; const c = this.amb.raw, k = 0.028; this.uD.uCol.value.setRGB((c[3].r + c[2].r) * k, (c[3].g + c[2].g) * k, (c[3].b + c[2].b) * k); this.uT.uCol.value.copy(this.uD.uCol.value); this.uD.uA.value = this.ang; this.uD.uW.value = 0.10 + w * 0.0125; this.uD.uK.value = b; this.uD.uCone.value = -0.02 + 0.075 * L; this.disc.visible = b > 0.01; const t = clamp((r - 0.06) / 0.2, 0, 1); this.tr.rotation.x = this.ta; this.tr.visible = t < 0.99; this.tm.opacity = 1 - t; this.uT.uA.value = this.ta * 0.13; this.uT.uK.value = t; this.tdisc.visible = t > 0.01;
    this.updateWorldMatrix(true, false); this.getWorldQuaternion(q0).invert(); if (this.world.sunDir) this.sl.value.copy(this.world.sunDir).negate().applyQuaternion(q0); this.amb.tick(dt, v1.set(0, 2.2, 0).applyMatrix4(this.matrixWorld), 0.25); this.amb.turn(); for (const g of Object.values(this.guns)) { g.amb.raw = this.amb.raw; g.amb.t = 9; if (g.hm) { this.updateMatrixWorld(true); g.inside(this); } g.update(dt, s.gun || {}); }
    if (s.eye) { const d = s.eye.distanceTo(this.position); this.gCab.visible = d < 70; }
  }
  dispose() { for (const g of Object.values(this.guns)) g.dispose(); super.dispose(); }
}
// o.gun: 'R'(기본), 'L', 'both', null
export async function heli(world, o = {}) { const w = o.gun === undefined ? 'R' : o.gun, K = w === 'both' ? ['R', 'L'] : w ? [w] : [], [D, tx, G] = await Promise.all([load('heli'), pic('data/craft/heli.webp'), load('minigun')]), guns = {}; for (const k of K) guns[k] = new Minigun(world, G, { heli: HOLES, k: 0.8, can: k === 'R' ? [-0.62, -0.483, -0.30] : [0.62, -0.483, -0.30], lo: [-1.0, -0.95], hi: [1.0, 0.42], ...o.mini }); return new Heli(world, D, tx, guns); }
