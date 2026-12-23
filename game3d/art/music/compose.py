"""배경 음악 작곡. python compose.py 출력폴더 [곡 이름...]
필요: node render.mjs (spessasynth_core), SF2=GeneralUser GS 경로, ffmpeg. 모든 가락은 이 파일에서 새로 지었다.
가락 L(어미 용의 자장가)이 모든 곡에 숨어 있고, H(렌의 가락)는 그 변주다. 장마다 '평소' 층과 '전투' 층을 같은 길이로 만들어 겹친다"""
import sys, os, json, subprocess, tempfile, numpy as np
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); N_ = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def P(n): a = 1 + (len(n) > 2 and n[1] in '#b'); return 12 * (int(n[a:]) + 1) + N_[n[0]] + (1 if '#' in n[:a] else -1 if 'b' in n[:a] else 0)
QL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'm7': (0, 3, 7, 10), 'M7': (0, 4, 7, 11), 'dim': (0, 3, 6), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), '5': (0, 7), 'm9': (0, 3, 7, 14), 'add9': (0, 4, 7, 14)}
def ch(c):
    b = None
    if '/' in c: c, b = c.split('/')
    a = 1 + (len(c) > 1 and c[1] in '#b'); r = N_[c[0]] + (1 if '#' in c[:a] else -1 if 'b' in c[:a] else 0); return r % 12, QL[c[a:]], (r if b is None else (N_[b[0]] + (1 if '#' in b else -1 if 'b' in b[1:] else 0))) % 12
def near(pc, lo): return lo + (pc - lo) % 12
def voice(c, lo, n=4): r, q, _ = ch(c); s = sorted(near(r + i, lo) for i in q); k = 0
def voicing(c, lo, n=4):
    r, q, _ = ch(c); s = sorted({near(r + i, lo) for i in q}); i = 0
    while len(s) < n: s.append(s[i] + 12); i += 1
    return s[:n]
def mel(t): return [(None if a.split(':')[0] == '-' else P(a.split(':')[0]), float(a.split(':')[1])) for a in t.split()]
L1 = mel('A4:2 D5:1 C5:2 A4:1 Bb4:2 G4:1 A4:3 F4:2 A4:1 G4:2 E4:1 F4:1 E4:1 C#4:1 D4:3'); L1c = 'Dm F Gm Dm/A Bb C A Dm'.split()
L2 = mel('F5:2 E5:1 D5:2 C5:1 Bb4:1 C5:1 D5:1 A4:3 Bb4:2 G4:1 A4:2 F4:1 E4:1 F4:1 E4:1 D4:3'); L2c = 'Bb F Gm Dm Gm Dm A7 Dm'.split()
H1 = mel('D4:1.5 E4:.5 F4:1 A4:1 G4:1.5 F4:.5 E4:1 C4:1 D4:1.5 F4:.5 A4:1 D5:1 C5:3 A4:1 Bb4:1.5 A4:.5 G4:1 D5:1 C5:1.5 Bb4:.5 A4:1 F4:1 G4:1 A4:1 Bb4:1 G4:1 A4:4'); H1c = 'Dm C Dm F Gm F Gm A'.split()
H2 = mel('D5:2 C5:1 Bb4:1 A4:2 F4:1 A4:1 Bb4:1.5 C5:.5 D5:1 F5:1 E5:3 C5:1 D5:1.5 C5:.5 Bb4:1 G4:1 A4:1.5 G4:.5 F4:1 D4:1 E4:1 F4:1 G4:1 E4:1 D4:4'); H2c = 'Bb F Gm C Bb Dm A Dm'.split()
MAJ = {1: 0, 5: 0, 10: 0, 8: 0}


class Song:
    def __init__(s, name, bpm, bars, meter=4, key=0, seed=1, rev=.24, size=2.6): s.name, s.bpm, s.bars, s.m, s.key, s.rs, s.rev, s.size = name, bpm, bars, meter, key, np.random.RandomState(seed), rev, size; s.T = []; s.b = 60 / bpm; s.len = bars * meter * s.b; s.booms = []; s.layer = 0
    def tr(s, prog, vol=1.0, pan=0.0, rev=None, bank=0, hum=.008, tune=0, eq=None): t = dict(prog=prog, bank=bank, vol=vol, pan=pan, rev=s.rev if rev is None else rev, notes=[], cc=[], hum=hum, tune=tune, layer=s.layer, eq=eq); s.T.append(t); return t
    def n(s, t, beat, dur, note, vel): t['notes'].append((beat * s.b + s.rs.normal() * t['hum'], max(.04, dur * s.b), int(note + s.key + t['tune']), int(np.clip(vel + s.rs.normal() * 4, 8, 127))))
    def swell(s, t, b0, b1, v0, v1, k=8):
        for i in range(k + 1): t['cc'].append((max(0, (b0 + (b1 - b0) * i / k) * s.b), 11, int(np.clip(v0 + (v1 - v0) * i / k, 1, 127))))
    def melody(s, t, M_, bar, vel=88, oct=0, leg=.98, acc=6, k=1.0):
        b = bar * s.m
        for p, d in M_:
            d *= k
            if p is not None: s.n(t, b, d * leg, p + 12 * oct, vel + acc * (abs(b % s.m) < .01) + (4 if d >= 2 else 0))
            b += d
        return b / s.m
    def pad(s, t, C, bar, lo=55, vel=64, n=4, every=1, leg=1.02, swell=True):
        for i, c in enumerate(C):
            b = (bar + i * every) * s.m
            for p in voicing(c, lo, n): s.n(t, b, s.m * every * leg, p, vel)
            if swell: s.swell(t, b, b + s.m * every * .5, 74, 104, 4); s.swell(t, b + s.m * every * .5, b + s.m * every, 104, 78, 4)
    def bass(s, t, C, bar, lo=33, vel=80, pat=None, every=1):
        for i, c in enumerate(C):
            r, q, b_ = ch(c); p = near(b_, lo); b = (bar + i * every) * s.m
            for o, d, k in (pat or [(0, s.m * every, 0)]): s.n(t, b + o, d * .96, p + k, vel + (5 if o == 0 else 0))
    def ost(s, t, C, bar, pat, lo=50, vel=74, step=.25, leg=.62, acc=(0,), every=1):
        """pat: 화음 음의 번호(0~), '.'은 쉼, 'n+12' 같은 옥타브는 번호 3 이상으로 적는다"""
        for i, c in enumerate(C):
            v = voicing(c, lo, 7); b = (bar + i * every) * s.m; k = 0
            while k * step < s.m * every - 1e-6: x = pat[k % len(pat)]; x != '.' and s.n(t, b + k * step, step * leg, v[int(x)], vel + (18 if k % len(pat) in acc else 0)); k += 1
    def hit(s, t, bar, pat, note, vel=100, bars=1, step=.25, rep=1):
        """pat: 'x..x' 글자마다 step 박. X 세게, x 보통, o 약하게"""
        for r in range(bars):
            for i, x in enumerate(pat):
                if x in 'Xxo': s.n(t, (bar + r) * s.m + i * step, .5, note if not callable(note) else note(i), vel * dict(X=1.0, x=.80, o=.55)[x])
    def boom(s, bar, k=1.0, beat=0): s.booms.append(((bar * s.m + beat) * s.b, k, s.layer))


