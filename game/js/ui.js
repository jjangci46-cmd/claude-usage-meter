'use strict';
/* 화면 위의 모든 글자와 창 */

const $ = s => document.querySelector(s);
const el = (tag, text, cls) => { const n = document.createElement(tag); if (text) n.textContent = text; if (cls) n.className = cls; return n; };

const UI = {
  talking: false, tall: false, skip: false, onNext: null, typing: null, open: false, hintT: 0,
  names: { ren: '렌', nameless: '이름 없는 기사', ashka: '아슈카', captain: '카셀 단장', king: '오르벤 왕', mirel: '미렐', roen: '변경백 로엔', ian: '가면 기사', ianFace: '이안', valok: '대원수 발로크', serion: '세리온', soldier: '병사' },
  pitch: { ren: 1, nameless: 1, ashka: 0.55, captain: 0.7, king: 0.75, mirel: 1.7, roen: 1.15, ian: 0.85, ianFace: 1.1, valok: 0.45, serion: 0.4, soldier: 0.8 },

  /* 장면이 바뀌면 진행 중이던 글자를 모두 치운다 */
  clear() {
    clearInterval(this.typing); this.typing = null; this.onNext = null; this.skip = false; this.talking = false;
    $('#talk').hidden = true; $('#picks').replaceChildren();
    for (const s of ['#card', '#narr', '#hint', '#toast']) $(s).classList.remove('on');
    this.bossBar(null); this.letter(false);
  },
  letter(on) { $('#bars').classList.toggle('on', !!on); this.modal(); if (!on) this.skip = false; },
  modal() {
    const cutting = !!S && S.cut && S.mode === 'play';
    $('#app').classList.toggle('locked', this.open || !S || S.cut || S.mode !== 'play');
    $('#skip').hidden = this.open || !(cutting || (S && S.mode === 'camp' && this.talking));
    $('#menu').hidden = this.open || !S || S.mode !== 'play' || S.cut;
  },
  next() { if (this.onNext) this.onNext(); },
  waitNext() { return new Promise(ok => { this.onNext = () => { this.onNext = null; ok(); }; }); },

  async say(who, text) {
    if (this.skip) return;
    if (who === 'ren' && !run().mem.name) who = 'nameless';
    const t = $('#talk'), p = t.querySelector('p'), cv = t.querySelector('canvas'), g = cv.getContext('2d');
    this.talking = true; t.hidden = false; $('#picks').replaceChildren(); t.querySelector('b').textContent = this.names[who]; this.modal();
    const face = who === 'nameless' ? 'ren' : who, theme = L ? THEMES[L.theme].sky : ['#2a1830'];
    this.face = () => { g.setTransform(1, 0, 0, 1, 0, 0); portrait(g, face, cv.width, performance.now() / 16, theme); };
    this.face(); p.classList.remove('done'); p.textContent = '';
    let i = 0;
    const full = () => { clearInterval(this.typing); this.typing = null; p.textContent = text; p.classList.add('done'); };
    clearInterval(this.typing);
    this.typing = setInterval(() => { i++; p.textContent = text.slice(0, i); if (i % 2 && /\S/.test(text[i - 1])) Snd.sfx('talk', this.pitch[who]); if (i >= text.length) full(); }, 28);
    await new Promise(ok => { this.onNext = () => { if (this.typing && !this.skip) { full(); return; } full(); this.onNext = null; ok(); }; });
    this.talking = false; t.hidden = true; this.face = null; this.modal();
  },
  async choose(list) {
    this.skip = false; this.talking = true;
    const t = $('#talk'), p = t.querySelector('p'), cv = t.querySelector('canvas'), g = cv.getContext('2d');
    t.hidden = false; t.querySelector('b').textContent = run().mem.name ? '렌' : this.names.nameless; p.textContent = '어떻게 할까?'; p.classList.remove('done');
    portrait(g, 'ren', cv.width, 0, THEMES[L.theme].sky); this.modal(); $('#skip').hidden = true;
    const at = performance.now();
    return new Promise(ok => {
      const bs = list.map((o, i) => {
        const b = el('button', o.lock ? '▒▒▒▒▒ ▒▒▒' : o.t, 'px'); b.disabled = !!o.lock;
        if (o.lock) { b.append(el('small', o.why || '떠오르지 않는다. 태운 기억이다.')); if (o.why) b.firstChild.textContent = o.t; }
        b.onclick = () => { if (performance.now() - at < 350) return; Snd.sfx('ok'); $('#picks').replaceChildren(); t.hidden = true; this.talking = false; this.modal(); ok(i); };
        return b;
      });
      $('#picks').replaceChildren(...bs); if (inputKind !== 'touch') bs.find(b => !b.disabled)?.focus({ preventScroll: true });
    });
  },
  async narr(lines) {
    const n = $('#narr'); n.classList.toggle('pic', !!S.pic); const p = n.querySelector('p');
    for (const s of lines) { if (this.skip) break; p.textContent = s; n.classList.add('on'); this.modal(); await new Promise(r => setTimeout(r, 320)); if (this.skip) break; await this.waitNext(); }
    n.classList.remove('on');
  },
  async card(a, b) {
    const c = $('#card'); c.querySelector('p').textContent = a; c.querySelector('h2').textContent = b; const id = `ch${parseInt(a.slice(1), 10)}`; showPic(id); c.classList.add('on'); Snd.sfx('card');
    await Promise.race([wait(ART[id] ? 300 : 170), this.waitNext()]); this.onNext = null; c.classList.remove('on'); hidePic(); await wait(34);
  },
  async item(a, b) {
    if (this.skip) return; Snd.sfx('ok');
    const n = $('#narr'), p = n.querySelector('p'); p.replaceChildren(el('b', a), document.createTextNode('\n' + b)); n.classList.add('on'); await this.waitNext(); n.classList.remove('on');
  },
  hint(text, f = 260) { const h = $('#hint'); h.textContent = text; h.classList.add('on'); this.hintT = f; },
  toast(text) { const t = $('#toast'); t.textContent = text; t.classList.add('on'); clearTimeout(this.toastT); this.toastT = setTimeout(() => t.classList.remove('on'), 2600); },
  bossBar(e) { const b = $('#boss'); b.hidden = !e; this.boss = e; if (e) { b.querySelector('b').textContent = e.name; } },

  /* ── 창 ── */
  sheet(cls, ...kids) { const s = $('#sheet'), d = el('div'); d.append(...kids); s.className = 'on ' + cls; s.replaceChildren(d); s.scrollTop = 0; this.open = true; clearInput(); this.modal(); this.openedAt = performance.now(); if (inputKind !== 'touch') (s.querySelector('.main') || s.querySelector('button:not(:disabled)'))?.focus({ preventScroll: true }); return d; },
  close() { $('#sheet').className = ''; $('#sheet').replaceChildren(); this.open = false; clearInput(); this.modal(); },
  btn(text, sub, fn, cls = '') { const b = el('button', text, 'px ' + cls); if (sub) b.append(el('small', sub)); b.onclick = () => { if (performance.now() - this.openedAt < 220) return; Snd.init(); Snd.sfx('ui'); fn(); }; return b; },
  row(...k) { const r = el('div', '', 'row'); r.append(...k); return r; },

  loading() { const i = el('i'), b = el('div', '', 'load'); b.append(i); this.sheet('title', el('h1', '마지막 용의 총'), el('p', '그림을 불러오는 중', 'note'), b); return p => { i.style.width = `${p * 100}%`; }; },
  title() {
    startTitle();
    const r = META.run, kids = [el('h1', '마지막\n용의 총'), el('p', '용의 뼈로 만든 총, 식어 가는 해, 그리고 태울 수 있는 기억 다섯 개.', 'note')];
    if (r) kids.push(this.btn('이어하기', `${CH_NAME[r.ch]}${r.camp ? ', 야영지' : ''}`, () => { this.close(); resume(); }, 'main'));
    kids.push(this.btn(r ? '처음부터' : '이야기를 시작한다', r ? '지금 진행은 지워진다' : '30분 안팎, 다섯 장, 결말 넷', () => this.difficulty(), r ? '' : 'main'));
    const more = []; if (Object.keys(META.snaps).length) more.push(this.btn('지난 장으로', '', () => this.chapters()));
    more.push(this.btn(`본 결말 ${Object.keys(META.ends).length} / 4`, '', () => this.gallery())); kids.push(this.row(...more));
    this.sheet('title', ...kids);
  },
  difficulty() {
    const D = [['이야기', '적이 약하게 때린다. 이야기를 따라가고 싶을 때'], ['기사', '권장. 피하고 쳐 내야 이긴다'], ['전설', '실수 몇 번이면 쓰러진다']];
    this.sheet('title', el('h2', '어떤 전설로 남을까?'), ...D.map(([a, b], i) => this.btn(a, b, () => { this.close(); newGame(i); }, i === 1 ? 'main' : '')), this.btn('돌아가기', '', () => this.title()));
  },
  chapters() {
    const ks = Object.keys(META.snaps).map(Number).sort();
    this.sheet('title', el('h2', '지난 장으로'), el('p', '그 장에 들어설 때의 기억과 선택으로 돌아간다. 지금 진행은 지워진다.', 'note'), ...ks.map(k => { const s = META.snaps[k]; return this.btn(CH_NAME[k], `남은 기억 ${Object.values(s.mem).filter(Boolean).length}개`, () => { this.close(); META.run = structuredClone(s); saveMeta(); resume(); }); }), this.btn('돌아가기', '', () => this.title()));
  },
  gallery() { this.sheet('title', el('h2', '결말'), ...ENDINGS.map((e, i) => { const b = this.btn(META.ends[i] ? e.name : '아직 보지 못한 결말', META.ends[i] ? e.sub : ['함께할 사람이 많을수록', '용과의 약속', '모든 것을 내어놓으면', '밤을 다스리는 길'][i], () => {}); return b; }), this.btn('돌아가기', '', () => this.title(), 'main')); },

  memList() { const u = el('ul', '', 'mem'); u.append(...MEMORIES.map(m => { const on = run().mem[m.id], li = el('li', on ? m.name : '▒▒▒▒▒', on ? '' : 'gone'); if (on) li.append(el('small', m.text)); return li; })); return u; },
  keyList() { const d = el('dl', '', 'keys'); for (const [a, b] of [['A D', '이동'], ['스페이스', '점프'], ['J, 오른쪽 클릭', '검 (탄 쳐 내기)'], ['K, 왼쪽 클릭', '총'], ['Shift', '구르기'], ['Q', '물약'], ['R', '재장전'], ['F', '기억 태우기'], ['S + 스페이스', '발판에서 내려가기'], ['Esc', '멈춤']]) d.append(el('dt', a), el('dd', b)); return d; },
  panel() { const a = el('div'), b = el('div'); a.append(el('h3', '남은 기억'), this.memList()); b.append(el('h3', '조작'), this.keyList()); $('#info').replaceChildren(a, b); },

  pause() {
    if (this.open || !S || S.mode !== 'play' || P.dead) return;
    const v = el('input'); v.type = 'range'; v.id = 'vol'; v.min = 0; v.max = 1; v.step = 0.05; v.value = META.vol; v.oninput = () => { Snd.setVol(+v.value); saveMeta(); };
    const lv = el('label', '소리'); lv.htmlFor = 'vol'; lv.append(v);
    const k = el('input'); k.type = 'checkbox'; k.id = 'shake'; k.checked = META.shake; k.onchange = () => { META.shake = k.checked; saveMeta(); }; const lk = el('label'); lk.append(k, '화면 흔들림');
    const seg = el('div', '', 'seg'); const D = ['이야기', '기사', '전설']; seg.append(...D.map((n, i) => { const b = this.btn(n, '', () => { run().diff = i; saveMeta(); [...seg.children].forEach((c, j) => c.setAttribute('aria-pressed', j === i)); }); b.setAttribute('aria-pressed', run().diff === i); return b; }));
    const a = el('div'), b = el('div'); a.append(el('h3', '남은 기억'), this.memList()); b.append(el('h3', inputKind === 'touch' ? '난이도와 소리' : '조작')); if (inputKind !== 'touch') b.append(this.keyList());
    this.sheet('dark pause', el('h2', '잠시 멈춤'), this.row(this.btn('계속한다', '', () => this.close(), 'main'), this.btn('마지막 봉화부터', '', () => { this.close(); loadLevel(run().ch); }), this.btn('첫 화면으로', '', () => { saveMeta(); this.title(); })), this.row(a, b), seg, this.row(lv, lk));
  },
  openMemory(revive) {
    const left = MEMORIES.filter(m => run().mem[m.id]);
    if (!left.length) { this.toast('더 태울 기억이 없다'); return; }
    this.sheet('dark', el('h2', '무엇을 잊을까?'), el('p', '태운 기억은 돌아오지 않는다. 그 기억이 필요한 순간에도.', 'note'), ...left.map(m => this.btn(m.name, m.text, () => { this.close(); if (revive) { P.dead = 0; P.hp = Math.round(P.max * 0.7); P.hurt = 0; S.slow = 0; if (S.song) Snd.play(S.song); } burnMemory(m.id); })), this.btn('그만둔다', '', () => { this.close(); if (revive) this.death(S); }, 'main'));
  },
  death(s) {
    if (s !== S || !P.dead) return;
    const kids = [el('h2', '불이 꺼졌다'), el('p', pick(['“일어나라, 렌. 아직 네 차례가 아니다.”', '아슈카가 아주 작게 이름을 불렀다.', '눈 속은 따뜻하다고, 누가 말했더라.']), 'note'), this.btn('봉화에서 다시 일어선다', '마지막 저장 지점부터', () => { this.close(); loadLevel(run().ch); }, 'main')];
    if (S.gun && memLeft()) kids.push(this.btn('기억을 태워 이 자리에서 일어선다', `남은 기억 ${memLeft()}개`, () => this.openMemory(true)));
    this.sheet('dark', ...kids);
  },
  camp(go) {
    const U = [['gun', '총신', '총알 위력 +28%'], ['ammo', '약실', '장탄 +2'], ['sword', '검날', '검 위력 +28%'], ['armor', '흉갑', '최대 체력 +20'], ['flask', '약주머니', '물약 +1']], cost = [40, 80, 130];
    const draw = () => {
      const r = run(), list = U.map(([id, n, d]) => {
        const lv = r.up[id], c = cost[lv], b = this.btn(n, lv < 3 ? `${d} (가루 ${c})` : '더 손볼 곳이 없다', () => { r.dust -= c; r.up[id]++; Snd.sfx('reload'); saveMeta(); draw(); }); b.disabled = lv >= 3 || r.dust < c;
        const p = el('span', '', 'pips'); for (let i = 0; i < 3; i++) p.append(el('i', '', i < lv ? 'on' : '')); b.insertBefore(p, b.childNodes[1]); return b;
      });
      this.sheet('camp', el('h2', '야영지'), el('p', `용골가루 ${r.dust}`, 'note'), this.row(...list, this.btn('불을 끄고 떠난다', CH_NAME[r.ch], () => { this.close(); go(); }, 'main')));
    };
    draw();
  },
  ending(i) {
    const r = run(), m = Math.floor(r.time / 3600), left = memLeft(), first = !META.ends[i];
    META.ends[i] = true; META.run = null; saveMeta(); showPic(`end${i}`);
    const st = el('p', '', 'stat'); for (const [a, b] of [['걸린 시간', `${m}분`], ['쓰러진 횟수', `${r.deaths}번`], ['남은 기억', `${left}개`], ['본 결말', `${Object.keys(META.ends).length} / 4`]]) { const s = el('span', a + ' '); s.append(el('b', b)); st.append(s); }
    this.sheet('dark end', el('p', first ? '새로운 결말' : '결말', 'note'), el('h2', ENDINGS[i].name), el('p', ENDINGS[i].sub), st, this.btn('첫 화면으로', '“지난 장으로”에서 다른 선택을 해 볼 수 있다', () => this.title(), 'main'));
  },
};
const CH_NAME = ['1장 불타는 성문', '2장 종이 울리지 않는 숲', '3장 천 기의 돌격', '3장 전함의 잔해', '4장 용의 무덤', '5장 검은 태양'];
