// 처음 하는 사람을 위한 안내: 사격장에서 하나씩 직접 해 보면 다음으로 넘어간다
import * as T from 'three'; const $ = id => document.getElementById(id), V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), txt = q => (typeof q[0] === 'function' ? q[0]() : q[0]);
export class Guide {
  constructor(G) { this.G = G; this.on = false; }
  // 단계: 할 말, 다 했나(s 는 그 단계 동안 쌓는 것)
  steps() {
    const G = this.G, k = a => G.kb.of(a), p = G.pl, hold = (s, ok, dt, n) => (s.h = ok ? (s.h || 0) + dt : 0) >= n, seen = (s, re) => { const a = G.arms.act; if (a && re.test(a.k)) s.a = 1; return s.a && !(a && re.test(a.k)); };
    return [
      [`${k('KeyW')} ${k('KeyA')} ${k('KeyS')} ${k('KeyD')} 로 걸어 본다`, (s, dt) => (s.d = (s.d || 0) + p.speed * dt) > 5], [`${k('ShiftLeft')} 를 누른 채 앞으로 달린다`, (s, dt) => hold(s, p.speed > 5, dt, 0.7)], [`${k('KeyC')} 를 눌러 앉는다. 달리다 누르면 미끄러진다`, (s, dt) => hold(s, p.crouch > 0.7, dt, 0.5)], ['오른쪽 단추를 누르고 겨눈다', (s, dt) => hold(s, G.arms.aim > 0.9, dt, 0.5)],
      ['겨눈 채 왼쪽 단추로 표적 셋을 맞힌다', s => { s.h0 ??= G.st.hits; s.n = Math.min(3, G.st.hits - s.h0); return s.n >= 3; }, s => `${s.n || 0}/3`], [`${k('KeyR')} 로 다시 채운다`, s => seen(s, /reload|shells/)], [`${k('Digit2')} 나 휠로 권총을 꺼낸다`, s => { s.i ??= G.arms.i; return G.arms.i !== s.i && !G.arms.act; }], [`${k('KeyQ')} 와 ${k('KeyE')} 로 몸을 내밀어 본다`, s => { if (p.lean < -0.7) s.l = 1; if (p.lean > 0.7) s.r = 1; return s.l && s.r; }],
      [`${k('KeyG')} 로 수류탄을 던진다. ${k('Digit3')} 으로 종류를 바꾼다`, s => seen(s, /throw/)], [`${k('KeyV')} 로 칼을 휘두른다`, s => seen(s, /stab/)], [`낮은 엄폐물 앞에서 ${k('Space')} 를 누르면 뛰어넘는다. 한 번 뛰어 본다`, s => { if (p.vt || !p.ground) s.j = 1; return s.j && p.ground && !p.vt; }], [`${k('KeyF')} 로 총을 살펴본다. 떨어진 총 줍기, 폭탄 해체, 분대원 일으키기도 ${k('KeyF')} 다`, s => { if (G.arms.act?.k === 'look') s.f = (s.f || 0) + 1; return s.f > 40; }],
      // 되감기: 적 하나에게 일부러 쓰러지고, 되감긴 뒤 그 적을 먼저 막아 지난 나를 살린다
      [() => `이제 「되감기」다. 앞에 적이 하나 나온다. ${this.fail ? '지난 내가 쓰러졌으니 한 번 더 한다. ' : ''}이번에는 쏘지 말고 그냥 맞는다`, (s, dt) => this.trap(s, dt)],
      [`10초 전으로 돌아왔다. 푸른 테두리가 방금 전의 나다. 붉은 표시의 적을 먼저 쓰러뜨려 지난 나를 살린다`, s => { s.n0 ??= G.rew.saved; if (G.rew.saved > s.n0) return true; if (!G.rew.loop && G.mode === 'play' && (s.w = (s.w || 0) + 1) > 30) { this.fail = 1; this.tidy(); this.i--; this.s = {}; this.draw(); } return false; }],
      [`살려 낸 지난 나는 끝까지 함께 싸운다. 죽지 않아도 ${k('KeyZ')} 를 누르고 있으면 되감는다. 한 번 해 본다`, s => { if (s.u === undefined) { s.u = G.rew.used; G.rew.max = G.rew.n = 1; G.rew.hud(); } return G.rew.used > s.u && G.mode === 'play'; }],
    ];
  }
  // 앞쪽 트인 자리에 적을 하나 세우고, 3초 뒤에는 반드시 쓰러지게 한다
  trap(s, dt) {
    const G = this.G, p = G.pl; if (G.rew.loop) return true; if (!s.p) { s.p = G.squad.arm(['ak', G.arms.W[0].gid, G.arms.w.gid]).then(() => (s.ok = 1)); G.rew.wipe(); G.rew.max = G.rew.n = 1; G.rew.hud(); s.t = 0; return false; } if (!s.ok || G.mode !== 'play') return false; s.t += dt;
    if (!s.f) { if (s.t < 2.2) return false; const N = G.world.nav, sg = p.pos.z > -24 ? -1 : 1; let at = null; for (const d of [13, 15, 11, 17, 9]) for (const x of [1.6, -1.6, 0, 3.2, -3.2]) { if (at || N.dist(x, p.pos.z + sg * d) < 0.4 || !N.path(p.pos.x, p.pos.z, x, p.pos.z + sg * d)) continue; const e = V(x, 1.5, p.pos.z + sg * d).sub(p.eye), l = e.length(); if (!G.world.ray(p.eye, e.multiplyScalar(1 / l), l - 0.3, {})) at = [x, p.pos.z + sg * d]; } at ||= [0, p.pos.z + sg * 12]; const f = (s.f = G.add(at[0], at[1], Math.atan2(p.pos.x - at[0], p.pos.z - at[1]), { kind: 'rifle' })); f.inq = 2; f.alert = true; f.nades = 0; s.t = 0; G.snd.voice(f, 'spot'); return false; }
    const f = s.f; if (f.dead) { s.f = null; s.t = 0; G.say('이번에는 맞아야 한다. 하나 더 나온다', 2); return false; } if (f.st !== 'peek') f.peek(5); f.tg = p; f.seen.copy(p.pos); f.seenT = 0; G.shooters.add(f); if (s.t > 3.2) { p.armor = 0; G.hurt(999, f.m.pos.clone(), 'rifle', f); } return false;
  }
  // 연습이 끝나면 적과 지난 나를 치운다
  tidy() { const G = this.G; for (const f of [...G.foes, ...G.crew.L]) { f.free?.(); G.scene.remove(f.m); f.m.dispose(); } G.foes.length = 0; G.crew.L = []; G.all = []; G.shooters.clear(); G.rew.reset(); G.crew.hud(); G.pl.hp = 100; }
  start() { this.L = this.steps(); this.i = this.fail = 0; this.s = {}; this.on = true; this.wait = 0; this.draw(); $('guide').hidden = false; }
  stop() { this.on = false; $('guide').hidden = true; }
  draw() { const q = this.L[this.i]; $('gdn').textContent = q ? `${this.i + 1} / ${this.L.length}` : '다 익혔다'; $('gdt').textContent = q ? txt(q) : 'ESC 를 누르고 메인 화면으로 가서 작전을 고른다. 여기서 더 쏴 봐도 된다.'; $('gdc').textContent = q?.[2]?.(this.s) || ''; }
  update(dt) {
    if (!this.on || this.G.mode !== 'play') return; const G = this.G; if (this.wait > 0) { if ((this.wait -= dt) <= 0) { $('guide').classList.remove('ok'); this.i++; this.s = {}; this.draw(); if (!this.L[this.i]) { this.tidy(); G.rec.store.set('guide', 1); G.snd.play('beep', 0.6, 1.2); } } return; }
    const q = this.L[this.i]; if (!q) return; if (q[1](this.s, dt)) { this.wait = 0.55; $('guide').classList.add('ok'); G.snd.play('tick', 0.8, 1.35); } if (q[2]) { const c = q[2](this.s); if (c !== this.c) $('gdc').textContent = this.c = c; }
  }
}
