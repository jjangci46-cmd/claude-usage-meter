// 화면: 물리 기반 재질, 실제 장소에서 찍은 빛, 세상과 손에 든 총을 다른 화각으로 겹쳐 그린다
import * as T from 'three';
import { EffectComposer } from '../lib/post/EffectComposer.js';
import { Pass, FullScreenQuad } from '../lib/post/Pass.js';
import { UnrealBloomPass } from '../lib/post/UnrealBloomPass.js';

const unzip = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };

// 환경 사진 → 비추는 빛. 거칠기마다 미리 흐려 둔 그림(PMREM)으로 바꾼다
export async function loadEnv(renderer, url) {
  const j = await (await fetch(url)).json(), s = new Uint16Array(await unzip(j.gz)), n = j.w * j.h, d = new Uint16Array(n * 4), one = T.DataUtils.toHalfFloat(1);
  for (let i = 0; i < n; i++) { d[i * 4] = s[i * 3]; d[i * 4 + 1] = s[i * 3 + 1]; d[i * 4 + 2] = s[i * 3 + 2]; d[i * 4 + 3] = one; }
  const t = new T.DataTexture(d, j.w, j.h, T.RGBAFormat, T.HalfFloatType); t.mapping = T.EquirectangularReflectionMapping; t.minFilter = t.magFilter = T.LinearFilter; t.colorSpace = T.LinearSRGBColorSpace; t.needsUpdate = true;
  const p = new T.PMREMGenerator(renderer), env = p.fromEquirectangular(t).texture; p.dispose(); return { env, sky: t };
}

// 세상을 그리고, 깊이만 지운 뒤 손과 총을 덧그린다. 그래야 총이 벽을 뚫지 않는다
class WorldPass extends Pass {
  constructor(v) { super(); this.v = v; this.needsSwap = false; }
  render(r, write, read) { const v = this.v; r.setRenderTarget(read); r.autoClear = false; r.clear(); r.render(v.scene, v.cam); if (v.shafts && v.scene.visible) v.shafts.render(r, read, v.cam, v.time); if (v.gun.visible) { r.clearDepth(); r.render(v.gun, v.gunCam); } }
}
// 먼지 낀 공기에 드러나는 햇살: 시선을 따라가며 그늘인지 볕인지 그림자 지도에 물어 더한다
export class Shafts {
  constructor(sun, dir, color, E, steps = 20, k = 0.5) {
    this.k = k; this.rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, depthBuffer: false }); this.sun = sun; const vs = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
    this.m = new T.ShaderMaterial({ depthTest: false, depthWrite: false, defines: { STEPS: steps }, uniforms: { uD: { value: null }, uS: { value: null }, uSM: { value: new T.Matrix4() }, uIV: { value: new T.Matrix4() }, uIP: { value: new T.Matrix4() }, uL: { value: dir }, uC: { value: new T.Color().copy(color).multiplyScalar(E) }, uT: { value: 0 }, uK: { value: 0.0085 } }, vertexShader: vs,
      fragmentShader: `precision highp sampler2DShadow; varying vec2 vUv; uniform sampler2D uD; uniform sampler2DShadow uS; uniform mat4 uSM, uIV, uIP; uniform vec3 uL, uC; uniform float uT, uK;
      float h31(vec3 p){ p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); } float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h31(i), h31(i + vec3(1,0,0)), f.x), mix(h31(i + vec3(0,1,0)), h31(i + vec3(1,1,0)), f.x), f.y), mix(mix(h31(i + vec3(0,0,1)), h31(i + vec3(1,0,1)), f.x), mix(h31(i + vec3(0,1,1)), h31(i + 1.), f.x), f.y), f.z); }
      void main(){ float d = texture2D(uD, vUv).r; vec4 v = uIP * vec4(vUv * 2. - 1., d * 2. - 1., 1.); v.xyz /= v.w; vec3 o = uIV[3].xyz, e = (uIV * vec4(v.xyz, 1.)).xyz, r = e - o; float L = length(r); r /= L; L = min(L, 42.); float st = L / float(STEPS), j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))) + uT * 7.13), a = 0.; float c = dot(r, -uL), g = .58; float ph = (1. - g * g) / (12.566 * pow(1. + g * g + 2. * g * c, 1.5)) + .012;
        for (int i = 0; i < STEPS; i++) { vec3 p = o + r * st * (float(i) + j); vec4 s = uSM * vec4(p, 1.); if (s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1.) continue; float l = texture(uS, vec3(s.xy, s.z - .0006)); if (l > 0.) a += l * (.55 + .9 * n3(p * .55 + vec3(uT * .05, -uT * .03, uT * .02))) * exp(-.012 * st * float(i)); }
        gl_FragColor = vec4(uC * ph * a * st * uK, 1.); }` });
    this.b = new T.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor, uniforms: { t: { value: this.rt.texture }, d: { value: null }, px: { value: new T.Vector2() } }, vertexShader: vs, fragmentShader: 'varying vec2 vUv; uniform sampler2D t, d; uniform vec2 px; float lz(vec2 u){ return 1. / max(1.0005 - texture2D(d, u).r, 1e-6); } void main(){ vec3 c = vec3(0.); float w = 0., z = lz(vUv); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 o = (floor(vUv / px) + .5 + vec2(x, y) * 1.4) * px; float k = exp(-float(x * x + y * y) * .35) * (.002 + exp(-abs(lz(o) - z) / z * 14.)); c += texture2D(t, o).rgb * k; w += k; } gl_FragColor = vec4(c / w, 0.); }' }); this.q = new FullScreenQuad(this.m); this.q2 = new FullScreenQuad(this.b);
  }
  render(r, read, cam, t) { const sh = this.sun.shadow; if (!sh.map || !read.depthTexture) return; const w = Math.max(2, Math.floor(read.width * this.k)), h = Math.max(2, Math.floor(read.height * this.k)); if (this.rt.width !== w || this.rt.height !== h) { this.rt.setSize(w, h); this.b.uniforms.px.value.set(1 / w, 1 / h); } const u = this.m.uniforms; u.uD.value = read.depthTexture; u.uS.value = sh.map.depthTexture; u.uSM.value = sh.matrix; u.uIV.value = cam.matrixWorld; u.uIP.value = cam.projectionMatrixInverse; u.uT.value = t % 100; r.setRenderTarget(this.rt); this.q.render(r); r.setRenderTarget(read); this.b.uniforms.d.value = read.depthTexture; this.q2.render(r); }
}

