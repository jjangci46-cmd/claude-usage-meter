// 이야기 모드의 탈것과 장비. 모형은 art/craft/*.py 가 짓고 data/craft/ 에 있다. 실제 상표나 부대 표식은 없고, 무기는 겉모습만 있다
// 쓰는 법: const h = await heli(G.world); G.scene.add(h); h.position.set(x, y, z); 매 장면 h.update(dt, { rpm: 1 }); 다 쓰면 h.dispose()
//   모두 T.Group 이고 앞이 +z, 왼쪽이 +x, 위가 +y, 단위는 미터. 이름 있는 마디는 h.muzzle 처럼 바로 꺼낸다(getWorldPosition 으로 읽는다)
//   ray(점, 방향, 최대) 총알 판정 → { d, n, name } 이나 null.  solids() 는 멈춘 것을 G.world.solids 에 넣을 때.  미리 받아 두기: await preload('heli', 'truck', 'small')
//   update 가 둘레 빛을 가끔 다시 재므로 서 있어도 불러 준다. 자리를 옮겨 놓았으면 h.settle() 을 한 번 부른다(빛과 바퀴를 그 자리에 맞춘다)
// heli(world, { gun: 'R' | 'L' | 'both' | null })  수송 헬기. 원점은 바퀴 밑 땅
//   update(dt, { rpm: 0~1, lift: 0~1, gun: { fire }, eye: 카메라 자리 })  .gun = 문 옆 회전 기관총  .cabinLight(k, 색) 객실 등
//   마디: rotor tail doorR doorL gunR gunL seatGunner(사수의 눈) seatDriver seatPilot seat0~5(앉는 자리) cam(객실 안 카메라 자리)
// minigun(world)  여섯 총열 회전 기관총(기둥과 탄통 포함). 원점은 기둥 꼭대기, 바닥은 그 아래 0.483
//   aim(좌우, 위아래) update(dt, { fire }) shot(자리, 방향) .spin 0~1   마디: yaw pitch barrels muzzle eject grip sight
// gunTruck(world, { dust })  기관총 단 픽업. aim(좌우, 위아래) aimAt(세상의 점) → [좌우, 위아래] shot(자리, 방향) kick() wreck(1)
//   update(dt, { steer, speed }) speed 를 빼면 움직인 거리로 바퀴를 굴린다   마디: wheel0~3(앞왼, 앞오, 뒤왼, 뒤오) yaw pitch muzzle seatDriver seatPassenger seatGunner(총을 따라 돈다) smoke lampL lampR
// apc(world)  장갑 수송차. 픽업과 같고 update 에 { ramp: 0~1 } 이 더 있다   마디: wheel0~7 yaw pitch muzzle ramp exit(내리는 곳) smoke
// mortar(world)  박격포. aim(좌우, 올림각) feed(0~1 | null) 포탄 넣기 kick() shot(자리, 방향)   마디: tube head legs muzzle shell eye(포수의 눈)
// drone(world)  정찰 드론. update(dt, { rpm, look })   마디: cam rotor0~3      dronePad(world, { hand })  조종기. show(그림, 밝기) fit(카메라, 채우는 만큼)
// wrist(world?, { strap })  손목 되감기 장치. world 없이 부르면 손과 총을 그리는 장면(view.gun)용. update(dt, { speed, charge, left, flash, glow })
// rocket(world, { hand })  어깨에 메는 발사기. .loaded = false 면 빈 관. shot() 은 날아갈 로켓탄 하나   마디: muzzle back grip grip2 sight shoulder
// heliWreck(world)  추락 잔해(움직이지 않는다)   마디: fire0~2 smoke
// heartMachine(world)  되감기 심장(빛나는 고리 넷이 든 실험 장비). 원점은 바닥 가운데, 앞(조작대)이 +z, .rad = 0.82
//   glow(색, 세기, 무엇) 무엇을 빼면 모두, 'ring0'~'ring3' 'rings' 'screen' 'lamp'. 고리의 빛은 제 몸과 바닥을 스스로 물들인다(조명을 달지 않는다)
//   update(dt, { v: 꺼진 만큼 0~1 })   마디: ring0~3 screen lamp beacon(경광등 자리) grip gripL gripR(두 손이 잡는 자리)
// transitCase(world)  나무 궤짝 위의 군용 운반 상자. open() close() 또는 open(1) 로 바로. .top 스펀지 윗면, .rad = 0.78   마디: lid seat(시계를 놓을 자리와 방향)
// doorCharge(world)  문에 붙이는 틀(겉모양뿐). 원점은 틀 가운데, 문 쪽이 -z. light(세기, 색) 작은 등   마디: led
import * as T from 'three'; import { patch, BOX } from './world.js'; import { LIT, lit, plain } from './lit.js'; import { Tris } from './solid.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), clamp = (v, a, b) => Math.max(a, Math.min(b, v)), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), TAU = Math.PI * 2;
const inflate = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
const FILES = new Map(), SMALL = 'wrist pad drone rocket mortar'.split(' '); let small = null; // 작은 것들은 small.json 하나에 묶여 있다
// 자료는 한 번만 받는다. 모양은 여럿이 함께 쓰고, 버릴 때도 자료는 남긴다
function load(name) {
  let p = FILES.get(name); if (p) return p;
  p = (async () => {
    const get = async n => (await fetch(`data/craft/${n}.json`)).json(), j = SMALL.includes(name) ? (await (small ||= get('small').catch(e => { small = null; throw e; })))[name] : await get(name), B = await inflate(j.gz), geo = {}, at = (C, [o, n]) => new C(B, o, n);
    for (const k in j.mesh) {
      const m = j.mesh[k], g = new T.BufferGeometry(), q = at(Uint16Array, m.p), P = new Float32Array(q.length); for (let i = 0; i < P.length; i++) P[i] = (q[i] / 65535) * m.k + m.lo[i % 3];
      g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(at(Int8Array, m.nn), 4, true)); g.setAttribute('ck', new T.BufferAttribute(at(Uint8Array, m.c), 4)); g.setAttribute('ta', new T.BufferAttribute(at(Uint8Array, m.a), 4, true)); g.setAttribute('tb', new T.BufferAttribute(at(Uint8Array, m.b), 4, true));
      if (m.g) g.setAttribute('gw', new T.BufferAttribute(at(Uint8Array, m.g), 4, true)); if (m.uv) g.setAttribute('uv', new T.BufferAttribute(at(Uint16Array, m.uv), 2, true)); g.setIndex(new T.BufferAttribute(at(m.w === 2 ? Uint16Array : Uint32Array, m.ix), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); geo[k] = g;
    } return { geo, node: j.node, j };
  })(); FILES.set(name, p); p.catch(() => FILES.delete(name)); return p;
}

export const preload = (...names) => Promise.all(names.map(n => load(n === 'small' ? 'wrist' : n)));

// 재질. 꼭짓점에 구워 둔 여섯 방향의 트임(ta, tb)에 그 자리의 둘레 빛을 곱한다. 둘레 빛은 물체의 방향으로 돌려서 넘기므로 기울거나 돌아도 맞다
const VARY = 'varying vec3 vOP, vN3; varying vec4 vC4, vA4, vB4; flat varying vec3 vNx, vNy;'; // 넘기는 값은 묶어서 적게 쓴다(그래픽카드마다 넘길 수 있는 개수가 다르다)
// 가장자리를 다듬을 때 가는 삼각형 밖까지 늘려 읽은 값이 튀어 밝은 점이 되지 않게 묶어 둔다
const DEF = `#define vCl clamp(vC4.rgb, 0., 1.)
#define vKd vC4.a
#define vTa clamp(vA4.xyz, 0., 1.)
#define vTb clamp(vB4.xyz, 0., 1.)
#define vRM clamp(vec2(vA4.w, vB4.w), 0., 1.)
#define vON clamp(vN3, -1., 1.)
#define vNz cross(vNx, vNy)
`, SET = '\nvC4 = vec4(ck.rgb / 255., ck.a); vOP = position; vN3 = normal.xyz; vA4 = ta; vB4 = tb; vNx = normalize(normalMatrix[0]); vNy = normalize(normalMatrix[1]);';
const PARS = `
${DEF}uniform vec3 uAC[6]; uniform vec4 uCab, uCabC, uBnc, uBncC; uniform float uRef, uK, uBurn, uGlow, uWear, uFine; ${VARY} vec3 gG = vec3(0.); float gCav = 0.;
float hs3(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); } float ns3(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hs3(i), hs3(i + vec3(1,0,0)), f.x), mix(hs3(i + vec3(0,1,0)), hs3(i + vec3(1,1,0)), f.x), f.y), mix(mix(hs3(i + vec3(0,0,1)), hs3(i + vec3(1,0,1)), f.x), mix(hs3(i + vec3(0,1,1)), hs3(i + 1.), f.x), f.y), f.z); } float fb3(vec3 p){ return ns3(p) * .55 + ns3(p * 2.13 + 7.) * .29 + ns3(p * 4.4 + 3.) * .16; }
bool kd(float k){ return abs(vKd - k) < .5; }
float hgt(vec2 p){ p *= uFine; if (vKd < 2.5) return vno(p * 900.) * .5 + vno(p * 260.) * .5;
  if (vKd < 3.5) { vec2 q = p * 620.; float a = sin(q.x * 3.1416) * .5 + .5, b = sin(q.y * 3.1416) * .5 + .5; return mix(a, b, step(.5, fract((floor(q.x) + floor(q.y)) * .5))); }
  if (vKd < 4.5) return pow(vno(p * 420.), 2.) + vno(p * 170.) * .5;
  if (vKd < 5.5) { vec2 q = vec2(p.x + p.y, p.x - p.y) * 7.6, f = abs(fract(q) - .5); float d = .5 - max(f.x, f.y); return 1. - exp(-d * 11.); }
  if (vKd < 9.5) return vno(p * 2600.) * .7 + vno(p * 700.) * .3;
  return vno(p * 700.) * .6 + vno(p * 190.) * .4; }
`;
const BUMP = `metalnessFactor = mix(vRM.y, .25, uBurn);
{ vec3 aN = abs(vON); bool X = aN.x > aN.y && aN.x > aN.z, Y = !X && aN.y > aN.z; vec2 p = X ? vOP.zy : Y ? vOP.xz : vOP.xy; vec3 e1 = X ? vec3(0., 0., 1.) : vec3(1., 0., 0.), e2 = Y ? vec3(0., 0., 1.) : vec3(0., 1., 0.);
  float px = length(fwidth(p)), k = vKd < .5 ? .10 : vKd < 1.5 ? .12 : vKd < 2.5 ? .16 : vKd < 3.5 ? .42 : vKd < 4.5 ? .95 : vKd < 5.5 ? .030 : vKd < 6.5 ? .10 : vKd < 7.5 ? 0. : vKd < 8.5 ? 0. : .12, fq = vKd < 2.5 ? 900. : vKd < 3.5 ? 1240. : vKd < 4.5 ? 420. : vKd < 5.5 ? 12. : vKd < 9.5 ? 2600. : 700., fd = 1. - smoothstep(.35, 1.1, px * fq * uFine);
  if (k * fd > .001) { fq *= uFine; float e = .22 / fq, h = hgt(p); vec2 g = (vec2(hgt(p + vec2(e, 0.)), hgt(p + vec2(0., e))) - h) / (e * fq); if (kd(5.)) g *= fq; gG = -(e1 * g.x + e2 * g.y) * k * fd * (kd(5.) ? 1. : 3.); }
  if (kd(3.) || kd(10.)) { float e = .004; vec3 q = vOP * 9.; float h = fb3(q); gG -= vec3(fb3(q + vec3(e * 9., 0., 0.)) - h, fb3(q + vec3(0., e * 9., 0.)) - h, fb3(q + vec3(0., 0., e * 9.)) - h) / e * .045; }
  gG -= vON * dot(gG, vON); normal = normalize(normal + (vNx * gG.x + vNy * gG.y + vNz * gG.z) * faceDirection); }`;
