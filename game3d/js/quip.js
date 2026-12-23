// 아슈카의 참견: 싸움을 지켜보다 한마디 던진다. 자주 떠들지 않고, 한 번 한 말은 다 돌 때까지 되풀이하지 않는다
import { G } from './game.js'; import { bark } from './tools.js';
const L = {
  rank: ['제법이군. 용이 봐도 부끄럽지 않아.', '그래, 그거다. 춤추듯이.', '지금 네 뒤에서 옛 용들이 박수를 친다. …농담이다.', '손이 안 떨리네. 언제부터지?'],
  spam: ['또 그거냐. 저놈들도 눈이 있다.', '같은 박자만 치면 종도 질린다. 섞어.', '오른손은 장식이냐? 강공격.', '읽혔다. 다른 걸 해.'],
  low: ['피 냄새가 네 거다. 물약.', '죽지 마라. 새 손은 싫다.', '물러나. 부끄러운 거 아니다.', '거기까지. 숨부터 쉬어.'], parry: ['소리 좋고.', '쇠가 웃는군.', '그 소리에 저쪽이 겁먹었다.'],
  evade: ['방금 건 나까지 식겁했다.', '머리카락 한 올 차이였다.', '춤이냐, 싸움이냐.'], keg: ['시원하군. 또 없나?', '사람이 만든 것 중에 제일 마음에 든다.', '저 빨간 통, 하나 챙겨 가자.'],
  exec: ['깔끔하다.', '무너진 놈은 오래 안 아프게. 좋아.'], rage: ['날개는 빌려준 거다. 돌려줘야 해.', '뜨겁지? 난 천 년을 그렇게 살았다.', '날아 본 적 없지? 나중에. 나중에 태워 주마.'], head: ['미간. 잘 배웠어.', '한 발이면 된다. 그렇지.'],
  clean: ['한 대도 안 맞았군. 얄밉게.', '먼지 하나 안 묻었네.', '이 정도면 자도 되겠다. 깨우지 마.'],
};
let at = 0, used = {}, hpAt = 0, hurtN = 0, hp0 = 0, k0 = 0;
const speak = (k, gap = 26) => { const r = G.run, h = G.hero; if (!r || r.side || G.mode !== 'play' || G.cut || !h?.gun || h.ride || h.dead || G.time < at || document.querySelector('#sub').classList.contains('on')) return; if (r.flags?.serion === false && G.ch === 5 && G.cp < 3) return; const u = (used[k] ??= []); if (u.length >= L[k].length) u.length = 0; const c = L[k].filter(t => !u.includes(t)), t = c[Math.floor(Math.random() * c.length)]; u.push(t); at = G.time + gap; bark('ashka', t); };
export const moved = id => { if (id === 'parry' && Math.random() < 0.25) speak('parry'); else if (id === 'evade' && Math.random() < 0.3) speak('evade'); else if (id === 'keg' && Math.random() < 0.6) speak('keg'); else if (id === 'exec' && Math.random() < 0.15) speak('exec'); else if (id === 'head' && Math.random() < 0.12) speak('head'); };
export const reset = () => { at = G.time + 14; hpAt = 0; hurtN = 0; hp0 = 0; k0 = G.kills ?? 0; }, cleared = () => { const n = (G.kills ?? 0) - k0; k0 = G.kills ?? 0; if (hurtN < 1 && n >= 3) setTimeout(() => speak('clean'), 900); hurtN = 0; };
export function tick(dt) { const h = G.hero; if (!h || G.mode !== 'play') return; hpAt -= dt; if (h.hp < hp0 - 1) hurtN++; hp0 = h.hp; if (h.hp > 0 && h.hp < h.max * 0.3 && hpAt <= 0) { hpAt = 40; speak('low', 18); } else if ((G.spam ?? 0) > 7) speak('spam', 34); else if (h.rank >= 5) speak('rank', 60); else if (h.rage > 0 && h.rage < 8) speak('rage', 70); }
