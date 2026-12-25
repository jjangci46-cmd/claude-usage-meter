// 맵에 구워 넣은 것보다 둥글고 촘촘해야 하는 물건: 트레일러 바퀴와 강판 두루마리. 부딪힘은 맵 자료의 'hid' 조각이 맡는다
import * as T from 'three'; import { patch } from './world.js'; import { AMB } from './man.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), TAU = Math.PI * 2;
// 여러 모양을 한 덩어리로 잇는다. [모양, 색, 거칠기, 금속]
function join(L) {
  let n = 0; const Q = L.map(([g, c, r, m]) => { const q = g.index ? g.toNonIndexed() : g; n += q.attributes.position.count; return [q, new T.Color(c), r, m]; }), P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), S = new Float32Array(n * 2); let i = 0;
  for (const [q, c, r, m] of Q) { const k = q.attributes.position.count; P.set(q.attributes.position.array, i * 3); N.set(q.attributes.normal.array, i * 3); for (let j = 0; j < k; j++) { C[(i + j) * 3] = c.r; C[(i + j) * 3 + 1] = c.g; C[(i + j) * 3 + 2] = c.b; S[(i + j) * 2] = r; S[(i + j) * 2 + 1] = m; } i += k; q.dispose(); }
  const g = new T.BufferGeometry(); for (const [k, a, s] of [['position', P, 3], ['normal', N, 3], ['color', C, 3], ['rm', S, 2]]) g.setAttribute(k, new T.BufferAttribute(a, s)); return g;
}
// 축이 z 인 회전체. L: [반지름, z] 줄. 꺾인 데는 같은 점을 두 번 넣어 모서리를 세운다
function lathe(L, seg = 72) { return new T.LatheGeometry(L.map(([r, z]) => new T.Vector2(Math.max(r, 1e-4), z)), seg).rotateX(Math.PI / 2); }
// 트럭 바퀴: 홈이 난 타이어, 접시처럼 파인 휠, 손 구멍 열, 너트 열
function wheel(w) {
  const h = w / 2, tire = [], rim = '#b4b6b2', A = [];
  const groove = z => [[0.500, z - 0.008], [0.500, z - 0.008], [0.489, z - 0.006], [0.489, z + 0.006], [0.500, z + 0.008], [0.500, z + 0.008]];
  tire.push([0.292, -h + 0.028], [0.300, -h + 0.012], [0.330, -h + 0.004], [0.360, -h + 0.001], [0.362, -h - 0.002], [0.372, -h - 0.002], [0.374, -h + 0.001], [0.430, -h + 0.002], [0.462, -h + 0.010], [0.484, -h + 0.024], [0.494, -h + 0.036], ...groove(-h * 0.52), ...groove(-h * 0.17), ...groove(h * 0.17), ...groove(h * 0.52), [0.494, h - 0.036], [0.484, h - 0.024], [0.462, h - 0.010], [0.430, h - 0.002], [0.374, h - 0.001], [0.372, h + 0.002], [0.362, h + 0.002], [0.360, h - 0.001], [0.330, h - 0.004], [0.300, h - 0.012], [0.292, h - 0.028]);
  A.push([lathe(tire, 84), '#2b2b2c', 0.86, 0]); for (const e of [-1, 1]) for (let i = 0; i < 44; i++) { const b = new T.BoxGeometry(0.0055, 0.022, w * 0.2).translate(0, 0.4848, e * (h - w * 0.12)); b.rotateZ((i / 44) * TAU + (e > 0 ? 0.07 : 0)); A.push([b, '#242425', 0.9, 0]); }
  // 휠: 바깥 테, 안쪽 벽, 구멍 난 판
  A.push([lathe([[0.292, h - 0.030], [0.303, h - 0.018], [0.303, h - 0.018], [0.296, h - 0.010], [0.288, h - 0.012], [0.282, h - 0.022], [0.278, h - 0.060], [0.272, h - 0.085], [0.272, h - 0.085], [0.272, h - 0.105]], 72), rim, 0.52, 0.35]);
  const s = new T.Shape(); s.absarc(0, 0, 0.274, 0, TAU); const hole = (r, d, n, o) => { for (let i = 0; i < n; i++) { const a = (i / n) * TAU + o, p = new T.Path(); p.absellipse(Math.cos(a) * d, Math.sin(a) * d, r, r * 0.86, 0, TAU, true, a); s.holes.push(p); } }; hole(0.030, 0.216, 10, 0);
  const d = new T.ExtrudeGeometry(s, { depth: 0.008, bevelEnabled: true, bevelThickness: 0.003, bevelSize: 0.003, bevelSegments: 2, curveSegments: 40 }).translate(0, 0, h - 0.108); A.push([d, rim, 0.55, 0.3], [new T.CircleGeometry(0.27, 40).translate(0, 0, h - 0.16), '#0a0a0a', 0.95, 0]);
  A.push([lathe([[0.150, h - 0.098], [0.146, h - 0.086], [0.132, h - 0.080], [0.086, h - 0.078], [0.084, h - 0.078], [0.082, h - 0.018], [0.078, h - 0.010], [0.060, h - 0.006], [1e-4, h - 0.004]], 48), '#5d5a55', 0.6, 0.45]); for (let i = 0; i < 10; i++) { const a = (i / 10) * TAU + 0.31; A.push([new T.CylinderGeometry(0.0115, 0.0125, 0.026, 6).rotateX(Math.PI / 2).translate(Math.cos(a) * 0.118, Math.sin(a) * 0.118, h - 0.070), '#6e6a62', 0.45, 0.7]); }
  return join(A);
}
// 감긴 강판: 옆면에 겹이 보이고, 겉은 매끈하며, 쇠띠 셋을 둘렀다
function coil() {
  const A = [], ri = 0.262, ro = 0.618, h = 0.62, n = 34, side = e => { const L = []; for (let i = 0; i <= n; i++) { const r = ri + ((ro - ri) * i) / n, z = h + Math.sin(i * 12.9898) * 0.0022 + (i % 7 === 0 ? -0.003 : 0); if (i) L.push([r - 0.0028, z - 0.0035]); L.push([r, z]); } return (e > 0 ? L : L.map(([r, z]) => [r, -z]).reverse()); };
  A.push([lathe(side(-1).reverse(), 84), '#8e9296', 0.46, 0.85], [lathe([[ro, -h], [ro + 0.0004, -h + 0.004], [ro + 0.0004, h - 0.004], [ro, h]], 96), '#a3a8ad', 0.30, 0.92], [lathe(side(1).reverse(), 84), '#8e9296', 0.46, 0.85], [lathe([[ri, h], [ri, -h]], 72), '#6d7175', 0.5, 0.8]);
  for (const z of [-0.36, 0, 0.36]) A.push([lathe([[ro, z - 0.017], [ro + 0.0024, z - 0.0165], [ro + 0.0024, z + 0.0165], [ro, z + 0.017]], 96), '#24272b', 0.55, 0.7], [new T.BoxGeometry(0.05, 0.006, 0.040).translate(0, ro + 0.004, z).rotateZ(-0.5), '#3a3d40', 0.5, 0.7]); return join(A);
}
export class Parts extends T.Group {
  constructor(world) {
    super(); this.world = world; const J = world.j.parts; if (world.j.wires) this.wires(world.j.wires); world.add(this); if (!J) return; const M = (key, uAC, x, amp = 1.5) => patch(new T.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 1, side: T.DoubleSide }), { key, uniforms: { uAC }, vPars: 'attribute vec2 rm; varying vec2 vRM; varying vec3 vOP;', vMain: '\nvRM = rm; vOP = position;', pars: AMB + 'uniform float uRef; varying vec2 vRM; varying vec3 vOP;', ...x, baked: `{ vec3 wn = normalize((vec4(normal, 0.) * viewMatrix).xyz); bakedIrr = acube(wn) * ${amp.toFixed(2)}; bakedIrr *= mix(.45, 1., smoothstep(.0, .9, vWP.y)); bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 2.); }` });
    const amb = p => { const L = Array.from({ length: 6 }, () => new T.Color()); world.ambient(p, L); return { value: L }; }, up = V(0, 1, 0), geo = {}, put = (g, m, [x, y, z, r]) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); o.quaternion.setFromAxisAngle(up, (r * Math.PI) / 180); o.castShadow = o.receiveShadow = true; o.updateMatrixWorld(); this.add(o); };
    // 흙먼지: 아래쪽과 옆면에 얼룩진다
    const dirt = { color: '{ float d = fbm(vOP.xy * 7. + vWP.x) * .6 + fbm(vOP.xy * 23.) * .4; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.155, .132, .104), smoothstep(.34, .72, d) * .62 + .16); }', rough: 'roughnessFactor = clamp(vRM.x + (fbm(vOP.xy * 11.) - .5) * .16, .05, 1.);' }, MET = 'metalnessFactor = vRM.y;', skin = { normal: 'metalnessFactor = vRM.y;', color: '{ float s = fbm(vec2(vOP.z * 1.2, atan(vOP.y, vOP.x) * 4.)); diffuseColor.rgb *= mix(.80, 1.06, s); }', rough: 'roughnessFactor = clamp(vRM.x + (fbm(vec2(vOP.z * 40., atan(vOP.y, vOP.x) * 3.)) - .5) * .22, .05, 1.);' };
    for (const q of J.wheel || []) { const g = (geo[q[4]] ||= wheel(q[4])), a = (q[3] * Math.PI) / 180, p = V(q[0] + Math.sin(a) * 1.3, q[1] + 0.7, q[2] + Math.cos(a) * 1.3); put(g, M('wheel', amb(p), { ...dirt, normal: MET }, 1.7), [q[0], q[1], q[2], q[3] + 0]); } for (const q of J.coil || []) put((geo.coil ||= coil()), M('coil', amb(V(q[0], q[1] + 0.8, q[2])), skin), q);
    if (J.ring) this.rings(J.ring, M);
    if (J.win) this.wins(J.win, M);
  }
  // 담 밖 집들의 창: 인방, 창틀, 문턱, 반쯤 열린 덧창
  wins(L, M) {
    const A = [], hs = i => { const v = Math.sin(i * 91.7 + 3.1) * 43758.5; return v - Math.floor(v); }, wood = ['#4b3828', '#54402d', '#3f3024'], pnt = ['#1f5a5c', '#2c6a4a', '#5b4630', '#23606b']; const box = (w, h, d, x, y, z, c, T1, tilt = 0) => { const g = new T.BoxGeometry(w, h, d); if (tilt) g.rotateZ(tilt); g.translate(x, y, z).applyMatrix4(T1); A.push([g, c, 0.9, 0]); };
    L.forEach(([x, y, z, w, h, nx, nz], i) => { const k = hs(i), T1 = new T.Matrix4().makeRotationY(Math.atan2(nx, nz)).setPosition(x, y, z), wd = wood[i % 3]; box(w + 0.42, 0.15, 0.16, (k - 0.5) * 0.08, h / 2 + 0.07, 0.03, wd, T1, (hs(i + 9) - 0.5) * 0.03); box(w + 0.14, 0.07, 0.20, 0, -h / 2 - 0.03, 0.05, '#8d7550', T1); for (const e of [-1, 1]) box(0.07, h, 0.09, e * (w / 2 - 0.035), 0, 0.01, wd, T1); box(w, 0.05, 0.05, 0, 0, 0.0, wd, T1);
      if (k < 0.62) { const c = pnt[(hs(i + 5) * 4) | 0]; for (const e of [-1, 1]) { if (hs(i * 2 + e) < 0.18) continue; const a = 0.15 + hs(i * 3 + e) * 1.3, g = new T.BoxGeometry(w / 2, h - 0.04, 0.035).translate(-e * w / 4, 0, 0).rotateY(e * (Math.PI - a)).translate(e * w / 2, 0, 0.07).applyMatrix4(T1); A.push([g, c, 0.85, 0]); } } else if (k > 0.86) for (let u = -2; u <= 2; u++) box(0.022, h, 0.022, (u * w) / 6, 0, 0.03, '#2a2623', T1); });
    const uAC = { value: Array.from({ length: 6 }, () => new T.Color()) }; this.world.ambient(V(0, 6, -40), uAC.value); const o = new T.Mesh(join(A), M('win', uAC, { color: '{ float d = fbm(vWP.xz * 3. + vWP.y * 4.); diffuseColor.rgb *= mix(.62, 1.15, d); }', normal: 'metalnessFactor = 0.;' }, 1.0)); o.castShadow = o.receiveShadow = true; o.frustumCulled = false; this.add(o);
  }
  // 전동차 손잡이 고리: 가까운 것은 촘촘하게, 먼 것은 성기게
  rings(L, M) {
    const W = this.world, lv = L.map(r => W.level(V(r[0], r[1] - 0.1, r[2]))), mid = [...lv].sort((a, b) => a - b)[lv.length >> 1] || 1, k0 = lv.findIndex(v => v === mid), uAC = { value: Array.from({ length: 6 }, () => new T.Color()) }; W.ambient(V(L[k0][0], L[k0][1] - 0.1, L[k0][2]), uAC.value);
    const m = M('ring', uAC, { normal: 'metalnessFactor = 0.;', rough: 'roughnessFactor = .34;' }, 1.25); m.vertexColors = false; m.color.setRGB(0.60, 0.575, 0.51); const Q = new T.Quaternion(), ax = V(0, 0, 1), mx = new T.Matrix4(), one = V(1, 1, 1); this.rm = L.map(r => new T.Matrix4().compose(V(r[0], r[1], r[2]), Q.setFromUnitVectors(ax, V(r[3], r[4], r[5]).normalize()).clone(), one)); this.rl = lv.map(v => Math.min(2.2, v / mid));
    this.R = [[30, 12], [16, 6]].map(([a, b]) => { const g = new T.TorusGeometry(L[0][6], L[0][7] * 0.92, b, a); g.setAttribute('rm', new T.BufferAttribute(new Float32Array(g.attributes.position.count * 2), 2)); const o = new T.InstancedMesh(g, m, L.length); o.frustumCulled = false; o.receiveShadow = true; o.instanceColor = new T.InstancedBufferAttribute(new Float32Array(L.length * 3), 3); this.add(o); return o; }); this.rt = 0; const at = V(1e9); this.R[0].onBeforeRender = (r, s, cam) => { if (cam.isPerspectiveCamera && at.distanceToSquared(cam.position) > 1) this.sift(at.copy(cam.position)); }; this.sift(V());
  }
  sift(p) { const n = [0, 0], c = new T.Color(); this.rm.forEach((m, i) => { const e = m.elements, d = (e[12] - p.x) ** 2 + (e[13] - p.y) ** 2 + (e[14] - p.z) ** 2, k = d < 49 ? 0 : 1; this.R[k].setColorAt(n[k], c.setScalar(this.rl[i])); this.R[k].setMatrixAt(n[k]++, m); }); this.R.forEach((o, k) => { o.count = Math.max(1, n[k]); o.instanceMatrix.needsUpdate = o.instanceColor.needsUpdate = true; }); }
  // 전깃줄: 늘 화면 한 픽셀 폭 넘게 그리고, 실제로 더 가늘면 그만큼 옅게 한다
  wires(L) {
    const n = L.length, P = new Float32Array(n * 12), D = new Float32Array(n * 12), S = new Float32Array(n * 8), I = new Uint32Array(n * 6); L.forEach(([a, b, c, d, e, f, r], i) => { for (let k = 0; k < 4; k++) { const o = i * 4 + k, q = k > 1; P.set(q ? [d, e, f] : [a, b, c], o * 3); D.set([d - a, e - b, f - c], o * 3); S.set([k & 1 ? 1 : -1, r], o * 2); } I.set([0, 1, 2, 2, 1, 3].map(v => v + i * 4), i * 6); });
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('dir', new T.BufferAttribute(D, 3)); g.setAttribute('sd', new T.BufferAttribute(S, 2)); g.setIndex(new T.BufferAttribute(I, 1)); const N = this.world.night, m = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, fog: true, uniforms: { ...T.UniformsUtils.clone(T.UniformsLib.fog), uH: { value: 1080 }, uC: { value: new T.Color(N ? 0x030303 : 0x17171a) } },
      vertexShader: 'attribute vec3 dir; attribute vec2 sd; uniform float uH; varying float vA, vS;\n#include <fog_pars_vertex>\nvoid main() { vec4 mvPosition = viewMatrix * vec4(position, 1.); vec3 d = mat3(viewMatrix) * dir, s = normalize(cross(d, mvPosition.xyz)); float px = -mvPosition.z * 2. / (projectionMatrix[1][1] * uH), r = max(sd.y, px * .62); mvPosition.xyz += s * sd.x * (r + px * .5); vS = sd.x * (r + px * .5) / max(px, 1e-5); vA = r / max(px, 1e-5); gl_Position = projectionMatrix * mvPosition;\n#include <fog_vertex>\n}',
      fragmentShader: 'uniform vec3 uC; varying float vA, vS;\n#include <common>\n#include <fog_pars_fragment>\nvoid main() { gl_FragColor = vec4(uC, clamp(vA + .5 - abs(vS), 0., 1.));\n#include <fog_fragment>\n}' });
    const o = new T.Mesh(g, m), u = m.uniforms, v2 = new T.Vector2(); o.frustumCulled = false; o.renderOrder = 1; o.onBeforeRender = r => { const t = r.getRenderTarget(); u.uH.value = t ? t.height : r.getDrawingBufferSize(v2).y; }; this.add(o);
  }
}