const COLOR = `{ vec3 oP = vOP * uFine, c = pow(vCl, vec3(2.2)); float d = fb3(oP * 2.3 + 3.), s = fb3(oP * vec3(17., 5., 17.)), g = fb3(oP * 60.), up = max(vON.y, 0.);
  if (vKd < 1.5 || kd(8.)) { c *= mix(1., mix(.80, 1.12, d) * mix(.93, 1.05, g), uWear); }
  if (kd(3.)) c *= mix(.72, 1.10, fb3(vOP * 7.)) * (1. - .30 * (1. - hgt(abs(vON.x) > .6 ? vOP.zy : abs(vON.y) > .6 ? vOP.xz : vOP.xy)) * (1. - smoothstep(.0003, .0011, length(fwidth(vOP)))));
  if (kd(4.)) { float w = smoothstep(.45, .72, fb3(vOP * vec3(3.1, 1., 2.3) + 9.)); c = mix(c * mix(.72, 1.05, g), c * 1.5 + .03, w * .45); c = mix(c, vec3(.16, .125, .085), smoothstep(.52, .80, fb3(vOP * 5. + 20.)) * .5); }
  if (kd(5.)) c *= mix(.62, 1.05, hgt(abs(vON.x) > .6 ? vOP.zy : abs(vON.y) > .6 ? vOP.xz : vOP.xy)) * mix(.8, 1.1, d);
  if (kd(9.)) { float r = fb3(vOP * vec3(60., 12., 60.)); c *= mix(.55, 1.25, r); }
  float cv = length(fwidth(vON)) / max(length(fwidth(oP)), 1e-6), ed = smoothstep(kd(6.) ? 45. : 90., kd(6.) ? 190. : 420., cv * (kd(6.) ? uFine : 1.)) * smoothstep(.46, .60, fb3(oP * 70. + 11.)) * uWear; if (kd(0.) || kd(8.)) c = mix(c, vec3(.33, .325, .31), ed * .55); if (kd(6.) || kd(1.)) c = mix(c, vec3(.36, .355, .34), ed * .5); gCav = ed;
  c = mix(c, c * vec3(.62, .56, .48) + vec3(.012, .010, .007), smoothstep(.50, .78, s * .5 + d * .5) * .55 * uWear * float(vKd < 2.5 || kd(8.)));
  if (uBurn > 0.) { float r = fb3(vOP * 3.1 + 2.), q = fb3(vOP * 19. + 5.), t = fb3(vOP * 74.); vec3 b = mix(vec3(.0085, .008, .0075), vec3(.026, .025, .0235), smoothstep(.30, .75, q * .6 + t * .4)); float ru = smoothstep(.50, .74, r * .72 + q * .28); b = mix(b, vec3(.060, .028, .014) * mix(.55, 1.35, t), ru * .85); b = mix(b, vec3(.115, .110, .100), smoothstep(.55, .80, q * .5 + r * .3 + t * .2) * smoothstep(.2, .9, vON.y) * .6); b = mix(b, vec3(.09, .042, .020), ed * .5); c = mix(c, b, uBurn * smoothstep(-.1, .25, r - (1. - uBurn) * 1.4 + uBurn * .4)); }
  diffuseColor.rgb = c; }`;
const ROUGH = 'roughnessFactor = clamp(mix(vRM.x + (fb3(vOP * 9.) - .5) * .20 * step(.12, vRM.x) - gCav * .18, .96, uBurn), .04, 1.);';
const BAKED = `{ vec3 a = vTa * vTa, b = vTb * vTb; bakedIrr = (uAC[0] * a.x + uAC[1] * a.y + uAC[2] * a.z + uAC[3] * b.x + uAC[4] * b.y + uAC[5] * b.z) * uK; bakedIrr += uRef * .012; if (uCab.w > 0.) { vec3 L = uCab.xyz - vOP; float d2 = dot(L, L); bakedIrr += uCabC.rgb * uCab.w * (max(dot(vON, L) / sqrt(d2), 0.) * .8 + .2) / (d2 + .25) * smoothstep(3.4, 2.6, abs(vOP.z - uCab.z)); } if (uBnc.w > 0.) { vec3 L = uBnc.xyz - vOP; float d2 = dot(L, L); bakedIrr += uBncC.rgb * uBnc.w * (max(dot(vON, L) / sqrt(d2), 0.) * .75 + .25) / (d2 + .9) * smoothstep(3.6, 1.2, abs(vOP.z - uBnc.z)) * (.35 + .65 * dot(a + b, vec3(1.))); } bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .01, 1.8); if (kd(7.)) { totalEmissiveRadiance += pow(vCl, vec3(2.2)) * vRM.x * 8. * uGlow * (1. - uBurn); } }`;
// 객실 안의 햇빛: 그림자 그림이 닿지 않는 하늘에서도 맞게, 문과 창으로 들어오는 만큼만 받는다. uSl: 해가 있는 쪽(물체 기준)
const SUNIN = n => `uniform vec3 uSl; uniform vec4 uHo[${n}]; uniform vec2 uWx; uniform mat4 uHM; float sunIn(vec3 p){ if (abs(uSl.x) < .02) return 0.; float w = uWx.x * sign(uSl.x), t = (w - p.x) / uSl.x; if (t < 0.) return 1.; vec2 q = (p + uSl * t).zy; float a = 0.; for (int i = 0; i < ${n}; i++) { vec2 d = abs(q - uHo[i].xy) - uHo[i].zw + .10; float s = length(max(d, 0.)) - .10; a = max(a, 1. - smoothstep(-.012, .012, s)); } return a; }\n`;
// 헬기 겉판 그림: r 색의 밝기(128 이 그대로), g 거칠기, b 높이(판 이음, 못). 좌우가 같은 그림을 쓴다
// 비에 젖으면 반들거리고 어두워진다(객실 안은 빼고)
const WET = '\nif (uRain > 0. && !kd(3.) && !kd(7.)) { float wt = uRain * (.40 + .60 * smoothstep(-.2, .6, vON.y)) * mix(.6, 1., fb3(vOP * 5.)); roughnessFactor = mix(roughnessFactor, .20, wt * .70); diffuseColor.rgb *= 1. - .40 * wt; }';
const SKINP = 'uniform sampler2D uSkin; varying vec2 vSk; vec3 gSk = vec3(.5);', SKINC = '\nif (kd(8.)) { gSk = texture2D(uSkin, vSk).rgb; float k = gSk.r * 2.; diffuseColor.rgb *= mix(k, 1., uBurn * .7); }', SKINR = '\nif (kd(8.)) roughnessFactor = clamp(roughnessFactor + (gSk.g - .5) * .8, .2, 1.);',
  SKINN = '\nif (kd(8.)) { vec2 t = vec2(textureSize(uSkin, 0)), dx = dFdx(vSk), dy = dFdy(vSk); vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition); float hx = texture2D(uSkin, vSk + dx * .5).b - texture2D(uSkin, vSk - dx * .5).b, hy = texture2D(uSkin, vSk + dy * .5).b - texture2D(uSkin, vSk - dy * .5).b; vec3 r1 = cross(py, normal), r2 = cross(normal, px); float d = dot(px, r1) * faceDirection; vec3 g = sign(d) * (hx * r1 + hy * r2) * .010; normal = normalize(max(abs(d), 1e-9) * normal - g * smoothstep(.02, .004, length(px))); }';
