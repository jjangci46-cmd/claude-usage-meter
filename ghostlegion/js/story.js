// 이야기의 차례표: 장마다 무대, 등장인물, 빛, 시작 자리. 5~7은 균열
import { R, Stop, tickJobs, skip } from './tools.js'; import * as c1 from './c1.js'; import * as c2 from './c2.js'; import * as c3 from './c3.js'; import * as c4 from './c4.js'; import * as gate from './gate.js';
export { tickJobs, skip }; export const LAST = 4;
export const CH = { 1: c1.ch, 2: c2.ch, 3: c3.ch, 4: c4.ch, 5: gate.G1, 6: gate.G2, 7: gate.G3 };
export const files = n => [`${CH[n].dir}/level.json`, `${CH[n].dir}/sky.webp`, ...CH[n].cast.flatMap(k => [`${k}.json`, `${k}.webp`])];
export const stop = () => { R.run++; }; export { Stop }; export const begin = () => { const me = ++R.run; return () => me === R.run; };
export async function play(ch, cpn) { R.run++; const me = R.run; try { await CH[ch].play(cpn); } catch (e) { if (!(e instanceof Stop)) throw e; } return me === R.run; }
export const titleShot = c4.titleShot, GRADE = gate.GRADE, NEED = gate.NEED;