// 마지막 손질: 필름 톤, 렌즈 가장자리의 색 번짐, 어두운 모서리, 낱알
const LENS = {
  uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uEx: { value: 1 }, uWB: { value: new T.Vector3(1, 1, 1) }, uHurt: { value: 0 }, uAim: { value: 0 }, uA: { value: 1.78 }, uP: { value: new T.Vector2(1 / 1920, 1 / 1080) }, uSh: { value: 0.36 }, uNV: { value: 0 }, uNG: { value: 30 }, uBlind: { value: 0 }, uGray: { value: 0 }, tDepth: { value: null }, uBl: { value: 0 }, uGain: { value: new T.Vector3(1, 1, 1) }, uLift: { value: new T.Vector3() }, uCS: { value: new T.Vector2(0, 1) }, uToe: { value: 0 }, uRew: { value: 0 }, uWv: { value: 0 }, uMes: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
  fragmentShader: `uniform sampler2D tDiffuse, tDepth; uniform vec3 uGain, uLift, uWB; uniform vec2 uCS; uniform float uRew, uWv, uMes, uToe, uBl, uT, uEx, uHurt, uAim, uA, uSh, uNV, uNG, uBlind, uGray; uniform vec2 uP; varying vec2 vUv;
  // 옆 칸보다 튀는 만큼 더 살린다. 밝은 곳이 번지지 않게 폭을 묶는다
  vec3 sharp(vec2 u){ vec3 c = texture2D(tDiffuse, u).rgb, a = texture2D(tDiffuse, u + vec2(uP.x, 0.)).rgb, b = texture2D(tDiffuse, u - vec2(uP.x, 0.)).rgb, d = texture2D(tDiffuse, u + vec2(0., uP.y)).rgb, e = texture2D(tDiffuse, u - vec2(0., uP.y)).rgb; vec3 lo = min(c, min(min(a, b), min(d, e))), hi = max(c, max(max(a, b), max(d, e))); return clamp(c + (c - (a + b + d + e) * .25) * uSh, lo * .94, hi * 1.01); }
  float h(vec2 p){ p = fract(p * vec2(443.897, 441.423)); p += dot(p, p + 19.19); return fract(p.x * p.y); }
  // 조준할 때 눈앞의 조준기 테두리는 초점이 안 맞아 흐리다. 총을 그린 깊이로 얼마나 가까운지 안다
  float coc(vec2 u){ float d = texture2D(tDepth, u).r; return d >= .99999 ? 0. : 1. - smoothstep(.085, .24, .144 / (12. - d * 11.988)); }
  vec3 near(vec2 u, vec3 c){ float R = uBl * .0070, k = coc(u), a = h(u * vec2(811., 577.)) * 6.283, n = 0.; vec3 s = vec3(0.); for (int i = 0; i < 20; i++) { float f = sqrt((float(i) + .5) / 20.), t = float(i) * 2.39996 + a; vec2 v = u + vec2(cos(t) / uA, sin(t)) * f * R; float w = smoothstep(f - .15, f + .05, coc(v)), q = w + (1. - w) * smoothstep(f - .15, f + .05, k); s += texture2D(tDiffuse, v).rgb * q; n += q; } return (s + c * (20. - n)) / 20.; }
  // AgX: 밝은 곳이 하얗게 타지 않고 필름처럼 눕는다
  vec3 agx(vec3 v){ const mat3 M = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104);
    v = M * max(v, 1e-6); v = clamp(log2(v), -12.47393, 4.026069); v = (v + 12.47393) / 16.5; vec3 x2 = v * v, x4 = x2 * x2;
    v = 15.5 * x4 * x2 - 40.14 * x4 * v + 31.96 * x4 - 6.868 * x2 * v + .4298 * x2 + .1191 * v - .00232;
    float l = dot(v, vec3(.2126, .7152, .0722)); v = l + (pow(max(v * vec3(1.02, 1.0, .985), 0.), vec3(1.27)) - l) * 1.20;
    const mat3 I = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116); return clamp(I * v, 0., 1.); }
  vec3 dev(vec2 u){ return agx(max(texture2D(tDiffuse, u).rgb, 0.) * uWB * uEx); }
  void main(){ vec2 c = vUv - .5; float r2 = dot(c * vec2(uA, 1.) / uA, c * vec2(uA, 1.) / uA), k = r2 * .0005; vec3 q = sharp(vUv); q.r += texture2D(tDiffuse, vUv - c * k).r - texture2D(tDiffuse, vUv).r; q.b += texture2D(tDiffuse, vUv + c * k).b - texture2D(tDiffuse, vUv).b; if (uBl > .02) q = near(vUv, q); q = max(q, 0.);
    q *= uWB * uEx * (1. - smoothstep(.12, .70, r2 * (1.5 + .5 * uAim)) * (.34 + .10 * uAim)); q *= 1. + uToe * exp(-9. * dot(q, vec3(.25, .65, .10))); vec3 o = agx(q); o = o * uGain + uLift * (1. - o); o = mix(o, o * o * (3. - 2. * o), uCS.x); float g = dot(o, vec3(.3, .6, .1)); o = max(mix(vec3(g), o, uCS.y), 0.); o = mix(o, g * vec3(.88, .99, 1.16), uMes * .58 * (1. - smoothstep(.05, .34, g))); /* 어두운 데서는 색이 옅어지고 푸른 기가 돈다 */ o = mix(o, vec3(g * 1.05, g * .42, g * .38), uHurt * smoothstep(.02, .30, r2) * .85);
    o += (h(vUv * vec2(1913., 1077.) + fract(uT) * 61.) - .5) * .014 * (1. - g * .6); o = mix(o, vec3(g), uGray);
    if (uNV > .001) { // 야간투시경: 두 눈 관, 형광막, 어두울수록 자글거림
      vec2 e = vec2((vUv.x - .5) * uA, vUv.y - .5); float m1 = length(e - vec2(-.27, 0.)), m2 = length(e - vec2(.27, 0.)), m = min(m1, m2), mask = smoothstep(.70, .57, m); vec2 px = floor(vUv / uP * .5); float L = dot(max(sharp(vUv), 0.), vec3(.30, .55, .15)) * uNG; float n1 = h(px * .00131 + fract(uT * 1.7)), n2 = h(px * .00173 + fract(uT * 2.3) + .37); L = L * (.84 + .32 * n1) + pow(n2, 60.) * .4 * (1. - smoothstep(.0, .8, L)) + .012; L *= 1.5; L = pow(L * (1. + L / 60.) / (1. + L), .66); L *= .93 + .07 * sin(vUv.y / uP.y * 1.6); vec3 nv = mix(vec3(.13, .50, .27), vec3(.66, 1., .78), smoothstep(.30, 1.05, L)) * L * 1.05; vec3 qd = texture2D(tDiffuse, vUv).rgb; nv = mix(nv, vec3(1., .24, .13), smoothstep(.08, .7, qd.r - 4. * max(qd.g, qd.b)) * smoothstep(.25, .8, uAim)); o = mix(o, nv * mask * (1. - .30 * smoothstep(.30, .66, m)), uNV); }
    if (uWv > .001) { vec2 c_ = (vUv - .5) * vec2(uP.y / uP.x, 1.); float R_ = (1. - uWv) * 1.25, g_ = exp(-pow((length(c_) - R_) * 7., 2.)) * smoothstep(0., .25, uWv); o += o * g_ * vec3(.10, .34, .62) + g_ * vec3(.006, .035, .075); o = mix(o, o * vec3(.80, .97, 1.16), uWv * .55 * smoothstep(.12, .75, length(c_))); }
    if (uRew > .001) { // 되감기: 테이프를 거꾸로 돌리는 화면. 가로줄이 밀리고 색이 갈라지며 밝은 띠가 거꾸로 올라간다
      float y = vUv.y, T0 = fract(uT * .37) * 40., n1 = h(vec2(floor(y * 120.) * .013, floor(T0 * 26.) * .017)), n2 = h(vec2(floor(y * 17.) * .031, floor(T0 * 13.) * .023)), bar = exp(-pow((fract(y - T0 * 1.7) - .5) * 9., 2.)); float sh = ((n1 - .5) * .012 * step(.70, n2) + (n2 - .5) * .004 + (n1 - .5) * .05 * bar * step(.5, n1)) * uRew; vec2 d = vec2(.0030 + .010 * r2 + .004 * bar, 0.) * uRew; vec2 u = vec2(vUv.x + sh, y); vec3 v = vec3(dev(u + d).r, dev(u).g, dev(u - d).b); float l = dot(v, vec3(.3, .6, .1)); v = mix(vec3(l), v, .42) * vec3(.86, .98, 1.10); v *= (.92 + .08 * sin(y / uP.y * 2.1)) * (1. + 2.2 * uNV); v += bar * .10 * vec3(.8, .95, 1.) + (n1 - .5) * .05; v *= 1. - smoothstep(.10, .62, r2) * .75; o = mix(o, v, min(1., uRew * 1.2)); }
    o = mix(o, vec3(1., .995, .97), uBlind); gl_FragColor = vec4(o, 1.); }`,
};
class LensPass extends Pass {
  constructor() { super(); this.m = new T.ShaderMaterial({ ...LENS, uniforms: T.UniformsUtils.clone(LENS.uniforms), depthTest: false, depthWrite: false }); this.q = new FullScreenQuad(this.m); }
  get u() { return this.m.uniforms; }
  render(r, write, read) { this.u.tDiffuse.value = read.texture; this.u.tDepth.value = read.depthTexture; r.setRenderTarget(this.renderToScreen ? null : write); this.q.render(r); }
}