# 악기 구실마다 알맞은 크기 (소리가 나는 동안의 평균, dB). vol 은 여기에 곱한다
LEVEL = {49: -31, 44: -33, 43: -26, 42: -27, 48: -26.5, 46: -29, 60: -23.5, 61: -23, 57: -26, 52: -26.5, 53: -26, 40: -23.5, 73: -26, 74: -25, 77: -27, 68: -26, 8: -29, 10: -28, 0: -24, 24: -25, 19: -32, 14: -28, (0, 116): -24, (8, 116): -23.5, (11, 119): -25, (120, 48): -28, 47: -26, 6: -30, 56: -24, 72: -27, 92: -35, 9: -30}


def ir(sz, seed): r = np.random.RandomState(seed); n = int(sz * SR); t = np.arange(n) / SR; x = r.normal(size=(2, n)) * np.exp(-6.0 * t / sz); f = np.fft.rfft(x, axis=1); fr = np.fft.rfftfreq(n, 1 / SR); dark = np.fft.irfft(f / (1 + (fr / 2600) ** 2), n, axis=1); mid = np.fft.irfft(f / (1 + (fr / 6500) ** 2), n, axis=1); g = np.exp(-t * 3.2); y = mid * g + dark * (1 - g) * 1.6; pre = int(.022 * SR); y = np.pad(y, ((0, 0), (pre, 0)))[:, :n]; y *= (1 - np.exp(-t * 60)); return y / np.sqrt((y ** 2).sum(1, keepdims=True))
def conv(x, h): n = x.shape[1] + h.shape[1] - 1; m = 1 << int(np.ceil(np.log2(n))); return np.fft.irfft(np.fft.rfft(x, m, axis=1) * np.fft.rfft(h, m, axis=1), m, axis=1)[:, :n]
def filt(x, hp=None, lp=None, shelf=None):
    f = np.fft.rfft(x, axis=1); fr = np.fft.rfftfreq(x.shape[1], 1 / SR); g = np.ones_like(fr)
    if hp: g *= (fr / hp) ** 2 / (1 + (fr / hp) ** 2)
    if lp: g *= 1 / np.sqrt(1 + (fr / lp) ** 4)
    if shelf: g *= 1 + (10 ** (shelf[1] / 20) - 1) / (1 + (shelf[0] / np.maximum(fr, 1)) ** 2)
    return np.fft.irfft(f * g, x.shape[1], axis=1)


def render(s, out, rms=-18.5):
    tail = 4.0; d = tempfile.mkdtemp(); total = s.len + tail; json.dump(dict(len=total, tracks=[dict(prog=t['prog'], bank=t['bank'], notes=[(max(0, a), b, n, v) for a, b, n, v in t['notes']], cc=sorted(t['cc'])) for t in s.T]), open(d + '/s.json', 'w')); subprocess.run(['node', os.environ.get('SYN', HERE) + '/render.mjs', d + '/s.json', d, os.environ['SF2']], check=True, stdout=subprocess.DEVNULL); n = int(total * SR) + 1; L = int(round(s.len * SR)); H = ir(s.size, 7); mix = {}
    for i, t in enumerate(s.T):
        x = np.fromfile(f'{d}/{i}.f32', 'f4').reshape(2, -1).astype(float); os.remove(f'{d}/{i}.f32'); x = filt(x, **t['eq']) if t['eq'] else x; a = (t['pan'] + 1) * np.pi / 4; x = x * np.array([[np.cos(a)], [np.sin(a)]]) * 1.414; q = np.abs(x).max(0) > .004; now = 20 * np.log10(np.sqrt((x[:, q] ** 2).mean()) + 1e-9) if q.any() else -30; lv = LEVEL.get((t['bank'], t['prog']), LEVEL.get(t['prog'], -28)); x = x * 10 ** ((lv - now) / 20) * t['vol']; w = conv(x, H)[:, :x.shape[1]] * t['rev'] * 2.2; q = x[:, np.abs(x).max(0) > .004]; os.environ.get('DBG') and print(f"  {i:2d} 층{t['layer']} 악기{t['bank']}/{t['prog']:<4d} 크기 {20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9) if q.size else -99:6.1f}dB 최고 {np.abs(x).max():.2f} 소리나는 시간 {q.shape[1] / x.shape[1]:.0%} 음 {len(t['notes'])}"); mix.setdefault(t['layer'], np.zeros((2, x.shape[1])))[:] += x + w
    for at, k, ly in s.booms:                                                                      # 바닥을 울리는 큰북: 직접 합성
        T = np.arange(int(1.7 * SR)) / SR; f = 34 + 62 * np.exp(-T * 22); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-T * 3.4) + .25 * np.random.RandomState(3).normal(size=len(T)) * np.exp(-T * 46); m = mix.setdefault(ly, np.zeros((2, n))); i = int(at * SR); e = min(m.shape[1], i + len(y)); m[:, i:e] += (y * .42 * k)[None, :e - i]
    res = []
    for ly in sorted(mix):
        m = filt(mix[ly], hp=30, shelf=(5000, 2.0)); m[:, :m.shape[1] - L] += m[:, L:]; m = m[:, :L]                      # 꼬리를 앞에 겹쳐 끊김 없이 돌게 한다
        if ly == 0: g0 = 10 ** (rms / 20) / np.sqrt((m ** 2).mean() + 1e-12)
        else: g0 = 10 ** ((rms + 1.0) / 20) / np.sqrt((m ** 2).mean() + 1e-12)
        m = m * g0; e = np.abs(m).max(0); k = int(.004 * SR); w = np.lib.stride_tricks.sliding_window_view(np.concatenate([e[-k:], e, e[:k]]), 2 * k + 1).max(1)[:L]; g = np.minimum(1, .80 / np.maximum(w, 1e-6)); c = np.cumsum(np.concatenate([g[-k:], g, g[:k]])); g = ((c[2 * k:] - c[:-2 * k]) / (2 * k))[:L]; m = np.tanh(m * g * 1.05) / 1.05; pad = int(.12 * SR); q = np.concatenate([m[:, -pad:], m, m[:, :pad]], 1); nm = f"{s.name}{'_b' if ly else ''}"; pcm = (np.clip(q.T, -1, 1) * 32767).astype('<i2').tobytes(); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-codec:a', 'libmp3lame', '-b:a', '96k', '-ar', '32000', f'{out}/{nm}.mp3'], input=pcm, check=True); res.append((nm, os.path.getsize(f'{out}/{nm}.mp3') // 1024))
    print(s.name, f'{s.len:.2f}초', res, flush=True); return s.len


