// WebGL2를 짧게 쓰기 위한 도우미
export let gl = null, ext = {};
const cache = [];
export function init(canvas) {
  gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', desynchronized: false });
  if (!gl) return null;
  ext.float = gl.getExtension('EXT_color_buffer_float'); ext.half = gl.getExtension('EXT_color_buffer_half_float'); ext.lin = gl.getExtension('OES_texture_float_linear'); ext.aniso = gl.getExtension('EXT_texture_filter_anisotropic'); ext.par = gl.getExtension('KHR_parallel_shader_compile');
  const d = gl.getExtension('WEBGL_debug_renderer_info'); ext.name = d ? gl.getParameter(d.UNMASKED_RENDERER_WEBGL) : ''; return gl;
}
// 셰이더는 한꺼번에 맡겨 두고(병렬), 처음 쓸 때 결과를 확인한다
export function program(name, vs, fs, defs = '') {
  const p = gl.createProgram(), mk = (t, src) => { const s = gl.createShader(t); gl.shaderSource(s, '#version 300 es\nprecision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;\n' + defs + src); gl.compileShader(s); gl.attachShader(p, s); return s; };
  const a = mk(gl.VERTEX_SHADER, vs), b = mk(gl.FRAGMENT_SHADER, fs); ATTR.forEach((n, i) => gl.bindAttribLocation(p, i, n)); gl.linkProgram(p); const o = { p, u: null, name, a, b }; cache.push(o); return o;
}
export const ATTR = ['aPos', 'aNrm', 'aUV', 'aCol', 'aMat', 'aJnt', 'aWgt', 'aLit', 'iA', 'iB', 'iC', 'iD'];
export const ready = () => !ext.par || cache.every(o => gl.getProgramParameter(o.p, ext.par.COMPLETION_STATUS_KHR));
export function use(o) {
  if (!o.u) {
    if (!gl.getProgramParameter(o.p, gl.LINK_STATUS)) throw new Error(`셰이더 ${o.name}: ${gl.getShaderInfoLog(o.a) || ''}${gl.getShaderInfoLog(o.b) || ''}${gl.getProgramInfoLog(o.p) || ''}`);
    o.u = {}; const n = gl.getProgramParameter(o.p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(o.p, i), k = a.name.replace('[0]', ''); o.u[k] = { l: gl.getUniformLocation(o.p, a.name), t: a.type, n: a.size }; }
  }
  gl.useProgram(o.p); return o;
}
export function set(o, k, v) {
  const u = o.u[k]; if (!u) return;
  switch (u.t) {
    case gl.FLOAT: u.n > 1 ? gl.uniform1fv(u.l, v) : gl.uniform1f(u.l, v); break; case gl.FLOAT_VEC2: gl.uniform2fv(u.l, v); break; case gl.FLOAT_VEC3: gl.uniform3fv(u.l, v); break; case gl.FLOAT_VEC4: gl.uniform4fv(u.l, v); break;
    case gl.FLOAT_MAT4: gl.uniformMatrix4fv(u.l, false, v); break; default: gl.uniform1i(u.l, v);
  }
}
export function tex(w, h, fmt, o = {}) {
  const t = gl.createTexture(), T = gl.TEXTURE_2D, [i, f, y] = FMT[fmt]; gl.bindTexture(T, t); if (o.mips) gl.texStorage2D(T, Math.floor(Math.log2(Math.max(w, h))) + 1, gl[i], w, h); else gl.texImage2D(T, 0, gl[i], w, h, 0, gl[f], gl[y], o.data ?? null);
  const l = o.near ? gl.NEAREST : gl.LINEAR; gl.texParameteri(T, gl.TEXTURE_MIN_FILTER, o.mips ? gl.LINEAR_MIPMAP_LINEAR : l); gl.texParameteri(T, gl.TEXTURE_MAG_FILTER, l); const c = o.repeat ? gl.REPEAT : gl.CLAMP_TO_EDGE; gl.texParameteri(T, gl.TEXTURE_WRAP_S, c); gl.texParameteri(T, gl.TEXTURE_WRAP_T, o.repeat === 'x' ? gl.CLAMP_TO_EDGE : c);
  if (o.cmp) { gl.texParameteri(T, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(T, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL); }
  return Object.assign(t, { w, h });
}
export const FMT = { rgba8: ['RGBA8', 'RGBA', 'UNSIGNED_BYTE'], rgb11: ['R11F_G11F_B10F', 'RGB', 'UNSIGNED_INT_10F_11F_11F_REV'], rgba16: ['RGBA16F', 'RGBA', 'HALF_FLOAT'], rgba32: ['RGBA32F', 'RGBA', 'FLOAT'], d16: ['DEPTH_COMPONENT16', 'DEPTH_COMPONENT', 'UNSIGNED_SHORT'], d24: ['DEPTH_COMPONENT24', 'DEPTH_COMPONENT', 'UNSIGNED_INT'] };
export function target(w, h, color, depth, ms = 0) {
  const f = gl.createFramebuffer(), o = { f, w, h, ms }; gl.bindFramebuffer(gl.FRAMEBUFFER, f);
  if (ms) {
    const rb = (fmt, at) => { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, ms, gl[FMT[fmt][0]], w, h); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, at, gl.RENDERBUFFER, r); return r; }; o.r = [rb(color, gl.COLOR_ATTACHMENT0), rb(depth, gl.DEPTH_ATTACHMENT)];
  } else {
    if (color) { o.c = tex(w, h, color); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, o.c, 0); }
    if (depth) { o.d = tex(w, h, depth, { cmp: !color, near: !!color }); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, o.d, 0); }
    if (!color) { gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE); }
  }
  o.ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; return o;
}
export function free(o) { if (!o) return; gl.deleteFramebuffer(o.f); o.c && gl.deleteTexture(o.c); o.d && gl.deleteTexture(o.d); o.r?.forEach(r => gl.deleteRenderbuffer(r)); }
export const bindTex = (unit, t, kind) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(kind ?? gl.TEXTURE_2D, t); };

