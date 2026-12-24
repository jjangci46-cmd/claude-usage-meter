// 키보드와 마우스. 누른 순간은 잠깐 기억해 두어(입력 저장) 동작이 끝나자마자 이어지게 한다
import { clamp } from './math.js';
// 바꿀 수 있는 글쇠: [동작, 이름, 처음 글쇠의 이름, 처음 글쇠]
export const BIND = [['dodge', '회피', '스페이스', 'Space'], ['guard', '막기, 쳐 내기', 'Q', 'KeyQ'], ['gun', '단검 던지기', 'R', 'KeyR'], ['claw', '유령 걸음', 'E', 'KeyE'], ['potion', '물약', 'C', 'KeyC'], ['memory', '이름 적기', 'F', 'KeyF'], ['use', '고스트 부르기', 'G', 'KeyG'], ['rage', '명부 개방', 'V', 'KeyV'], ['next', '칼 바꿔 쥐기', 'T', 'KeyT'], ['lock', '적 고정', 'Tab', 'Tab'], ['run', '달리기', 'Shift', 'ShiftLeft'], ['s1', '기술 하나', '1', 'Digit1'], ['s2', '기술 둘', '2', 'Digit2'], ['s3', '기술 셋', '3', 'Digit3'], ['bag', '명부', 'I', 'KeyI']];
const NAMES = { Space: '스페이스', Tab: 'Tab', ShiftLeft: 'Shift', ShiftRight: '오른쪽 Shift', CapsLock: 'Caps', Backquote: '`', Mouse3: '옆 버튼 뒤', Mouse4: '옆 버튼 앞', Comma: ',', Period: '.', Slash: '/', Semicolon: ';', Quote: '’', BracketLeft: '[', BracketRight: ']', Minus: '-', Equal: '=', Backslash: '￦' }, keyName = c => NAMES[c] ?? c.replace(/^(Key|Digit)/, '').replace(/^Numpad/, '숫자판 ');
const FIXED = ['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Escape', 'Enter', 'KeyX', 'F5', 'F11', 'F12'];
const MAP = { KeyW: 'up', ArrowUp: 'up', KeyS: 'down', ArrowDown: 'down', KeyA: 'left', ArrowLeft: 'left', KeyD: 'right', ArrowRight: 'right', Space: 'dodge', ShiftLeft: 'run', ShiftRight: 'run', KeyQ: 'guard', KeyE: 'claw', KeyF: 'memory', KeyC: 'potion', KeyR: 'gun', Digit1: 's1', Digit2: 's2', Digit3: 's3', KeyI: 'bag', KeyG: 'use', KeyV: 'rage', KeyT: 'next', Tab: 'lock', KeyJ: 'atk', KeyK: 'heavy', Enter: 'ok', Mouse3: 'guard', Mouse4: 'dodge' };
let M = { ...MAP }, own = {};
export const In = {
  held: {}, buf: {}, long: {}, mx: 0, my: 0, locked: false, sens: 1, inv: 1, on: false, any: 0, edge: 0, free: false,
  // 글쇠 바꾸기. own 은 {동작: 글쇠}. 이미 쓰던 동작과는 서로 맞바꾼다
  setKeys(o) { own = { ...o }; M = { ...MAP }; for (const [a, c] of Object.entries(own)) { const d = BIND.find(b => b[0] === a); if (!d || FIXED.includes(c)) continue; for (const k of Object.keys(M)) if (M[k] === a && !k.startsWith('Mouse')) delete M[k]; } for (const [a, c] of Object.entries(own)) if (!FIXED.includes(c)) M[c] = a; },
  codeOf(a) { return own[a] ?? BIND.find(b => b[0] === a)[3]; }, keyOf(a) { return keyName(this.codeOf(a)); },
  bind(a, c) { if (FIXED.includes(c)) return false; const old = this.codeOf(a), b = BIND.find(q => q[0] !== a && this.codeOf(q[0]) === c); const o = { ...own, [a]: c }; if (b) o[b[0]] = old; for (const k of Object.keys(o)) if (o[k] === BIND.find(q => q[0] === k)?.[3]) delete o[k]; this.setKeys(o); return own; },
  // 처음 글쇠 이름('Q')을 지금 글쇠 이름으로
  name(t) { const b = BIND.find(q => q[2] === t); return b ? this.keyOf(b[0]) : t; },
  init(cv, h) {
    this.cv = cv; this.h = h;
    addEventListener('keydown', e => { if (this.capture) { e.preventDefault(); if (!e.repeat) this.capture(e.code); return; } if (e.ctrlKey || e.metaKey || e.altKey) return; if (e.code === 'Escape') { h.esc(); return; } const a = M[e.code]; if (a === 'bag' && !e.repeat) { h.bag?.(); return; } if (!a || !this.on) return; e.preventDefault(); if (e.repeat) return; this.press(a); });
    for (const n of ['mousedown', 'mouseup', 'auxclick']) addEventListener(n, e => { if (e.button > 2) { e.preventDefault(); if (n === 'mousedown' && this.capture) this.capture('Mouse' + e.button); } });
    addEventListener('keyup', e => { const a = M[e.code]; if (a) this.held[a] = false; });
    cv.addEventListener('mousedown', e => { if (!this.on) return; e.preventDefault(); if (!this.locked && !this.free) { this.grab(); if (!this.tried) return; } const a = e.button > 2 ? M['Mouse' + e.button] : e.button === 0 ? 'atk' : e.button === 2 ? 'heavy' : 'lock'; if (a) this.press(a); });
    addEventListener('mouseup', e => { this.held[e.button > 2 ? M['Mouse' + e.button] : e.button === 0 ? 'atk' : e.button === 2 ? 'heavy' : 'lock'] = false; }); addEventListener('contextmenu', e => e.preventDefault());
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
