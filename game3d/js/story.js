// 이야기의 차례표: 장마다 무대, 등장인물, 빛, 시작 자리. 진행은 ch1.js ~ ch5.js
import { G } from './game.js'; import { Snd } from './sound.js'; import { R, Stop, tickJobs, skip, T } from './tools.js'; import * as c1 from './ch1.js'; import * as c2 from './ch2.js'; import * as c3 from './ch3.js'; import * as c4 from './ch4.js'; import * as c5 from './ch5.js'; import * as cp from './camp.js'; import * as c0 from './ch0.js'; import * as c9 from './bells.js';
export { tickJobs, skip };
export const CH = { 1: c1.ch, 2: c2.ch, 3: c3.ch, 4: c4.ch, 5: c5.ch, 6: cp.ch, 7: c5.dawn, 8: c0.ch, 9: c9.ch };
export const files = n => [`${CH[n].dir}/level.json`, `${CH[n].dir}/sky.webp`, ...CH[n].cast.flatMap(k => [`${k}.json`, `${k}.webp`])];
export const stop = () => { R.run++; }; export { Stop }; export const begin = () => { const me = ++R.run; return () => me === R.run; };
export async function play(ch, cpn) { R.run++; const me = R.run; try { await CH[ch].play(cpn); } catch (e) { if (!(e instanceof Stop)) throw e; } return me === R.run; }
export const camp = async (n, go) => { R.run++; try { await cp.play(n, go); } catch (e) { if (!(e instanceof Stop)) throw e; } }, titleShot = c1.titleShot, titleDawn = c5.titleDawn;
