// 처음 하는 사람을 위한 안내: 사격장에서 하나씩 직접 해 보면 다음으로 넘어간다
const $ = id => document.getElementById(id);
export class Guide {
  constructor(G) { this.G = G; this.on = false; }
  // 단계: 할 말, 다 했나(s 는 그 단계 동안 쌓는 것)
  steps() {
    const G = this.G, k = a => G.kb.of(a), p = G.pl, hold = (s, ok, dt, n) => (s.h = ok ? (s.h || 0) + dt : 0) >= n, seen = (s, re) => { const a = G.arms.act; if (a && re.test(a.k)) s.a = 1; return s.a && !(a && re.test(a.k)); };
    return [
      [`${k('KeyW')} ${k('KeyA')} ${k('KeyS')} ${k('KeyD')} 로 걸어 본다`, (s, dt) => (s.d = (s.d || 0) + p.speed * dt) > 5], [`${k('ShiftLeft')} 를 누른 채 앞으로 달린다`, (s, dt) => hold(s, p.speed > 5, dt, 0.7)], [`${k('KeyC')} 를 눌러 앉는다. 달리다 누르면 미끄러진다`, (s, dt) => hold(s, p.crouch > 0.7, dt, 0.5)], ['오른쪽 단추를 누르고 겨눈다', (s, dt) => hold(s, G.arms.aim > 0.9, dt, 0.5)],
      ['겨눈 채 왼쪽 단추로 표적 셋을 맞힌다', s => { s.h0 ??= G.st.hits; s.n = Math.min(3, G.st.hits - s.h0); return s.n >= 3; }, s => `${s.n || 0}/3`], [`${k('KeyR')} 로 다시 채운다`, s => seen(s, /reload|shells/)], [`${k('Digit2')} 나 휠로 권총을 꺼낸다`, s => { s.i ??= G.arms.i; return G.arms.i !== s.i && !G.arms.act; }], [`${k('KeyQ')} 와 ${k('KeyE')} 로 몸을 내밀어 본다`, s => { if (p.lean < -0.7) s.l = 1; if (p.lean > 0.7) s.r = 1; return s.l && s.r; }],
      [`${k('KeyG')} 로 수류탄을 던진다. ${k('Digit3')} 으로 종류를 바꾼다`, s => seen(s, /throw/)], [`${k('KeyV')} 로 칼을 휘두른다`, s => seen(s, /stab/)], [`낮은 엄폐물 앞에서 ${k('Space')} 를 누르면 뛰어넘는다. 한 번 뛰어 본다`, s => { if (p.vt || !p.ground) s.j = 1; return s.j && p.ground && !p.vt; }], [`${k('KeyF')} 로 총을 살펴본다. 떨어진 총 줍기, 폭탄 해체, 분대원 일으키기도 ${k('KeyF')} 다`, s => { if (G.arms.act?.k === 'look') s.f = (s.f || 0) + 1; return s.f > 40; }],
    ];
  }
  start() { this.L = this.steps(); this.i = 0; this.s = {}; this.on = true; this.wait = 0; this.draw(); $('guide').hidden = false; }
  stop() { this.on = false; $('guide').hidden = true; }
  draw() { const q = this.L[this.i]; $('gdn').textContent = q ? `${this.i + 1} / ${this.L.length}` : '다 익혔다'; $('gdt').textContent = q ? q[0] : 'ESC 를 누르고 메인 화면으로 가서 작전을 고른다. 여기서 더 쏴 봐도 된다.'; $('gdc').textContent = q?.[2]?.(this.s) || ''; }
  update(dt) {
    if (!this.on || this.G.mode !== 'play') return; const G = this.G; if (this.wait > 0) { if ((this.wait -= dt) <= 0) { $('guide').classList.remove('ok'); this.i++; this.s = {}; this.draw(); if (!this.L[this.i]) { G.rec.store.set('guide', 1); G.snd.play('beep', 0.6, 1.2); } } return; }
    const q = this.L[this.i]; if (!q) return; if (q[1](this.s, dt)) { this.wait = 0.55; $('guide').classList.add('ok'); G.snd.play('tick', 0.8, 1.35); } if (q[2]) { const c = q[2](this.s); if (c !== this.c) $('gdc').textContent = this.c = c; }
  }
}