// 긁힌 자국. n: 1m 에 몇 칸(칸마다 한 줄쯤), k: 짙기
const SCR = (n, k, few = 0.72, w = 0.10, mask = 0) => ({ pars: 'float scr(vec2 p, float a, float n){ vec2 q = mat2(cos(a), -sin(a), sin(a), cos(a)) * p * n; vec2 i = floor(q * vec2(1., 9.)), f = fract(q * vec2(1., 9.)); float h = h21(i + a * 17.); float y = .5 + (h - .5) * .7 + (f.x - .5) * (h21(i + 3.1) - .5) * .8; return step(FEW, h) * smoothstep(WID, .0, abs(f.y - y)) * smoothstep(0., .25, f.x) * smoothstep(1., .6, f.x); }\n'.replace('FEW', few.toFixed(2)).replace('WID', w.toFixed(3)), color: `\nif (vKd < 1.5 || kd(6.)) { vec2 p = abs(vON.y) > .6 ? vOP.xz : abs(vON.x) > .6 ? vOP.zy : vOP.xy; float s = max(scr(p, .5, ${n.toFixed(1)}), max(scr(p, 1.9, ${(n * 1.47).toFixed(1)}), scr(p, 2.7, ${(n * 0.74).toFixed(1)})))${mask ? ` * smoothstep(.47, .66, fb3(vOP * ${mask.toFixed(1)}))` : ''}; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.42, .42, .41), s * ${k.toFixed(2)}); gCav = max(gCav, s * ${(k / 0.75).toFixed(2)}); float sm = fb3(vOP * ${(n * 2.7).toFixed(1)}), du = fb3(vOP * ${(n * 1.3).toFixed(1)} + 9.); diffuseColor.rgb *= mix(.72, 1.06, sm); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.10, .085, .065), smoothstep(.45, .8, du) * (.10 + .22 * max(vON.y, 0.)) * ${n < 40 ? '1.' : '.3'}); }`, rough: `\nif (kd(6.)) roughnessFactor = clamp(roughnessFactor + (fb3(vOP * ${(n * 2.7).toFixed(1)}) - .5) * .42, .16, 1.);` });
function skin(u, o = {}) {
  const U = { uK: { value: 1 }, uBurn: { value: 0 }, uGlow: { value: 1 }, uWear: { value: 1 }, uFine: { value: o.fine || 1 }, uCab: { value: new T.Vector4() }, uCabC: { value: new T.Vector4() }, uBnc: { value: new T.Vector4() }, uBncC: { value: new T.Vector4() }, ...u }, m = new T.MeshStandardMaterial({ roughness: 1, metalness: 1, side: o.side ?? T.FrontSide }); if (o.map) { m.userData.maps = 1; }
  patch(m, { key: 'craft' + (o.holes || '') + (o.map ? 'm' : '') + (o.key || ''), uniforms: U, vPars: 'attribute vec4 ck, ta, tb; ' + VARY + (o.map ? 'varying vec2 vSk;' : '') + (o.glow ? 'attribute vec4 gw; varying vec4 vGw;' : ''), vMain: SET + (o.glow ? ' vGw = gw;' : '') + '\n#ifdef USE_INSTANCING\n{ vec3 nn = normalize(mat3(instanceMatrix) * normal), s = nn * nn * .8; vN3 = nn; vA4.xyz = sqrt(vec3(max(nn.x, 0.) > 0. ? s.x : 0., nn.x < 0. ? s.x : 0., nn.y > 0. ? s.y : 0.)); vB4.xyz = sqrt(vec3(nn.y < 0. ? s.y : 0., nn.z > 0. ? s.z : 0., nn.z < 0. ? s.z : 0.)); }\n#endif\n' + (o.map ? ' vSk = uv;' : ''),
    pars: PARS + (o.glow ? GLOWP : '') + (o.map ? SKINP : '') + (o.holes ? SUNIN(o.holes) : '') + (o.pars || ''), color: COLOR + (o.map ? SKINC : '') + (o.color || ''), rough: ROUGH + (o.map ? SKINR : '') + (o.rough || '') + (o.holes ? '' : WET), normal: BUMP + (o.map ? SKINN : '') + (o.normal || ''), baked: BAKED + (o.glow ? GLOWB : ''), heat: o.heat,
    more: o.holes ? s => { const k = '#if UNROLLED_LOOP_INDEX == 0 && NUM_DIR_LIGHT_SHADOWS > 1'; if (!s.fragmentShader.includes(k)) throw Error('셰이더에서 못 찾음: 해'); s.fragmentShader = s.fragmentShader.replace(k, 'directLight.color *= sunIn((uHM * vec4(vOP, 1.)).xyz);\n\t\t' + k); } : null }); m.userData.u = U; return m;
}
// 유리: 비치는 것은 하늘, 뒤는 조금 어둡게
function glass(col = '#0a0f0e', op = 0.34, rough = 0.05, dirt = 1) { return patch(new T.MeshStandardMaterial({ color: col, roughness: rough, metalness: 0, transparent: true, opacity: op, side: T.DoubleSide, depthWrite: false }), { key: 'craftglass' + dirt, pars: 'uniform float uRef;', color: '{ float d = fbm(vWP.zy * 3. + vWP.x) * .6 + fbm(vWP.zy * 11.) * .4; diffuseColor.a *= mix(' + (dirt ? '.8' : '1.') + ', 1.35, smoothstep(.4, .75, d) * ' + dirt.toFixed(2) + '); }', baked: 'bakedIrr = vec3(uRef) * .5; bakedSpec = 1.;' }); }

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
const M6 = new T.Matrix4(), v2 = V(), tris = g => (g.userData.tris ||= new Tris(g.attributes.position.array, g.index.array));
class Craft extends T.Group {
  constructor(world, D) { super(); this.world = world; this.D = D; this.amb = new Amb(world); this.mats = []; this.seen = 0; }
  // 이름 있는 마디를 만든다. 부모가 적혀 있으면 그 밑에 단다
  nodes() { const N = this.D.node; for (const k in N) { const o = new T.Group(); o.name = k; o.position.set(N[k][0], N[k][1], N[k][2]); this[k] = o; } for (const k in N) (this[N[k][3]] || this).add(this[k]); }
  mesh(key, mat, parent = this, cast = true) { const o = new T.Mesh(this.D.geo[key], mat); o.name = 'g_' + key; o.castShadow = cast; o.receiveShadow = true; parent.add(o); if (!this.mats.includes(mat)) this.mats.push(mat); if (this.D.geo[key + '_lo']) (this.lo_ ||= []).push([o, this.D.geo[key], this.D.geo[key + '_lo']]); return o; }
  // 멀면 성긴 모양으로 바꾼다. far: 바꾸는 거리
  coarse(dt, far) { if (!this.lo_ || (this.ct = (this.ct || 0) - dt) > 0) return; this.ct = 0.2; const c = this.world?.view?.cam; if (!c) return; const d = this.getWorldPosition(v1).distanceTo(c.position) * Math.min(1, c.fov / 60), k = this.isLo ? d > far * 0.9 : d > far; if (k === !!this.isLo) return; this.isLo = k; for (const [o, a, b] of this.lo_) o.geometry = k ? b : a; }
  // 땅에 닿는 둘레의 그늘(맵의 소품과 같은 방식). L: [가운데 x, z, 반폭, 반길이, 번지는 너비, 짙기]. 땅에서 떨어지면 옅어진다
  ground(L) {
    const n = L.length, g = new T.InstancedBufferGeometry(), p = new T.PlaneGeometry(2, 2).rotateX(-Math.PI / 2); g.index = p.index; g.attributes.position = p.attributes.position; g.instanceCount = n; const a = new Float32Array(n * 4), b = new Float32Array(n * 2); L.forEach((q, i) => { a.set([q[2], q[3], q[4], q[5]], i * 4); b.set([q[0], q[1]], i * 2); }); g.setAttribute('aH', new T.InstancedBufferAttribute(a, 4)); g.setAttribute('aO', new T.InstancedBufferAttribute(b, 2)); this.uG = { value: 1 };
    const m = new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { uK: this.uG }, vertexShader: 'attribute vec4 aH; attribute vec2 aO; varying vec2 p; varying vec4 h; void main(){ p = position.xz * (aH.xy + aH.z); h = aH; gl_Position = projectionMatrix * modelViewMatrix * vec4(p.x + aO.x, 0.014, p.y + aO.y, 1.); }', fragmentShader: 'uniform float uK; varying vec2 p; varying vec4 h; void main(){ float d = length(max(abs(p) - h.xy, 0.)) / h.z; gl_FragColor = vec4(0., 0., 0., uK * h.w * pow(max(0., 1. - d), 1.7)); }' });
    const o = (this.shadow = new T.Mesh(g, m)); o.frustumCulled = false; o.renderOrder = 0.4; o.name = 'shade'; this.add(o); this.mats.push(m); (this.own ||= []).push(g);
  }
  // 땅에서 떨어진 높이에 맞춰 그늘을 옅게 한다
  near(dt) { if (!this.shadow || (this.nt = (this.nt || 0) - dt) > 0) return; this.nt = 0.1; const p = this.getWorldPosition(v1), N = this.world?.nav, y = N?.ground ? N.ground(p.x, p.z) : 0, h = isFinite(y) ? Math.abs(p.y - y) : 0; this.uG.value = clamp(1 - h / 1.2, 0, 1); this.shadow.visible = this.uG.value > 0.01; }
  // 새 자리에 놓은 뒤 부른다: 그 자리의 빛으로 바로 바꾸고, 옮긴 거리를 달린 것으로 세지 않는다
  settle() { this.amb.first = true; this.amb.t = 0; this.lastP?.set(NaN, NaN, NaN); this.updateMatrixWorld(true); this.update?.(0.001); this.updateMatrixWorld(true); }
  // 총알 판정: 세상의 한 점에서 쏜 선이 이 모형에 맞는가. { d 거리, n 법선, name 덩어리 이름 } 이나 null. 움직이고 있어도 맞다(모양은 처음 한 번만 정리한다)
  ray(o, d, max = 200, r = {}) {
    r.d = max; r.name = ''; for (const m of this.hitList()) { M6.copy(m.matrixWorld).invert(); v0.copy(o).applyMatrix4(M6); v1.copy(d).transformDirection(M6); const b = m.geometry.boundingSphere; if (v2.copy(b.center).sub(v0).cross(v1).lengthSq() > b.radius * b.radius) continue; const t = tris(m.geometry), h = t.hit(v0.x, v0.y, v0.z, v1.x, v1.y, v1.z, r.d); if (h < r.d) { r.d = h; r.name = m.name.slice(2); (r.n ||= V()).set(t.nx, t.ny, t.nz).transformDirection(m.matrixWorld); } } return r.name ? r : null;
  }
  hitList() { if (!this.hl) { this.hl = []; this.traverse(m => { if (m.isMesh && m.castShadow && !m.isInstancedMesh && m.geometry.attributes.ck) this.hl.push(m); }); } return this.hl.filter(m => m.visible); }
  // 멈춰 있는 것(잔해, 박격포)을 맵의 물건으로: G.world.solids.push(...g.solids()) 하면 총알과 시야가 막힌다
  solids(name = 'craft') { this.updateWorldMatrix(true, true); return this.hitList().map((m, i) => { const bb = m.geometry.boundingBox.clone(); return { t: tris(m.geometry), kind: 'prop', name, bb, M: m.matrixWorld.clone(), W: m.matrixWorld.clone().invert(), s: 1, box: bb.clone().applyMatrix4(m.matrixWorld), i, craft: this }; }); }
  burn(k = 1) { this.burnt = k; for (const m of this.mats) if (m.userData.u) m.userData.u.uBurn.value = k; }
  dispose() { this.removeFromParent(); for (const m of this.mats) m.dispose(); for (const g of this.own || []) g.dispose(); }
}
// 여섯 총열 회전 기관총. yaw → pitch → barrels 로 이어진다. aim(좌우, 위아래) 은 라디안, 앞(+z)이 0
const M4 = new T.Matrix4(), M5 = new T.Matrix4();
class Minigun extends Craft {
  constructor(world, D, o = {}) {
    super(world, D); this.nodes(); const H = o.heli, A = this.amb, sk = (u, q) => skin(u, { fine: 1.8, ...SCR(24, 0.24, 0.86, 0.045, 8), key: 'g', ...q, ...(H && { holes: H.length }) }), u = n => { const h = H && { uCab: { value: new T.Vector4() }, uCabC: { value: new T.Vector4() }, uBnc: { value: new T.Vector4() }, uBncC: { value: new T.Vector4() }, uSl: (this.sl ||= { value: V() }), uHo: (this.ho ||= { value: H.map(h => new T.Vector4(...h)) }), uWx: { value: new T.Vector2(1.15, 0) }, uHM: { value: new T.Matrix4() } }; if (h) (this.hm ||= []).push([n, h.uHM.value, h]); return { ...A.add(n), uK: { value: o.k ?? 1 }, ...h }; }; this.spin = 0; this.speed = 0; this.ang = 0; this.lo = o.lo || [-1.2, -1.05]; this.hi = o.hi || [1.2, 0.55];
    this.mB = sk(u(this.barrels)); this.mesh('pitch', sk(u(this.pitch)), this.pitch); this.mesh('yaw', sk(u(this.yaw)), this.yaw); this.gB = this.mesh('barrels', this.mB, this.barrels); this.mP = sk(u(this)); this.mesh('post', this.mP, this.post); this.mesh('can', this.mP, this.can);
    // 빨리 돌 때 보이는 흐린 다발
    const blur = new T.LatheGeometry([[0.0405, 0.13], [0.0405, 0.20], [0.0395, 0.215], [0.0395, 0.345], [0.046, 0.347], [0.046, 0.363], [0.0395, 0.365], [0.0395, 0.548], [0.046, 0.55], [0.046, 0.598], [0.0405, 0.60], [0.0405, 0.675], [0.024, 0.677]].map(([r, z]) => new T.Vector2(r, z)), 40).rotateX(Math.PI / 2); this.own = [blur]; this.bm = patch(new T.MeshStandardMaterial({ color: '#2c2e31', roughness: 0.5, metalness: 0.75, transparent: true, opacity: 0, depthWrite: false }), { key: 'craftblur', uniforms: A.add(this.barrels), pars: 'uniform vec3 uAC[6]; uniform float uRef; varying vec3 vOP;', vPars: 'varying vec3 vOP;', vMain: ' vOP = position;', color: '{ float a = atan(vOP.y, vOP.x), s = vno(vec2(a * 3., vOP.z * 90.)); diffuseColor.rgb *= mix(.7, 1.25, s); diffuseColor.a *= vOP.z > .13 && vOP.z < .68 ? 1. : 0.; }', baked: 'bakedIrr = (uAC[0] + uAC[1] + uAC[2] + uAC[3] + uAC[4] + uAC[5]) / 6.; bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 1.6);' }); this.gX = new T.Mesh(blur, this.bm); this.gX.visible = false; this.barrels.add(this.gX); this.mats.push(this.bm);
    // 탄띠 관: 마디를 곡선에 늘어놓는다. 총을 돌리면 따라 휜다
    const n = (this.nL = o.links || 64), lm = sk({ ...u(this), uK: { value: 0.75 } }, { key: 'i' }); this.links = new T.InstancedMesh(D.geo.link, lm, n); this.links.castShadow = true; this.links.receiveShadow = true; this.links.frustumCulled = false; this.add(this.links); this.mats.push(lm); this.key = '';
    this.can.position.set(...(o.can || [-0.42, -0.476, -0.26])); this.can.rotation.y = o.canYaw || 0; this.aim(0, 0); this.chute();
  }
  aim(y, p) { this.yaw.rotation.y = clamp(y, this.lo[0], this.hi[0]); this.pitch.rotation.x = -clamp(p, this.lo[1], this.hi[1]); }
  // 헬기 안에 있을 때: 부품마다 헬기 좌표로 옮기는 행렬과 해의 방향
  inside(h) { M4.copy(h.matrixWorld).invert(); for (const [n, m, q] of this.hm) { m.multiplyMatrices(M4, n.matrixWorld); M5.copy(m).invert(); for (const k of ['uCab', 'uBnc']) { const a = h.cab[k].value; v0.set(a.x, a.y, a.z).applyMatrix4(M5); q[k].value.set(v0.x, v0.y, v0.z, a.w); q[k + 'C'].value.copy(h.cab[k + 'C'].value); } } this.sl.value.copy(h.sl.value); }
  // 총구의 자리와 방향(세상 좌표)
  shot(pos, dir) { this.muzzle.getWorldPosition(pos); this.muzzle.getWorldDirection(dir); return pos; }
  chute() {
    const k = `${this.yaw.rotation.y.toFixed(3)},${this.pitch.rotation.x.toFixed(3)}`; if (k === this.key) return; this.key = k; this.updateMatrixWorld(true); const inv = new T.Matrix4().copy(this.matrixWorld).invert(), a = this.worldToLocal(this.chute0.getWorldPosition(V())), b = this.worldToLocal(this.chute1.getWorldPosition(V())), da = V(-1, 0.05, -0.05).transformDirection(this.chute0.matrixWorld).transformDirection(inv), db = V(0, 1, 0).transformDirection(this.chute1.matrixWorld).transformDirection(inv), l = a.distanceTo(b), c = new T.CubicBezierCurve3(a, a.clone().addScaledVector(da, l * 0.55), b.clone().addScaledVector(db, l * 0.75), b), L = c.getLength(), M = new T.Matrix4(), z = V(), x = V(0, 0, 1).transformDirection(this.chute0.matrixWorld).transformDirection(inv), y = V(), p = V(), n = Math.min(this.nL, Math.ceil(L / 0.0135));
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n; c.getPointAt(t, p); c.getTangentAt(t, z); y.crossVectors(z, x).normalize(); x.crossVectors(y, z).normalize(); M.makeBasis(x, y, z).setPosition(p); this.links.setMatrixAt(i, M); } this.links.count = n; this.links.instanceMatrix.needsUpdate = true;
  }
  // s.fire: 방아쇠를 당기고 있는가. spin 이 1 이면 다 돈 것
  update(dt, s = {}) {
    this.spin = damp(this.spin, s.fire ? 1 : 0, s.fire ? 7 : 1.8, dt); const w = this.spin * 95; this.ang = (this.ang + Math.min(w * dt, 0.62 + 0.13 * Math.sin(this.ang * 7))) % TAU; this.barrels.rotation.z = this.ang; const b = clamp((this.spin - 0.35) / 0.4, 0, 1); this.bm.opacity = b * 0.72; this.gX.visible = b > 0.01; this.coarse(dt, 9); this.chute(); this.amb.tick(dt, this.getWorldPosition(v1)); this.amb.turn();
  }
}
export async function minigun(world, o) { const g = new Minigun(world, await load('minigun'), o); g.amb.measure(g.getWorldPosition(V())); return g; }
// 수송 헬기. 원점은 바퀴가 닿는 땅, 앞이 +z, 왼쪽이 +x
const HOLES = [[0.10, 1.7175, 1.06, 0.7525], [1.91, 2.04, 0.45, 0.38], [3.06, 2.03, 0.46, 0.38], [-1.45, 2.03, 0.29, 0.37]], pic = url => new T.TextureLoader().loadAsync(url).then(t => { t.flipY = false; t.colorSpace = T.NoColorSpace; t.anisotropy = 8; t.wrapS = T.ClampToEdgeWrapping; return t; });
const bent = (m, k) => { const f = m.onBeforeCompile, u = (m.userData.bend = { value: 0 }); m.onBeforeCompile = s => { f(s); s.uniforms.uBend = u; s.vertexShader = 'uniform float uBend;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.y += uBend * pow(max(position.x - 1., 0.) / 7.2, 2.);'); }; m.customProgramCacheKey = () => k; return m; };
// 빨리 도는 날개: 날개가 지나간 자리의 흐린 자국. uA 는 날개의 각도, uW 는 한 장면 동안 도는 각
const DISC = (R0, R1, ch, n, u) => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: u, vertexShader: 'varying vec2 p; varying float vF; uniform float uCone; void main(){ p = position.xz; vec3 q = position; float r = length(p); q.y += uCone * r; vec4 m = modelViewMatrix * vec4(q, 1.); vF = -m.z; gl_Position = projectionMatrix * m; }',
  fragmentShader: `varying vec2 p; varying float vF; uniform float uA, uW, uK; uniform vec3 uCol; void main(){ float r = length(p), s = 6.28318 / ${n.toFixed(1)}, a = mod(uA - atan(-p.y, p.x) + .5 * s, s) - .5 * s, w = .5 * ${ch.toFixed(3)} / r; // a: 날개에서 뒤로 처진 각
    float tr = smoothstep(-w - .01, w, a) * (1. - smoothstep(0., uW + w, a - w)) * min(1., 1.6 * w / uW), h = ${(ch * n).toFixed(3)} / (6.28318 * r); float al = (tr * .80 + h * .42) * smoothstep(${R0.toFixed(2)}, ${(R0 * 2.2).toFixed(2)}, r) * (1. - smoothstep(${(R1 - 0.12).toFixed(2)}, ${R1.toFixed(2)}, r)); vec3 c = uCol * (r > ${(R1 * 0.965).toFixed(2)} ? 1.7 : 1.); gl_FragColor = vec4(c, clamp(al, 0., .8) * uK); }` });
