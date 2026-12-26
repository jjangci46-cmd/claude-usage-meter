// 방의 세간, 문틀, 지붕 위 물건, 벽의 얼룩(data/map/맵_fit.json). 만드는 쪽은 art/fit/. 점마다 낮과 밤에 받는 빛을 구워 두었다
import * as T from 'three'; import { patch, BOX } from './world.js'; import { Tris } from './solid.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
const DEC = 'vec3 c_ = aL.rgb; vPL = mix(c_ / 12.92, pow((c_ + .055) / 1.055, vec3(2.4)), step(.04045, c_)); vPL *= vPL;';
// 요철 그림에는 xy 만 있고 파란 칸은 거칠기다
const NRM = 'vec4 nr_ = texture2D(normalMap, vNormalMapUv); vec3 mn_ = vec3(nr_.xy * 2. - 1., 0.); mn_.xy *= normalScale; mn_.z = sqrt(max(.05, 1. - dot(mn_.xy, mn_.xy))); normal = normalize(tbn * mn_);\n';
const swap = (s, a, b) => { if (!s.fragmentShader.includes(a)) throw Error('셰이더에서 못 찾음: ' + a); s.fragmentShader = s.fragmentShader.replace(a, b); };
export async function fit(W, F, B, tex, base) {
  const at = (C, [p, n]) => new C(B, p, n), night = W.night, dust = W.map === 'village' ? [0.42, 0.31, 0.19, 0.42] : W.map === 'metro' ? [0.13, 0.125, 0.115, 0.30] : [0.20, 0.185, 0.16, 0.30], uD = { value: new T.Vector4(...dust) }, LK = { value: F.lmk[night ? 'night' : 'day'] * Math.PI };
  const mats = await Promise.all(['fit', 'fit2'].map(async (n, k) => {
    const [b, r] = await Promise.all([tex(`data/tile/${n}_base.webp`, true, 2), tex(`data/tile/${n}_nr.webp`, false, 1)]), m = new T.MeshStandardMaterial({ map: b, normalMap: r, roughness: 1, metalness: 0, side: T.DoubleSide, shadowSide: T.DoubleSide });
    return patch(m, { key: 'fit' + k, uniforms: { uLK: LK, uD }, vPars: 'attribute vec4 aN, aC, aL; varying vec4 vC; varying vec3 vPL; varying vec3 vGN; varying float vMe, vQ;', vMain: `\nvC = aC; vMe = aN.w; vQ = aL.a * 4.; vGN = normal; { ${DEC} }`, pars: 'varying vec4 vC; varying vec3 vPL, vGN; varying float vMe, vQ; uniform float uLK, uRef; uniform vec4 uD; float gDu = 0.;',
      color: `diffuseColor.rgb *= vC.rgb * vC.rgb; { vec2 p_ = vWP.xz * 1.7 + vWP.y * 1.3; float a_ = fbm(p_ * 1.6 + 3.), b_ = fbm(p_ * 13.); gDu = uD.w * smoothstep(.55, .95, vGN.y) * mix(.35, 1.25, a_) * mix(.55, 1.15, b_); diffuseColor.rgb = mix(diffuseColor.rgb * mix(.90, 1.06, b_), uD.rgb, clamp(gDu, 0., .8));
      if (vQ > 1.6 && vQ < 2.4) { // 세워 둔 차의 칠: 아래로 튄 흙, 비에 흘러내린 먼지, 바랜 자리, 돌 튄 자국의 녹
        float y_ = vWP.y, s_ = fbm(vec2((vWP.x + vWP.z) * 6.5, y_ * .7)), d_ = fbm(vWP.xz * 2.3 + y_ * 3.1), f_ = fbm(vWP.xz * 21. + y_ * 27.); float lo = smoothstep(.75, .22, y_ + (f_ - .5) * .30); diffuseColor.rgb *= mix(.88, 1.03, d_); diffuseColor.rgb = mix(diffuseColor.rgb, uD.rgb * .85, clamp(lo * .55 + smoothstep(.56, .82, s_) * .16 + smoothstep(.25, .9, vGN.y) * (.10 + .26 * d_), 0., .85)); float r_ = smoothstep(.755, .785, f_ * .55 + d_ * .35 + .12 * lo + .02); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .046, .022) * mix(.6, 1.5, f_), r_ * .9); gDu = max(gDu, clamp(lo * .7 + r_ + smoothstep(.25, .9, vGN.y) * (.15 + .4 * d_), 0., .9)); } }`,
      rough: 'roughnessFactor = clamp(vC.a * texture2D(normalMap, vNormalMapUv).b * 2. + gDu * .5, .05, 1.);', normal: 'metalnessFactor = vMe * (1. - gDu);', baked: `bakedIrr = vPL * uLK + uRef * ${night ? '.03' : '.02'}; { vec3 up = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz), dv = normal - nonPerturbedNormal; bakedIrr *= clamp(1. + dot(dv, normalize(up + nonPerturbedNormal * .6)) * 1.2, .4, 1.6); } bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 2.2);`,
      more: s => swap(s, '#include <normal_fragment_maps>', NRM) });
  }));
  const P4 = at(Uint16Array, F.p), N4 = at(Int8Array, F.nr), UV = at(Uint16Array, F.uv), C4 = at(Uint8Array, F.c), L4 = at(Uint8Array, F[night ? 'night' : 'day']); W.fits = [];
  for (const [tag, sh, v0, vn, ix, wd, lo, k] of F.chunk) {
    const g = new T.BufferGeometry(), s = (A, n, w = 4) => new T.BufferAttribute(A.slice(v0 * w, (v0 + vn) * w), w, n), nn = s(N4, true); g.setAttribute('position', s(P4, true)); g.setAttribute('normal', nn); g.setAttribute('aN', nn); g.setAttribute('uv', s(UV, true, 2)); g.setAttribute('aC', s(C4, true)); g.setAttribute('aL', s(L4, true)); g.setIndex(new T.BufferAttribute((wd === 2 ? at(Uint16Array, ix) : at(Uint32Array, ix)).slice(), 1)); g.computeBoundingSphere();
    const o = new T.Mesh(g, mats[sh]); o.position.set(...lo); o.scale.setScalar(k); o.name = 'fit_' + tag; o.castShadow = o.receiveShadow = true; o.updateMatrixWorld(); o.matrixAutoUpdate = false; W.add(o); W.arch.push(o); W.fits.push(o);
  }
  if (F.dec) await decals(W, F.dec, at, tex, base);
  // 총알이 맞는 상자
  const G = new Map(); for (const q of F.box) { const kind = { wood: 'wood', card: 'card', block: 'barrier', rubber: 'plastic' }[q[15]] || 'steel'; let L = G.get(kind); if (!L) G.set(kind, (L = [])); L.push(q); }
  for (const [kind, L] of G) {
    const P = new Float32Array(L.length * 24), I = new Uint32Array(L.length * 36), one = new T.Matrix4(), bb = new T.Box3(), v = V(); L.forEach((q, i) => { for (let c = 0; c < 8; c++) { const h = [c & 1 ? q[12] : -q[12], c & 2 ? q[13] : -q[13], c & 4 ? q[14] : -q[14]]; for (let e = 0; e < 3; e++) P[(i * 8 + c) * 3 + e] = q[e] + q[3 + e] * h[0] + q[6 + e] * h[1] + q[9 + e] * h[2]; bb.expandByPoint(v.fromArray(P, (i * 8 + c) * 3)); } I.set([0, 1, 3, 0, 3, 2, 4, 6, 7, 4, 7, 5, 0, 4, 5, 0, 5, 1, 2, 3, 7, 2, 7, 6, 0, 2, 6, 0, 6, 4, 1, 5, 7, 1, 7, 3].map(k => k + i * 8), i * 36); });
    W.solids.push({ t: new Tris(P, I), kind: 'prop', name: 'fit_' + kind, bb, M: one, W: one.clone(), s: 1, box: bb.clone(), i: 0 });
  }
  W.foot = F.foot; W.fitKeep = (F.keep || []).concat(F.box.filter(q => q[14] > 0.02).map(q => { const e = [0, 1, 2].map(i => Math.abs(q[3 + i]) * q[12] + Math.abs(q[6 + i]) * q[13] + Math.abs(q[9 + i]) * q[14] + 0.02); return [q[0] - e[0], q[1] - e[1], q[2] - e[2], q[0] + e[0], q[1] + e[1], q[2] + e[2]]; })); // 이 자리의 벽에는 게시판을 달지 않는다
}
// 벽과 바닥의 얼룩: 붙은 면의 빛 지도를 그대로 물려받는다
async function decals(W, D, at, tex, base) {
  const [b, r] = await Promise.all([tex('data/tile/wear_base.webp', true, 2), tex('data/tile/wear_nr.webp', false, 1)]), m = new T.MeshStandardMaterial({ map: b, normalMap: r, roughness: 1, metalness: 0, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  patch(m, { key: 'wear', uniforms: base, vPars: 'varying vec2 vLM; varying vec4 vC;\n#ifndef USE_UV1\nattribute vec2 uv1;\n#endif\nattribute vec4 aC;', vMain: '\nvLM = uv1; vC = aC;', pars: 'varying vec2 vLM; varying vec4 vC; uniform sampler2D uLM; uniform float uLK, uRef;', color: 'diffuseColor.rgb *= vC.rgb * vC.rgb * 2.; diffuseColor.a *= vC.a;', rough: 'roughnessFactor = texture2D(normalMap, vNormalMapUv).b;', baked: `bakedIrr = texture2D(uLM, vLM).rgb; bakedIrr *= bakedIrr * uLK; bakedIrr += uRef * ${W.night && W.open ? '.052' : '.028'}; { vec3 up = normalize((viewMatrix * vec4(0., 1., 0., 0.)).xyz), dv = normal - nonPerturbedNormal; bakedIrr *= clamp(1. + dot(dv, normalize(up + nonPerturbedNormal * .6)) * 1.3, .35, 1.7); } bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 2.2);`, more: s => swap(s, '#include <normal_fragment_maps>', NRM) });
  const P = at(Float32Array, D.p), N = at(Int8Array, D.nr), U = at(Uint16Array, D.uv), U2 = at(Uint16Array, D.u2), C = at(Uint8Array, D.c), I = at(Uint32Array, D.ix);
  for (const [v0, vn, i0, n] of D.chunk) {
    const g = new T.BufferGeometry(), s = (A, w, q) => new T.BufferAttribute(A.slice(v0 * w, (v0 + vn) * w), w, q); g.setAttribute('position', s(P, 3)); g.setAttribute('normal', s(N, 4, true)); g.setAttribute('uv', s(U, 2, true)); g.setAttribute('uv1', s(U2, 2, true)); g.setAttribute('aC', s(C, 4, true)); g.setIndex(new T.BufferAttribute(I.slice(i0, i0 + n).map(v => v - v0), 1)); g.computeBoundingSphere();
    const o = new T.Mesh(g, m); o.name = 'wear'; o.receiveShadow = true; o.castShadow = false; o.renderOrder = 0.45; o.matrixAutoUpdate = false; W.add(o); W.fits.push(o);
  }
}
