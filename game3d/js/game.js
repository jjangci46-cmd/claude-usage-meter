// 모두가 함께 쓰는 상태와 시간
export const G = { prints: [], time: 0, stop: 0, slow: 1, slowT: 0, foes: [], hero: null, giant: null, cut: false, clips: null, meshes: {}, diff: 1, shots: [], waves: [], zones: [], ghosts: [], inv: null, ch: 1, spam: 0, fade: 0, set: { quality: 'auto', sens: 1, vol: 0.8, shake: true, inv: false } };
export const hitstop = t => { G.stop = Math.max(G.stop, t); };
export const slowmo = (k, t) => { G.slow = k; G.slowT = t; };
export const DMG_IN = [0.5, 1, 1.5], DMG_OUT = [1.35, 1, 0.9];