class Heli extends Craft {
  constructor(world, D, tx, guns) {
    super(world, D); this.nodes(); const A = this.amb, day = Math.min(1, (world.ref || 1.8) / 1.8), sl = (this.sl = { value: V(0, 1, 0) }), ho = { uSl: sl, uHo: { value: HOLES.map(h => new T.Vector4(...h)) }, uWx: { value: new T.Vector2(1.15, 0) }, uHM: { value: new T.Matrix4() } }; this.day = day; this.own = []; this.tx = tx; this.rpm = 1; this.ang = 0; this.ta = 0; this.lift = 1;
    this.cab = { uCab: { value: new T.Vector4(0, 2.42, 0.1, 0) }, uCabC: { value: new T.Vector4(0.44, 1.0, 0.74, 0) }, uBnc: { value: new T.Vector4(0, 1.02, 0.1, 0) }, uBncC: { value: new T.Vector4(1, 0.88, 0.72, 0) } }; this.lit = 1; const gl = { value: Math.pow(day, 0.75) };
    this.hullM = skin({ ...A.add(this), uSkin: { value: tx }, uGlow: gl }, { map: 1, heat: '.10 + .30 * clamp(dot(diffuseColor.rgb, vec3(.3, .6, .1)), 0., .5) + .55 * smoothstep(1.4, .0, length(vec3(abs(vOP.x) - .95, vOP.y - 2.98, (vOP.z + 1.2) * .8)))' }); this.gHull = this.mesh('hull', this.hullM); this.cabM = skin({ ...A.add(this), ...ho, ...this.cab, uGlow: gl }, { holes: HOLES.length }); this.gCab = this.mesh('cabin', this.cabM);
    this.glass = glass(); this.chin = glass('#0b0e0f', 0.88, 0.06, 0); for (const [k, m] of [['glass', this.glass], ['chinglass', this.chin]]) { const o = this.mesh(k, m, this, false); o.receiveShadow = false; o.renderOrder = 2; }
    const ro = skin(A.add(this.rotor)), bm = (this.bm = bent(skin(A.add(this.rotor), {}), 'craftblade')); bm.transparent = true; this.mesh('rotor', ro, this.rotor); this.blades = [0, 1, 2, 3].map(i => { const g = new T.Group(); g.rotation.order = 'YXZ'; g.rotation.y = (i * Math.PI) / 2; this.rotor.add(g); this.mesh('blade', bm, g); return g; });
    this.tail.rotation.z = -0.35; this.tr = new T.Group(); this.tail.add(this.tr); this.tm = skin(A.add(this.tr)); this.tm.transparent = true; this.mesh('tail', this.tm, this.tr);
    const ring = (a, b, s) => new T.RingGeometry(a, b, s, 6).rotateX(-Math.PI / 2), g1 = ring(0.9, 8.18, 72), g2 = ring(0.15, 1.68, 40); this.own.push(g1, g2); this.uD = { uA: { value: 0 }, uW: { value: 0.3 }, uK: { value: 0 }, uCone: { value: 0.05 }, uCol: { value: new T.Color() } }; this.uT = { uA: { value: 0 }, uW: { value: 1.5 }, uK: { value: 0 }, uCone: { value: 0 }, uCol: { value: new T.Color() } }; this.disc = new T.Mesh(g1, DISC(0.95, 8.18, 0.53, 4, this.uD)); this.rotor.parent.add(this.disc); this.disc.position.copy(this.rotor.position); this.disc.renderOrder = 3; this.tdisc = new T.Mesh(g2, DISC(0.2, 1.68, 0.245, 4, this.uT)); this.tdisc.rotation.z = -Math.PI / 2; this.tail.add(this.tdisc); this.tdisc.renderOrder = 3; this.mats.push(this.disc.material, this.tdisc.material); this.guns = guns; for (const [k, g] of Object.entries(guns)) { g.rotation.y = k === 'R' ? -Math.PI / 2 : Math.PI / 2; this['gun' + k].add(g); } this.gun = guns.R || guns.L || null; this.cabinLight(world.night ? 1 : 0); this.ground([[0, 0.3, 0.5, 2.6, 1.5, 0.62], [1.36, 1.5, 0.08, 0.07, 0.26, 0.7], [-1.36, 1.5, 0.08, 0.07, 0.26, 0.7], [0, -8.22, 0.04, 0.05, 0.18, 0.65]]); this.update(0);
  }
  // 객실 등. k 0~1, 색을 바꾸려면 둘째 값에 T.Color (기본은 초록빛)
  cabinLight(k, col) { this.cab.uCab.value.w = k * (this.world.ref || 1.8) * 0.50; if (col) this.cab.uCabC.value.set(col.r, col.g, col.b, 0); }
  // s.rpm: 날개 빠르기 0(멈춤)~1(뜰 때). s.lift: 날개가 들어 올리는 힘 0~1(생략하면 빠르기를 따른다)
  update(dt, s = {}) {
    if (s.rpm !== undefined) this.rpm = s.rpm; const r = this.rpm, w = r * 27; this.lift = damp(this.lift, s.lift ?? r * r, 1.5, dt); this.ang = (this.ang + w * dt) % TAU; this.ta = (this.ta + r * 125 * dt) % TAU; this.rotor.rotation.y = this.ang; const b = clamp((r - 0.22) / 0.35, 0, 1), L = this.lift; this.blades.forEach((g, i) => { g.rotation.z = -0.022 + 0.062 * L + 0.012 * L * Math.sin(this.ang + (i * Math.PI) / 2); }); this.bm.userData.bend.value = -0.42 + 0.62 * L; this.bm.opacity = 1 - 0.55 * b; const c = this.amb.raw, k = 0.028; this.uD.uCol.value.setRGB((c[3].r + c[2].r) * k, (c[3].g + c[2].g) * k, (c[3].b + c[2].b) * k); this.uT.uCol.value.copy(this.uD.uCol.value); this.uD.uA.value = this.ang; this.uD.uW.value = 0.10 + w * 0.018; this.uD.uK.value = b; this.uD.uCone.value = -0.02 + 0.075 * L; this.disc.visible = b > 0.01; const t = clamp((r - 0.06) / 0.2, 0, 1); this.tr.rotation.x = this.ta; this.tr.visible = t < 0.99; this.tm.opacity = 1 - t; this.uT.uA.value = this.ta * 0.13; this.uT.uK.value = t; this.tdisc.visible = t > 0.01;
    this.updateWorldMatrix(true, false); this.getWorldQuaternion(q0).invert(); if (this.world.sunDir) this.sl.value.copy(this.world.sunDir).negate().applyQuaternion(q0); this.bt = (this.bt || 0) - dt; if (this.bt <= 0) { this.bt = 0.5; this.lit = this.world.sunlit?.(v1.set(-1.6 * Math.sign(-this.sl.value.x || 1), 2.0, 0.1).applyMatrix4(this.matrixWorld)) ? 1 : 0; } { const S = this.sl.value, B = this.cab.uBnc.value; B.w = damp(B.w, this.lit * (this.world.sunE || 0) * 0.11 * clamp(Math.abs(S.x) * 1.5, 0, 1) * clamp(S.y * 1.5, 0, 1), 3, dt); B.x = -Math.sign(S.x) * 0.45; } this.amb.tick(dt, v1.set(0, 2.2, 0).applyMatrix4(this.matrixWorld), 0.25); this.amb.turn(); for (const g of Object.values(this.guns)) { g.amb.raw = this.amb.raw; g.amb.t = 9; if (g.hm) { this.updateMatrixWorld(true); g.inside(this); } g.update(dt, s.gun || {}); }
    this.near(dt); this.coarse(dt, 24); if (s.eye) { const d = s.eye.distanceTo(this.position); this.gCab.visible = d < 70; }
  }
  dispose() { for (const g of Object.values(this.guns)) g.dispose(); this.tx.dispose(); super.dispose(); }
}
// o.gun: 'R'(기본), 'L', 'both', null
export async function heli(world, o = {}) { const w = o.gun === undefined ? 'R' : o.gun, K = w === 'both' ? ['R', 'L'] : w ? [w] : [], [D, tx, G] = await Promise.all([load('heli'), pic('data/craft/heli.webp'), load('minigun')]), guns = {}; for (const k of K) guns[k] = new Minigun(world, G, { heli: HOLES, k: 0.8, can: k === 'R' ? [-0.62, -0.483, -0.30] : [0.62, -0.483, -0.30], lo: [-1.0, -0.95], hi: [1.0, 0.42], ...o.mini }); return new Heli(world, D, tx, guns); }
// 기관총 단 픽업. 원점은 두 축 가운데의 땅, 앞이 +z, 왼쪽(운전석)이 +x
const DUST = { color: '\n{ float low = smoothstep(1.05, .18, vOP.y + uDy.x), d = fb3(vOP * 3.7 + 5.), e = fb3(vOP * vec3(15., 4., 15.)), top = smoothstep(.55, .95, vON.y); vec3 sand = vec3(.27, .205, .135); float k = clamp(low * (.30 + .75 * d) + top * d * .55 + smoothstep(.52, .78, e) * .25, 0., .88) * uDust * uDy.y * (1. - uRain * .6) * (kd(7.) ? 0. : 1.) * (vRM.x < .13 ? .25 : 1.); diffuseColor.rgb = mix(diffuseColor.rgb, sand * mix(.6, 1.15, d), k * (1. - uBurn)); float ru = smoothstep(.60, .70, fb3(vOP * 8.) * .6 + fb3(vOP * 27.) * .4 + low * .05); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .046, .020) * mix(.6, 1.4, d), ru * .85 * min(1., uDust * uDust * 1.2) * float(vKd < .5) * step(.2, vRM.x) * (1. - uBurn)); }', rough: '\nroughnessFactor = mix(roughnessFactor, .92, clamp(smoothstep(1.05, .18, vOP.y + uDy.x) * .6 + smoothstep(.55, .95, vON.y) * .4, 0., 1.) * uDust);', pars: 'uniform float uDust; uniform vec2 uDy;', heat: '.05 + .28 * clamp(dot(diffuseColor.rgb, vec3(.3, .6, .1)), 0., .5) + .55 * float(uDy.x < .1) * (1. - uBurn) * smoothstep(1.5, .3, length(vOP - vec3(0., .95, 1.5))) + .30 * uBurn' }; // heat: 열화상에서 엔진 쪽이 밝다
class GunTruck extends Craft {
  constructor(world, D, o) {
    super(world, D); this.nodes(); const A = this.amb, du = { value: o.dust ?? 1 }, s = (n, y = 0, k = 1) => skin({ ...A.add(n), uDust: du, uDy: { value: new T.Vector2(y, k) } }, { ...DUST, key: 'd' }); this.speed = 0; this.steer = 0; this.roll = 0; this.dead = 0; this.lim = [-3.2, 3.2, -0.12, 0.85];
    this.body = new T.Group(); this.add(this.body); for (const k of ['yaw', 'seatDriver', 'seatPassenger', 'smoke', 'lampL', 'lampR']) this.body.add(this[k]); this.mesh('body', s(this.body), this.body); this.mesh('yaw', s(this.yaw, 1.9, 0.8), this.yaw); this.mesh('pitch', s(this.pitch, 1.9, 0.45), this.pitch); this.gm = glass(); this.gm2 = glass('#0a1412', 0.55, 0.06); this.pane = this.mesh('glass', this.gm, this.body, false); this.pane2 = this.mesh('glass2', this.gm2, this.yaw, false); this.pane.renderOrder = this.pane2.renderOrder = 2; this.pane.receiveShadow = this.pane2.receiveShadow = false;
    this.wm = s(this, 0.55, 0.75); this.wheels = [0, 1, 2, 3].map(i => { const w = this['wheel' + i], g = new T.Group(); w.add(g); this.mesh('wheel', this.wm, g); w.rotation.order = 'YXZ'; if (i % 2) g.rotation.y = Math.PI; w.spin = 0; return w; }); this.lastP = new T.Vector3(NaN); this.lean = 0; this.dip = 0; this.ground([[0, -0.05, 0.55, 1.95, 0.55, 0.78], ...[[0.74, 1.43], [-0.74, 1.43], [0.74, -1.43], [-0.74, -1.43]].map(([x, z]) => [x, z, 0.09, 0.10, 0.26, 0.72])]);
  }
  // 총을 겨눈다. 좌우는 차의 앞이 0(왼쪽이 +), 위아래는 위가 +
  aim(y, p) { this.yaw.rotation.y = clamp(y, this.lim[0], this.lim[1]); this.pitch.rotation.x = -clamp(p, this.lim[2], this.lim[3]); }
  // 세상의 한 점을 겨눌 각도 [좌우, 위아래]
  aimAt(p) { const v = this.body.worldToLocal(v1.copy(p)).sub(this.yaw.position); return [Math.atan2(v.x, v.z), Math.atan2(v.y - 0.075, Math.hypot(v.x, v.z))]; }
  shot(pos, dir) { this.muzzle.getWorldPosition(pos); this.muzzle.getWorldDirection(dir); return pos; }
  // 쏠 때마다 부른다: 총이 뒤로 밀리고 차체가 흔들린다
  kick(k = 1) { this.rec = Math.min(1, (this.rec || 0) + 0.6 * k); this.dip += 0.05 * k; }
  // 부서진 모습. k 0~1. 유리가 깨지고 바퀴가 내려앉고 총이 고개를 숙인다
  wreck(k = 1) { this.dead = k; this.burn(k); this.pane.visible = this.pane2.visible = k < 0.5; if (k > 0.5) { this.body.position.y = -0.17; this.body.rotation.set(0.018, 0, 0.045); this.wheels.forEach((w, i) => { w.children[0].children[0].scale.set(1.12, 0.62 + 0.09 * i, 0.98); w.children[0].children[0].position.y = -0.14 + 0.03 * i; w.children[0].rotation.x = 0; w.rotation.z = (i % 2 ? -1 : 1) * (i === 1 ? 0.24 : 0.07); }); this.steer = 0.35; this.wheel0.rotation.y = this.wheel1.rotation.y = 0.35; this.aim(0.7, -0.12); this.pitch.rotation.x = 0.36; } }
  // s.speed: 앞으로 가는 빠르기(m/s, 생략하면 움직인 거리에서 잰다), s.steer: 앞바퀴 각(라디안, 왼쪽이 +)
  update(dt, s = {}) {
    const p = this.position; if (!this.dead) { let v = s.speed; if (v === undefined) { v = 0; if (!isNaN(this.lastP.x) && dt > 0) v = v0.copy(p).sub(this.lastP).dot(v1.set(0, 0, 1).applyQuaternion(this.quaternion)) / dt; } this.lastP.copy(p); const a = dt > 0 ? (v - this.speed) / Math.max(dt, 0.008) : 0; this.speed = v; this.steer = damp(this.steer, clamp(s.steer ?? 0, -0.6, 0.6), 8, dt); this.wheels.forEach((w, i) => { w.spin = (w.spin + (v * dt) / 0.385) % TAU; if (i < 2) w.rotation.y = this.steer; w.children[0].rotation.x = (i % 2 ? -1 : 1) * w.spin; }); this.t = (this.t || 0) + dt * Math.min(1, Math.abs(v) / 3); this.lean = damp(this.lean, clamp(-this.steer * v * 0.012, -0.07, 0.07), 4, dt); this.dip = damp(this.dip, clamp(-a * 0.006, -0.05, 0.05), 5, dt); const j = Math.min(1, Math.abs(v) / 9); this.body.rotation.set(this.dip * 0.6 + 0.006 * j * Math.sin(this.t * 13.1), 0, this.lean + 0.009 * j * Math.sin(this.t * 8.7 + 1)); this.body.position.y = 0.012 * j * Math.sin(this.t * 10.3); }
    this.rec = damp(this.rec || 0, 0, 18, dt); this.pitch.position.z = -0.03 * this.rec; this.amb.tick(dt, this.getWorldPosition(v1).add(v0.set(0, 1.5, 0)), 0.3); this.amb.turn(); this.near(dt); this.coarse(dt, 15);
  }
}
export async function gunTruck(world, o = {}) { const g = new GunTruck(world, await load('truck'), o); g.amb.measure(g.getWorldPosition(V()).add(V(0, 1.5, 0))); return g; }
// 박격포(81mm 급 겉모습)와 포탄 한 발. 원점은 받침판 가운데 땅, +z 쪽으로 쏜다
class Mortar extends Craft {
  constructor(world, D) {
    super(world, D); this.nodes(); const A = this.amb; this.turnG = new T.Group(); this.add(this.turnG); for (const k of ['tube', 'head', 'legs']) this.turnG.add(this[k]); this.mesh('base', skin(A.add(this)), this); for (const k of ['tube', 'head', 'legs', 'shell']) this.mesh(k, skin(A.add(this[k])), this[k]); this.home = this.shell.position.clone(); this.rec = 0; this.shell.rotation.order = 'YXZ'; this.aim(0, 1.1); this.ground([[0, 0, 0.19, 0.19, 0.16, 0.8], [this.home.x, this.home.z, 0.012, 0.012, 0.07, 0.6]]);
  }
  // 좌우(라디안, 왼쪽이 +), 올림각(0.75~1.45 라디안). 두 다리와 기둥이 따라 움직인다
  aim(az, el) { this.az = clamp(az, -0.35, 0.35); this.el = clamp(el, 0.75, 1.45); this.pose(); }
  pose() { const t = Math.PI / 2 - this.el, s = Math.sin(t), c = Math.cos(t), r = this.rec * 0.018; this.turnG.rotation.y = this.az; this.tube.rotation.x = t; this.tube.position.y = 0.112 - r; const y = 0.112 + 0.875 * c - 0.118 * s - r, z = 0.875 * s + 0.118 * c, a = Math.atan2(-0.24, y); this.head.position.set(0, y, z); this.head.rotation.x = a; this.legs.position.set(0, 0, z + 0.24); this.legs.rotation.x = a; this.children.find(o => o.name === 'g_base').position.y = -r * 0.5; }
  // 포구의 자리와 포신이 향한 쪽(세상 좌표)
  shot(pos, dir) { this.muzzle.getWorldPosition(pos); dir.set(0, 1, 0).transformDirection(this.tube.matrixWorld); return pos; }
  // 포탄 넣기: k 0 이면 포구 위에 들고 있고, 1 이면 포신 속으로 사라졌다. null 이면 받침판 옆에 세워 둔다
  feed(k) { const S = this.shell; if (k === null) { this.add(S); S.position.copy(this.home); S.rotation.set(0, 0, 0); S.visible = true; return; } this.tube.add(S); S.rotation.set(0, 0, 0); S.position.set(0, 1.272 + 0.30 - k * 0.62, 0); S.visible = k < 0.98; }
  kick() { this.rec = 1; }
  update(dt) { if (this.rec > 0.001) { this.rec = damp(this.rec, 0, 9, dt); this.pose(); } this.amb.tick(dt, this.getWorldPosition(v1).add(v0.set(0, 0.8, 0)), 0.5); this.amb.turn(); this.near(dt); this.coarse(dt, 6); }
}
export async function mortar(world) { const g = new Mortar(world, await load('mortar')); g.amb.measure(g.getWorldPosition(V()).add(V(0, 0.8, 0))); return g; }
// 정찰 드론(날개 넷). 원점은 몸통 가운데, 앞이 +z. cam 은 카메라를 매단 마디(위아래로 돌린다)
class Drone extends Craft {
  constructor(world, D) {
    super(world, D); this.nodes(); const A = this.amb, day = Math.min(1, (world.ref || 1.8) / 1.8), gl = { uGlow: { value: Math.pow(day, 0.75) } }; this.mesh('drone', skin({ ...A.add(this), ...gl }, { fine: 3 })); this.mesh('gimbal', skin(A.add(this.cam), { fine: 3 }), this.cam); this.rpm = 1; this.a = 0; const ring = new T.RingGeometry(0.008, 0.093, 28, 3).rotateX(-Math.PI / 2); this.own = [ring]; this.pm = skin(A.add(this)); this.uD = { uA: { value: 0 }, uW: { value: 1.2 }, uK: { value: 0 }, uCone: { value: 0 }, uCol: { value: new T.Color() } }; const dm = DISC(0.009, 0.092, 0.014, 2, this.uD); this.mats.push(dm); this.discs = []; this.props = [0, 1, 2, 3].map(i => { const r = this['rotor' + i], g = new T.Group(); r.add(g); this.mesh('prop', this.pm, g); const d = new T.Mesh(ring, dm); d.renderOrder = 3; r.add(d); this.discs.push(d); g.scale.x = i % 3 ? 1 : -1; g.rotation.y = i * 0.9; return g; }); this.t = 0;
  }
  // s.rpm 0~1, s.look: 카메라 내려다보는 각(라디안, 아래가 +)
  update(dt, s = {}) { if (s.rpm !== undefined) this.rpm = s.rpm; if (s.look !== undefined) this.cam.rotation.x = s.look; const w = this.rpm * 620, b = clamp((this.rpm - 0.08) / 0.2, 0, 1); this.a = (this.a + Math.min(w * dt, 2.3)) % TAU; this.props.forEach((g, i) => { g.rotation.y = i * 0.9 + (i % 3 ? 1 : -1) * this.a; g.visible = b < 0.98; }); this.uD.uA.value = this.a * 0.21; this.uD.uK.value = b * 1.25; const c = this.amb.raw; this.uD.uCol.value.setRGB((c[2].r + c[3].r) * 0.03, (c[2].g + c[3].g) * 0.03, (c[2].b + c[3].b) * 0.03); for (const d of this.discs) d.visible = b > 0.01; this.amb.tick(dt, this.getWorldPosition(v1), 0.3); this.amb.turn(); }
}
export async function drone(world) { const g = new Drone(world, await load('drone')); g.amb.measure(g.getWorldPosition(V())); return g; }

