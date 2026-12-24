// 이야기의 차례표: 장마다 무대, 등장인물, 빛, 시작 자리. 101~103은 균열
import { R, Stop, tickJobs, skip } from './tools.js'; import * as c1 from './c1.js'; import * as c2 from './c2.js'; import * as c3 from './c3.js'; import * as c4 from './c4.js'; import * as c5 from './c5.js'; import * as c6 from './c6.js'; import * as c7 from './c7.js'; import * as c8 from './c8.js'; import * as c9 from './c9.js'; import * as c10 from './c10.js'; import * as c11 from './c11.js'; import * as c12 from './c12.js'; import * as c13 from './c13.js'; import * as c14 from './c14.js'; import * as c15 from './c15.js'; import * as c16 from './c16.js'; import * as c17 from './c17.js'; import * as c18 from './c18.js'; import * as c19 from './c19.js'; import * as c20 from './c20.js'; import * as gate from './gate.js';
export { tickJobs, skip };
export const CH = { 1: c1.ch, 2: c2.ch, 3: c3.ch, 4: c4.ch, 5: c5.ch, 6: c6.ch, 7: c7.ch, 8: c8.ch, 9: c9.ch, 10: c10.ch, 11: c11.ch, 12: c12.ch, 13: c13.ch, 14: c14.ch, 15: c15.ch, 16: c16.ch, 17: c17.ch, 18: c18.ch, 19: c19.ch, 20: c20.ch, 101: gate.G1, 102: gate.G2, 103: gate.G3 };
// 만들어 둔 장의 차례. 아직 없는 장은 건너뛴다
export const LIST = Object.keys(CH).map(Number).filter(n => n < 100).sort((a, b) => a - b), LAST = LIST.at(-1), after = n => LIST.find(k => k > n) ?? n, GATE = 101;
// 한 장이 여러 무대를 쓰면 sets 에 적고, 저장 지점마다 at 으로 고른다
export const scene = (n, cp = 0) => { const C = CH[n], s = C.sets?.[C.at?.[cp] ?? 0]; return s ? { ...C, ...s } : C; };
export const files = (n, cp = 0) => { const C = scene(n, cp); return [`${C.dir}/level.json`, `${C.sky ?? C.dir}/sky.webp`, ...C.cast.flatMap(k => [`${k}.json`, `${k}.webp`])]; };
export const stop = () => { R.run++; }; export { Stop }; export const begin = () => { const me = ++R.run; return () => me === R.run; };
export async function play(ch, cpn) { R.run++; const me = R.run; try { await CH[ch].play(cpn); } catch (e) { if (!(e instanceof Stop)) throw e; } return me === R.run; }
export const titleShot = c7.titleShot, TITLE = 7, GRADE = gate.GRADE, NEED = gate.NEED, DEEP = gate.DEEP;