// 가장자리 다듬기(FXAA). 밝은 하늘 앞의 어두운 선은 MSAA 로 섞어도 밝은 쪽으로 치우쳐 계단이 남는다. 톤을 다 입힌 그림에서 한 번 더 다듬는다
const EDGE = {
  uniforms: { tDiffuse: { value: null }, uP: { value: new T.Vector2(1 / 1920, 1 / 1080) } }, vertexShader: LENS.vertexShader,
  fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uP; varying vec2 vUv; const vec3 K = vec3(.299, .587, .114);
  float L(vec2 o){ return dot(texture2D(tDiffuse, vUv + o * uP).rgb, K); }
  void main(){ vec4 c0 = texture2D(tDiffuse, vUv); float M = dot(c0.rgb, K), n = L(vec2(0., 1.)), s = L(vec2(0., -1.)), e = L(vec2(1., 0.)), w = L(vec2(-1., 0.)), hi = max(M, max(max(n, s), max(e, w))), lo = min(M, min(min(n, s), min(e, w))), R = hi - lo;
    if (R < max(.045, hi * .125)) { gl_FragColor = vec4(c0.rgb, 1.); return; }
    float nw = L(vec2(-1., 1.)), ne = L(vec2(1., 1.)), sw = L(vec2(-1., -1.)), se = L(vec2(1., -1.));
    float eh = abs(nw + sw - 2. * w) + 2. * abs(n + s - 2. * M) + abs(ne + se - 2. * e), ev = abs(nw + ne - 2. * n) + 2. * abs(w + e - 2. * M) + abs(sw + se - 2. * s); bool H = eh >= ev; // 가로로 뻗은 경계인가
    float p1 = H ? s : w, p2 = H ? n : e, g1 = abs(p1 - M), g2 = abs(p2 - M), G = .25 * max(g1, g2), st = H ? uP.y : uP.x, avg; if (g1 >= g2) { st = -st; avg = .5 * (p1 + M); } else avg = .5 * (p2 + M);
    vec2 u = vUv, d = H ? vec2(uP.x, 0.) : vec2(0., uP.y); if (H) u.y += st * .5; else u.x += st * .5; vec2 a = u - d, b = u + d; float ea = dot(texture2D(tDiffuse, a).rgb, K) - avg, eb = dot(texture2D(tDiffuse, b).rgb, K) - avg; bool fa = abs(ea) >= G, fb = abs(eb) >= G;
    for (int i = 0; i < 9; i++) { if (fa && fb) break; float q = i < 1 ? 1. : i < 5 ? 1.5 : i < 7 ? 2.5 : 5.; if (!fa) { a -= d * q; ea = dot(texture2D(tDiffuse, a).rgb, K) - avg; fa = abs(ea) >= G; } if (!fb) { b += d * q; eb = dot(texture2D(tDiffuse, b).rgb, K) - avg; fb = abs(eb) >= G; } }
    float da = H ? vUv.x - a.x : vUv.y - a.y, db = H ? b.x - vUv.x : b.y - vUv.y, len = da + db, off = .5 - min(da, db) / len; bool small = M < avg, ok = ((da < db ? ea : eb) < 0.) != small; if (!ok) off = 0.;
    float A9 = (2. * (n + s + e + w) + nw + ne + sw + se) / 12., sp = clamp(abs(A9 - M) / R, 0., 1.); sp = (3. - 2. * sp) * sp * sp; off = max(off, sp * sp * .55);
    vec2 f = vUv; if (H) f.y += off * st; else f.x += off * st; gl_FragColor = vec4(texture2D(tDiffuse, f).rgb, 1.); }`,
};
class EdgePass extends Pass {
  constructor() { super(); this.m = new T.ShaderMaterial({ ...EDGE, uniforms: T.UniformsUtils.clone(EDGE.uniforms), depthTest: false, depthWrite: false }); this.q = new FullScreenQuad(this.m); }
  render(r, write, read) { this.m.uniforms.tDiffuse.value = read.texture; r.setRenderTarget(this.renderToScreen ? null : write); this.q.render(r); }
}

export class View {
  constructor(canvas, o = {}) {
    const r = (this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false })); r.toneMapping = T.NoToneMapping; r.outputColorSpace = T.LinearSRGBColorSpace; r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.info.autoReset = true;
    this.scene = new T.Scene(); this.gun = new T.Scene(); this.cam = new T.PerspectiveCamera(75, 1.78, 0.05, 400); this.gunCam = new T.PerspectiveCamera(54, 1.78, 0.012, 12); this.samples = o.samples ?? 4; this.maxPx = o.maxPx || 3.7e6; this.scale = o.scale ?? 1; this.build(); addEventListener('resize', () => this.size());
  }
  build() {
    const t = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: this.samples, depthTexture: new T.DepthTexture(4, 4, T.UnsignedIntType) }); this.c = new EffectComposer(this.r, t); this.world = new WorldPass(this); this.bloom = new UnrealBloomPass(new T.Vector2(4, 4), 0.022, 0.45, 2.6); this.lens = new LensPass(); this.edge = new EdgePass(); this.edge.enabled = this.samples > 2; for (const p of [this.world, this.bloom, this.lens, this.edge]) this.c.addPass(p); this.size();
  }
  size() { const w = innerWidth, h = innerHeight; const full = Math.min(devicePixelRatio || 1, 2, Math.sqrt(this.maxPx / (w * h))); this.r.setPixelRatio(Math.max(0.35, full * this.scale)); this.r.setSize(w, h, false); this.c.setPixelRatio(this.r.getPixelRatio()); this.c.setSize(w, h); for (const c of [this.cam, this.gunCam]) { c.aspect = w / h; c.updateProjectionMatrix(); } this.lens.u.uA.value = w / h; const b = this.c.renderTarget1; this.lens.u.uP.value.set(1 / b.width, 1 / b.height); this.edge.m.uniforms.uP.value.set(1 / b.width, 1 / b.height); }
  // 배율 조준경용 그림. tanHalf 는 위아래 반각의 탄젠트
  scope(tanHalf, size, prep) {
    if (!this.sRT) { this.sRT = new T.WebGLRenderTarget(size, size, { type: T.HalfFloatType, samples: 2, generateMipmaps: false }); this.sCam = new T.PerspectiveCamera(10, 1, 0.3, 400); } if (this.sRT.width !== size) this.sRT.setSize(size, size); const c = this.sCam, r = this.r; this.cam.updateMatrixWorld(); c.position.setFromMatrixPosition(this.cam.matrixWorld); c.quaternion.setFromRotationMatrix(this.cam.matrixWorld); c.fov = (Math.atan(tanHalf) * 360) / Math.PI; c.updateProjectionMatrix(); c.updateMatrixWorld(); prep?.(c); r.setRenderTarget(this.sRT); r.autoClear = false; r.clear(); r.render(this.scene, c); r.setRenderTarget(null); return this.sRT.texture;
  }
  // 맵과 시간마다 다른 색감 [밝은 곳의 색, 어두운 곳의 색, 명암, 진하기]
  look(map, night) { const [g, l, c, s] = night ? { metro: [[0.96, 1.0, 1.05], [0, 0.003, 0.008], 0.14, 0.98] }[map] || [[0.94, 0.99, 1.07], [0, 0.002, 0.012], 0.12, 0.96] : { warehouse: [[1.035, 1.0, 0.945], [0.003, 0.001, 0.004], 0.18, 1.06], yard: [[1.015, 1.0, 0.98], [0, 0.002, 0.009], 0.18, 1.08], village: [[1.045, 1.0, 0.925], [0.005, 0.001, 0], 0.16, 1.07], metro: [[0.985, 1.01, 0.985], [0, 0.004, 0.004], 0.20, 1.08] }[map] || [[1, 1, 1], [0, 0, 0], 0.1, 1]; const u = this.lens.u; u.uGain.value.set(...g); u.uLift.value.set(...l); u.uCS.value.set(c, s); }
  draw(t) { this.time = t; this.lens.u.uT.value = t; this.c.render(); }
}
export { T };