STR, SLOW, TREM, PIZ, HARP, TIMP, CHOIR, OOH, HORN, BRASS, TBN, TUBA, VLN, VLA, VC, CB, OB, FL, EH, CEL, MBOX, PNO, GTR, ORG, TBELL, TAIKO = 48, 49, 44, 45, 46, 47, 52, 53, 60, 61, 57, 58, 40, 41, 42, 43, 68, 73, 69, 8, 10, 0, 24, 19, 14, 116


def drums(s, bar, bars, k=1.0, fill=True, kind='siege'):
    """전쟁의 북: 태고, 큰북, 심벌, 작은북"""
    tk, bd, cy, sn = s.dr; P1 = dict(siege='X..x..x.X.x.x.xx', boss='X.x.X..xX.x.X.xx', ride='X.xX.xX.xX.x', slow='X.....x.x...x...')[kind]; st = .25 if kind != 'ride' else 1 / 3
    for b in range(bar, bar + bars):
        last = fill and (b - bar) % 4 == 3; s.hit(tk, b, P1 if not last else (P1[:len(P1) // 2] + ('XxXxXXXX' if kind != 'ride' else 'XxXXXX')), lambda i: 45 + (i % 3) * 3, 118 * k, step=st); s.hit(bd, b, ('X.......X.....x.' if kind != 'ride' else 'X.....X.....'), 40, 120 * k, step=st); s.hit(sn, b, ('....X.......X..o' if kind != 'slow' else '........X.......') if kind != 'ride' else '...x.o...x.o', 38, 84 * k, step=st)
        if (b - bar) % 8 == 0: s.hit(cy, b, 'X', 60, 104 * k); s.boom(b, 1.0 * k)
        elif (b - bar) % 4 == 0: s.boom(b, .7 * k)
def kit(s, v=1.0): s.dr = (s.tr(116, 1.15 * v, -.15, .30), s.tr(116, 1.2 * v, .1, .30, bank=8), s.tr(119, .40 * v, .3, .4, bank=11), s.tr(48, .75 * v, .12, .35, bank=120))


def fury(s, C, bell=62, chant='X.xX..X.X.xX.X..', k=1.0):
    """보스 후반 층: 외치는 합창, 몰아치는 북, 높은 현, 길게 뻗는 금관. 화음 C 를 그대로 따라가 아무 때나 겹쳐도 맞는다"""
    s.layer = 1; kit(s, k); tk, bd, cy, sn = s.dr; c1 = s.tr(CHOIR, 1.0, -.15, .34); c2 = s.tr(CHOIR, .8, .2, .4); hi = s.tr(STR, .8, -.4, .2); tr = s.tr(TREM, .6, .4, .25); br = s.tr(61, .85, .12, .24, bank=11); hn = s.tr(HORN, .9, -.25, .28); be = s.tr(TBELL, .6, .3, .45); ti = s.tr(TIMP, .9, .05, .25)
    for b, c in enumerate(C):
        last = b % 4 == 3; s.hit(tk, b, 'XxxXxxXxXxxXxxXx' if not last else 'XxxXxxXxXxXxXXXX', lambda i: 45 + (i * 2 % 3) * 3, 116); s.hit(bd, b, 'X..X..X.X..X..X.', 40, 116); s.hit(sn, b, '..xo..xo..xo.xXo' if not last else 'xoxoxxxxxXxXXXXX', 38, 80)
        for i, p in enumerate(voicing(c, 60, 3)): s.hit(c1, b, chant, p, 104 - i * 4)
        r = ch(c)[0]; s.hit(ti, b, 'X.....X...X.X...', near(r, 40), 100)
        if b % 4 == 0: s.hit(cy, b, 'X', 60, 104)
        if b % 2 == 0: s.n(be, b * s.m, 3.9, near(r, bell - 5), 88)
        if b % 8 == 0: s.boom(b, 1.0)
        elif b % 4 == 2: s.boom(b, .6)
    s.ost(hi, C, 0, '4565456545654565', 57, 78, .25, .55, (0, 4, 8, 12)); s.pad(tr, C, 0, 69, 70, 3); s.pad(c2, C, 0, 67, 84, 3); s.pad(br, C, 0, 62, 92, 2); s.pad(hn, C, 0, 50, 90, 2); return s


def title():
    s = Song('title', 70, 32, seed=1, rev=.34, size=3.4); C = H1c + H2c; pad = s.tr(SLOW, .9, -.1); lo = s.tr(CB, .9, .1); hp = s.tr(HARP, .8, .35); hn = s.tr(HORN, 1.0, -.25); ch_ = s.tr(CHOIR, .55, 0, .45); vn = s.tr(STR, .85, -.3); fl = s.tr(FL, .5, .25, .4)
    s.pad(pad, C + C, 0, 50, 58); s.bass(lo, C + C, 0, 28, 70); s.ost(hp, C[:8] + C[8:], 0, '0123456543', 50, 52, .5, 1.6); s.ost(hp, C + [], 16, '0246531', 50, 56, .5, 1.6); s.melody(hn, H1, 0, 74); s.melody(fl, H2, 8, 66, 1); s.pad(ch_, C, 16, 57, 62); s.melody(vn, H1, 16, 88, 1); s.melody(hn, H1, 16, 82); s.melody(vn, H2, 24, 92, 0); s.melody(hn, H2, 24, 84, -1); ti = s.tr(TIMP, .8, .1); [s.n(ti, b * 4 + k, .5, 38 if b % 8 < 6 else 45, 50 + 10 * k) for b in (15, 23) for k in (0, 1, 2, 2.5, 3, 3.25, 3.5, 3.75)]; s.boom(16, .7); s.boom(24, .8); return s
def siege():
    s = Song('siege', 138, 40, seed=2); C = 'Dm Dm Bb C Dm Dm Gm A'.split(); D = H1c; pad = s.tr(SLOW, .55, .1); vc = s.tr(STR, .8, .25, .16, tune=0); vc2 = s.tr(VC, .75, .4, .16); lo = s.tr(CB, .95, .15); tr = s.tr(TREM, .45, -.35); hn = s.tr(HORN, .8, -.3)
    A = '0.02.10.0.02.312'; s.ost(vc2, C * 5, 0, A, 38, 78, .25, .55, (0, 6, 10)); s.ost(vc, C + D + C + H2c + D, 0, '2.24.2.32.24.543', 50, 62, .25, .5, (0, 6, 12)); s.bass(lo, C + D + C + H2c + D, 0, 28, 84, [(0, 1.5, 0), (1.5, 1.5, 0), (3, 1, 0)]); s.pad(tr, C + D + C + H2c + D, 0, 62, 50, 3); s.pad(pad, C + D + C + H2c + D, 0, 50, 58)
    M1 = [(p, d) for p, d in H1]; s.melody(hn, M1, 8, 78, 0); s.melody(hn, H2, 24, 80, -1)
    s.layer = 1; kit(s); br = s.tr(61, .85, -.1, .22, bank=11); tb = s.tr(TBN, .8, .2); ch_ = s.tr(CHOIR, .6, 0, .35); hi = s.tr(STR, .7, -.35, .2); [drums(s, b, 8, k) for b, k in ((0, .9), (8, 1), (16, .85), (24, 1.05), (32, 1.05))]
    for b in range(0, 40, 8): s.hit(br, b, 'X.....X.........', 50, 96); s.hit(br, b + 2, 'X.....X.........', 46, 92); s.hit(br, b + 3, 'X...X...X.X.XXXX', 48, 96); s.hit(br, b + 7, 'X...X...X.X.XXXX', 45, 100); s.hit(tb, b, 'X.....X.........', 38, 96); s.hit(tb, b + 3, 'X...X...X.X.XXXX', 36, 92)
    s.melody(br, H1, 8, 100); s.melody(br, H2, 24, 104, -1); s.melody(hi, H2, 24, 92, 0); s.melody(br, H1, 32, 104); s.melody(hi, H1, 32, 96, 1); s.pad(ch_, H2c + D, 24, 60, 76, 3); return s
def sad():
    s = Song('sad', 60, 32, 3, seed=3, rev=.36, size=3.2); C = L1c + L2c; pn = s.tr(PNO, 1.0, -.05); vc = s.tr(VC, .9, .2); pad = s.tr(SLOW, .7, 0, .4); vn = s.tr(VLN, .55, -.25, .4); lo = s.tr(CB, .6, .1)
    s.melody(pn, L1, 0, 66); s.melody(pn, L2, 8, 70); s.ost(pn, C + C, 0, '0.2.3.', 45, 42, .5, 1.9, ()); s.pad(pad, C, 16, 55, 52, 4); s.pad(pad, C[8:], 8, 55, 40, 3); s.melody(vn, L1, 16, 76, 1); s.melody(vn, L2, 24, 80, 0); s.bass(lo, C, 16, 33, 58); cm = mel('F4:3 A4:3 D4:3 F4:3 D4:3 E4:3 C#4:2 E4:1 D4:3 D4:3 F4:3 G4:3 F4:3 D4:3 D4:3 C#4:3 D4:3'); s.melody(vc, cm, 0, 62, -1); s.melody(vc, cm, 16, 72, -1); return s
def camp():
    s = Song('camp', 88, 32, 3, seed=4, rev=.26, size=2.2); C = 'F C Dm Bb F C Bb C F C Dm Bb Gm C F F'.split(); g = s.tr(GTR, 1.0, -.15, .2); fl = s.tr(74, .62, .2, .35); pad = s.tr(SLOW, .45, 0, .4); g2 = s.tr(GTR, .5, .3, .2); vc = s.tr(VC, .55, .25)
    M = mel('C5:2 A4:1 G4:2 E4:1 F4:1 G4:1 A4:1 D5:3 C5:2 A4:1 G4:1 A4:1 C5:1 D5:2 C5:1 G4:3 C5:2 F5:1 E5:2 C5:1 D5:1 C5:1 A4:1 Bb4:3 Bb4:1 A4:1 G4:1 E4:2 G4:1 F4:3 F4:3'); s.ost(g, C + C, 0, '024354', 41, 62, .5, 1.7, (0,)); s.melody(fl, M, 0, 70); s.melody(g2, M, 16, 66, 0); s.pad(pad, C + C, 0, 53, 46, 3); s.melody(vc, mel('A3:3 G3:3 F3:3 F3:3 A3:3 G3:3 F3:3 E3:3 A3:3 C4:3 A3:3 D4:3 Bb3:3 G3:3 A3:3 F3:3'), 16, 60, 0); s.melody(fl, M[21:], 24, 60, 1); return s
def forest():
    s = Song('forest', 92, 32, seed=5, rev=.40, size=3.6); C = 'Dm Dm Bb Bb Gm Gm A A'.split(); pad = s.tr(TREM, .55, -.2); lo = s.tr(SLOW, .75, .1, tune=-12); ce = s.tr(CEL, .7, .35, .5); hp = s.tr(HARP, .6, -.35, .45); pf = s.tr(77, .5, .15, .55); oo = s.tr(OOH, .45, 0, .55); bs = s.tr(CB, .8, 0)
    s.pad(lo, C * 4, 0, 50, 58, 3); s.pad(pad, C * 4, 0, 62, 40, 3); s.bass(bs, C * 4, 0, 28, 62); s.ost(ce, C * 4, 0, '4.6.5...3.5.....', 62, 50, .25, 2.5, ()); s.ost(hp, C * 2, 16, '0.2.3.4.3.2.1...', 50, 50, .25, 2, ()); s.melody(pf, mel('-:4 A4:2 D5:1 C5:1 A4:4 -:4 Bb4:2 G4:1 F4:1 G4:4 -:4 E4:2 F4:1 E4:1'), 0, 62); s.melody(pf, mel('D5:3 C5:1 A4:4 Bb4:3 A4:1 F4:4 G4:2 Bb4:2 D5:4 C#5:3 D5:1 E5:4'), 16, 64); s.pad(oo, C * 2, 16, 60, 54, 3)
    s.layer = 1; kit(s, .9); st = s.tr(STR, .8, .2, .2); vc = s.tr(VC, .85, .35, .16); hn = s.tr(HORN, .85, -.2); tb = s.tr(TBN, .7, .2)
    for b in range(0, 32, 8): drums(s, b, 8, .92, kind='slow' if b % 16 == 0 else 'siege')
    s.ost(vc, C * 4, 0, '0.0010.00.001032', 38, 84, .25, .5, (0, 4, 8)); s.ost(st, C * 4, 0, '2.2.3.2.2.2.4.3.', 50, 72, .25, .5, (0, 8)); s.melody(hn, mel('D4:3 F4:1 A4:3 G4:1 F4:3 D4:1 Bb3:4 G3:2 Bb3:1 D4:1 G4:3 F4:1 E4:4 C#4:4'), 8, 86); s.melody(hn, mel('A4:3 D5:1 C5:3 A4:1 Bb4:3 G4:1 F4:4 G4:2 A4:1 Bb4:1 D5:3 Bb4:1 A4:4 A4:4'), 24, 90); [s.hit(tb, b, 'X.......', 38 if b % 8 < 2 else 34 if b % 8 < 4 else 43 - 12 if b % 8 < 6 else 33, 88) for b in range(0, 32, 2)]; return s
def boss():
    s = Song('boss', 154, 48, seed=6, rev=.22, size=2.4); A = 'Dm Dm Eb Dm Dm Dm Bb A'.split(); B = 'Gm Dm Bb C Gm Dm Eb A'.split(); C = A + A + B + H2c + A + B; kit(s, 1.05); vc = s.tr(VC, .95, .35, .14); st = s.tr(STR, .85, -.3, .16); lo = s.tr(CB, 1.0, .1, .12); br = s.tr(61, .95, -.1, .2, bank=11); tb = s.tr(TBN, .9, .2, .2); cr = s.tr(CHOIR, .8, 0, .32); hn = s.tr(HORN, .9, -.25); ti = s.tr(TIMP, .9, .1, .25); hi = s.tr(STR, .7, -.4, .2)
    s.ost(vc, C, 0, '0010200300102032', 38, 92, .25, .5, (0, 4, 7, 10, 14)); s.ost(st, C, 0, '24.24.2324.24.54', 50, 78, .25, .5, (0, 3, 6, 10)); s.bass(lo, C, 0, 28, 96, [(0, .75, 0), (.75, .75, 0), (1.5, .5, 0), (2, .75, 0), (2.75, .75, 0), (3.5, .5, 0)]); [drums(s, b, 8, 1.0, kind='boss') for b in range(0, 48, 8)]
    for b in range(0, 16, 4): s.hit(br, b, 'X..X..X.........', 50, 108); s.hit(tb, b, 'X..X..X.........', 38, 104); s.hit(br, b + 2, 'X..X..X.....X.X.', 51, 108); s.hit(tb, b + 2, 'X..X..X.....X.X.', 39, 104)
    for b in range(8, 16): s.hit(cr, b, 'X.x.X...X.x.X...', 62 if b % 4 < 2 else 63 if b % 4 == 2 else 62, 100); s.hit(cr, b, 'X.x.X...X.x.X...', 69 if b % 4 < 2 else 67 if b % 4 == 2 else 69, 96)
    s.melody(hn, mel('G4:3 Bb4:1 A4:2 F4:2 D4:3 F4:1 E4:4 G4:3 Bb4:1 D5:2 A4:2 G4:2 Bb4:2 A4:4'), 16, 104); s.melody(tb, mel('G4:3 Bb4:1 A4:2 F4:2 D4:3 F4:1 E4:4 G4:3 Bb4:1 D5:2 A4:2 G4:2 Bb4:2 A4:4'), 16, 92, -1); s.melody(br, H2, 24, 112); s.melody(hi, H2, 24, 100, 1); s.pad(cr, H2c, 24, 57, 92, 4); s.melody(hi, mel('D5:1 Eb5:1 D5:1 C5:1 Bb4:2 A4:2 G4:1 A4:1 Bb4:1 G4:1 A4:4 D5:1 Eb5:1 F5:1 D5:1 Eb5:2 C5:2 D5:2 Bb4:2 C#5:4'), 32, 98, 1); s.pad(cr, B, 40, 57, 94, 4); s.melody(hn, L_44(), 40, 104); s.melody(br, L_44(), 40, 104); [s.n(ti, (b + 1) * 4 - 1 + k * .25, .3, 45, 80 + 10 * k) for b in range(7, 48, 8) for k in range(4)]; return fury(s, C)
def L_44(): return mel('A4:3 D5:1 C5:3 A4:1 Bb4:3 G4:1 A4:4 F4:3 A4:1 G4:3 E4:1 F4:1 E4:1 D4:1 E4:1 C#4:4')
def duel():
    s = Song('duel', 132, 48, seed=7, rev=.26, size=2.6); A = 'Am F C G Am F Dm E'.split(); B = 'F G Am Am F G E E'.split(); s.key = 0; C = A + A + B + A + B + A; hc = s.tr(6, .42, .35, .2); vn = s.tr(VLN, .85, -.2, .3); st = s.tr(STR, .85, -.3, .2); vc = s.tr(VC, .9, .3, .16); lo = s.tr(CB, .95, .1, .14); kit(s, .8); pad = s.tr(SLOW, .5, 0, .35); cr = s.tr(CHOIR, .5, 0, .4)
    s.ost(hc, C, 0, '0234323423432343', 57, 62, .25, .9, (0, 8)); s.ost(st, C, 0, '2.3.2.3.4.3.2.3.', 57, 66, .25, .5, (0, 6, 12)); s.ost(vc, C, 0, '0.0.3.0.0.3.0.2.', 38, 82, .25, .55, (0, 4, 10)); s.bass(lo, C, 0, 28, 88, [(0, 1.5, 0), (1.5, 1.5, 0), (3, 1, 0)]); [drums(s, b, 8, k, kind='siege') for b, k in ((8, .8), (16, .95), (24, .9), (32, 1), (40, 1))]
    M = mel('E5:3 A5:1 F5:3 E5:1 G5:3 E5:1 D5:4 C5:3 E5:1 A4:3 C5:1 F5:1 E5:1 D5:1 F5:1 E5:4'); M2 = mel('A5:2 G5:1 F5:1 G5:2 F5:1 D5:1 E5:3 C5:1 A4:4 A5:2 G5:1 F5:1 B5:2 A5:1 G5:1 G#5:4 E5:4'); s.melody(vn, M, 8, 92); s.melody(vn, M2, 16, 98); s.melody(vn, M, 24, 96); s.melody(st, M, 24, 84, -1); s.melody(vn, M2, 32, 102); s.melody(st, M2, 32, 90, -1); s.melody(vn, M, 40, 98); s.pad(pad, C, 0, 55, 56, 4); s.pad(cr, B + A, 32, 60, 78, 3); return fury(s, C, 57, 'X..x..X.x..x..X.', .95)
def ride():
    s = Song('ride', 158, 48, seed=8, rev=.24, size=2.6); A = 'Dm C Bb C Dm F Gm A'.split(); C = A + H1c + H2c + A + H1c + H2c; st = s.tr(STR, .85, -.3, .2); vc = s.tr(VC, .95, .3, .16); lo = s.tr(CB, .95, .1, .14); br = s.tr(TRP := 56, .75, -.05, .3); hn = s.tr(HORN, 1.0, -.25, .3); kit(s, 1.0); tb = s.tr(TBN, .8, .2, .22); cr = s.tr(CHOIR, .55, 0, .36); fl = s.tr(72, .4, .3, .35)
    s.ost(vc, C, 0, '0.00.00.00.0', 38, 86, 1 / 3, .55, (0, 6)); s.ost(st, C, 0, '234234345432', 50, 74, 1 / 3, .55, (0, 3, 6, 9)); s.bass(lo, C, 0, 28, 90, [(0, 1.66, 0), (1.66, .33, 0), (2, 1.66, 7), (3.66, .33, 0)]); [drums(s, b, 8, k, kind='ride') for b, k in ((0, .85), (8, .95), (16, 1), (24, .9), (32, 1), (40, 1.05))]; s.melody(hn, H1, 8, 100); s.melody(br, H2, 16, 100); s.melody(hn, H2, 16, 90, -1); s.melody(fl, mel('D5:1 E5:1 F5:1 A5:1 G5:2 E5:2 F5:1 E5:1 D5:1 C5:1 E5:4 D5:1 E5:1 F5:1 A5:1 C6:2 A5:2 Bb5:1 A5:1 G5:1 F5:1 A5:4'), 24, 84); s.melody(br, H1, 32, 104, 1); s.melody(hn, H1, 32, 100); s.melody(br, H2, 40, 106); s.melody(hn, H2, 40, 100, -1); s.pad(cr, H1c + H2c, 32, 57, 84, 4); s.pad(tb, C, 0, 38, 62, 3); return s
def snow():
    s = Song('snow', 84, 32, seed=9, rev=.44, size=4.2); A = 'Dm Bb F C Dm Bb Gm A'.split(); cr = s.tr(CHOIR, .7, 0, .55); ce = s.tr(CEL, .65, .35, .5); hs = s.tr(SLOW, .55, -.3, .5); lo = s.tr(SLOW, .7, .1, .4, tune=-12); hp = s.tr(HARP, .55, -.35, .5); ob = s.tr(OB, .5, .15, .5); bs = s.tr(CB, .75, 0); wb = s.tr(92, .3, 0, .5)
    s.pad(lo, A * 4, 0, 50, 56, 3); s.pad(hs, A * 4, 0, 69, 40, 3); s.bass(bs, A * 4, 0, 28, 60); s.ost(ce, A * 4, 0, '6.5.4.6.5.3.4...', 62, 46, .25, 2.4, ()); M = mel('A4:3 D5:1 C5:3 A4:1 A4:2 C5:2 G4:4 F4:3 A4:1 Bb4:3 D5:1 Bb4:2 G4:2 A4:4'); s.melody(ob, M, 0, 66); s.melody(cr, M, 8, 74); s.pad(cr, A, 16, 57, 60, 4); s.melody(ob, mel('F5:3 E5:1 D5:4 C5:3 A4:1 G4:4 A4:3 F4:1 D4:4 G4:2 Bb4:2 E4:4'), 16, 66); s.melody(cr, M, 24, 80); s.ost(hp, A * 2, 16, '0234.432', 50, 48, .5, 1.8, ()); s.pad(wb, A * 4, 0, 62, 36, 2)
    s.layer = 1; kit(s, .95); vc = s.tr(VC, .9, .35, .18); st = s.tr(STR, .85, -.2, .2); hn = s.tr(HORN, .9, -.2); tb = s.tr(TBN, .8, .2); [drums(s, b, 8, .95, kind='siege' if b % 16 else 'slow') for b in range(0, 32, 8)]; s.ost(vc, A * 4, 0, '0.00.00.0.00.0.2', 38, 88, .25, .5, (0, 5, 10)); s.ost(st, A * 4, 0, '2.32.32.4.32.34.', 50, 74, .25, .5, (0, 5, 10)); s.melody(hn, M, 8, 90, -1); s.melody(hn, M, 24, 98); s.melody(tb, M, 24, 90, -1); s.pad(tb, A * 2, 0, 38, 74, 2); s.pad(tb, A, 16, 38, 80, 2); return s
def lullaby():
    s = Song('lullaby', 66, 32, 3, seed=10, rev=.42, size=3.8); C = L1c + L2c; mb = s.tr(MBOX, .8, .1, .5); oo = s.tr(OOH, .8, -.1, .5); hp = s.tr(HARP, .6, -.3, .4); pad = s.tr(SLOW, .5, 0, .45); cr = s.tr(CHOIR, .45, 0, .5); s.melody(oo, L1, 0, 74); s.melody(mb, L1, 0, 52, 1); s.melody(oo, L2, 8, 78); s.ost(hp, C + C, 0, '024354', 45, 44, .5, 1.9, ()); s.pad(pad, C + C, 0, 53, 44, 3); s.melody(oo, L1, 16, 80); s.melody(mb, L1, 16, 56, 1); s.melody(oo, L2, 24, 84); s.pad(cr, C, 16, 57, 58, 3); return s
def sun():
    s = Song('sun', 100, 32, seed=11, rev=.36, size=3.4); A = 'Dm Dm Eb Eb Dm Bb Gm A'.split(); og = s.tr(ORG, .32, 0, .4); lo = s.tr(SLOW, .8, .1, .3, tune=-12); cr = s.tr(CHOIR, .7, 0, .5); tb = s.tr(TBELL, .55, .3, .5); bs = s.tr(CB, .9, 0); hn = s.tr(HORN, .75, -.25, .35); tr = s.tr(TREM, .45, -.35, .3); vc = s.tr(VC, .6, .35, .2)
    s.pad(lo, A * 4, 0, 50, 64, 3); s.pad(og, A * 4, 0, 50, 52, 4, swell=False); s.bass(bs, A * 4, 0, 28, 76); s.pad(tr, A * 4, 0, 62, 48, 3); [s.n(tb, b * 4, 4, 62 if b % 8 != 2 else 63, 70) for b in range(0, 32, 2)]; M = mel('D4:3 A4:1 F4:4 Eb4:3 Bb4:1 G4:4 A4:3 F4:1 D4:3 F4:1 G4:2 Bb4:2 A4:4'); s.melody(cr, M, 0, 78); s.melody(hn, M, 8, 80); s.pad(cr, A, 8, 57, 64, 4); s.melody(cr, L_44(), 16, 84); s.melody(hn, M, 24, 84); s.melody(cr, M, 24, 84, 1); s.ost(vc, A * 4, 0, '0...0...0...0.2.', 38, 72, .25, .8, (0, 8))
    s.layer = 1; kit(s, 1.0); v2 = s.tr(VC, .95, .35, .16); st = s.tr(STR, .85, -.3, .18); br = s.tr(61, .9, -.05, .24, bank=11); t2 = s.tr(TBN, .9, .2, .22); [drums(s, b, 8, 1.0, kind='boss' if b % 16 else 'siege') for b in range(0, 32, 8)]; s.ost(v2, A * 4, 0, '0010200300102032', 38, 88, .25, .5, (0, 4, 7, 10, 14)); s.ost(st, A * 4, 0, '24.24.2324.24.54', 50, 74, .25, .5, (0, 3, 6, 10)); [(s.hit(br, b, 'X.....X.........', 50 if b % 8 < 2 else 51 if b % 8 < 4 else 50, 100), s.hit(t2, b, 'X.....X.....X...', 38 if b % 8 < 2 else 39 if b % 8 < 4 else 38, 98)) for b in range(0, 32, 2)]; s.melody(br, M, 8, 104); s.melody(br, M, 24, 108); s.melody(t2, M, 24, 98, -1); return s
def god():
    s = Song('god', 148, 56, seed=12, rev=.28, size=3.0); A = 'Dm Dm Bb A Dm Dm Eb A'.split(); C = A + A + H1c + H2c + A + H1c + H2c; kit(s, 1.1); vc = s.tr(VC, .95, .35, .14); st = s.tr(STR, .85, -.3, .16); lo = s.tr(CB, 1.0, .1, .12); br = s.tr(61, 1.0, -.1, .22, bank=11); tb = s.tr(TBN, .95, .2, .2); cr = s.tr(CHOIR, .95, 0, .36); hn = s.tr(HORN, .95, -.25); og = s.tr(ORG, .34, 0, .3); hi = s.tr(STR, .75, -.4, .22); be = s.tr(TBELL, .6, .3, .4)
    s.ost(vc, C, 0, '0010200300102032', 38, 94, .25, .5, (0, 4, 7, 10, 14)); s.ost(st, C, 0, '2345432323454565', 50, 76, .25, .5, (0, 4, 8, 12)); s.bass(lo, C, 0, 28, 96, [(0, .75, 0), (.75, .75, 0), (1.5, .5, 0), (2, .75, 0), (2.75, .75, 0), (3.5, .5, 0)]); [drums(s, b, 8, 1.05, kind='boss') for b in range(0, 56, 8)]; [s.n(be, b * 4, 4, 62, 92) for b in range(0, 56, 4)]; s.pad(og, C, 0, 45, 62, 4, swell=False)
    for b in range(8, 16): s.hit(cr, b, 'X.x.X.x.X...X.x.', [62, 62, 62, 61, 62, 62, 63, 61][b % 8], 104); s.hit(cr, b, 'X.x.X.x.X...X.x.', [69, 69, 70, 69, 69, 69, 70, 69][b % 8], 100)
    for b in range(0, 16, 2): s.hit(br, b, 'X..X..X.....X...', [50, 50, 46, 45, 50, 50, 51, 45][b % 8], 108); s.hit(tb, b, 'X..X..X.....X...', [38, 38, 34, 33, 38, 38, 39, 33][b % 8], 104)
    s.melody(hn, H1, 16, 106); s.melody(cr, H1, 16, 96); s.melody(br, H2, 24, 112); s.melody(cr, H2, 24, 104); s.melody(hi, H2, 24, 100, 1); s.melody(hn, L_44(), 32, 106); s.melody(hi, L_44(), 32, 98, 1); s.melody(br, H1, 40, 112, 1); s.melody(cr, H1, 40, 106, 1); s.melody(hn, H1, 40, 108); s.melody(br, H2, 48, 116); s.melody(cr, H2, 48, 110); s.melody(hi, H2, 48, 106, 1); s.melody(tb, H2, 48, 104, -1); return fury(s, C, 62, 'X.X.x.X.X.x.X.xx', 1.05)
def dawn():
    s = Song('dawn', 76, 32, seed=13, rev=.36, size=3.4); A = 'D A Bm G D A G A'.split(); B = 'G A D Bm Em A D D'.split(); C = A + B; M = mel('F#4:1.5 E4:.5 D4:1 A4:1 C#5:1.5 B4:.5 A4:1 E4:1 D5:1.5 C#5:.5 B4:1 F#4:1 G4:3 B4:1 A4:1.5 F#4:.5 D4:1 D5:1 C#5:1.5 B4:.5 A4:1 C#5:1 B4:1 C#5:1 D5:1 E5:1 E5:4'); M2 = mel('D5:2 B4:1 G4:1 E5:2 C#5:1 A4:1 F#5:1.5 E5:.5 D5:1 A4:1 B4:3 D5:1 G5:1.5 F#5:.5 E5:1 B4:1 C#5:1 D5:1 E5:1 G5:1 F#5:4 D5:4'); pn = s.tr(PNO, .7, -.1, .3); st = s.tr(SLOW, .85, -.15); hp = s.tr(HARP, .7, .35, .35); fl = s.tr(FL, .6, .25, .4); hn = s.tr(HORN, .85, -.25); vn = s.tr(STR, .9, -.3); lo = s.tr(CB, .8, .1); cr = s.tr(OOH, .45, 0, .5); gl = s.tr(9, .35, .3, .5)
    s.pad(st, C + C, 0, 54, 56); s.bass(lo, C + C, 0, 28, 66); s.ost(hp, C + C, 0, '0123454321', 50, 52, .5, 1.7, ()); s.melody(pn, M, 0, 72); s.melody(fl, M2, 8, 74, 0); s.melody(vn, M, 16, 90, 0); s.melody(hn, M, 16, 82, -1); s.melody(vn, M2, 24, 96, 0); s.melody(hn, M2, 24, 86, -1); s.pad(cr, C, 16, 62, 62, 3); s.melody(gl, M2, 24, 56, 1); ti = s.tr(TIMP, .7, .1); [s.n(ti, 15 * 4 + k, .4, 45, 44 + 12 * k) for k in (0, 1, 2, 2.5, 3, 3.25, 3.5, 3.75)]; s.boom(16, .6); s.boom(24, .7); cy = s.tr(119, .3, .3, .4, bank=11); [s.n(cy, b * 4, 2, 60, 88) for b in (16, 24)]; return s

# ── 외전 「천 개의 종」: 가락은 비워 두고 반주만 굽는다. 가락은 플레이어가 종으로 친다. bells_chart() 가 그 악보를 js/score.js 로 적는다 ──
BL = [('A', 4, L1), ('B', 12, L2),
      ('C', 20, mel('A4:1 F4:.5 A4:.5 D5:1 C5:1 Bb4:.5 C5:.5 A4:1 Bb4:1 A4:.5 Bb4:.5 G4:1 A4:1.5 F4:.5 A4:1 F4:1 E4:.5 F4:.5 A4:1 G4:1 F4:.5 G4:.5 E4:1 F4:1 E4:1 C#4:1 D4:3')),
      ('D', 28, mel('D4:1 F4:.5 A4:.5 D5:1 D4:1 F4:.5 Bb4:.5 D5:1 D4:1 G4:.5 Bb4:.5 D5:1 E4:1 A4:.5 C#5:.5 E5:1')),
      ('E', 32, mel('F5:1 E5:.5 F5:.5 E5:1 D5:1 C5:.5 D5:.5 C5:1 Bb4:.5 C5:.5 D5:1 C5:1 A4:1 F4:.5 G4:.5 A4:1 Bb4:1 A4:.5 Bb4:.5 G4:1 A4:1 G4:.5 A4:.5 F4:1 E4:.5 F4:.5 G4:1 E4:1 A4:1 C#5:1 E5:1')),
      ('F', 40, mel('A4:2 D5:1 C#5:2 A4:1 B4:2 G4:1 A4:3 F#4:1 G4:1 A4:1 B4:1 A4:.5 G4:.5 E4:1 F#4:.5 G4:.5 E4:1 C#4:1 D4:3')),
      ('G', 48, mel('D4:1 F#4:1 A4:1 D5:3'))]
def bells():
    s = Song('bells', 92, 56, 3, seed=14, rev=.40, size=3.6); I = 'Dm Bb Gm A'.split(); D_ = 'Dm Bb Gm/D A'.split(); F_ = 'D F#m G D/A Bm Em A D'.split(); E_ = 'Bb F Gm Dm Gm Dm A7 A'.split(); O = 'D G/D D D'.split(); C = I + L1c + L2c + L1c + D_ + E_ + F_ + O
    hp = s.tr(HARP, .8, -.3, .4); pad = s.tr(SLOW, .75, 0, .4); lo = s.tr(CB, .85, .1); vc = s.tr(VC, .75, .35, .22); cr = s.tr(CHOIR, .7, 0, .5); oo = s.tr(OOH, .6, -.1, .5); hn = s.tr(HORN, .9, -.25); st = s.tr(STR, .85, -.3); tb = s.tr(TBN, .7, .2); be = s.tr(TBELL, .45, .3, .5); kit(s, .8); ti = s.tr(TIMP, .7, .1)
    s.ost(hp, C, 0, '024354', 45, 50, .5, 1.8, ()); s.pad(pad, C[4:], 4, 53, 50, 3); s.bass(lo, C[12:], 12, 28, 68); s.pad(oo, C[12:20], 12, 57, 54, 3); s.ost(vc, C[20:28], 20, '0.2030', 38, 66, .5, .7, (0,)); s.pad(cr, C[20:28], 20, 57, 60, 3)
    s.ost(vc, C[28:32], 28, '002002', 38, 88, .5, .55, (0, 3)); s.ost(st, C[28:32], 28, '234345234345', 50, 76, .25, .55, (0, 6)); [s.hit(ti, b, 'X.x.X.XxX.XX', 45 if b == 31 else 50, 80 + 6 * (b - 28)) for b in range(28, 32)]
    s.ost(vc, C[32:40], 32, '0.2030', 38, 84, .5, .7, (0,)); s.ost(st, C[32:40], 32, '234543', 53, 70, .5, .8, (0,)); s.melody(hn, L2, 32, 88, -1); s.pad(cr, C[32:40], 32, 57, 74, 4)
    LM = mel('A4:2 D5:1 C#5:2 A4:1 B4:2 G4:1 A4:3 F#4:2 A4:1 G4:2 E4:1 F#4:1 E4:1 C#4:1 D4:3'); s.melody(hn, LM, 40, 98, -1); s.melody(st, LM, 40, 84); s.pad(cr, C[40:52], 40, 57, 84, 4); s.pad(tb, C[40:52], 40, 45, 70, 3); s.ost(vc, C[40:48], 40, '0.2030', 38, 90, .5, .7, (0,)); [s.n(be, b * 3, 3, 62, 84) for b in range(40, 52, 2)]
    tk, bd, cy, sn = s.dr; [s.hit(tk, b, 'X..x..x.X.xx' if b < 32 else 'X.....x...x.', lambda i: 45 + (i % 3) * 3, 104) for b in list(range(28, 40)) + list(range(40, 48))]; [s.hit(bd, b, 'X...........', 40, 112) for b in range(28, 48)]; [(s.hit(cy, b, 'X', 60, 100), s.boom(b, .9)) for b in (28, 32, 40, 48)]; return s
LANE = lambda p: 0 if p <= 64 else 1 if p <= 67 else 2 if p <= 71 else 3
def bells_chart(path):
    b = 60 / 92; L = []
    for nm, bar, M_ in BL:
        q = bar * 3
        for p, d in M_:
            if p is not None: L.append([round(q * b, 3), LANE(p), p, nm]); (nm == 'F' and q % 3 == 0) and L.append([round(q * b, 3), 0 if LANE(p) else 3, 50 if LANE(p) else 74, nm + '2'])
            q += d
    open(path, 'w').write('// 외전 「천 개의 종」의 악보: [때(초), 종(0 아래 1 왼쪽 2 오른쪽 3 위), 음, 마디]. art/music/compose.py 의 bells_chart 가 만든다\nexport const SCORE = ' + json.dumps(L, separators=(',', ':')) + ';\n'); print(len(L), '음', L[-1])
def chime(path):
    """종지기가 치는 종소리 하나(라4 = 440Hz). 음높이는 재생 빠르기로 바꾼다"""
    d = tempfile.mkdtemp(); json.dump(dict(len=4.2, tracks=[dict(prog=p, bank=0, notes=[(0.02, 3.6, 69 + o, v)], cc=[]) for p, o, v in ((14, 0, 112), (14, -12, 74), (8, 12, 78), (9, 12, 54))]), open(d + '/s.json', 'w')); subprocess.run(['node', os.environ.get('SYN', HERE) + '/render.mjs', d + '/s.json', d, os.environ['SF2']], check=True, stdout=subprocess.DEVNULL); x = sum(np.fromfile(f'{d}/{i}.f32', 'f4').reshape(2, -1).astype(float) for i in range(4)); w = conv(x, ir(3.4, 5))[:, :x.shape[1]] * .8; x = x + w; k = int(np.argmax(np.abs(x).max(0) > .02 * np.abs(x).max())); x = x[:, k:k + int(3.6 * SR)]; n = x.shape[1]; x *= np.clip((n - np.arange(n)) / (1.2 * SR), 0, 1); x /= np.abs(x).max() * 1.1; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', '128k', path], input=(x.T * 32767).astype('<i2').tobytes(), check=True)


SONGS = dict(title=title, siege=siege, sad=sad, camp=camp, forest=forest, boss=boss, duel=duel, ride=ride, snow=snow, lullaby=lullaby, sun=sun, god=god, dawn=dawn, bells=bells)
if __name__ == '__main__' and len(sys.argv) > 1: out = sys.argv[1]; os.makedirs(out, exist_ok=True); json.dump({n: round(f().len, 5) for n, f in SONGS.items()}, open(out + '/len.json', 'w')); [render(SONGS[n](), out) for n in (sys.argv[2:] or SONGS)]; ('bells' in (sys.argv[2:] or SONGS)) and (bells_chart(HERE + '/../../js/score.js'), chime(out + '/chime.mp3'))


def check():
    """가락이 화음과 부딪히는지 살핀다"""
    for n, f in SONGS.items():
        s = f(); g = {}; 
        for t in s.T:
            if t['prog'] in (116, 119) or t['bank'] == 120 or t['prog'] == 47: continue
            for a, d, p, v in t['notes']:
                for k in range(int(round(a / s.b * 4)), max(int(round(a / s.b * 4)) + 1, int(round((a + d) / s.b * 4)))): g.setdefault(k, set()).add(p)
        bad = 0
        for k, P_ in g.items():
            L_ = sorted(P_); bad += any(b - a in (1, 13) for i, a in enumerate(L_) for b in L_[i + 1:])
        print(n, f'{s.len:.0f}초', '반음 충돌이 있는 순간', f'{bad / len(g):.0%}')
