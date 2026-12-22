'use strict';
/* 흐름: 구간 불러오기, 프레임 진행, 화면 배치, 입력 연결 */
{
  const view = $('#view'), app = $('#app');
  let g = view.getContext('2d'), last = 0, acc = 0, shown = '';

  window.loadLevel = i => {
    UI.clear(); clearInput(); L = LEVELS[i]();
    const r = run(); r.ch = i; r.camp = false; r.cp = clamp(r.cp, 0, L.cps.length - 1); saveMeta();
    const x = L.cps[r.cp].x; S = newScene('play'); P = newPlayer(x); P.y = Math.min(groundY(x), 180);
    for (const f of L.foes) if (f[1] > x + 60) spawn(f[0], f[1], f[2]);
    L.cps.forEach((c, k) => { if (k && !c.manual) { const p = ['beacon', c.x]; p.on = k <= r.cp; c.prop = p; L.props.push(p); } });
    if (L.start) L.start(r.cp);
    S.fade.a = 1; if (r.cp || i) fade(0, 40); S.song = L.song; Snd.combat = false; if (L.song) Snd.play(L.song);
    camera(true); UI.panel(); UI.modal();
  };
  window.nextLevel = async () => { await fade(1, 50); const r = run(); r.ch++; r.cp = 0; if (CAMP_BEFORE.includes(r.ch)) enterCamp(); else loadLevel(r.ch); };
  window.enterCamp = async () => {
    UI.clear(); const r = run(); r.camp = true; META.snaps[r.ch] = structuredClone(r); saveMeta();
    L = { id: 8, theme: 'camp', len: 1200, ground: [[-600, 2000, 180]], plats: [], props: [['fire', 400], ['stump', 352]], foes: [], cps: [], ev: [] };
    S = newScene('camp'); P = newPlayer(358); P.y = 180; S.cut = true; S.pose = { cr: 1.5, arm: 0.6, wa: 1.2, wep: 'gun' }; S.fireX = 400; S.free = true; S.gun = true; S.fade.a = 1;
    L.tick = () => { S.cam.x = 400 - VW * (UI.tall ? 0.5 : 0.76); }; L.tick();
    if (r.ch >= 2) npc('mirel', 444, { s: 0.82, f: -1, pose: { cr: 1.4, arm: 0.8 } });
    if (r.ch === 5 && r.flags.village) for (let i = 0; i < 7; i++) npc('villager', 500 + i * 22, { f: -1, seed: i * 9, draw: (q, n, t) => { human(q, { x: n.x, y: 180, f: -1, t: t + n.seed, arm: 0.2 }, FOE_LOOK.villager); box(q, n.x - 11, 160, 4, 5, '#ffcf6a'); glow(q, n.x - 9, 162, 18, '#ffb040', 0.9); } });
    UI.panel(); Snd.play('camp'); fade(0, 50); UI.modal(); const here = S; await wait(40);
    await CAMP_TALK[r.ch](); if (S !== here) return; UI.skip = false; UI.camp(async () => { await fade(1, 40); loadLevel(r.ch); });
  };
  window.newGame = d => { META.run = freshRun(); META.run.diff = d; META.snaps[0] = structuredClone(META.run); saveMeta(); loadLevel(0); };
  window.resume = () => (run().camp ? enterCamp() : loadLevel(run().ch));
  window.startTitle = () => {
    UI.clear(); L = { id: 9, theme: 'plain', len: 1e7, ground: [[-1e4, 1e7, 180]], plats: [], props: [], foes: [], cps: [], ev: [] };
    S = newScene('title'); P = newPlayer(300); P.y = 180; S.ride = true; S.sv = 2.6; S.base = 100; S.cut = true; Snd.play('title'); UI.modal();
    for (let i = 0; i < 4; i++) npc('soldier', 0, { horse: true, seed: i * 2 });
    L.tick = () => { const c = app.classList.contains('tall') ? VW * 0.5 : VW * 0.72; P.x = S.cam.x + S.sv + c; P.f = 1; S.npcs.forEach((n, i) => { n.x = S.cam.x + c - 56 - i * 40 + Math.sin(S.t / 50 + i) * 7; }); };
  };

  function events() {
    const r = run();
    L.cps.forEach((c, i) => {
      if (i > r.cp && !c.manual && P.x >= c.x && P.on) { r.cp = i; c.prop.on = true; P.flask = P.maxFlask; P.hp = Math.min(P.max, P.hp + P.max * 0.5); P.heal = 30; saveMeta(); UI.toast('봉화를 밝혔다'); Snd.sfx('heal'); burst(c.x, 158, 24, EMBERS, { vy: -1.5 }); }
    });
    if (S.busy) return;
    for (const e of L.ev) if (!S.done.has(e) && P.x >= e.x && r.cp < e.cp && (!e.when || e.when())) {
      S.done.add(e); S.busy = true; const here = S;
      e.run().catch(x => console.error(x)).then(() => { if (S === here) S.busy = false; }); return;
    }
  }
  function tick() {
    for (const k in buf) if (buf[k] > 0) buf[k]--;
    const f = S.fade; if (f.a !== f.to) f.a = Math.abs(f.to - f.a) <= f.spd ? f.to : f.a + Math.sign(f.to - f.a) * f.spd;
    if (S.flash > 0) S.flash = Math.max(0, S.flash - 0.05); S.shake *= 0.86;
    if (UI.hintT > 0 && --UI.hintT === 0) $('#hint').classList.remove('on');
    if (S.stop > 0) { S.stop--; return; }
    if (S.slow > 0) { S.slow--; if (S.slow % 4) return; }
    tickWorld();
    if (S.mode === 'play') {
      run().time++; if (!P.dead) events();
      if (S.t % 30 === 0) Snd.combat = !!S.arena || S.ents.some(e => !e.dead && e.wake && Math.abs(e.x - P.x) < 240);
    }
    for (const w of [...S.waits]) if (w.fn()) { S.waits.splice(S.waits.indexOf(w), 1); w.ok(); }
  }
  
  /* ── HUD ── */
  const D5 = { 0: '75557', 1: '26227', 2: '71747', 3: '71717', 4: '55711', 5: '74717', 6: '74757', 7: '71122', 8: '75757', 9: '75717' };
  const num = (n, x, y, c) => { for (const ch of String(n)) { [...D5[ch]].forEach((r, i) => { for (let b = 0; b < 3; b++) if (r >> (2 - b) & 1) box(g, x + b, y + i, 1, 1, c); }); x += 4; } };
  function hud() {
    const r = run(), w = 40 + P.max * 0.42; P.hpShow = lerp(P.hpShow ?? P.hp, P.hp, 0.12);
    box(g, 7, 7, w + 4, 11, '#0c060e'); box(g, 8, 8, w + 2, 9, '#7d4c3c'); box(g, 9, 9, w, 7, '#24101a');
    box(g, 9, 9, w * (P.hpShow / P.max), 7, '#ffd08a'); box(g, 9, 9, w * (P.hp / P.max), 7, P.hp < P.max * 0.3 && S.t % 30 < 15 ? '#ff7a5a' : '#d8352e'); box(g, 9, 9, w * (P.hp / P.max), 2, '#ff8a6a');
    for (let i = 0; i < P.maxFlask; i++) { const x = 9 + i * 9; box(g, x + 1, 21, 3, 2, i < P.flask ? '#e9dfc4' : '#4a333a'); box(g, x, 23, 5, 5, i < P.flask ? '#e0463a' : '#2a1820'); if (i < P.flask) box(g, x + 1, 24, 1, 2, '#ffb09a'); }
    if (!S.gun) return;
    for (let i = 0; i < P.maxAmmo; i++) { const x = 9 + i * 5, on = P.reload ? i < P.maxAmmo * (1 - P.reload / 52) : i < P.ammo; box(g, x, 32, 3, 7, '#0c060e'); box(g, x, 32, 3, 6, on ? (P.reload ? '#8a6a4a' : '#f2c46a') : '#3a2630'); if (on && !P.reload) box(g, x, 32, 1, 5, '#fff2c8'); }
    MEMORIES.forEach((m, i) => { const x = 11 + i * 10, on = r.mem[m.id], k = on ? Math.sin(S.t / 9 + i * 2) : 0; if (on) { box(g, x - 1, 46 - k, 4, 6 + k, '#e0562c'); box(g, x, 44 - k, 2, 7 + k, '#ff9a3c'); box(g, x, 48, 2, 3, '#ffe2a0'); } else box(g, x - 1, 50, 4, 2, '#4a333a'); });
    box(g, 9, 57, 3, 3, '#e9dfc4'); box(g, 10, 58, 1, 1, '#ff9a3c'); num(r.dust, 15, 56, '#0c060e'); num(r.dust, 14, 56, '#e9dfc4');
  }
  function draw() {
    if (view.width !== VW || view.height !== VH) { view.width = VW; view.height = VH; g = view.getContext('2d'); g.imageSmoothingEnabled = false; }
    drawWorld(g);
    if (S.mode === 'play' && !S.cut) hud();
    if (S.flash > 0) { g.globalAlpha = Math.min(0.8, S.flash); box(g, 0, 0, VW, VH, S.flashCol); g.globalAlpha = 1; }
    if (S.fade.a > 0) { g.globalAlpha = S.fade.a; box(g, 0, 0, VW, VH, S.fade.col); g.globalAlpha = 1; }
    const b = UI.boss, s = b ? `${Math.max(0, (b.hp / b.max) * 100).toFixed(1)}%` : ''; if (s !== shown) { $('#boss u').style.width = s; shown = s; }
    const hide = !b || S.cut || b.dead; if ($('#boss').hidden !== hide) $('#boss').hidden = hide;
    if (UI.face) UI.face();
  }
  window.GAME = { tick, draw }; // 자동 점검용
  function frame(now) {
    requestAnimationFrame(frame);
    acc += Math.min(60, now - last); last = now;
    const stopped = UI.open && S.mode === 'play';
    while (acc >= 1000 / 60) { if (!stopped) tick(); acc -= 1000 / 60; }
    draw();
  }

  /* ── 화면 배치 ── */
  function layout() {
    const w = app.clientWidth, h = app.clientHeight; if (!w || !h) return;
    const tall = h > w * 0.95; UI.tall = tall; app.classList.toggle('tall', tall); app.classList.toggle('touching', inputKind === 'touch');
    const st = $('#stage').style;
    if (tall) { VW = w < 560 ? 288 : 352; const sh = Math.min(h - (inputKind === 'touch' ? 276 : 250), w * 1.12, h * 0.64); VH = clamp(Math.round((VW * sh) / w), 200, 320); st.height = `${(VH / VW) * w}px`; }
    else { VH = 216; VW = 2 * Math.round(clamp((216 * w) / h, 270, 500) / 2); st.height = ''; }
    if (S) camera(true);
  }
  const ro = new ResizeObserver(layout); ro.observe(app);
  const useInput = k => { if (inputKind !== k) { inputKind = k; layout(); } };

  /* ── 입력 연결 ── */
  addEventListener('keydown', e => {
    Snd.init(); if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.code !== 'Tab') useInput('key');
    if (e.code === 'Escape') { e.preventDefault(); if (UI.open && S.mode === 'play' && !P.dead) UI.close(); else UI.pause(); return; }
    const list = UI.open ? $('#sheet') : $('#picks').children.length ? $('#picks') : null;
    if (list) {
      const d = { ArrowDown: 1, ArrowRight: 1, KeyS: 1, ArrowUp: -1, ArrowLeft: -1, KeyW: -1 }[e.code];
      if (d && document.activeElement?.type !== 'range') { const b = [...list.querySelectorAll('button:not(:disabled), input')]; b[mod(b.indexOf(document.activeElement) + d, b.length)]?.focus(); e.preventDefault(); }
      return;
    }
    if (UI.onNext && ['Enter', 'Space', 'KeyJ', 'KeyK', 'KeyE', 'KeyZ', 'KeyX'].includes(e.code)) { e.preventDefault(); if (!e.repeat) UI.next(); return; }
    const a = KEYS[e.code]; if (!a) return; e.preventDefault(); if (a === 'gun') mouse.aim = false; if (!e.repeat) press(a);
  });
  addEventListener('keyup', e => { const a = KEYS[e.code]; if (a) release(a); });
  const seek = e => { const r = view.getBoundingClientRect(), k = Math.min(r.width / VW, r.height / VH); mouse.x = (e.clientX - r.left - (r.width - VW * k) / 2) / k; mouse.y = (e.clientY - r.top - (r.height - VH * k) / 2) / k; };
  app.addEventListener('pointerdown', e => {
    Snd.init(); useInput(e.pointerType === 'mouse' ? 'key' : 'touch');
    if (e.target.closest('button, input, label, #dpad')) return;
    if (UI.onNext) { UI.next(); return; }
    if (e.pointerType === 'mouse' && e.target.closest('#stage') && !UI.open) { seek(e); mouse.aim = e.button === 0; press(e.button === 0 && S.gun ? 'gun' : 'sword'); }
  });
  app.addEventListener('pointermove', e => { if (e.pointerType === 'mouse') seek(e); });
  addEventListener('pointerup', e => { if (e.pointerType === 'mouse') { release('gun'); release('sword'); } });
  app.addEventListener('contextmenu', e => e.preventDefault());
  addEventListener('blur', () => { clearInput(); });
  document.addEventListener('visibilitychange', () => { Snd.pause(document.hidden); if (document.hidden) { UI.pause(); saveMeta(); } });
  $('#menu').onclick = () => UI.pause();
  $('#skip').onclick = () => { UI.skip = true; UI.next(); };

  /* 터치 */
  const dp = $('#dpad'), pads = dp.children;
  const steer = e => { const r = dp.getBoundingClientRect(), d = e.clientX - r.left - r.width / 2, a = Math.abs(d) < 8 ? 0 : Math.sign(d); held.left = a < 0; held.right = a > 0; pads[0].className = a < 0 ? 'on' : ''; pads[1].className = a > 0 ? 'on' : ''; };
  dp.addEventListener('pointerdown', e => { e.preventDefault(); dp.setPointerCapture(e.pointerId); steer(e); });
  dp.addEventListener('pointermove', e => { if (dp.hasPointerCapture(e.pointerId)) steer(e); });
  for (const n of ['pointerup', 'pointercancel']) dp.addEventListener(n, () => { held.left = held.right = false; pads[0].className = pads[1].className = ''; });
  const ICON = {
    sword: q => { limb(q, 5, 19, 19, 5, 3, '#c5d2de', 2); limb(q, 7, 17, 19, 5, 1, '#fff'); limb(q, 4, 14, 10, 20, 2, '#d9a94c'); }, gun: q => { limb(q, 4, 11, 21, 9, 4, '#e9dfc4', 3); limb(q, 6, 12, 3, 19, 4, '#8a5c3c'); box(q, 9, 13, 4, 3, '#ff9a3c'); },
    jump: q => { poly(q, [12, 3, 21, 13, 3, 13], '#f3e8d2'); box(q, 9, 13, 6, 7, '#f3e8d2'); }, roll: q => { for (let i = 0; i < 26; i++) { const a = i / 26 * 4.9 - 0.6; box(q, 11 + Math.cos(a) * 7, 11 + Math.sin(a) * 7, 3, 3, '#f3e8d2'); } poly(q, [13, 0, 13, 11, 21, 5], '#f3e8d2'); },
    potion: q => { box(q, 9, 3, 6, 4, '#e9dfc4'); ell(q, 12, 14, 7, 7, '#e0463a'); box(q, 8, 11, 2, 4, '#ffb09a'); }, memory: q => { poly(q, [12, 1, 20, 13, 17, 21, 7, 21, 4, 13], '#e0562c'); poly(q, [12, 7, 17, 15, 14, 21, 10, 21, 7, 15], '#ffcf6a'); },
  };
  for (const [a, n] of [['sword', '검'], ['gun', '총'], ['jump', '점프'], ['roll', '회피'], ['potion', '물약'], ['memory', '기억']]) {
    const b = el('button', '', a), q = mkCanvas(24, 24); ICON[a](q); b.append(q.canvas, el('span', n)); $('#acts').append(b);
    b.addEventListener('pointerdown', e => { e.preventDefault(); b.setPointerCapture(e.pointerId); mouse.aim = false; b.classList.add('on'); press(a); });
    for (const k of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(k, () => { b.classList.remove('on'); release(a); });
  }

  /* 시작 */
  loadMeta(); layout();
  window.claude?.hot?.snapshot?.(() => ({ playing: !!S && S.mode !== 'title' && !!META.run }));
  const boot = d => { UI.title(); if (d && d.playing && META.run) { UI.close(); resume(); } UI.panel(); requestAnimationFrame(t => { last = t; frame(t); }); };
  window.claude?.hot?.ready ? window.claude.hot.ready(boot) : boot(window.claude?.hot?.data ?? {});
}
