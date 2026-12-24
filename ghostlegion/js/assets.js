// 자료 읽기: 압축된 묶음(.json 안의 base64)과 그림(.webp)
const T = { u1: Uint8Array, i1: Int8Array, u2: Uint16Array, i2: Int16Array, u4: Uint32Array };
// 다음 장을 미리 받아 둔다. 한 번에 하나씩, 노는 사이에
const early = new Map(), asked = new Set(); export async function ahead(L) { for (const u of L) { if (early.has(u) || asked.has(u)) continue; const p = fetch(u, { priority: 'low' }).then(r => (r.ok ? r.arrayBuffer() : null)).then(b => b && new Uint8Array(b)).catch(() => null); early.set(u, p); await p; } }
// 길이 끊기면 조금 쉬었다가 세 번까지 다시 받는다
export async function bytes(url, onByte) { for (let i = 0; ; i++) try { return await once(url, onByte); } catch (e) { if (i > 2) throw e; await new Promise(r => setTimeout(r, 500 * 2 ** i)); } }
async function once(url, onByte) {
  asked.add(url); if (early.has(url)) { const b = await early.get(url); early.delete(url); if (b) { onByte?.(b.length); return b; } }
  const r = await fetch(url); if (!r.ok) throw new Error(`${url} ${r.status}`); if (!r.body || !onByte) return new Uint8Array(await r.arrayBuffer());
  const parts = [], rd = r.body.getReader(); let n = 0; for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onByte(value.length); } const o = new Uint8Array(n); let k = 0; for (const p of parts) { o.set(p, k); k += p.length; } return o;
}
export async function pack(url, onByte) {
  const s = JSON.parse(new TextDecoder().decode(await bytes(url, onByte))).gz; let b; if (Uint8Array.fromBase64) b = Uint8Array.fromBase64(s); else { const t = atob(s); b = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) b[i] = t.charCodeAt(i); }
  b = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  const n = new DataView(b.buffer).getUint32(0, true), h = JSON.parse(new TextDecoder().decode(b.subarray(4, 4 + n))), a = {};
  for (const q of h.arrays) { // 바이트별로 모아 둔 '이웃과의 차이'를 되돌린다
    const Z = T[q.t], z = Z.BYTES_PER_ELEMENT, N = q.c * q.w, s = 4 + n + q.o, o = new Z(N);
    for (let c = 0; c < q.w; c++) { let p = 0; const m = z === 1 ? 0xff : z === 2 ? 0xffff : -1; for (let i = 0, k = s + c * q.c; i < q.c; i++, k++) { let v = b[k]; if (z > 1) { v |= b[k + N] << 8; if (z > 2) v |= (b[k + 2 * N] << 16) | (b[k + 3 * N] << 24); } p = (p + v) & m; o[i * q.w + c] = p; } }
    a[q.n] = o;
  }
  return { meta: h.meta, a };
}
export async function image(url, onByte) { return createImageBitmap(new Blob([await bytes(url, onByte)], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); }
