// 키 바꾸기. 게임 안에서는 늘 처음 키 이름(KeyR 이 재장전)으로 부르고, 여기서 실제로 누른 키를 그 이름으로 옮긴다
const el = (t, c, s) => { const e = document.createElement(t); if (c) e.className = c; if (s !== undefined) e.textContent = s; return e; };
export const ACT = { KeyW: '앞으로', KeyS: '뒤로', KeyA: '왼쪽으로', KeyD: '오른쪽으로', ShiftLeft: '달리기', KeyC: '앉기, 미끄러지기', Space: '점프, 뛰어넘기', KeyQ: '왼쪽으로 내밀기', KeyE: '오른쪽으로 내밀기', KeyR: '재장전', KeyF: '줍기, 문, 해체, 총 살펴보기', KeyX: '붕대', KeyV: '칼', KeyG: '던지기, 장비 쓰기', Digit3: '던질 것 고르기', Digit1: '주무장', Digit2: '보조무장', KeyB: '연발 단발', KeyT: '손전등', KeyN: '야간투시경', Tab: '목표까지 길 보기', KeyM: '작전 지도', KeyH: '분대 명령', KeyZ: '되감기 (누르고 있기)', Digit4: '정찰 무인기', Digit5: '박격포' };
const NAME = { Space: 'Space', Tab: 'Tab', ShiftLeft: 'Shift', ShiftRight: '오른쪽 Shift', AltLeft: 'Alt', AltRight: '오른쪽 Alt', CapsLock: 'Caps Lock', Enter: 'Enter', Backspace: '지우기', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', Backquote: '`', Minus: '-', Equal: '=', BracketLeft: '[', BracketRight: ']', Semicolon: ';', Quote: "'", Comma: ',', Period: '.', Slash: '/', Backslash: '\\' };
export const label = c => NAME[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, '숫자판 ');
export class Keys {
  constructor(store) { this.store = store; this.m = store.get('kb', {}); this.build(); }
  build() { this.r = {}; for (const a in ACT) this.r[this.m[a] || a] = a; }
  // 누른 키 → 게임 안의 이름. 다른 일에 넘겨준 키는 아무것도 하지 않는다
  to(c) { return this.r[c] || (ACT[c] ? null : c); }
  of(a) { return label(this.m[a] || a); }
  // 안내 글 속의 키 이름을 지금 키로 바꾼다
  tr(s) { return Object.keys(this.m).length ? s.replace(/(^|[ ,.])(Tab|Space|[A-Z])(?= (키|를|을|로|야간|손전등))/g, (x, p, k) => { const a = k.length > 1 ? k : 'Key' + k; return p + (ACT[a] ? this.of(a) : k); }) : s; }
  set(a, p) { const cur = this.m[a] || a, o = this.r[p]; if (o && o !== a) this.m[o] = cur; this.m[a] = p; for (const k in this.m) if (this.m[k] === k) delete this.m[k]; this.store.set('kb', this.m); this.build(); }
  reset() { this.m = {}; this.store.set('kb', this.m); this.build(); }
  // 목록: 칸을 누르고 새 키를 누른다. 이미 쓰는 키면 서로 바꾼다
  draw(box, note) {
    this.off?.(); note.textContent = '바꿀 칸을 누른 다음 새 키를 누른다. 이미 쓰는 키를 고르면 둘이 서로 바뀐다.'; box.replaceChildren(...Object.entries(ACT).map(([a, n]) => { const b = el('button', this.m[a] ? 'mine' : ''); b.append(el('b', '', this.of(a)), el('span', '', n)); b.onclick = () => { this.off?.(); b.classList.add('wait'); b.firstChild.textContent = '누를 키'; const f = e => { e.preventDefault(); e.stopImmediatePropagation(); if (e.code === 'Escape') return this.draw(box, note); if (/^(Control|Meta|F\d)/.test(e.code)) { note.textContent = 'Ctrl 과 F1~F12 는 브라우저가 먼저 쓴다. 다른 키를 눌러 달라.'; return; } const o = this.r[e.code]; this.set(a, e.code); this.draw(box, note); if (o && o !== a) note.textContent = `${ACT[o]} 키가 ${this.of(o)} 로 바뀌었다.`; }; addEventListener('keydown', f, true); this.off = () => { removeEventListener('keydown', f, true); this.off = null; }; }; return b; }));
  }
  stop() { this.off?.(); }
}
