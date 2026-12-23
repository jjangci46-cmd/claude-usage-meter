// 기록 옮기기: 저장한 것을 모두 짧은 글(코드)로 바꾸고, 붙여 넣으면 되살린다. 앱과 브라우저, 다른 PC 사이를 오갈 때 쓴다
const KEYS = ['run', 'snaps', 'set', 'ends', 'feats', 'arena', 'rush', 'rushT', 'open', 'best', 'sbest', 'codex'], HEAD = 'LDG3:';
const pipe = async (b, S) => new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(S)).arrayBuffer());
export async function pack(store) { const o = {}; for (const k of KEYS) { const v = store.get(k); if (v !== null && v !== undefined) o[k] = v; } const b = await pipe(new TextEncoder().encode(JSON.stringify(o)), new CompressionStream('deflate-raw')); let s = ''; for (const c of b) s += String.fromCharCode(c); return HEAD + btoa(s); }
export async function unpack(t) {
  t = t.replace(/\s+/g, ''); if (!t.startsWith(HEAD)) throw new Error('머리말'); const s = atob(t.slice(HEAD.length)), b = Uint8Array.from(s, c => c.charCodeAt(0)), o = JSON.parse(new TextDecoder().decode(await pipe(b, new DecompressionStream('deflate-raw')))); if (!o || typeof o !== 'object' || Array.isArray(o)) throw new Error('모양');
  // 게임이 아는 이름만 받고, 모양이 어긋난 값은 버린다
  const R = {}, obj = v => v && typeof v === 'object' && !Array.isArray(v); for (const k of KEYS) { const v = o[k]; if (v === undefined || v === null) continue; if (['arena', 'rush', 'rushT', 'open'].includes(k) ? Number.isFinite(+v) : obj(v)) R[k] = v; } if (R.run && (!obj(R.run.inv) || !Array.isArray(R.run.inv.swords) || !(R.run.ch >= 1 && R.run.ch <= 5))) throw new Error('여정'); return R;
}
export function sheet(u, store, back) {
  const out = u.el('textarea', 'code'), inn = u.el('textarea', 'code'), msg = u.el('p', 'dim', '지금까지의 기록이 이 글 안에 모두 들어 있다. 다른 곳에서 붙여 넣으면 그대로 이어진다.'); out.readOnly = true; out.rows = inn.rows = 4; out.setAttribute('aria-label', '내 기록 코드'); inn.setAttribute('aria-label', '가져올 기록 코드'); inn.placeholder = '가져올 코드를 여기에 붙여 넣는다 (Ctrl+V)'; for (const e of [out, inn]) for (const n of ['keydown', 'keyup']) e.addEventListener(n, q => q.stopPropagation()); out.onfocus = () => out.select(); pack(store).then(t => (out.value = t)).catch(() => (msg.textContent = '이 브라우저에서는 기록을 글로 바꿀 수 없다.'));
  const copy = u.btn('내 기록 복사', '', async () => { try { await navigator.clipboard.writeText(out.value); msg.textContent = '복사했다. 옮겨 갈 곳의 이 화면에 붙여 넣으면 된다.'; } catch { out.focus(); out.select(); msg.textContent = '자동으로 복사할 수 없다. 글이 선택되어 있으니 Ctrl+C 를 누른다.'; } }, 'main'); let sure = null;
  const load = u.btn('이 코드로 바꾸기', '지금 기록은 사라진다', async () => { try { const R = await unpack(inn.value); if (sure !== inn.value) { sure = inn.value; msg.textContent = `제${R.run?.ch ?? 1}장까지의 기록이다. 한 번 더 누르면 지금 기록을 덮어쓴다.`; return; } for (const k of KEYS) store.set(k, R[k] ?? null); location.reload(); } catch { sure = null; msg.textContent = '알아볼 수 없는 코드다. 처음부터 끝까지 빠짐없이 붙여 넣었는지 살핀다.'; } });
  u.sheet('dark', u.el('h2', '', '기록 옮기기'), msg, out, u.row(copy), inn, u.row(load, u.btn('돌아간다', '', back)));
}
