// 한 화면을 그리는 순서: 그림자 → 세상 → 하늘 → 입자 → 빛 번짐 → 색 보정
import * as M from './math.js';
import { gl, ext, init, program, use, set, tex, target, free, bindTex, draw, quad, stat, mesh, ready } from './gl.js';
import * as SH from './shaders.js';
export const ROWS = 64, WIDE = 96;
export const QUAL = {
  low: { px: 0.62, ms: 0, sh: 1024, st: 2048, rays: 0, part: 0.55, aa: 0, sharp: 0.35, maxpx: 1.3e6 },
  mid: { px: 0.9, ms: 2, sh: 1536, st: 4096, rays: 0.7, part: 0.8, aa: 0, sharp: 0.25, maxpx: 2.1e6 },
  high: { px: 1, ms: 4, sh: 2048, st: 4096, rays: 1, part: 1, aa: 0, sharp: 0, maxpx: 3.8e6 },
};
const MAXP = 1800;
export class Renderer {
  constructor(canvas) {
    this.cv = canvas; if (!init(canvas)) throw new Error('WebGL2'); if (!ext.float && !ext.half) throw new Error('HDR');
    this.fmt = ext.float ? 'rgb11' : 'rgba16'; const P = (n, v, f, d = '') => program(n, v, f, d);
    this.p = { st: P('static', SH.WORLD_V, SH.WORLD_F, '#define STATIC\n'), sk: P('skin', SH.WORLD_V, SH.WORLD_F, '#define SKIN\n'), skl: P('skline', SH.WORLD_V, SH.LINE_F, '#define SKIN\n#define LINE\n'), tn: P('toon', SH.TOON_V, SH.TOON_F), tnl: P('toonline', SH.TOON_V, SH.TOON_F, '#define LINE\n'), dtn: P('dtoon', SH.TOON_V, SH.DEPTH_F), ins: P('inst', SH.WORLD_V, SH.WORLD_F, '#define INST\n'), dst: P('dst', SH.WORLD_V, SH.DEPTH_F, '#define STATIC\n'), dsk: P('dsk', SH.WORLD_V, SH.DEPTH_F, '#define SKIN\n'), dins: P('dins', SH.WORLD_V, SH.DEPTH_F, '#define INST\n'), sky: P('sky', SH.SKY_V, SH.SKY_F), part: P('part', SH.PART_V, SH.PART_F), rib: P('rib', SH.RIB_V, SH.RIB_F), down: P('down', SH.POST_V, SH.DOWN_F), up: P('up', SH.POST_V, SH.UP_F), fin: P('fin', SH.POST_V, SH.FINAL_F) };
    this.bones = new Float32Array(ROWS * WIDE * 4); this.boneTex = tex(WIDE, ROWS, 'rgba32', { near: true });
    this.sun = M.norm([-0.36, 0.5, 0.86]); this.sunCol = [9.5, 5.2, 2.5]; this.fog = [0.0105, 0.16, 0.62]; this.wet = 0.55;
    this.key = null; this.tone = [0.42, 0.085, 1.0, 0.35]; this.line = 1.5; this.stat = []; this.batches = []; this.insts = []; this.lights = []; this.ribs = []; this.time = 0; this.scale = 1; this.auto = 1; this.box = null; this.dirty = true;
    this.post = { flash: [1, 1, 1, 0], hurt: 0, slow: 0, rad: 0, bloom: 0.17 }; this.grade = [1.22, 1.16, 0.16, 0.74]; this.tint = [0.86, 0.94, 1.18];
    // 입자 버퍼: 위치·크기, 색, 늘림·회전, 종류
    this.pa = new Float32Array(MAXP * 16); this.pn = 0; this.pvao = gl.createVertexArray(); this.pbuf = gl.createBuffer(); gl.bindVertexArray(this.pvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.pbuf); gl.bufferData(gl.ARRAY_BUFFER, this.pa.byteLength, gl.DYNAMIC_DRAW); for (let i = 0; i < 4; i++) { gl.enableVertexAttribArray(8 + i); gl.vertexAttribPointer(8 + i, 4, gl.FLOAT, false, 64, i * 16); gl.vertexAttribDivisor(8 + i, 1); }
    this.ra = new Float32Array(9000 * 10); this.rn = 0; this.rvao = gl.createVertexArray(); this.rbuf = gl.createBuffer(); gl.bindVertexArray(this.rvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.rbuf); gl.bufferData(gl.ARRAY_BUFFER, this.ra.byteLength, gl.DYNAMIC_DRAW); [[0, 4, 0], [2, 2, 16], [3, 4, 24]].forEach(([l, n, o]) => { gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, 40, o); }); gl.bindVertexArray(null);
    this.ds = target(8, 8, null, 'd16');
  }
  setQuality(name) { this.qname = name; this.q = QUAL[name]; this.dirty = true; this.staticDone = false; free(this.dyn); free(this.sts); this.dyn = target(this.q.sh, this.q.sh, null, 'd16'); this.sts = target(this.q.st, this.q.st, null, ext.name.includes('Swift') ? 'd16' : 'd24'); this.resize(true); }
  resize(force) {
    const dpr = Math.min(window.devicePixelRatio || 1, 2), w = Math.max(64, Math.round(this.cv.clientWidth * dpr)), h = Math.max(64, Math.round(this.cv.clientHeight * dpr)); if (this.cv.width !== w || this.cv.height !== h) { this.cv.width = w; this.cv.height = h; force = true; }
    let s = this.q.px * this.auto; const px = w * h * s * s; if (px > this.q.maxpx) s *= Math.sqrt(this.q.maxpx / px); const W = Math.max(64, Math.round((w * s) / 8) * 8), H = Math.max(64, Math.round((h * s) / 8) * 8); if (!force && this.W === W && this.H === H) return;
    this.W = W; this.H = H; this.scale = W / w; free(this.main); free(this.ms); free(this.fx); this.bl?.forEach(free); const ms = this.q.ms ? Math.min(this.q.ms, gl.getParameter(gl.MAX_SAMPLES)) : 0;
    this.main = target(W, H, this.fmt, 'd24'); this.ms = ms ? target(W, H, this.fmt, 'd24', ms) : null; if (this.ms && !this.ms.ok) { free(this.ms); this.ms = null; free(this.main); this.main = target(W, H, this.fmt, 'd24'); }
    this.bl = []; let a = W, b = H; for (let i = 0; i < 5; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.bl.push(target(a, b, this.fmt)); }
  }
  setSky(img) { this.sky = tex(img.width, img.height, 'rgba8', { mips: true, repeat: 'x' }); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); }
  setTiles(img, n) { // 한 줄에 [밝기 | 가로 기울기 | 세로 기울기 | 거칠기]로 놓인 그림을 층마다 한 장으로 합친다
    const s = img.width / 4, t = gl.createTexture(), A = gl.TEXTURE_2D_ARRAY; gl.bindTexture(A, t); gl.texStorage3D(A, Math.log2(s) + 1, gl.RGBA8, s, s, n); const c = document.createElement('canvas'); c.width = s * 4; c.height = s; const g = c.getContext('2d', { willReadFrequently: true }), o = new Uint8Array(s * s * 4);
    for (let i = 0; i < n; i++) { g.drawImage(img, 0, i * s, s * 4, s, 0, 0, s * 4, s); const d = g.getImageData(0, 0, s * 4, s).data; for (let y = 0, k = 0; y < s; y++) for (let x = 0; x < s; x++) for (let j = 0; j < 4; j++) o[k++] = d[(y * s * 4 + x + j * s) * 4]; gl.texSubImage3D(A, 0, 0, 0, i, s, s, 1, gl.RGBA, gl.UNSIGNED_BYTE, o); }
    gl.generateMipmap(A); gl.texParameteri(A, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(A, gl.TEXTURE_WRAP_S, gl.REPEAT); gl.texParameteri(A, gl.TEXTURE_WRAP_T, gl.REPEAT); if (ext.aniso) gl.texParameterf(A, ext.aniso.TEXTURE_MAX_ANISOTROPY_EXT, 4); this.tiles = t;
  }
  atlas(img) { const t = tex(img.width, img.height, 'rgba8', { mips: true }); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, img); gl.generateMipmap(gl.TEXTURE_2D); if (ext.aniso) gl.texParameterf(gl.TEXTURE_2D, ext.aniso.TEXTURE_MAX_ANISOTROPY_EXT, 4); return t; }
  addStatic(info, a) { const m = mesh(info, a); this.stat.push(m); this.staticDone = false; return m; }
  addInst(info, a, cap) { const m = mesh(info, a), o = { m, n: 0, a: new Float32Array(cap * 12), b: gl.createBuffer(), cap }; gl.bindVertexArray(m.v); gl.bindBuffer(gl.ARRAY_BUFFER, o.b); gl.bufferData(gl.ARRAY_BUFFER, o.a.byteLength, gl.DYNAMIC_DRAW); for (let i = 0; i < 3; i++) { gl.enableVertexAttribArray(8 + i); gl.vertexAttribPointer(8 + i, 4, gl.FLOAT, false, 48, i * 16); gl.vertexAttribDivisor(8 + i, 1); } gl.bindVertexArray(null); this.insts.push(o); return o; }
  common(p) { set(p, 'uCam', this.eye); set(p, 'uSun', this.sun); set(p, 'uSunCol', this.sunCol); set(p, 'uTime', this.time); set(p, 'uNear', this.near ?? 0); set(p, 'uSky', 0); set(p, 'uTex', 1); set(p, 'uSh0', 2); set(p, 'uSh1', 3); set(p, 'uBones', 4); set(p, 'uM0', this.m0); set(p, 'uM1', this.m1); set(p, 'uLP', this.lp); set(p, 'uLC', this.lc); set(p, 'uFog', this.fog); set(p, 'uShPx', [1 / this.q.st, 1 / this.q.sh]); set(p, 'uFx', this.qname === 'low' && this.noDyn ? 0 : 1); set(p, 'uWet', this.wet); set(p, 'uVP', this.vp); set(p, 'uKey', this.key ?? this.sun); set(p, 'uAmb', this.amb ?? [0, 0, 0]); set(p, 'uTone', this.tone); set(p, 'uLine', [(this.line * 2) / this.cv.height / this.proj[5], 0.011]); }
  // 움직이지 않는 것들의 그림자는 한 번만 그려 둔다
  staticShadow() {
    const b = this.box, L = this.sun, c = [(b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2], V = M.look(M.add(c, L, 200), c, [0, 1, 0]), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < 8; i++) { const q = M.apply(V, [b[i & 1 ? 3 : 0], b[i & 2 ? 4 : 1], b[i & 4 ? 5 : 2]]); for (let j = 0; j < 3; j++) { lo[j] = Math.min(lo[j], q[j]); hi[j] = Math.max(hi[j], q[j]); } }
    this.m0 = M.mul(M.ortho(lo[0], hi[0], lo[1], hi[1], -hi[2] - 5, -lo[2] + 5), V); gl.bindFramebuffer(gl.FRAMEBUFFER, this.sts.f); gl.viewport(0, 0, this.q.st, this.q.st); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(2, 3); const p = use(this.p.dst); set(p, 'uVP', this.m0); for (const m of this.stat) if (!m.hide && !m.noShadow) { set(p, 'uBox', m.box); draw(m); } gl.disable(gl.POLYGON_OFFSET_FILL); this.staticDone = true;
  }
  dynShadow(c, r) {
    const L = this.sun, V0 = M.look([L[0] * 60, L[1] * 60, L[2] * 60], [0, 0, 0]), q = M.apply(V0, c), s = (r * 2) / this.q.sh, x = Math.round(q[0] / s) * s, y = Math.round(q[1] / s) * s; this.m1 = M.mul(M.ortho(x - r, x + r, y - r, y + r, -q[2] - 45, -q[2] + 45), V0);
    gl.bindFramebuffer(gl.FRAMEBUFFER, this.dyn.f); gl.viewport(0, 0, this.q.sh, this.q.sh); gl.clear(gl.DEPTH_BUFFER_BIT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.5, 2);
    let p = use(this.p.dsk); set(p, 'uVP', this.m1); set(p, 'uBones', 4); for (const b of this.batches) if (b.n && b.m && !b.noShadow) { const q = b.lo ?? b.m; set(p, 'uBox', q.box); set(p, 'uRow', b.row); draw(q, undefined, 0, b.n); }
    p = use(this.p.dtn); set(p, 'uVP', this.m1); set(p, 'uBones', 4); for (const b of this.batches) if (b.n && b.skin && !b.noShadow) { const q = b.skinLo ?? b.skin; set(p, 'uBox', q.box); set(p, 'uRow', b.row); draw(q, undefined, 0, b.n); }
    p = use(this.p.dins); set(p, 'uVP', this.m1); for (const b of this.insts) if (b.n && !b.noShadow) { set(p, 'uBox', b.m.box); draw(b.m, undefined, 0, b.n); } gl.disable(gl.POLYGON_OFFSET_FILL);
  }
  // 입자 하나를 이번 화면에 추가. a<1이면 빛나는 쪽, a=1이면 가리는 쪽
  put(k, x, y, z, s, r, g, b, a, sx = 0, sy = 0, sz = 0, rot = 0, flat = 0, seed = 0) { if (this.pn >= MAXP) return; const o = this.pn++ * 16, p = this.pa; p[o] = x; p[o + 1] = y; p[o + 2] = z; p[o + 3] = s; p[o + 4] = r; p[o + 5] = g; p[o + 6] = b; p[o + 7] = a; p[o + 8] = sx; p[o + 9] = sy; p[o + 10] = sz; p[o + 11] = rot; p[o + 12] = k; p[o + 13] = flat; p[o + 14] = seed; }
  // 띠: 양쪽 점 목록 [[a,b],...]
  ribbon(L, col, alpha, v0 = 0, v1 = 1) { const p = this.ra; let q = null; const n = L.length; for (let i = 0; i < n - 1; i++) { if (this.rn > 8990) return; const A = L[i], C = L[i + 1], s = i / (n - 1), t = (i + 1) / (n - 1); for (const [P, u, v] of [[A[0], s, v0], [A[1], s, v1], [C[0], t, v0], [C[0], t, v0], [A[1], s, v1], [C[1], t, v1]]) { const o = this.rn++ * 10; p[o] = P[0]; p[o + 1] = P[1]; p[o + 2] = P[2]; p[o + 3] = 1; p[o + 4] = u; p[o + 5] = v; p[o + 6] = col[0]; p[o + 7] = col[1]; p[o + 8] = col[2]; p[o + 9] = alpha; } } }
  camera(eye, at, fov, roll = 0) { this.eye = eye; const a = this.W / this.H, f = M.norm(M.sub(at, eye)), up = roll ? M.qrot(M.qaxis(f, roll), [0, 1, 0]) : [0, 1, 0]; this.view = M.look(eye, at, up); this.proj = M.persp(fov, a, 0.12, 420); this.vp = M.mul(this.proj, this.view); this.fwd = f; this.right = [this.view[0], this.view[4], this.view[8]]; this.upv = [this.view[1], this.view[5], this.view[9]]; }
  seen(b) { const m = this.vp, [x0, y0, z0, x1, y1, z1] = b; for (let k = 0; k < 6; k++) { const s = k & 1 ? -1 : 1, r = k >> 1, A = m[3] + s * m[r], B = m[7] + s * m[4 + r], C = m[11] + s * m[8 + r], D = m[15] + s * m[12 + r]; if (A * (A > 0 ? x1 : x0) + B * (B > 0 ? y1 : y0) + C * (C > 0 ? z1 : z0) + D < 0) return false; } return true; }
  frame(focus, radius = 16) {
    stat.calls = stat.tris = 0; this.resize(); if (!this.staticDone && this.box) this.staticShadow();
    const rows = this.rows | 0; bindTex(4, this.boneTex); if (rows) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, WIDE, rows, gl.RGBA, gl.FLOAT, this.bones); for (const b of this.insts) if (b.n) { gl.bindBuffer(gl.ARRAY_BUFFER, b.b); gl.bufferSubData(gl.ARRAY_BUFFER, 0, b.a, 0, b.n * 12); }
    gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.depthFunc(gl.LEQUAL); gl.disable(gl.CULL_FACE); this.dynShadow(focus, radius);
    // 가까운 불빛 여섯 개만 쓴다
    this.lp = new Float32Array(24); this.lc = new Float32Array(24); const near = this.lights.filter(l => l.k > 0.01).sort((a, b) => a.pri - b.pri || M.len(M.sub(a.p, focus)) - a.r - M.len(M.sub(b.p, focus)) + b.r).slice(0, 6); near.forEach((l, i) => { this.lp.set([...l.p, l.r], i * 4); this.lc.set([l.c[0] * l.k, l.c[1] * l.k, l.c[2] * l.k, 0], i * 4); });
    const T = this.ms ?? this.main; gl.bindFramebuffer(gl.FRAMEBUFFER, T.f); gl.viewport(0, 0, this.W, this.H); gl.clear(gl.DEPTH_BUFFER_BIT); bindTex(0, this.sky); bindTex(1, this.tiles, gl.TEXTURE_2D_ARRAY); bindTex(2, this.sts.d); bindTex(3, this.dyn.d); bindTex(4, this.boneTex);
    let p = use(this.p.sk); this.common(p); for (const b of this.batches) if (b.n && b.m) { set(p, 'uBox', b.m.box); set(p, 'uRow', b.row); draw(b.m, undefined, 0, b.n); }
    if (this.batches.some(b => b.skin)) { if (this.ms) gl.enable(gl.SAMPLE_ALPHA_TO_COVERAGE); p = use(this.p.tn); this.common(p); set(p, 'uAtlas', 5); for (const b of this.batches) if (b.n && b.skin) { bindTex(5, b.skin.tex); set(p, 'uLining', b.skin.lining); set(p, 'uBox', b.skin.box); set(p, 'uRow', b.row); draw(b.skin, undefined, 0, b.n); } gl.disable(gl.SAMPLE_ALPHA_TO_COVERAGE); }
    if (this.line) { gl.enable(gl.CULL_FACE); gl.cullFace(gl.FRONT); p = use(this.p.skl); this.common(p); for (const b of this.batches) if (b.n && b.m && !b.far) { set(p, 'uBox', b.m.box); set(p, 'uRow', b.row); draw(b.m, undefined, 0, b.n); } p = use(this.p.tnl); this.common(p); set(p, 'uAtlas', 5); for (const b of this.batches) if (b.n && b.skin && !b.far) { bindTex(5, b.skin.tex); set(p, 'uBox', b.skin.box); set(p, 'uRow', b.row); draw(b.skin, undefined, 0, b.n); } gl.disable(gl.CULL_FACE); }
    p = use(this.p.ins); this.common(p); for (const b of this.insts) if (b.n) { set(p, 'uBox', b.m.box); draw(b.m, undefined, 0, b.n); }
    p = use(this.p.st); this.common(p); for (const m of this.stat) { if (m.hide) continue; set(p, 'uBox', m.box); if (!m.chunks) { draw(m); continue; } let a = -1, n = 0; for (const c of m.chunks) { if (this.seen(c.b)) { if (a >= 0 && a + n === c.a) n += c.n; else { if (a >= 0) draw(m, n, a); a = c.a; n = c.n; } } } if (a >= 0) draw(m, n, a); }
    p = use(this.p.sky); this.common(p); set(p, 'uIVP', M.invert(this.vp)); set(p, 'uDisc', this.disc ?? 0.115); gl.depthMask(false); quad();
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    if (this.rn) { p = use(this.p.rib); set(p, 'uVP', this.vp); set(p, 'uTex', 1); set(p, 'uTime', this.time); gl.bindVertexArray(this.rvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.rbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.ra, 0, this.rn * 10); gl.drawArrays(gl.TRIANGLES, 0, this.rn); stat.calls++; }
    if (this.pn) { p = use(this.p.part); set(p, 'uVP', this.vp); set(p, 'uCam', this.eye); set(p, 'uR', this.right); set(p, 'uU', this.upv); set(p, 'uTime', this.time); set(p, 'uTex', 1); gl.bindVertexArray(this.pvao); gl.bindBuffer(gl.ARRAY_BUFFER, this.pbuf); gl.bufferSubData(gl.ARRAY_BUFFER, 0, this.pa, 0, this.pn * 16); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, this.pn); stat.calls++; }
    gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST); this.partN = this.pn; this.pn = this.rn = 0;
    if (this.ms) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.ms.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.main.f); gl.blitFramebuffer(0, 0, this.W, this.H, 0, 0, this.W, this.H, gl.COLOR_BUFFER_BIT, gl.NEAREST); }
    // 연출 때 초점: 깊이를 읽을 수 있게 옮겨 둔다
    const dof = this.dof && this.dof[0] > 0.02 && this.qname !== 'low'; if (dof && this.ms) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.ms.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, this.main.f); gl.blitFramebuffer(0, 0, this.W, this.H, 0, 0, this.W, this.H, gl.DEPTH_BUFFER_BIT, gl.NEAREST); } if (this.ms) { gl.bindFramebuffer(gl.READ_FRAMEBUFFER, this.ms.f); gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]); }
    p = use(this.p.down); set(p, 'uT', 0); let src = this.main; this.bl.forEach((b, i) => { gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.viewport(0, 0, b.w, b.h); bindTex(0, src.c); set(p, 'uPx', [1 / src.w, 1 / src.h]); set(p, 'uK', i ? 0 : 1.15); quad(); src = b; });
    p = use(this.p.up); set(p, 'uT', 0); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); for (let i = 3; i >= 0; i--) { const a = this.bl[i + 1], b = this.bl[i]; gl.bindFramebuffer(gl.FRAMEBUFFER, b.f); gl.viewport(0, 0, b.w, b.h); bindTex(0, a.c); set(p, 'uPx', [1 / a.w, 1 / a.h]); set(p, 'uK', 0.85); quad(); } gl.disable(gl.BLEND);
    const o = this.post, s = M.apply(this.vp, M.add(this.eye, this.sun, 100)); p = use(this.p.fin); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); bindTex(0, this.main.c); bindTex(1, this.bl[0].c); set(p, 'uT', 0); set(p, 'uB', 1); set(p, 'uD', 2); bindTex(2, this.main.d); set(p, 'uDof', dof ? [this.dof[0] * this.H / 1080, this.dof[1]] : [0, 1]); set(p, 'uPx', [1 / this.W, 1 / this.H]); set(p, 'uTime', this.time); set(p, 'uFlash', o.flash); set(p, 'uHurt', o.hurt); set(p, 'uSlow', o.slow); set(p, 'uRad', o.rad); set(p, 'uBloom', o.bloom); set(p, 'uGrade', this.grade); set(p, 'uTint', this.tint); set(p, 'uAA', this.ms ? 0 : this.q.aa); set(p, 'uSharp', this.scale < 0.95 ? this.q.sharp : 0);
    const vis = s[3] > 0 ? M.clamp(1.6 - Math.max(Math.abs(s[0] / s[3]), Math.abs(s[1] / s[3]))) : 0; set(p, 'uSunS', [(s[0] / s[3]) * 0.5 + 0.5, (s[1] / s[3]) * 0.5 + 0.5]); set(p, 'uRays', this.q.rays * vis * 0.16); quad(); this.calls = stat.calls; this.tris = stat.tris;
  }
}
export { ready };
