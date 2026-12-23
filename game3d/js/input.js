// 키보드와 마우스. 누른 순간은 잠깐 기억해 두어(입력 저장) 동작이 끝나자마자 이어지게 한다
import { clamp } from './math.js';
const MAP = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', Space: 'dodge', ShiftLeft: 'run', ShiftRight: 'run', KeyQ: 'guard', KeyE: 'claw', KeyF: 'memory', KeyC: 'potion', KeyR: 'gun', Digit1: 's1', Digit2: 's2', Digit3: 's3', KeyI: 'bag', KeyG: 'use', KeyV: 'rage', KeyT: 'next', Tab: 'lock', KeyJ: 'atk', KeyK: 'heavy', Enter: 'ok' };
export const In = {
  held: {}, buf: {}, long: {}, mx: 0, my: 0, locked: false, sens: 1, inv: 1, on: false, any: 0, edge: 0, free: false,
  init(cv, h) {
    this.cv = cv; this.h = h;
    addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.code === 'Escape') { h.esc(); return; } const a = MAP[e.code]; if (a === 'bag' && !e.repeat) { h.bag?.(); return; } if (!a || !this.on) return; e.preventDefault(); if (e.repeat) return; this.press(a); });
    addEventListener('keyup', e => { const a = MAP[e.code]; if (a) this.held[a] = false; });
    cv.addEventListener('mousedown', e => { if (!this.on) return; e.preventDefault(); if (!this.locked && !this.free) { this.grab(); if (!this.tried) return; } this.press(e.button === 0 ? 'atk' : e.button === 2 ? 'heavy' : 'lock'); });
    addEventListener('mouseup', e => { this.held[e.button === 0 ? 'atk' : e.button === 2 ? 'heavy' : 'lock'] = false; }); addEventListener('contextmenu', e => e.preventDefault());
    addEventListener('mousemove', e => { if (!this.on) return; if (this.locked || this.free) { this.mx += clamp(e.movementX || 0, -300, 300); this.my += clamp(e.movementY || 0, -300, 300); } this.cx = e.clientX / innerWidth; });
    cv.addEventListener('wheel', e => { e.preventDefault(); if (this.on) { this.buf.swap = 0.2; this.wheel = e.deltaY < 0 ? -1 : 1; } }, { passive: false });
    document.addEventListener('pointerlockchange', () => { const l = document.pointerLockElement === cv; if (this.locked && !l && this.on && !this.releasing) h.esc(true); this.locked = l; this.releasing = false; if (l) this.free = false; });
    document.addEventListener('pointerlockerror', () => { this.free = true; }); addEventListener('blur', () => { this.held = {}; if (this.on) h.esc(true); });
  },
  // 마우스를 화면에 가둔다. 막힌 곳이면 커서가 가장자리로 갈 때 시점이 돌게 한다
  grab() { this.tried = true; try { const p = this.cv.requestPointerLock({ unadjustedMovement: true }); p?.catch?.(() => { try { const q = this.cv.requestPointerLock(); q?.catch?.(() => { this.free = true; }); } catch { this.free = true; } }); } catch { this.free = true; } },
  release() { this.releasing = true; if (document.pointerLockElement) document.exitPointerLock(); else this.releasing = false; this.held = {}; },
  press(a) { if (!this.held[a]) this.long[a] = 0; this.held[a] = true; this.buf[a] = a === 'dodge' || a === 'guard' ? 0.36 : a === 'atk' || a === 'heavy' ? 0.34 : 0.26; this.any++; },
  take(a) { if (this.buf[a] > 0) { this.buf[a] = 0; return true; } return false; },
  peek(a) { return this.buf[a] > 0; },
  tick(dt) { for (const k in this.held) if (this.held[k]) this.long[k] = (this.long[k] ?? 0) + dt; for (const k in this.buf) if (this.buf[k] > 0) this.buf[k] -= dt; this.edge = this.free && this.cx !== undefined ? (this.cx < 0.1 ? this.cx * 10 - 1 : this.cx > 0.9 ? (this.cx - 0.9) * 10 : 0) : 0; },
  look() { const r = [this.mx, this.my]; this.mx = this.my = 0; return r; },
  clear() { this.held = {}; this.buf = {}; this.mx = this.my = 0; },
  move() { const h = this.held; return [(h.left ? 1 : 0) - (h.right ? 1 : 0), (h.up ? 1 : 0) - (h.down ? 1 : 0)]; }, // x: 왼쪽 +
};
