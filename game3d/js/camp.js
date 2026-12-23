// 야영지: 장과 장 사이. 모닥불 곁에서 이야기하고, 네아에게 영혼 조각을 주고 강해진다
import { G } from './game.js'; import { Snd } from './sound.js'; import { wait, until, say, cut, npc, until2, T, hold, shot, flag, mem, choose, setFlag, gift } from './tools.js'; import { PI, yawTo, add } from './math.js';
export const ch = { name: '야영지', dir: 'camp', wait: '모닥불을 피우는 중', cast: ['mirel', 'nea'], look: { disc: 0.0593, sun: [-0.6, 0.32, 0.55], sunCol: [2.2, 2.6, 4.4], fog: [0.010, 0.14, 0.9], wet: 0, grade: [1.75, 1.14, 0.13, 0.80], tint: [1.02, 0.97, 1.04], tone: [0.42, 0.10, 1.05, 0.46], ambient: [0.02, 0.026, 0.05], amb: 'leaf' }, start: [[-2.45, -0.75, 1.3]], cps: [], play: async () => {} };
const view = t => shot([{ eye: [1.9, 1.75, 5.0], at: [-0.5, 1.0, -0.9], to: { eye: [1.2, 1.55, 4.5], at: [-0.5, 1.0, -0.9] }, t: t ?? 1e5, fov: 0.82, drift: 0.05 }]), H = f => hold([-0.55, 1.35, 0.9], [-2.4, 1.0, -0.75], f ?? 0.6), M = () => hold([0.6, 1.45, -0.4], [1.75, 1.0, -2.2], 0.62), N = () => hold([2.6, 1.55, 0.6], [3.7, 1.35, -1.2], 0.62);
const TALK = {
  2: async () => {
    if (!flag('nea')) { N(); await say('smith', '불 좀 빌릴게. 난 네아, 떠돌이 대장장이야.'); await say('smith', '너한테서 빛나는 조각이 떨어지네. 영혼 조각이지? 그걸 주면 검이든 심장이든 벼려 줄게.'); H(); await say('ashka', '총은 사양하지.'); N(); await say('smith', '…방금 총이 거절했어?'); setFlag('nea'); }
    H(); await say('ashka', '묻고 싶은 게 많은 얼굴인데.'); const c = await choose([{ t: '해를 되살릴 방법이 있어?' }, { t: '넌 왜 날 돕지?' }]); if (c === 0) await say('ashka', '북쪽 끝, 용의 무덤. 답이 있다면 거기다. 답이 마음에 들지는 장담 못 하고.'); else { await say('ashka', '돕는 게 아니야. 방아쇠는 네 쪽에 있잖아.'); await say('ashka', '…그래도 넌 쏘기 전에 숨을 참더라. 예의 있는 버릇이지.'); } await say('ren', '난 렌이야.'); await say('ashka', '알아. 단장이라는 사람이 그렇게 불렀지. 잊지 마라. 그것도 태울 수 있는 거니까.');
  },
  3: async () => {
    M(); Snd.play('lullaby'); await say('mirel', '♪ 음, 음… 음, 음음….'); H(); if (mem('song')) { await say('ren', '그 노래, 어디서 배웠어?'); M(); await say('mirel', '할아버지요. 종 치는 박자래요.'); H(); await say('ren', '우리 어머니도 불러 주셨어. 눈 오는 밤이면.'); await say('ashka', '…그건 사람이 만든 노래가 아니야. 어미 용이 알을 품을 때 부르는 노래다.'); } else { await say('ren', '예쁜 노래네. 처음 들어.'); M(); await say('mirel', '기사님… 울어요?'); H(); await say('ren', '응? 아니. …왜 이러지.'); await say('ashka', '……'); }
    M(); await say('mirel', '근데 기사님은 형제 있어요?'); H(); if (mem('face')) await say('ren', '동생이 있었어. 이안. 웃을 때 눈이 먼저 감겼지. 눈사태가 난 겨울에… 내가 늦었어.'); else { await say('ren', '있었던 것 같아. 얼굴이… 이상하네. 분명 있었는데.'); M(); await say('mirel', '괜찮아요. 저도 할아버지 얼굴 가끔 흐릿해요.'); } N(); await say('smith', flag('village') ? '오늘 밤엔 멀리 불빛이 보이네. 저 마을, 네가 깨웠다며?' : '오늘 밤은 유난히 어둡다. 저 숲 쪽 마을, 불이 하나도 없어.');
  },
  4: async () => {
    M(); await say('mirel', flag('mercy') ? '그 아저씨들, 집에 잘 갔을까요?' : '다리 옆에 있던 돌들… 무덤이었죠?'); H(); await say('ren', flag('mercy') ? '그랬으면 좋겠다.' : '…그래.'); if (flag('knew')) { await say('ashka', '가면 쓴 녀석. 네 동생이지.'); await say('ren', '죽은 줄 알았어. 십 년을.'); await say('ashka', '살아 있는 원망은 죽은 그리움보다 낫다. 만질 수는 있으니까.'); } else { await say('ashka', '그 가면 쓴 녀석 말인데.'); await say('ren', '왜, 아는 자야?'); await say('ashka', '…아니. 검이 좋더군.'); } await say('ren', mem('spring') ? '북쪽이 끝나면 고향에 들르고 싶어. 이맘때면 사과꽃이 질 텐데.' : '북쪽이 끝나면… 어디로 가지. 돌아갈 데가 있었던 것 같은데.'); N(); await say('smith', '북쪽은 춥다. 칼날에 기름 먹여 둬. 얼면 부러지니까.');
  },
  5: async () => {
    H(); if (flag('serion')) await say('ashka', '엄마가 노래를 고맙다고 하더라. 음정은 엉망이었다고도 했고.'); else { await say('ren', '아슈카. 미안해.'); await say('ashka', '……장작이나 넣어라. 추우니까.'); } M(); if (flag('village')) await say('mirel', '마을 사람들이 왔어요! 등불을 들고, 저기 줄지어서요!'); else await say('mirel', '왕도의 종은… 저 혼자서는 다 못 칠 텐데.'); H(); await say('ren', '내일이면 끝나겠지.'); await say('ashka', '무엇이 끝날지는 네가 고르는 거다.'); if (!mem('name')) { M(); await say('mirel', '근데 기사님, 이름이 뭐였죠?'); H(); await say('nameless', '……'); await say('ashka', '렌이다. 내가 기억하니까 걱정 마.'); } N(); await say('smith', '마지막이니까 외상도 받아. 살아서 갚으러 와.'); if (!G.run.flags.gift5) { setFlag('gift5'); G.inv.soul += 150; G.ui.toast('네아가 영혼 조각 150개를 쥐여 주었다'); }
  },
};
export async function play(n, go) {
  const h = G.hero, ui = G.ui; Snd.play('camp'); cut(true); h.gun = true; h.act = true; h.p = [-2.5, G.W.y(-2.5, -0.62), -0.62]; h.yaw = 1.34; h.play('sit', { force: true, fade: 0 }); G.gunAt = null; const nea = npc('nea', [3.7, 0, -1.2], -1.9, 'talk', { who: 'smith' }); if (n > 2) { const m = npc('mirel', [1.7, 0, -2.3], 0, 'sit', { who: 'mirel' }); m.yaw = -0.55; m.still = true; m.p[1] = G.W.y(1.7, -2.3) + 0.02; } nea.watch = false; view(9); G.fadeTo = 0; ui.card('', '야영지'); await until2(2.6); T.skip = false; await TALK[n]?.(); T.skip = false; ui.unsay(); view(); ui.bars_(false); document.querySelector('#skip').classList.remove('on'); Snd.play('camp');
  ui.camp(async () => { ui.close(); G.fadeTo = 1; setTimeout(() => { h.act = false; go(); }, 900); }, null); void until; void wait; void PI; void yawTo; void add; void gift;
}