// 손에 드는 것은 세상과 따로 그리므로(js/lit.js) 그쪽 빛을 쓰는 같은 재질이 따로 있다
const NOISE = 'float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float vno(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + 1.), f.x), f.y); }\n';
function hand(u = {}, o = {}) {
  const U = { uBurn: { value: 0 }, uGlow: { value: 1 }, uWear: { value: 1 }, uFine: { value: o.fine || 1 }, ...u }, m = new T.MeshStandardMaterial({ roughness: 1, metalness: 1 }); m.userData.u = U; m.customProgramCacheKey = () => 'crafthand' + (o.key || '');
  m.onBeforeCompile = s => { lit(s); Object.assign(s.uniforms, U); const r = (a, b) => { if (!s.fragmentShader.includes(a)) throw Error('셰이더에서 못 찾음: ' + a); s.fragmentShader = s.fragmentShader.replace(a, b); };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 ck, ta, tb; ' + VARY).replace('#include <project_vertex>', '#include <project_vertex>\n' + SET);
    r('#include <common>', '#include <common>\n' + NOISE + PARS.replace('uniform vec3 uAC[6]; uniform vec4 uCab, uCabC, uBnc, uBncC; uniform float uRef, uK, ', 'uniform float ') + (o.pars || '')); r('#include <map_fragment>', '#include <map_fragment>\n' + COLOR + (o.color || '')); r('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + ROUGH + (o.rough || '')); r('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + BUMP + (o.normal || ''));
    r('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\nif (kd(7.)) totalEmissiveRadiance += pow(vCl, vec3(2.2)) * vRM.x * 8. * uGlow;'); r('#include <aomap_fragment>', '{ float ao = clamp(dot(vTa * vTa + vTb * vTb, vec3(1.)), 0., 1.); reflectedLight.indirectDiffuse *= ao; reflectedLight.indirectSpecular *= ao * mix(ao, 1., .3); }'); }; return m;
}
const lum = c => c.r * 0.3 + c.g * 0.6 + c.b * 0.1, litLum = () => LIT.uAC.value.reduce((s, c) => s + lum(c), 0) / 6;

