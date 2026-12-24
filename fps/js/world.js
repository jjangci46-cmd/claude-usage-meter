// 폐창고: 미리 계산한 간접광 + 실시간 햇빛. 소품은 스캔한 모형을 겹쳐 그린다(인스턴싱)
import * as T from 'three'; import { tex } from './gun.js'; import { Tris, Nav } from './solid.js';
const inflate = async b64 => { const r = atob(b64), u = new Uint8Array(r.length); for (let i = 0; i < r.length; i++) u[i] = r.charCodeAt(i); return new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
const CH = T.ShaderChunk, rep = (s, a, b) => { if (!s.includes(a)) throw Error('셰이더에서 못 찾음: ' + a.slice(0, 60)); return s.replace(a, b); };
export const SUN = { color: new T.Color(1, 0.9, 0.76), E: 13 };

// 모든 재질이 함께 쓰는 조각: 구운 빛, 상자 모양 방에 맞춘 반사, 정적 그림자 × 움직이는 그림자
const LIGHT_MAPS = rep(rep(CH.lights_fragment_maps, 'irradiance += getIBLIrradiance( geometryNormal );', 'irradiance += bakedIrr;'), 'radiance += iblRadiance;', 'radiance += iblRadiance * bakedSpec;');
const ENV = rep(CH.envmap_physical_pars_fragment, 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );\n\t\t\tvec4', 'reflectVec = boxed( transformDirectionByInverseViewMatrix( reflectVec, viewMatrix ) );\n\t\t\tvec4');
const DIRS = rep(CH.lights_fragment_begin, 'directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;', `directionalLightShadow.shadowRadius, vDirectionalShadowCoord[ i ] ) : 1.0;
		#if UNROLLED_LOOP_INDEX == 0 && NUM_DIR_LIGHT_SHADOWS > 1
		directLight.color *= receiveShadow ? getShadow( directionalShadowMap[ 1 ], directionalLightShadows[ 1 ].shadowMapSize, 1., directionalLightShadows[ 1 ].shadowBias, directionalLightShadows[ 1 ].shadowRadius, vDirectionalShadowCoord[ 1 ] ) : 1.0;
		#endif`);
const PARS = `vec3 bakedIrr = vec3(0.); float bakedSpec = 1.; varying vec3 vWP; uniform vec3 uBoxA, uBoxB, uBoxC;
vec3 boxed(vec3 r){ vec3 a = (uBoxB - vWP) / r, b = (uBoxA - vWP) / r, m = max(a, b); float d = min(min(m.x, m.y), m.z); return normalize(vWP + r * max(d, .1) - uBoxC); }
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float vno(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + 1.), f.x), f.y); } float fbm(vec2 p){ float a = 0., w = .5; for (int i = 0; i < 4; i++){ a += vno(p) * w; p = p * 2.03 + 17.1; w *= .5; } return a / .9375; }`;
export const BOX = { uBoxA: { value: new T.Vector3(-12.9, 0, -46) }, uBoxB: { value: new T.Vector3(12.9, 7, 0) }, uBoxC: { value: new T.Vector3(0, 2.4, -21) } };
const WVS = 'vec4 wpos = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nwpos = instanceMatrix * wpos;\n#endif\nvWP = (modelMatrix * wpos).xyz;';
export function patch(m, o) {
  m.onBeforeCompile = s => { Object.assign(s.uniforms, BOX, o.uniforms || {}); let f = s.fragmentShader, v = s.vertexShader;
    v = rep(v, '#include <common>', '#include <common>\nvarying vec3 vWP;\n' + (o.vPars || '')); v = rep(v, '#include <project_vertex>', '#include <project_vertex>\n' + WVS + (o.vMain || '')); f = rep(f, '#include <common>', '#include <common>\n' + PARS + (o.pars || '')); f = rep(f, '#include <envmap_physical_pars_fragment>', ENV); f = rep(f, '#include <lights_fragment_begin>', (o.baked || '') + '\n' + DIRS); f = rep(f, '#include <lights_fragment_maps>', LIGHT_MAPS); if (o.color) f = rep(f, '#include <map_fragment>', '#include <map_fragment>\n' + o.color); if (o.rough) f = rep(f, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + o.rough); if (o.normal) f = rep(f, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + o.normal); s.fragmentShader = f; s.vertexShader = v; o.more?.(s); };
  m.customProgramCacheKey = () => o.key; return m;
}
// 울퉁불퉁한 면은 간접광도 다르게 받는다. 천창이 있는 위쪽을 주된 방향으로 본다
const BUMP = `{ vec3 up = normalize((viewMatrix * vec4(.0, 1., .0, 0.)).xyz); vec3 dv = normal - nonPerturbedNormal; float side = abs(dot(nonPerturbedNormal, up)); vec3 dom = normalize(up + nonPerturbedNormal * .6); bakedIrr *= clamp(1. + dot(dv, dom) * 1.3, .35, 1.7); }`;
const SPEC = 'bakedSpec = clamp(dot(bakedIrr, vec3(.3, .6, .1)) / uRef, .02, 2.2);';

// 재질마다: [무늬 한 장의 크기(m), 밝기 맞춤, 거칠기 배수, 금속성]
const TILE = { floor: [2.6, 2.05, 1.0, 0], block: [2.4, 1.62, 1, 0], iron: [1.5, 1.7, 1.0, 0.35], steel: [1.3, 1.55, 1.0, 0.1], plaster: [2.5, 1.0, 1, 0], shutter: [2.2, 1.15, 0.8, 0.45], contain: [2.0, 1.9, 1.35, 0.1], wood: [0.9, 1.5, 1, 0], pipe: [1.3, 1.9, 0.9, 0.55], trim: [2.0, 0.75, 1, 0], ground: [3.0, 1.9, 1, 0] };
const SRC = { pipe: 'steel' };
const EXTRA = {
  floor: { color: `{ vec2 p = vWP.xz; float a = fbm(p * .33), b = fbm(p * 1.9 + 9.), c = fbm(p * 7.); diffuseColor.rgb *= mix(.60, 1.22, smoothstep(.22, .74, a * .65 + b * .35)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.74, .66, .55), smoothstep(.55, .72, fbm(p * .7 + 40.)) * .7);
      float ln = min(abs(abs(p.x) - 4.55), 9.); ln = min(ln, abs(p.x) < 4.6 ? abs(p.y + 20.6) : 9.); float pa = (1. - smoothstep(.046, .054, ln)) * smoothstep(.40, .56, b * .55 + c * .45); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.46, .30, .035) * (.6 + c * .7), pa * .82);
      float tr = fbm(vec2(p.x * 2.6, p.y * .16)); diffuseColor.rgb *= 1. - .32 * smoothstep(.52, .68, tr) * (1. - smoothstep(2.4, 3.6, abs(p.x)));
      gWet = smoothstep(.605, .70, fbm(p * .30 + vec2(3.7, 11.2)) + (c - .5) * .05); diffuseColor.rgb *= mix(1., .42, gWet); gPud = smoothstep(.655, .705, fbm(p * .30 + vec2(3.7, 11.2)) + (c - .5) * .03); }`, rough: 'roughnessFactor = clamp(roughnessFactor * 1.05 + (vno(vWP.xz * 1.3) - .5) * .18, .2, 1.); roughnessFactor = mix(roughnessFactor, .24, gWet * .75); roughnessFactor = mix(roughnessFactor, .045, gPud);', normal: 'normal = normalize(mix(normal, nonPerturbedNormal, gPud * .97));', pars: 'float gWet = 0., gPud = 0.;' },
  block: { color: `{ vec2 p = abs(vWN.x) > .5 ? vWP.zy : vWP.xy; float d = fbm(p * vec2(.55, .9)), s = fbm(vec2(p.x * 2.4, p.y * .22 + 5.)); diffuseColor.rgb *= mix(.68, 1.14, d); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.42, .38, .31), smoothstep(.55, .75, s) * .65); diffuseColor.rgb *= mix(.45, 1., smoothstep(.0, .55, vWP.y + (d - .5) * .5)); }` },
  iron: { color: `{ vec2 p = abs(vWN.x) > .5 ? vWP.zy : abs(vWN.y) > .5 ? vWP.zx : vWP.xy; float r = fbm(vec2(p.x * 1.5, p.y * .3) + 30.); diffuseColor.rgb *= mix(.72, 1.18, fbm(p * .5)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.17, .075, .03), smoothstep(.60, .78, r) * .75); }` },
  plaster: { color: `{ vec2 p = abs(vWN.x) > .5 ? vWP.zy : vWP.xy; float d = fbm(p * .9), s = fbm(vec2(p.x * 3., p.y * .3)); diffuseColor.rgb *= mix(.74, 1.08, d); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.50, .47, .40), smoothstep(.56, .74, s) * .6); diffuseColor.rgb *= mix(.55, 1., smoothstep(.0, .4, vWP.y + (d - .5) * .4)); if (abs(vWN.y) < .5 && vWP.y < 1.12) diffuseColor.rgb *= vec3(.47, .60, .54); }` },
  trim: { color: 'diffuseColor.rgb *= mix(.6, 1.1, fbm(vec2(vWP.x + vWP.z, vWP.y) * 1.4));' }, ground: { color: 'diffuseColor.rgb *= mix(.8, 1.2, fbm(vWP.xz * .8));' }, wood: { color: 'diffuseColor.rgb *= mix(.55, 1.15, vno(vWP.xz * 3.7 + vWP.y * 9.));' }, pipe: { color: 'diffuseColor.rgb = vec3(dot(diffuseColor.rgb, vec3(.4, .5, .1))) * vec3(1., .98, .93);' },
};

export class World extends T.Group {
  static async load(view, o = {}) {
    const j = await (await fetch('data/stage.json')).json(), B = await inflate(j.gz), w = new World(); await w.build(view, j, B, o); return w;
  }
  async build(view, j, B, o) {
    this.j = j; this.view = view; const at = (C, [p, n]) => new C(B, p, n), big = o.big || 1024, small = o.small || 512, an = o.aniso || 8, wait = [], T_ = (u, s, mx) => { const p = tex(u, s, an, mx); wait.push(p); return p; };
    const geo = m => { const p = at(Uint16Array, m.p), P = new Float32Array(p.length), q = at(Uint16Array, m.uv), U = new Float32Array(q.length); for (let i = 0; i < P.length; i++) P[i] = (p[i] / 65535) * m.k + m.lo[i % 3]; for (let i = 0; i < U.length; i++) U[i] = (q[i] / 65535) * m.uk + m.ul[i & 1]; return { P, U, N: at(Int16Array, m.n), I: at(m.w === 2 ? Uint16Array : Uint32Array, m.ix), U2: m.u2 && at(Uint16Array, m.u2) }; };
    const attrs = (g, G) => { g.setAttribute('position', G.aP ||= new T.BufferAttribute(G.P, 3)); g.setAttribute('normal', G.aN ||= new T.BufferAttribute(G.N, 3, true)); g.setAttribute('uv', G.aU ||= new T.BufferAttribute(G.U, 2)); if (G.U2) g.setAttribute('uv1', G.a2 ||= new T.BufferAttribute(G.U2, 2, true)); return g; };
    const lm = await T_('data/stage/light.webp', true); lm.channel = 1; lm.wrapS = lm.wrapT = T.ClampToEdgeWrapping; lm.anisotropy = 4; const uRef = { value: 0.30 }, K = { value: j.lmk * Math.PI }, base = { uLM: { value: lm }, uLK: K, uRef };
    // 건물
    const A = geo(j.arch); this.solids = [{ t: new Tris(A.P, this.opaque(A, j.arch.groups)), kind: 'arch', mats: j.arch.groups }]; this.arch = [];
    for (const [n, s, c] of j.arch.groups) {
      const g = attrs(new T.BufferGeometry(), A); g.setIndex(new T.BufferAttribute(A.I.subarray(s, s + c), 1)); g.computeBoundingSphere(); let m;
      if (n === 'glass' || n === 'skyglass') { m = new T.MeshBasicMaterial({ color: '#fff', side: T.DoubleSide }); const sky = n === 'skyglass'; m.onBeforeCompile = q => { q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWP;').replace('#include <project_vertex>', '#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.)).xyz;'); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\n' + PARS.replace(/uniform vec3 uBox[^;]*;|vec3 boxed[^}]*}/g, '')).replace('#include <map_fragment>', sky ? 'float d = fbm(vWP.xz * vec2(.9, 2.2)) * .6 + fbm(vWP.xz * 6.) * .4; diffuseColor.rgb = vec3(.92, .97, 1.) * mix(1.1, 3.4, smoothstep(.2, .8, d)); diffuseColor.rgb *= 1. - .35 * step(.86, abs(fract(vWP.z * 7.) - .5) * 2.);' : 'vec2 p = vWP.zy; float d = fbm(p * 1.6) * .5 + fbm(p * 7.) * .5; float pane = vno(floor(vec2(p.x / .7, (p.y - 3.5) / .9)) * 13.7); diffuseColor.rgb = vec3(.80, .92, 1.) * mix(.9, 3.1, smoothstep(.15, .85, d * .7 + pane * .4));'); }; }
      else { const t = TILE[n] || [1.5, 1, 1, 0], f = SRC[n] || n, [b, nm, or] = await Promise.all([T_(`data/tile/${f}_base.webp`, true), T_(`data/tile/${f}_normal.webp`, false), T_(`data/tile/${f}_orm.webp`, false)]), e = EXTRA[n] || {};
        const cl = q => { const c = q.clone(); c.repeat.set(1 / t[0], 1 / t[0]); c.needsUpdate = true; return c; }; m = new T.MeshStandardMaterial({ map: cl(b), normalMap: cl(nm), roughnessMap: cl(or), aoMap: cl(or), roughness: t[2], metalness: t[3], color: new T.Color(t[1], t[1], t[1]), side: T.FrontSide, shadowSide: T.DoubleSide, normalScale: new T.Vector2(1, 1) }); m.aoMapIntensity = 0.8;
        patch(m, { key: 'arch-' + n, uniforms: base, vPars: 'varying vec2 vLM; varying vec3 vWN;\n#ifndef USE_UV1\nattribute vec2 uv1;\n#endif', vMain: '\nvLM = uv1; vWN = normal;', pars: 'varying vec2 vLM; varying vec3 vWN; uniform sampler2D uLM; uniform float uLK, uRef;' + (e.pars || ''), color: e.color, rough: e.rough, normal: e.normal, baked: `bakedIrr = texture2D(uLM, vLM).rgb * uLK; ${BUMP} ${SPEC}` }); }
      const o2 = new T.Mesh(g, m); o2.name = n; o2.receiveShadow = true; o2.castShadow = !/glass/.test(n); o2.matrixAutoUpdate = false; this.add(o2); this.arch.push(o2);
    }
    // 소품
    const L = j.light, pt = new T.DataTexture(at(Uint8Array, L.d).slice(), L.w, L.h, T.RGBAFormat); pt.needsUpdate = true; const uP = { uPL: { value: pt }, uLK: K, uRef }; this.props = [];
    for (const n in j.props) {
      const m = j.props[n], G = geo(m), num = m.at.length / 16, dims = m.hi_.map((v, i) => v - m.lo_[i]), mx = Math.max(...dims) > 0.75 ? big : small, inv = [];
      for (let i = 0; i < num; i++) inv.push(new T.Matrix4().fromArray(m.at, i * 16)); const tri = new Tris(G.P, G.I); inv.forEach((M, i) => { const box = new T.Box3(new T.Vector3(...m.lo_), new T.Vector3(...m.hi_)).applyMatrix4(M); this.solids.push({ t: tri, kind: 'prop', name: n, M, W: M.clone().invert(), s: M.getMaxScaleOnAxis(), box, i }); });
      for (const [t, s, c, e = {}] of m.mats) {
        const [b, nm, or, em] = await Promise.all([t.base && T_(`data/stage/${t.base}.webp`, true, mx), t.normal && T_(`data/stage/${t.normal}.webp`, false, mx), t.orm && T_(`data/stage/${t.orm}.webp`, false, mx >> 1), t.emi && T_(`data/stage/${t.emi}.webp`, true, 256)]);
        const q = new T.MeshStandardMaterial({ map: b || null, normalMap: nm || null, roughnessMap: or || null, metalnessMap: or || null, aoMap: or || null, roughness: 1, metalness: or ? e.m ?? 1 : 0, side: T.DoubleSide }); if (e.c) q.color.setRGB(...e.c); if (e.g) { q.transparent = true; q.opacity = 0.22; q.roughness = 0.1; } if (em) { q.emissiveMap = em; q.emissive = new T.Color(1, 0.88, 0.70); q.emissiveIntensity = 9; } const g = attrs(new T.BufferGeometry(), G); g.setIndex(new T.BufferAttribute(G.I.subarray(s, s + c), 1));
        patch(q, { key: 'prop' + (em ? 'e' : ''), uniforms: { ...uP, uRow: { value: m.row }, uN: { value: m.v } }, vPars: 'attribute float iId; uniform sampler2D uPL; uniform int uRow, uN; varying vec3 vPL;', vMain: '\n{ int k = uRow + int(iId + .5) * uN + gl_VertexID; vec3 c = texelFetch(uPL, ivec2(k % 1024, k / 1024), 0).rgb; vPL = mix(c / 12.92, pow((c + .055) / 1.055, vec3(2.4)), step(.04045, c)); }', pars: 'varying vec3 vPL; uniform float uLK, uRef;', baked: `bakedIrr = vPL * uLK; ${BUMP} ${SPEC}` });
        const I = new T.InstancedMesh(g, q, num); inv.forEach((M, i) => I.setMatrixAt(i, M)); I.frustumCulled = false; g.setAttribute('iId', new T.InstancedBufferAttribute(Float32Array.from({ length: num }, (_, i) => i), 1)); I.userData.all = inv.map(M => ({ M, s: new T.Box3(new T.Vector3(...m.lo_), new T.Vector3(...m.hi_)).applyMatrix4(M).getBoundingSphere(new T.Sphere()) })); I.castShadow = I.receiveShadow = true; I.name = n; this.add(I); this.props.push(I);
      }
    }
    // 그림자 오차로 벽 밑에 빛이 새지 않게, 벽 바깥 15cm 에 그림자만 드리우는 껍데기를 세운다
    const sm = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: T.DoubleSide, shadowSide: T.DoubleSide }), sh = (w, h, x, y, z, ry) => { const o = new T.Mesh(new T.PlaneGeometry(w, h), sm); o.position.set(x, y, z); o.rotation.y = ry; o.castShadow = true; o.frustumCulled = false; this.add(o); this.arch.push(o); };
    for (const e of [-1, 1]) { sh(47, 3.98, e * 13.16, 1.49, -23, Math.PI / 2); sh(47, 1.1, e * 13.16, 6.0, -23, Math.PI / 2); sh(10.4, 7, e * 8.1, 3, -46.2, 0); sh(27, 7, 0, 3, 0.16, 0); } sh(6, 5.6, 0, 3.7, -46.3, 0);
    // 빛 측정점, 걷는 자리
    this.pr = { x: j.probe.x, y: j.probe.y, z: j.probe.z, d: at(Float32Array, j.probe.d) }; this.nav = new Nav(j.nav, at(Uint8Array, j.nav.d), at(Uint8Array, j.nav.top)); await Promise.all(wait);
    // 해: 멈춘 것의 그림자는 한 번만, 움직이는 것의 그림자는 매번
    const d = new T.Vector3(...j.sun).normalize(); this.sunDir = d; const mk = (sz, on) => { const s = new T.DirectionalLight(SUN.color, on ? SUN.E : 1e-6); s.castShadow = true; s.position.copy(d).multiplyScalar(-40).add(new T.Vector3(0, 3, -23)); s.target.position.set(0, 3, -23); const c = s.shadow.camera; c.near = 1; c.far = 90; s.shadow.mapSize.set(sz, sz); this.add(s, s.target); return s; };
    const s = (this.sun = mk(o.shadow || 4096, true)); s.updateMatrixWorld(); s.target.updateMatrixWorld(); const cam = s.shadow.camera; cam.position.copy(s.position); cam.lookAt(s.target.position); cam.updateMatrixWorld(); const v = new T.Vector3(), lo = [1e9, 1e9], hi = [-1e9, -1e9], inv = cam.matrixWorld.clone().invert(); for (const x of [-13.4, 13.4]) for (const y of [0, 8.6]) for (const z of [0.3, -47]) { v.set(x, y, z).applyMatrix4(inv); lo[0] = Math.min(lo[0], v.x); hi[0] = Math.max(hi[0], v.x); lo[1] = Math.min(lo[1], v.y); hi[1] = Math.max(hi[1], v.y); }
    Object.assign(cam, { left: lo[0], right: hi[0], bottom: lo[1], top: hi[1] }); cam.updateProjectionMatrix(); s.shadow.bias = -0.0004; s.shadow.normalBias = 0.012; s.shadow.radius = 2.6; s.shadow.autoUpdate = false; s.shadow.needsUpdate = true;
    const m = (this.sun2 = mk(o.shadow2 || 2048, false)); Object.assign(m.shadow.camera, { left: lo[0], right: hi[0], bottom: lo[1], top: hi[1] }); m.shadow.camera.updateProjectionMatrix(); m.shadow.bias = -0.0012; m.shadow.radius = 2; this.fresh = 2;
    view.scene.background = new T.Color(2.6, 3.0, 3.4); return this;
  }
  opaque(G, groups) { const n = groups.filter(g => !/glass/.test(g[0])).reduce((a, g) => a + g[2], 0), I = new Uint32Array(n); let k = 0; this.triMat = []; for (const [m, s, c] of groups) if (!/glass/.test(m)) { this.triMat.push([k / 3, m]); I.set(G.I.subarray(s, s + c), k); k += c; } return I; }
  // 화면에 걸리는 소품만 앞으로 모아 그린다
  cull(fr) { if (this.fresh > 0) return; for (const I of this.props) { const id = I.geometry.attributes.iId; let n = 0; I.userData.all.forEach((a, i) => { if (fr.intersectsSphere(a.s)) { I.setMatrixAt(n, a.M); id.setX(n++, i); } }); I.count = n; I.visible = n > 0; if (n) I.instanceMatrix.needsUpdate = id.needsUpdate = true; } }
  // 방 한가운데서 여섯 면을 찍어 반사에 쓴다
  probe(view, size = 256) { const r = view.r, rt = new T.WebGLCubeRenderTarget(size, { type: T.HalfFloatType, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }), c = new T.CubeCamera(0.1, 100, rt); c.position.copy(BOX.uBoxC.value); view.scene.environment = null; c.update(r, view.scene); const p = new T.PMREMGenerator(r), e = p.fromCubemap(rt.texture).texture; view.scene.environment = e; view.gun.environment = e; c.update(r, view.scene); const e2 = p.fromCubemap(rt.texture).texture; view.scene.environment = e2; view.gun.environment = e2; e.dispose(); rt.dispose(); p.dispose(); return e2; }
  // 멈춘 것의 그림자를 한 번 그린 뒤에는 더 이상 그리지 않는다
  settle(view) { if (this.fresh > 0 && --this.fresh === 0) { for (const o of [...this.arch, ...this.props]) o.castShadow = false; } }
  // 그 자리의 여섯 방향 밝기
  ambient(p, out) { const P = this.pr, idx = (a, v) => { let i = 0; const up = a[1] > a[0]; while (i < a.length - 2 && (up ? v > a[i + 1] : v < a[i + 1])) i++; return [i, Math.max(0, Math.min(1, (v - a[i]) / (a[i + 1] - a[i])))]; }, [i, a] = idx(P.x, p.x), [j, b] = idx(P.y, p.y), [k, c] = idx(P.z, p.z), X = P.x.length, Z = P.z.length; for (let f = 0; f < 6; f++) { let r = 0, g = 0, l = 0; for (let q = 0; q < 8; q++) { const w = (q & 1 ? a : 1 - a) * (q & 2 ? b : 1 - b) * (q & 4 ? c : 1 - c); if (!w) continue; const s = (((j + (q >> 1 & 1)) * Z + k + (q >> 2)) * X + i + (q & 1)) * 18 + f * 3; r += P.d[s] * w; g += P.d[s + 1] * w; l += P.d[s + 2] * w; } out[f].set(r, g, l).multiplyScalar(Math.PI); } return out; }
  // 광선: { d, n, name, mat }
  ray(o, d, max = 200, r = {}) { r.d = max; r.s = null; for (const s of this.solids) { let h; if (s.kind === 'arch') { h = s.t.hit(o.x, o.y, o.z, d.x, d.y, d.z, r.d); if (h < r.d) { r.d = h; r.s = s; (r.n ||= new T.Vector3()).set(s.t.nx, s.t.ny, s.t.nz); let m = ''; for (const [k, n] of this.triMat) if (s.t.tri >= k) m = n; r.mat = m; } }
      else { if (!boxHit(s.box, o, d, r.d)) continue; a1.copy(o).applyMatrix4(s.W); a2.copy(d).transformDirection(s.W); h = s.t.hit(a1.x, a1.y, a1.z, a2.x, a2.y, a2.z, r.d / s.s) * s.s; if (h < r.d) { r.d = h; r.s = s; (r.n ||= new T.Vector3()).set(s.t.nx, s.t.ny, s.t.nz).transformDirection(s.M); r.mat = PMAT(s.name); } } } return r.s ? r : null; }
  sunlit(p) { a3.copy(this.sunDir).negate(); return !this.ray(p, a3, 60, RR); }
}
const a1 = new T.Vector3(), a2 = new T.Vector3(), a3 = new T.Vector3(), RR = {}, PMAT = n => (/wood|military/.test(n) ? 'wood' : /card/.test(n) ? 'card' : /barrier/.test(n) ? 'block' : /tyre|plastic/.test(n) ? 'rubber' : 'steel');
function boxHit(b, o, d, max) { let t0 = 0, t1 = max; for (const k of ['x', 'y', 'z']) { const i = 1 / (d[k] || 1e-9); let a = (b.min[k] - o[k]) * i, c = (b.max[k] - o[k]) * i; if (a > c) [a, c] = [c, a]; if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1) return false; } return true; }