// 메시: 압축된 정수 배열을 그대로 그래픽카드에 올린다
const LAY = { pos: [0, 4, 'SHORT', true], nrm: [1, 4, 'BYTE', true], uv: [2, 2, 'SHORT', false], col: [3, 4, 'UNSIGNED_BYTE', true], mat: [4, 4, 'UNSIGNED_BYTE', true], jnt: [5, 4, 'UNSIGNED_BYTE', false, true], wgt: [6, 4, 'UNSIGNED_BYTE', true], lit: [7, 4, 'UNSIGNED_BYTE', true], mo0: [3, 4, 'BYTE', true], mo1: [4, 4, 'BYTE', true], mo2: [7, 4, 'BYTE', true], mo3: [8, 4, 'BYTE', true], mo4: [9, 4, 'BYTE', true] };
export function mesh(info, a) {
  const v = gl.createVertexArray(), bufs = []; gl.bindVertexArray(v);
  for (const k in LAY) { if (!a[k]) continue; const [i, n, t, nz, int] = LAY[k], b = gl.createBuffer(); bufs.push(b); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, a[k], gl.STATIC_DRAW); gl.enableVertexAttribArray(i); int ? gl.vertexAttribIPointer(i, n, gl[t], 0, 0) : gl.vertexAttribPointer(i, n, gl[t], nz, 0, 0); }
  const e = gl.createBuffer(); bufs.push(e); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, e); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, a.idx, gl.STATIC_DRAW); gl.bindVertexArray(null);
  return { v, bufs, n: a.idx.length, t: a.idx.BYTES_PER_ELEMENT === 2 ? gl.UNSIGNED_SHORT : gl.UNSIGNED_INT, z: a.idx.BYTES_PER_ELEMENT, box: [...info.center, info.half], chunks: info.chunks };
}
export function freeMesh(m) { for (const b of m.bufs ?? []) gl.deleteBuffer(b); gl.deleteVertexArray(m.v); }
export const stat = { calls: 0, tris: 0 };
export function draw(m, n = m.n, at = 0, inst = 0) { gl.bindVertexArray(m.v); inst ? gl.drawElementsInstanced(gl.TRIANGLES, n, m.t, at * m.z, inst) : gl.drawElements(gl.TRIANGLES, n, m.t, at * m.z); stat.calls++; stat.tris += (n / 3) * (inst || 1); }
let fsq = null;
export function quad() { fsq ??= gl.createVertexArray(); gl.bindVertexArray(fsq); gl.drawArrays(gl.TRIANGLES, 0, 3); stat.calls++; }