// 드론 조종기. 화면이 +z 를 보고 원점이 화면 가운데(가로 0.200, 세로 0.1125). show(그림) 으로 화면을 바꾼다
class Pad extends Craft {
  constructor(world, D, o) {
    super(world, D); this.nodes(); const u = o.hand ? null : this.amb.add(this); this.u = u; this.mesh('pad', o.hand ? hand({}, { fine: 4 }) : skin(u, { fine: 4 })); const g = new T.PlaneGeometry(0.2, 0.1125); this.own = [g]; this.gain = { value: 1 }; this.sm = new T.ShaderMaterial({ uniforms: { map: { value: null }, uG: this.gain, uOn: { value: 0 }, uT: { value: 0 } }, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 vU; uniform sampler2D map; uniform float uG, uOn, uT; void main(){ vec3 c = uOn > .5 ? texture2D(map, vU).rgb : vec3(.004, .006, .008); c *= .94 + .06 * sin(vU.y * 1700.); vec2 q = abs(vU - .5); c *= 1. - .35 * smoothstep(.40, .5, max(q.x, q.y)); gl_FragColor = vec4(c * uG, 1.); }' }); this.view = new T.Mesh(g, this.sm); this.view.name = 'view'; this.view.position.z = 0.0004; this.screen.add(this.view); this.mats.push(this.sm);
  }
  // t: 화면에 띄울 그림(T.Texture, WebGLRenderTarget 의 texture). gain: 밝기(그림이 이미 노출된 색이면 노출의 역수)
  show(t, gain = 1) { this.sm.uniforms.map.value = t; this.sm.uniforms.uOn.value = t ? 1 : 0; this.gain.value = gain; }
  // 카메라 앞에 놓는다. fill: 화면이 시야의 세로를 얼마나 채우는가
  fit(cam, fill = 0.8) { const d = 0.05625 / fill / Math.tan((cam.fov * Math.PI) / 360); this.position.set(0, 0, -d).applyMatrix4(cam.matrixWorld); this.quaternion.setFromRotationMatrix(cam.matrixWorld); return d; }
  update(dt) { if (this.u) { this.amb.tick(dt, this.getWorldPosition(v1), 0.4); this.amb.turn(); } }
}
// o.hand: 손과 총을 그리는 장면(view.gun)에 넣을 때 true
export async function dronePad(world, o = {}) { const g = new Pad(world, await load('pad'), o); if (g.u) g.amb.measure(g.getWorldPosition(V())); return g; }

// 손목 되감기 장치. 겉(유리)이 +y, 12시 쪽이 +z, 띠가 ±z 로 손목을 감는다. 원점은 손목에 닿는 바닥
const DIAL = { vertexShader: 'varying vec2 p; varying vec3 vV; void main(){ p = vec2(-position.x, position.z); vec4 m = modelViewMatrix * vec4(position, 1.); vV = ((inverse(modelViewMatrix) * vec4(0., 0., 0., 1.)).xyz - position) * vec3(-1., 1., 1.); gl_Position = projectionMatrix * m; }',
  fragmentShader: `varying vec2 p; varying vec3 vV; uniform float uT, uG, uC, uN, uF, uM; const float R = .0172;
float ln(float d, float w, float a){ return 1. - smoothstep(w - a, w + a, abs(d)); }
float ticks(float th, float r, float n, float r0, float r1, float w, float px){ float s = 6.28318 / n, a = (fract(th / s + .5) - .5) * s * r; return ln(a, w, px) * smoothstep(r0 - px, r0 + px, r) * (1. - smoothstep(r1 - px, r1 + px, r)); }
float ring(float r, float r0, float w, float px){ return ln(r - r0, w, px); }
void main(){ vec3 col = vec3(0.); vec3 v = normalize(vV); float px0 = length(fwidth(p)) / R * .7 + .002; vec3 blue = vec3(.045, .30, 1.), ice = vec3(.32, .72, 1.);
  for (int L = 0; L < 3; L++) { float dep = float(L) * .0011; vec2 q = (p - v.xz / max(v.y, .25) * dep) / R; float r = length(q), th = atan(q.x, q.y), px = px0; if (r > 1.02) continue; float c = 0.;
    if (L == 0) { c += ticks(th + uT * .55, r, 60., .86, .93, .0055, px) + ticks(th + uT * .55, r, 12., .80, .95, .011, px) + ring(r, .975, .004, px) * .5; float a = mod(-th, 6.28318) / 6.28318; c += ring(r, .755, .016, px) * step(a, uC) * (.55 + .45 * step(.5, fract(a * 48.))); }
    if (L == 1) { c += ticks(th + uT * 1.6, r, 36., .60, .67, .006, px) * .9 + ring(r, .69, .003, px) * .5 + ring(r, .57, .003, px) * .4; float h = mod(th + uT * 1.6, 6.28318); c += (1. - smoothstep(.0, 1.6, 6.28318 - h)) * smoothstep(.58, .60, r) * (1. - smoothstep(.67, .69, r)) * .55; for (int k = 0; k < 3; k++) { float a = 2.0944 * float(k); vec2 o = vec2(sin(a), cos(a)) * .47; float d = length(q - o); c += (1. - smoothstep(.045 - px, .045 + px, d)) * (float(k) < uN ? 1.5 : .07) + ring(d, .07, .004, px) * .5; } }
    if (L == 2) { float s = uT * 3.4; for (int k = 0; k < 2; k++) { float x = -q.x + .085 - float(k) * .15; vec2 t = vec2(x, abs(q.y)); float e = max(-t.x - .055 + t.y * 0., t.x - .075 + t.y * 1.05); c += (1. - smoothstep(-px, px, max(e, -t.x - .055))) * (1.1 + .5 * sin(uT * 4. - float(k))); } c += ticks(th + s, r, 24., .27, .31, .010, px) * .7 + ring(r, .335, .0035, px) * .5; }
    col += mix(blue, ice, clamp(c * .45, 0., 1.)) * c * (1. - .22 * float(L)); }
  float r = length(p) / R; col += blue * exp(-r * r * 3.) * .06 + ice * uF * (exp(-pow((r - fract(uM) * 1.2) * 7., 2.)) + .08); col += vec3(.0035, .005, .008); col *= 1. - smoothstep(.985, 1.0, r) * .8; gl_FragColor = vec4(col * uG, 1.); }` };
class Wrist extends Craft {
  constructor(world, D, o) {
    super(world, D); const inW = !!world, mk = q => (inW ? skin({ ...this.amb.add(this), uK: { value: 1 } }, q) : hand({}, q)); if (!inW) this.amb.w = null; this.body = this.mesh('wrist', mk({ ...SCR(95, 0.75), key: 's', fine: 7 })); this.strap = this.mesh('strap', mk({ key: 'n', fine: 1.7 })); this.strap.visible = o.strap !== false; const f = new T.CircleGeometry(0.0172, 48).rotateX(-Math.PI / 2), dome = []; for (let i = 0; i <= 8; i++) { const r = (0.0182 * i) / 8; dome.push(new T.Vector2(r, 0.0011 * (1 - (i / 8) ** 2))); } const gg = new T.LatheGeometry(dome.reverse(), 48); this.own = [f, gg];
    this.u = { uT: { value: 0 }, uG: { value: 1 }, uC: { value: 1 }, uN: { value: 3 }, uF: { value: 0 }, uM: { value: 0 } }; this.face = new T.Mesh(f, new T.ShaderMaterial({ ...DIAL, uniforms: this.u })); this.face.position.y = 0.0126; this.add(this.face); const gm = new T.MeshPhysicalMaterial({ color: 0x000000, transparent: true, opacity: 0.10, roughness: 0.06, metalness: 0, ior: 1.6, depthWrite: false }); this.glass = new T.Mesh(gg, inW ? glass('#05080c', 0.10, 0.04, 0) : plain(gm)); this.glass.position.y = 0.0163; this.glass.renderOrder = 3; this.add(this.glass); this.mats.push(this.face.material, this.glass.material); this.rate = 1; this.fl = 0; this.inW = inW;
  }
  // s.speed: 눈금이 거꾸로 도는 빠르기(1 이 평소, 되감을 때 12쯤), s.charge: 둘레 눈금이 찬 만큼 0~1, s.left: 남은 되감기 0~3, s.flash: 번쩍임 0~1, s.glow: 밝기 배수
  update(dt, s = {}) { this.rate = damp(this.rate, s.speed ?? 1, 5, dt); const u = this.u; u.uT.value += dt * this.rate * 0.5; if (s.charge !== undefined) u.uC.value = s.charge; if (s.left !== undefined) u.uN.value = s.left; this.fl = Math.max(s.flash ?? 0, this.fl - dt * 1.6); u.uF.value = this.fl; u.uM.value += dt * 1.6; if (this.inW) { this.amb.tick(dt, this.getWorldPosition(v1), 0.4); this.amb.turn(); } const l = this.inW ? this.amb.raw.reduce((a, c) => a + lum(c), 0) / 6 : litLum(); u.uG.value = (0.10 + l * 1.25) * (s.glow ?? 1) * (1 + this.fl * 2); this.body.material.userData.u.uGlow.value = u.uG.value * 0.5; }
}
// world 를 주면 세상 장면(탁자 위 등)에, 주지 않으면 손과 총을 그리는 장면(view.gun)에 맞는 빛을 쓴다. o.strap: false 면 띠 없이
export async function wrist(world, o = {}) { const g = new Wrist(world, await load('wrist'), o); if (world) g.amb.measure(g.getWorldPosition(V())); return g; }
// 어깨에 메는 로켓 발사기(겉모습). 원점은 뒤 손잡이 위 관의 축, 앞이 +z. loaded=false 면 로켓탄이 빠진 모습
class Rocket extends Craft {
  constructor(world, D, o) { super(world, D); this.nodes(); this.mesh('tube', o.hand ? hand({}, { fine: 2 }) : skin(this.amb.add(this), { fine: 2 }), this.tube); this.shellM = this.mesh('round', this.mats[0], this.round); this.hand = o.hand; }
  set loaded(v) { this.round.visible = v; }
  get loaded() { return this.round.visible; }
  // 날아가는 로켓탄 하나를 따로 떼어 낸다(재질과 모양을 함께 쓴다). 앞이 +z, 원점은 몸통 가운데
  shot() { const g = new T.Group(), m = new T.Mesh(this.D.geo.round, this.mats[0]); m.position.z = -0.6; m.castShadow = true; g.add(m); return g; }
  update(dt) { if (!this.hand) { this.amb.tick(dt, this.getWorldPosition(v1), 0.4); this.amb.turn(); } }
}
export async function rocket(world, o = {}) { const g = new Rocket(world, await load('rocket'), o); if (!o.hand) g.amb.measure(g.getWorldPosition(V())); return g; }
// 헬기 추락 잔해. 움직이지 않는 한 덩어리. 원점은 부서진 앞 몸통 밑의 땅. fire0~2, smoke 마디에 불과 연기를 놓는다
export async function heliWreck(world) { const g = new Craft(world, await load('wreck')); g.nodes(); g.mesh('wreck', skin({ ...g.amb.add(g) }, { side: T.DoubleSide })); g.burn(0.94); g.ground([[0, 0.3, 0.75, 3.2, 0.9, 0.72], [1.7, -6.4, 0.3, 1.9, 0.7, 0.6]]); g.update = dt => { g.amb.tick(dt, g.getWorldPosition(v1).add(v0.set(0, 1.5, 0)), 2); g.coarse(dt, 20); }; g.amb.measure(g.getWorldPosition(V()).add(V(0, 1.5, 0))); return g; }
// 바퀴 여덟 개짜리 장갑 수송차. 원점은 땅, 앞이 +z. 지붕의 기관총은 yaw, pitch, 뒷문은 ramp
class Apc extends Craft {
  constructor(world, D, o) {
    super(world, D); this.nodes(); const A = this.amb, du = { value: o.dust ?? 0.7 }, s = (n, y = 0, k = 1) => skin({ ...A.add(n), uDust: du, uDy: { value: new T.Vector2(y, k) } }, { ...DUST, key: 'd' }); this.body = new T.Group(); this.add(this.body); for (const k of ['yaw', 'ramp', 'seatDriver', 'smoke']) this.body.add(this[k]); this.mesh('hull', s(this.body), this.body); this.mesh('yaw', s(this.yaw, 2.5, 0.8), this.yaw); this.mesh('pitch', s(this.pitch, 2.5, 0.5), this.pitch); this.mesh('ramp', s(this.ramp, 0.8), this.ramp); const wm = s(this, 0.45, 0.8); this.wheels = Array.from({ length: 8 }, (_, i) => { const w = this['wheel' + i], g = new T.Group(); w.add(g); this.mesh('wheel', wm, g); w.rotation.order = 'YXZ'; if (i % 2) g.rotation.y = Math.PI; w.spin = 0; return w; }); this.steer = 0; this.speed = 0; this.t = 0; this.lean = 0; this.dip = 0; this.open = 0; this.dead = 0; this.lastP = new T.Vector3(NaN); this.ground([[0, 0.1, 0.85, 2.7, 0.7, 0.80], ...[2.1, 0.92, -0.62, -1.8].flatMap(z => [1, -1].map(e => [e * 1.12, z, 0.14, 0.12, 0.32, 0.72]))]);
  }
  aim(y, p) { this.yaw.rotation.y = y; this.pitch.rotation.x = -clamp(p, -0.2, 0.9); }
  aimAt(p) { const v = this.body.worldToLocal(v1.copy(p)).sub(this.yaw.position); return [Math.atan2(v.x, v.z), Math.atan2(v.y - 0.075, Math.hypot(v.x, v.z))]; }
  shot(pos, dir) { this.muzzle.getWorldPosition(pos); this.muzzle.getWorldDirection(dir); return pos; }
  kick() { this.rec = 1; }
  wreck(k = 1) { this.dead = k; this.burn(k); if (k > 0.5) { this.body.position.y = -0.14; this.body.rotation.set(0.01, 0, -0.035); this.wheels.forEach((w, i) => { const m = w.children[0].children[0]; m.scale.set(1.12, 0.72 + 0.03 * (i % 3), 1); m.position.y = -0.14; w.children[0].rotation.x = 0; }); this.aim(1.1, 0); this.pitch.rotation.x = 0.28; } }
  // s.speed, s.steer 는 픽업과 같다. s.ramp: 뒷문이 열린 만큼 0~1
  update(dt, s = {}) {
    if (!this.dead) { const p = this.position; let v = s.speed; if (v === undefined) { v = 0; if (!isNaN(this.lastP.x) && dt > 0) v = v0.copy(p).sub(this.lastP).dot(v1.set(0, 0, 1).applyQuaternion(this.quaternion)) / dt; } this.lastP.copy(p); const a = dt > 0 ? (v - this.speed) / Math.max(dt, 0.008) : 0; this.speed = v; this.steer = damp(this.steer, clamp(s.steer ?? 0, -0.5, 0.5), 6, dt); this.wheels.forEach((w, i) => { w.spin = (w.spin + (v * dt) / 0.56) % TAU; if (i < 4) w.rotation.y = this.steer * (i < 2 ? 1 : 0.62); w.children[0].rotation.x = (i % 2 ? -1 : 1) * w.spin; }); this.t += dt * Math.min(1, Math.abs(v) / 3); this.lean = damp(this.lean, clamp(-this.steer * v * 0.008, -0.04, 0.04), 3, dt); this.dip = damp(this.dip, clamp(-a * 0.004, -0.03, 0.03), 4, dt); const j = Math.min(1, Math.abs(v) / 9); this.body.rotation.set(this.dip + 0.003 * j * Math.sin(this.t * 9), 0, this.lean + 0.005 * j * Math.sin(this.t * 6.1)); this.body.position.y = 0.008 * j * Math.sin(this.t * 7.7); if (s.ramp !== undefined) { this.open = damp(this.open, s.ramp, 1.6, dt); this.ramp.rotation.x = -1.93 * this.open; } }
    this.rec = damp(this.rec || 0, 0, 18, dt); this.pitch.position.z = -0.03 * this.rec; this.amb.tick(dt, this.getWorldPosition(v1).add(v0.set(0, 2, 0)), 0.3); this.amb.turn(); this.near(dt); this.coarse(dt, 18);
  }
}
export async function apc(world, o = {}) { const g = new Apc(world, await load('apc'), o); g.amb.measure(g.getWorldPosition(V()).add(V(0, 2, 0))); return g; }
// 스스로 빛나는 것이 제 몸을 물들이는 빛: 빛나는 것마다 꼭짓점에 구워 둔 양(gw)에 지금의 색을 곱한다. 새 조명을 달지 않는다. 쇠에는 고리가 비쳐 보인다
const GLOWP = 'varying vec4 vGw; uniform vec3 uGl[4], uEyeO; uniform float uGk; const float GY[4] = float[4](.52, .80, 1.08, 1.36);\n';
const GLOWB = `{ vec4 g = clamp(vGw, 0., 1.); g = g * g * 2. * uGk; bakedIrr += uGl[0] * g.x + uGl[1] * g.y + uGl[2] * g.z + uGl[3] * g.w; vec3 no = normalize(vec3(dot(normal, vNx), dot(normal, vNy), dot(normal, vNz))), ro = reflect(normalize(vOP - uEyeO), no); float gg[4] = float[4](g.x, g.y, g.z, g.w);
  for (int i = 0; i < 4; i++) { float dy = GY[i] - vOP.y, a = max(abs(ro.y), .06), t = dy * sign(ro.y) / a; if (t < 0.) continue; vec2 q = vOP.xz + ro.xz * t; float w = .026 + roughnessFactor * roughnessFactor * (t * .9 + .04), d = (length(q) - .215) * mix(a, 1., .25); bakedRef += uGl[i] * exp(-d * d / (w * w)) * min(1., .040 / w) * smoothstep(0., .05, gg[i]) * smoothstep(2.4, 1.2, t); } bakedRef += (uGl[0] * g.x + uGl[1] * g.y + uGl[2] * g.z + uGl[3] * g.w) * .10; }`;
// 오래 쓴 장비: 벗겨진 칠(밑칠이 드러나고 그 안에 쇠), 흘러내린 때, 손때, 구리의 갈변, 빗금 친 바닥판과 노랑 검정 띠
const AGED = { pars: 'float tread(vec2 p){ p = mat2(.7071, -.7071, .7071, .7071) * p * 38.; vec2 i = floor(p), f = fract(p) - .5; if (mod(i.x + i.y, 2.) > .5) f = f.yx; return smoothstep(.17, .05, abs(f.y) + .10 * f.x * f.x) * smoothstep(.44, .36, abs(f.x)); }\n',
  color: `{ float n1 = fb3(vOP * 13.), n2 = fb3(vOP * 51. + 3.), n3 = fb3(vOP * 170.), low = smoothstep(.45, .0, vOP.y), pr = length(vOP.xz);
  if (kd(0.) && vOP.y < .125 && vOP.y > .034 && abs(pr - .4615) < .003 && abs(vON.y) < .3) { float s = step(.5, fract(atan(vOP.x, vOP.z) * 5.7296 + vOP.y * 11.)); diffuseColor.rgb = mix(vec3(.018), vec3(.52, .30, .012), s) * mix(.62, 1.05, n1); }
  if (kd(0.) && vRM.x > .3 && (vCl.r < vCl.b * 2.4 || vCl.b > .2)) { float h = n1 * .52 + n2 * .34 + n3 * .14 + low * .055 + gCav * .10; float c1 = smoothstep(.640, .652, h), c2 = smoothstep(.668, .680, h); vec3 pm = mix(vec3(.17, .052, .026), vec3(.20, .19, .165), step(.5, fract(vCl.r * 7.3))); diffuseColor.rgb = mix(diffuseColor.rgb, pm * mix(.6, 1.1, n3), c1); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.10, .055, .032), vec3(.24, .235, .225), n2), c2); gCav = max(gCav, c2 * .4); }
  float st = fb3(vec3(atan(vOP.x, vOP.z) * 15., vOP.y * 1.7, pr * 9.)); if (vKd < 1.5) diffuseColor.rgb *= mix(1., mix(.58, 1., n1), smoothstep(.52, .74, st) * (1. - abs(vON.y)) * .8);
  if (kd(1.) && vCl.r > vCl.b * 2.2) { float ox = smoothstep(.38, .78, fb3(vOP * 5.) * .55 + n1 * .30 + n2 * .15); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.19, .066, .030), ox * .60); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.075, .125, .095), smoothstep(.66, .76, n2 * .7 + n1 * .3) * .5); }
  float gp = length((vOP - vec3(clamp(vOP.x, -.17, .17), .90, .668)) * vec3(1., 1., 1.)); if (gp < .10) diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.50, .44, .38), smoothstep(.10, .03, gp) * mix(.4, 1., n1));
  float du = smoothstep(.55, .95, vON.y) * (kd(4.) ? .35 : 1.); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.135, .118, .095), clamp(du * (.10 + .55 * smoothstep(.45, .75, n1)) + low * smoothstep(.5, .8, n2) * .35, 0., .7)); if (kd(4.)) { float e = tread(vOP.xz); diffuseColor.rgb = mix(diffuseColor.rgb * .78, vec3(.30, .295, .28), e * smoothstep(.40, .60, n1 + .1) * .7); } }`,
  rough: '\n{ float n1 = fb3(vOP * 13.), n2 = fb3(vOP * 51. + 3.); if (kd(1.)) roughnessFactor = clamp(roughnessFactor + (n2 - .5) * .30 + (n1 - .5) * .26, .14, .95); if (kd(0.) && vRM.x > .3) roughnessFactor = clamp(roughnessFactor + (n1 - .5) * .35, .22, .95); }',
  normal: '\nif (kd(1.) && vCl.r > vCl.b * 2.2) metalnessFactor *= 1. - .30 * smoothstep(.38, .78, fb3(vOP * 5.) * .55 + fb3(vOP * 13.) * .45);\nif (kd(4.)) { float px = length(fwidth(vOP.xz)), k = 1. - smoothstep(.0025, .009, px); if (k > .01) { float e = .0012, h = tread(vOP.xz); vec3 g = -vec3(tread(vOP.xz + vec2(e, 0.)) - h, 0., tread(vOP.xz + vec2(0., e)) - h) / e * .0016 * k; normal = normalize(normal + vNx * g.x + vNz * g.z); } }' };
// 되감기 심장. 원점은 바닥 가운데, 앞(조작대)이 +z. 고리와 화면과 표시등의 색은 glow 로 정한다
class Heart extends Craft {
  constructor(world, D) {
    super(world, D); this.nodes(); this.rad = 0.82; const cols = (this.gl = { value: [0, 1, 2, 3].map(() => new T.Color(0, 0, 0)) }), gu = (this.gu = { uGl: cols, uGk: { value: 1.6 }, uEyeO: { value: V(0, 1.6, 1.2) }, uGlow: { value: 0 } });
    this.body = this.mesh('hull', skin({ ...this.amb.add(this), ...gu }, { ...AGED, glow: 1, key: 'h' }));
    const rv = 'varying vec3 vN, vV; void main(){ vec4 m = modelViewMatrix * vec4(position, 1.); vN = normalMatrix * normal; vV = -m.xyz; gl_Position = projectionMatrix * m; }', tubeF = 'varying vec3 vN, vV; uniform vec3 uC; uniform float uTh; void main(){ float f = clamp(dot(normalize(vN), normalize(vV)), 0., 1.), l = max(uC.r, max(uC.g, uC.b)); vec3 c = uC * (.30 + .85 * f) + vec3(l) * .30 * pow(f, 5.) + vec3(.020, .021, .022); gl_FragColor = vec4(uTh > .5 ? vec3(.2 + min(l, .8)) : c, 1.); }';
    this.rings = [0, 1, 2, 3].map(i => { const m = new T.ShaderMaterial({ uniforms: { uC: { value: cols.value[i] }, uTh: BOX.uTh }, vertexShader: rv, fragmentShader: tubeF }), n = this['ring' + i], o = this.mesh('ring', m, n, false); o.receiveShadow = false; this.mesh('collar', this.body.material, n, false).userData.i = i; return n; });
    this.lampC = new T.Color(0, 0, 0); this.lampM = new T.ShaderMaterial({ uniforms: { uC: { value: this.lampC }, uTh: BOX.uTh, uA: { value: new T.Color(0.25, 0.25, 0.25) } }, vertexShader: rv, fragmentShader: tubeF.replace('vec3(.020, .021, .022)', 'uA * mix(vec3(.10, .012, .008), vec3(.5), pow(1. - f, 3.))').replace('uniform vec3 uC;', 'uniform vec3 uC, uA;') }); this.mesh('lamp', this.lampM, this.lamp, false).receiveShadow = false;
    // 화면: 뛰는 줄과 막대. 색은 glow 를 따른다
    const sg = new T.PlaneGeometry(0.15, 0.094), hz = new T.CylinderGeometry(0.252, 0.252, 0.96, 40, 1, true), gg = new T.CylinderGeometry(0.262, 0.262, 0.99, 64, 1, true), gi = new T.CylinderGeometry(0.254, 0.254, 0.99, 64, 1, true); this.own = [sg, hz, gg, gi]; this.scC = new T.Color(0, 0, 0); this.sm = new T.ShaderMaterial({ uniforms: { uC: { value: this.scC }, uT: { value: 0 }, uV: { value: 0 }, uB: { value: 0 }, uTh: BOX.uTh }, vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
      fragmentShader: `varying vec2 vU; uniform vec3 uC; uniform float uT, uV, uB, uTh; float w(float x){ float p = fract(x), a = exp(-pow((p - .30) * 34., 2.)) * .9 - exp(-pow((p - .36) * 30., 2.)) * .42 + exp(-pow((p - .56) * 13., 2.)) * .20 + exp(-pow((p - .18) * 20., 2.)) * .10; return a; }
void main(){ vec2 p = vU * vec2(1.6, 1.); float px = fwidth(p.y) * .8 + .004; vec3 c = vec3(.0); vec2 g = abs(fract(p * 10. + .5) - .5) / (fwidth(p * 10.) + .04); float grid = (1. - smoothstep(0., 1., min(g.x, g.y))) * .10; float amp = 1. - uV * .94, x = p.x * 1.5 + floor(uT * 60.) / 60. * .8, head = fract(uT * .5), y = .60 + w(x) * .32 * amp, y2 = .60 + w(x + .006) * .32 * amp, d = abs(p.y - (y + y2) * .5) / sqrt(1. + pow((y2 - y) / .006, 2.) * .30); float ln = 1. - smoothstep(px * .6, px * 2.2, d), hl = exp(-d * 34.) * .30, age = fract(head - vU.x); ln *= .35 + .65 * (1. - age); c += uC * (ln * 1.25 + hl + grid * .8);
  if (p.y < .24 && p.y > .07) { float i = floor(p.x / .10), f = fract(p.x / .10), h = .3 + .7 * abs(sin(i * 2.7 + uT * (1. + i * .13))); h = mix(h, .12, uV); c += uC * step(.18, f) * step(f, .82) * step((p.y - .07) / .17, h) * .55; } c += uC * step(.93, p.y) * step(p.x, 1.6 * uV) * .8; c *= .82 + .18 * sin(vU.y * 560.); vec2 q = abs(vU - .5); c *= 1. - .5 * smoothstep(.42, .5, max(q.x, q.y)); gl_FragColor = vec4(c + vec3(.004, .005, .005), 1.); }` }); const sc = new T.Mesh(sg, this.sm); sc.rotation.x = -(Math.PI / 2 - (D.j.tilt * Math.PI) / 180); this.screen.add(sc);
    // 유리관 안의 뿌연 빛과 유리
    this.hm = new T.ShaderMaterial({ side: T.BackSide, transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { uGl: cols, uE: gu.uEyeO }, vertexShader: 'varying vec3 vP; void main(){ vP = position + vec3(0., .964, 0.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec3 vP; uniform vec3 uGl[4], uE; void main(){ vec3 d = normalize(vP - uE); float A = dot(d.xz, d.xz), B = dot(vP.xz, d.xz), l = 2. * abs(B) / max(A, .05); l = min(l, .9); vec3 c = vec3(0.); float GY[4] = float[4](.52, .80, 1.08, 1.36); for (int k = 0; k < 6; k++) { vec3 q = vP - d * l * (float(k) + .5) / 6.; float r = length(q.xz) - .215; for (int i = 0; i < 4; i++) { float y = q.y - GY[i]; c += uGl[i] * (l / 6.) * .010 / (r * r + y * y + .0022); } } gl_FragColor = vec4(c * .20, 1.); }` }); const hz_ = new T.Mesh(hz, this.hm); hz_.position.y = 0.964; hz_.renderOrder = 2; this.add(hz_);
    const gm = (this.gm = patch(new T.MeshStandardMaterial({ color: '#070909', roughness: 0.045, metalness: 0, transparent: true, side: T.DoubleSide, depthWrite: false }), { key: 'craftjar', vPars: 'varying vec3 vOP, vON;', vMain: ' vOP = position; vON = normal;', pars: 'uniform float uRef; varying vec3 vOP, vON;', color: `{ float f = 1. - abs(dot(normalize(vNormal), normalize(vViewPosition))), d = fbm(vec2(atan(vOP.x, vOP.z) * 3., vOP.y * 5.)), e = smoothstep(.36, .49, abs(vOP.y)); diffuseColor.a = .05 + .62 * pow(f, 3.5) + e * .30 * mix(.5, 1.2, d) + smoothstep(.56, .80, d) * .05; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.060, .040, .022), e); }`, baked: 'bakedIrr = vec3(uRef) * .35; bakedSpec = .8;' })); for (const g of [gi, gg]) { const o = new T.Mesh(g, gm); o.position.y = 0.964; o.renderOrder = 3; this.add(o); } this.mats.push(this.sm, this.hm, gm);
    // 바닥에 번지는 빛
    this.fm = new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, blending: T.AdditiveBlending, uniforms: { uGl: cols, uGk: gu.uGk }, vertexShader: 'attribute vec4 gw; varying vec4 g; varying float r; void main(){ g = gw; r = length(position.xz); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec4 g; varying float r; uniform vec3 uGl[4]; uniform float uGk; void main(){ vec4 k = g * g * 2.; gl_FragColor = vec4((uGl[0] * k.x + uGl[1] * k.y + uGl[2] * k.z + uGl[3] * k.w) * uGk * .075 * smoothstep(2.6, 1.7, r), 1.); }' }); const f = this.mesh('floor', this.fm, this, false); f.receiveShadow = false; f.renderOrder = 0.5; this.ground([[0, 0, 0.36, 0.36, 0.42, 0.85]]); this.t = 0; this.glow('#ff2a10', 1.5);
  }
  // 색과 세기(그려질 밝기). what 을 빼면 모두, 'ring0'~'ring3' 'rings' 'screen' 'lamp' 로 따로
  glow(col, k = 1, what) { const c = G0.set(col).multiplyScalar(k), on = n => !what || what === n; for (let i = 0; i < 4; i++) if (on('ring' + i) || what === 'rings') this.gl.value[i].copy(c); if (on('screen')) this.scC.copy(c).multiplyScalar(what ? 1 : 0.55); if (on('lamp')) this.lampC.copy(c).multiplyScalar(what ? 1 : 0.8); return this; }
  // s.v: 꺼진 만큼 0~1(화면의 줄이 잦아든다)
  update(dt, s = {}) { this.t += dt; this.sm.uniforms.uT.value = this.t; if (s.v !== undefined) this.sm.uniforms.uV.value = s.v; this.amb.tick(dt, this.getWorldPosition(v1).add(v0.set(0, 1.2, 0)), 1); const a = this.amb.raw; this.lampM.uniforms.uA.value.setRGB(a[2].r, a[2].g, a[2].b); this.near(dt); this.coarse(dt, 8); const c = this.world?.view?.cam; if (c) { this.updateWorldMatrix(true, false); this.worldToLocal(this.gu.uEyeO.value.setFromMatrixPosition(c.matrixWorld)); } }
}
const G0 = new T.Color();
export async function heartMachine(world) { const g = new Heart(world, await load('heart')); g.amb.measure(g.getWorldPosition(V()).add(V(0, 1.2, 0))); return g; }

// 운반 상자의 결: 나무 널(나뭇결은 널의 길이 쪽), 거친 합성수지, 스펀지의 숨구멍
const CASE = { color: `{ float gm = vB4.w; if (kd(9.)) { vec3 k = gm < .015 ? vec3(7., 90., 90.) : gm < .045 ? vec3(90., 7., 90.) : vec3(90., 90., 7.); float a = fb3(vOP * k + 3.), b = fb3(vOP * k * vec3(3.1) + 11.), d = fb3(vOP * 5.); vec3 c = pow(vCl, vec3(2.2)); c *= mix(.66, 1.18, a) * mix(.82, 1.12, b); c = mix(c, vec3(.155, .150, .138) * mix(.6, 1.2, a), .35 + .35 * smoothstep(.4, .7, d)); c = mix(c, vec3(.030, .024, .017), smoothstep(.60, .78, fb3(vOP * 9. + 4.)) * .55 + smoothstep(.09, .0, vOP.y) * .45); c *= mix(.66, 1., smoothstep(.30, .42, a)); diffuseColor.rgb = c; }
  if (kd(2.)) { float n = fb3(vOP * 21.), m = fb3(vOP * 88.); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 1.7 + .012, gCav * .55 + smoothstep(.60, .74, n * .6 + m * .4) * .30); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.092, .080, .060), smoothstep(.40, .85, fb3(vOP * 7.) * .6 + n * .4) * (.08 + .22 * smoothstep(.5, .95, vON.y))); }
  if (kd(10.)) { float px = length(fwidth(vOP)), k = 1. - smoothstep(.0004, .0016, px), p = fb3(vOP * 1500.), q = fb3(vOP * 420.); diffuseColor.rgb *= mix(1., mix(.45, 1.35, smoothstep(.30, .62, p)) * mix(.8, 1.1, q), k); diffuseColor.rgb *= mix(.80, 1.12, fb3(vOP * 16.)); } }`, rough: '\nif (kd(2.)) roughnessFactor = clamp(vRM.x + .06 + (fb3(vOP * 30.) - .5) * .10 - gCav * .1, .3, 1.); if (kd(9.)) roughnessFactor = .9;' };
// 군용 운반 상자. 원점은 땅, 앞이 +z. open() 하면 뚜껑이 열린다. 시계는 seat 마디의 자리와 방향에 놓는다
class Case extends Craft {
  constructor(world, D) { super(world, D); this.nodes(); const A = this.amb; this.rad = 0.78; this.top = D.j.top; this.mesh('body', skin(A.add(this), { ...CASE, key: 'k', fine: 1.6 })); this.mesh('crate', this.children.at(-1).material); this.mesh('lid', skin(A.add(this.lid), { ...CASE, key: 'k', fine: 1.6 }), this.lid); this.op = 0; this.u = 0; this.seat.rotation.y = Math.PI; this.ground([[0, 0, 0.44, 0.28, 0.30, 0.85]]); }
  open(now) { this.op = 1; if (now) this.lift(1); return this; }
  close(now) { this.op = 0; if (now) this.lift(0); return this; }
  lift(u) { this.u = u; const e = u < 1 ? 1 - (1 - u) ** 3 : 1; this.lid.rotation.x = -1.85 * e - 0.05 * Math.sin(Math.min(1, Math.max(0, (u - 0.75) / 0.25)) * Math.PI) * (1 - u) * 4; }
  update(dt) { const g = this.op ? 1 : 0; if (this.u !== g) this.lift(clamp(this.u + (Math.sign(g - this.u) * dt) / 0.9, 0, 1)); this.amb.tick(dt, this.getWorldPosition(v1).add(v0.set(0, 1.1, 0)), 1); this.amb.turn(); this.near(dt); this.coarse(dt, 5); }
}
export async function transitCase(world) { const g = new Case(world, await load('case')); g.amb.measure(g.getWorldPosition(V()).add(V(0, 1.1, 0))); return g; }
// 문에 붙이는 틀(겉모양뿐). 원점은 틀 가운데, 문 쪽이 -z, 보는 쪽이 +z. led 가 작은 등: light(세기, 색)
class Charge extends Craft {
  constructor(world, D) { super(world, D); this.nodes(); this.mesh('charge', skin(this.amb.add(this), { fine: 2 })); this.lc = new T.Color(0, 0, 0); this.lm = new T.ShaderMaterial({ uniforms: { uC: { value: this.lc } }, vertexShader: 'varying vec3 vN, vV; void main(){ vec4 m = modelViewMatrix * vec4(position, 1.); vN = normalMatrix * normal; vV = -m.xyz; gl_Position = projectionMatrix * m; }', fragmentShader: 'varying vec3 vN, vV; uniform vec3 uC; void main(){ float f = clamp(dot(normalize(vN), normalize(vV)), 0., 1.); gl_FragColor = vec4(uC * (.4 + .8 * f) + vec3(.035, .006, .005) * (.4 + f), 1.); }' }); this.mesh('led', this.lm, this.led, false); }
  light(k = 1, col = '#ff2a12') { this.lc.set(col).multiplyScalar(k); return this; }
  update(dt) { this.amb.tick(dt, this.getWorldPosition(v1).addScaledVector(this.getWorldDirection(v0), 0.7), 1); this.amb.turn(); }
}
export async function doorCharge(world) { const g = new Charge(world, await load('charge')); g.amb.measure(g.getWorldPosition(V()).addScaledVector(g.getWorldDirection(V()), 0.7)); return g; }
