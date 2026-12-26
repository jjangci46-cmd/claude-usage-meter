"""이야기의 음악. python music.py [이름 정규식] → mus/*.mp3, data/mus.mp3 + data/mus.json({이름: [시작 바이트, 길이 바이트, 초, 고리 시작 초(고리만)]})
악기: GeneralUser GS(실제 악기 녹음 모음)를 fluidsynth 로 줄기마다 따로 울리고, 직접 합성한 저음, 톱니 현, 북, 잡음, 금속을 겹친 뒤, 큰 방 울림과 마스터링까지 계산으로 한다.
한 작품의 주제: 레 미 파 라(짧게, 짧게, 길게 오르고) | 라 솔 | 파 미 레 도 | 라. 곡마다 모습을 바꾸고, 마지막 싸움에서는 거꾸로 되감은 주제가 같이 울린다"""
from base2 import *
import tempfile, struct, time, scipy.fft as sfft; from scipy.fft import next_fast_len as nfl; SF2 = os.environ['SF2']
NM = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def P(s): m = re.match(r'([A-G])([#b]*)(-?\d)', s); return NM[m[1]] + m[2].count('#') - m[2].count('b') + 12 * (int(m[3]) + 1)
hz = lambda p: 440 * 2 ** ((p - 69) / 12); db = lambda g: 10 ** (g / 20)
def mel(s, at=0., v=80, leg=1., tr=0):
    """'D4:2.5 E4:.5 r:1' → 음표(박, 길이, 음, 세기). '!' 는 세게"""
    o = []
    for w in s.replace('|', ' ').split():
        n, d = w.split(':'); d = float(d); h = n.endswith('!'); n = n.rstrip('!')
        if n != 'r': o += [(at, d * leg, P(q) + tr, min(127, v + 22 * h)) for q in n.split('+')]
        at += d
    return o
def blk(L, at=0., v=70, leg=1.): return mel(' '.join(f"{'+'.join(c.split())}:{d}" for d, c in L), at, v, leg)
shift = lambda L, t=0., tr=0, dv=0: [(a + t, d, p + tr, int(np.clip(v + dv, 1, 127))) for a, d, p, v in L]
rev = lambda L, end: [(end - a - d, d, p, v) for a, d, p, v in L]                                      # 되감은 가락
TH1 = 'D4:2.5 E4:.5 F4:1 | A4:3 G4:1 | F4:1.5 E4:.5 D4:1 C4:1 | A3:4'; TH2 = 'D4:2.5 E4:.5 F4:1 | C5:3 Bb4:1 | A4:1.5 G4:.5 F4:1 E4:1 | D4:4'; HEAD = 'D4:.5 E4:.5 F4:.5 A4:1.5'


class Song:
    def __init__(s, name, bpm, bars, loop=1, tail=6., beats=4, seed=1): s.name, s.b, s.D, s.loop, s.tail = name, 60 / bpm, bars * beats * 60 / bpm, loop, tail; s.n = int(round((s.D + tail) * SR)); s.dry = np.zeros((s.n, 2)); s.wet = np.zeros((s.n, 2)); s.r = np.random.RandomState(seed); s.bars = bars; s.stems = {}
    def T(s): return np.arange(s.n) / SR
    # ── 줄기: SF2 악기를 울린다
    def sf(s, notes, prog, bank=0, cc=(), hum=.007, tr=0, off=0., vib=0):
        """cc: [(박, 세기 0~1)] 표현의 곡선. tr 반음 옮겨 울린 뒤 되돌려 다른 녹음을 쓰게 한다(여럿이 같이 켜는 느낌)"""
        k = 2 ** (tr / 12); ev = []; q = np.random.RandomState(len(notes) * 7 + prog + bank * 3 + int(tr * 5) + 50); tk = lambda t: max(0, int(round(t / k * 960)))
        for a, d, p, v in notes: t = a * s.b + q.normal() * hum + off + .05; ev += [(tk(t), 1, p + tr, int(np.clip(v + q.normal() * 3, 1, 127))), (tk(max(t + .03, a * s.b + d * s.b + off + .05)), 0, p + tr, 0)]
        for (a, x), (b, y) in zip(cc, list(cc)[1:]): 
            for i in range(24): ev.append((tk((a + (b - a) * i / 24) * s.b + .05), 2, 11, int(np.clip((x + (y - x) * i / 24) * 127, 0, 127))))
        if cc: ev += [(0, 2, 11, int(cc[0][1] * 127)), (tk(cc[-1][0] * s.b + .05), 2, 11, int(cc[-1][1] * 127))]
        if vib: ev.append((0, 2, 1, vib))
        ev.sort(key=lambda e: (e[0], -e[1])); dr = bank in (120, 128); ch = 9 if dr else 0; vl = lambda n: bytes([*( [0x80 | (n >> 21) & 127] if n >> 21 else []), *([0x80 | (n >> 14) & 127] if n >> 14 else []), *([0x80 | (n >> 7) & 127] if n >> 7 else []), n & 127])
        tr_ = b'\0\xff\x51\x03\x07\xa1\x20' + (b'' if dr else bytes([0, 0xB0 | ch, 0, bank])) + bytes([0, 0xC0 | ch, prog]); t0 = 0
        for t, c, a, b in ev: tr_ += vl(t - t0) + bytes([(0x90 if c < 2 else 0xB0) | ch, int(a), int(b)]); t0 = t
        tr_ += vl(int((s.tail) * 960)) + b'\xff\x2f\0'; f = tempfile.mktemp(dir='st'); open(f + '.mid', 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 480) + b'MTrk' + struct.pack('>I', len(tr_)) + tr_)
        subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.5', '-r', str(SR), '-o', 'synth.polyphony=512', '-T', 'raw', '-O', 'float', '-F', f + '.raw', SF2, f + '.mid'], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); x = np.fromfile(f + '.raw', np.float32).reshape(-1, 2).astype(float); os.remove(f + '.raw'); os.remove(f + '.mid')
        if tr: x = fast(x, 1 / k)
        return fit(x[int(.05 * SR):], s.n)
    def ens(s, notes, prog, bank=0, cc=(), hum=.014, w=.6):
        """여럿이 켜는 소리: 반음 위아래의 다른 녹음을 좌우로 겹친다"""
        a, b, c = s.sf(notes, prog, bank, cc, hum), s.sf(notes, prog, bank, cc, hum, 1, .009), s.sf(notes, prog, bank, cc, hum, -1, .016); m = lambda x, p: x * np.array([1.4 * (1 - p), 1.4 * p]); return a + m(b, .5 - w / 2) * .8 + m(c, .5 + w / 2) * .8
    # ── 직접 만드는 소리
    def osc(s, notes, kind='saw', n=5, det=.09, a=.02, r=.15, cut=1800, res=0., fenv=0., fd=6., wide=.8, sub=0., vib=.0, cc=None):
        half = cut * 2 ** fenv < 7000 and kind != 'sin' or kind == 'sin' and max([p for _, _, p, _ in notes], default=0) < 100; K = 2 if half else 1; sr = SR // K; N_ = s.n // K + 2; x = np.zeros((N_, 2), np.float32); q = np.random.RandomState(len(notes) + int(cut)); memo = {}
        for at, d, p, v in notes:
            i = int(at * s.b * sr); m = min(int((d * s.b + r * 4) * sr), N_ - i)
            if m <= 0: continue
            key = (round(d, 3), p, v); short = d * s.b < .7                                                 # 짧게 되풀이되는 음은 세 벌만 만들어 돌려 쓴다
            if short and len(memo.get(key, ())) >= 3: y = memo[key][q.randint(3)][:m]; x[i:i + len(y)] += y; continue
            t = np.arange(m, dtype=np.float32) / sr; e = np.clip(t / a, 0, 1) * np.exp(-np.maximum(0, t - d * s.b) / r) * (v / 100) ** 1.3; y = np.zeros((m, 2), np.float32)
            for k in range(n):
                f = hz(p + (k - (n - 1) / 2) * det + q.normal() * .012); u = (f / sr) * np.arange(m) + q.rand()
                if vib: u = u + f * np.log(2) / 12 * vib * -np.cos(2 * np.pi * (4.7 + .5 * k / n) * t + k * 2) / (2 * np.pi * (4.7 + .5 * k / n)) * np.clip(t / .5, 0, 1)
                u = np.mod(u, 1).astype(np.float32); dt = f / sr
                if kind == 'saw': w = 2 * u - 1; z = u < dt; w[z] += (1 - u[z] / dt) ** 2; z = u > 1 - dt; w[z] -= ((u[z] - 1) / dt + 1) ** 2
                elif kind == 'sq': w = np.tanh(np.sin(2 * np.pi * u) * 6) * .8
                else: w = np.sin(2 * np.pi * u)
                pn = .5 + wide / 2 * ((k / max(1, n - 1)) * 2 - 1); y += w[:, None] * np.array([np.sqrt(1 - pn), np.sqrt(pn)], np.float32)
            y /= np.sqrt(n)
            if cut < 15000:
                c = cut * (.5 + v / 160)
                if fenv: lo, hi_ = lowq(y, c, res, sr), lowq(y, c * 2 ** fenv, res, sr); g = np.exp(-t * fd)[:, None]; y = lo * (1 - g) + hi_ * g
                else: y = lowq(y, c, res, sr)
            if sub: y = y + sub * np.sin(2 * np.pi * hz(p) / 2 * t)[:, None]
            y = (y * e[:, None]).astype(np.float32); x[i:i + m] += y
            if short: memo.setdefault(key, []).append(y)
        x = x.astype(float)
        if K == 2: x = np.repeat(x, 2, 0); x[1:-1:2] = (x[:-2:2] + x[2::2]) / 2; x = fit(x, s.n)
        else: x = x[:s.n]
        if cc: x *= np.interp(s.T(), [c[0] * s.b for c in cc], [c[1] for c in cc])[:, None]
        return x
    def hits(s, L, f, wide=.0, hum=.004):
        """북: [(박, 세기 0~1, 자리)]"""
        x = np.zeros((s.n, 2))
        for j, (at, v, *p) in enumerate(L):
            y = f(v, j); y = y if y.ndim > 1 else st(y); p = p[0] if p else .5; i = max(0, int((at * s.b + s.r.normal() * hum) * SR)); m = min(len(y), s.n - i)
            if m > 0: x[i:i + m] += y[:m] * np.array([1.4 * (1 - p), 1.4 * p]) if wide or p != .5 else y[:m]
        return x
    def noise(s, L, lo, hi):
        """부풀고 꺼지는 잡음: [(시작 박, 끝 박, 세기, 모양)]"""
        x = np.zeros((s.n, 2))
        for a, b, g, k in L: i = int(a * s.b * SR); m = min(int((b - a) * s.b * SR), s.n - i); u = np.linspace(0, 1, m); w = bp(s.r.normal(size=(m, 2)), lo, hi); x[i:i + m] += w * (g * (u ** k if k > 0 else (1 - u) ** -k) * np.clip((1 - u) / .01, 0, 1) * np.clip(u / .01, 0, 1))[:, None]
        return x
    # ── 섞기: 줄기의 크기를 귀에 들리는 만큼으로 맞춘 뒤 g(dB)
    def add(s, nm, x, g=0., pan=.5, send=-10., lo=None, hi=None, eq_=None, width=1., dly=0.):
        x = bp(x, lo, hi) if lo or hi else x; x = eqz(x, eq_) if eq_ else x; k = kw(x); e = np.convolve((k ** 2).sum(1)[::64], np.ones(200) / 200, 'same'); a = e > e.max() * .03
        if e.max() < 1e-12: print('빈 줄기', nm); return x
        x = x / np.sqrt(e[a].mean()) * .1 * db(g); 
        if width != 1: m = x.mean(1, keepdims=True); x = m + (x - m) * width
        if pan != .5: x = x * np.array([1.4 * np.sqrt(1 - pan) * .72, 1.4 * np.sqrt(pan) * .72]) * 1.4
        if dly: 
            for i in range(1, 6): d = int(dly * s.b * SR * i); y = x[:-d] * .5 ** i if d < s.n else None; 
            y = x.copy()
            for i in range(1, 6):
                d = int(dly * s.b * SR * i)
                if d < s.n: z = bp(x[:s.n - d] * .55 ** i, 250, 3200); y[d:] += z[:, ::-1] if i % 2 else z
            x = y
        s.dry += x; s.wet += x * db(send); s.stems[nm] = round(20 * np.log10(np.abs(x).max() + 1e-9), 1); E('TT') and print('  ', nm, s.stems[nm], '%.0fs' % time.process_time(), flush=True); return x


def lowq(y, c, res=0., sr=SR):
    c = min(c, sr * .42); b = sosfilt(butter(2, c, 'low', fs=sr, output='sos'), y, 0)
    if res: b = b + res * sosfilt(butter(1, [c * .8, min(c * 1.25, sr * .46)], 'band', fs=sr, output='sos'), y, 0)
    return b
def eqz(x, pts): x = np.asarray(x); n = nfl(len(x) + 8192, True); f = np.fft.rfftfreq(n, 1 / SR); g = 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log([p[0] for p in pts]), [p[1] for p in pts]) / 20); return sfft.irfft(sfft.rfft(np.asarray(x, np.float32), n, axis=0) * g[:, None].astype(np.float32), n, axis=0)[:len(x)].astype(x.dtype)
_h = butter(2, 60, 'high', fs=SR, output='sos')
def kw(x): return sosfilt(_h, eqz(x, ((20, 0), (1000, 0), (2200, 3.5), (20000, 4))), axis=0)
def lufs(x):
    k = kw(x); h = int(.1 * SR); e = np.add.reduceat((k ** 2).sum(1), np.arange(0, len(k) - h, h)) / h; b = np.convolve(e, np.ones(4) / 4, 'valid'); L = -.691 + 10 * np.log10(b + 1e-12); g = L > -70; r_ = -.691 + 10 * np.log10(b[g].mean()) - 10; g &= L > r_; return -.691 + 10 * np.log10(b[g].mean())
@lru_cache(None)
def hall(t60=2.9, seed=5, dark=1.):
    """큰 녹음실: 앞 반사 스무 개 남짓과 대역마다 길이가 다른 꼬리"""
    n = int((t60 * 1.15 + .2) * SR); t = np.arange(n) / SR; q = np.random.RandomState(seed); x = np.zeros((n, 2))
    for a, b, k, g in ((None, 220, 1.05, .75), (220, 900, 1.0, 1.), (900, 3000, .82, .8), (3000, 7500, .55, .42 / dark), (7500, None, .3, .16 / dark)): x += bp(q.normal(size=(n, 2)), a, b) * (np.exp(-6.9 * t / (t60 * k)) * np.clip((t - .018) / .06, 0, 1))[:, None] * g
    x /= np.sqrt((x ** 2).sum() / 2); e = np.zeros((n, 2))
    for _ in range(26): i = int(q.uniform(.012, .09) * SR); p = q.rand(); e[i] += np.array([1 - p, p]) * q.choice((-1, 1)) * np.exp(-i / SR * 14)
    x += bp(e, 120, 6500) * .35; return x
def master(s, target, glue=1., low=0., air=0., t60=2.9, wetg=0., dark=1., lift=0.):
    """고리는 넘친 꼬리를 앞에 포개고, 누르기와 자르기는 세 바퀴를 이어 가운데만 쓴다 → 이음매가 없다"""
    h = hall(t60, 5, dark); w = bp(s.wet, 140, None); n = nfl(s.n + len(h), True); f = lambda x: sfft.rfft(x, n, axis=0); w = sfft.irfft(f(w) * f(h), n, axis=0) * db(wetg); x = np.concatenate([s.dry, np.zeros((n - s.n, 2))]) + w; L = int(round(s.D * SR))
    if s.loop:
        y = np.zeros((L, 2)); 
        for i in range(0, len(x), L): p = x[i:i + L]; y[:len(p)] += p
        x = np.concatenate([y] * 3)
        del y
    x = x.astype(np.float32); s.dry = s.wet = w = None
    x = eqz(x, ((20, -14), (32, -3), (60, low), (130, low * .5), (320, -1.5), (900, 0), (3000, .5 + air * .5), (9000, 1 + air), (18000, air)))
    for lo, hi_, th, ra in ((None, 160, -21, 3.), (160, 2400, -23, 2.), (2400, None, -29, 2.)):                         # 대역 셋을 따로 누른다
        b = band(x, lo, hi_); e = np.sqrt(sosfiltfilt(butter(1, 7, 'low', fs=SR, output='sos'), (b ** 2).sum(1)).clip(1e-12)); e = e / (10 ** (lufs(x) / 20)) * 10 ** (-18 / 20); G = np.minimum(0, -(20 * np.log10(e + 1e-9) - th) * (1 - 1 / ra)) * .8 * glue; G = G - np.percentile(G, 90) * .6; x = x + b * (10 ** (G / 20) - 1).astype(np.float32)[:, None]
    x *= db(target - lufs(x)); x = np.tanh(x * 1.15) / 1.15 * .985 if glue > .5 else x; pk = np.maximum.reduce([np.abs(np.roll(x, k * 40, 0)).max(1) for k in range(-3, 4)]); g = np.minimum(1, .89 / np.maximum(pk, 1e-6)); g = np.minimum.reduce([np.roll(g, k * 30) for k in range(-6, 7)]); g = np.convolve(np.pad(g, 600, mode='edge'), np.hanning(1201) / np.hanning(1201).sum(), 'valid'); x = x * np.minimum(g, .89 / np.maximum(np.abs(x).max(1), .89))[:, None] if s.loop or 1 else x
    if s.loop: return x[L:2 * L]
    e = np.sqrt((x ** 2).sum(1)); last = np.nonzero(e > 2e-4)[0][-1]; return end_(x[:min(last, L + int(4 * SR))], 3.)
def band(x, lo, hi):
    n = nfl(len(x), True); f = np.fft.rfftfreq(n, 1 / SR); g = np.ones(len(f)); w = lambda c: 1 / (1 + (np.maximum(f, 1) / c) ** 6)
    if hi: g = g * w(hi)
    if lo: g = g * (1 - w(lo))
    return sfft.irfft(sfft.rfft(x, n, axis=0) * g[:, None].astype(np.float32), n, axis=0)[:len(x)].astype(x.dtype)
def end_(x, d): n = min(len(x), int(d * SR)); x = x.copy(); x[-n:] *= (np.linspace(1, 0, n) ** 1.6)[:, None]; return x


# ── 북과 쇠. 세기에 따라 밝기도 달라진다
mxx = lru_cache(None)(lambda n: (lambda x: x / np.abs(x).max())(raw(f'{MX}/{n}.flac')))
def taiko(v, j, k=1., big=0):
    q = np.random.RandomState(j * 13 + int(v * 50) + big); n = .9 + .9 * big; t = T(n); x = np.zeros((len(t), 2))
    for i in range(3 if big else 2):                                                                  # 여럿이 조금씩 어긋나게 친다
        f = (74 if big else 98) * k * q.uniform(.97, 1.04); o = int(q.uniform(0, .011) * SR); y = (np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * np.exp(-t * 42) + .06 * np.exp(-t * 6))) / SR) * np.exp(-t * (5.5 if big else 8)) + .45 * np.sin(2 * np.pi * np.cumsum(f * 1.59 * (1 + .4 * np.exp(-t * 40))) / SR + 1) * np.exp(-t * 15) + .25 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 22)); y += bp(q.normal(size=len(t)), 160, 1100) * np.exp(-t * 48) * (.5 + .9 * v) + bp(q.normal(size=len(t)), 1300, 5200) * np.exp(-t * 130) * 1.1 * v ** 1.6; p = q.uniform(.3, .7); x += np.roll(y, o)[:, None] * np.array([1.4 * (1 - p), 1.4 * p])
    d = fast(mxx('cinematic-hits/cinematic-drum-big'), 1.5 * k if not big else 1.05 * k); x += fit(d, len(t)) * (1.3 if big else .8); return np.tanh(x * (.5 + .5 * v)) * v ** 1.2
big = lambda v, j: taiko(v, j, .82, 1)
def rim(v, j): q = np.random.RandomState(j); t = T(.12); return (np.sin(2 * np.pi * 820 * q.uniform(.97, 1.03) * t) * np.exp(-t * 70) + np.sin(2 * np.pi * 1310 * t) * np.exp(-t * 95) * .7 + bp(q.normal(size=len(t)), 1500, 8000) * np.exp(-t * 150) * .9) * v
def snare(v, j): q = np.random.RandomState(j + 9); t = T(.35); return (np.sin(2 * np.pi * np.cumsum(190 * (1 + .5 * np.exp(-t * 60))) / SR) * np.exp(-t * 24) * .8 + bp(q.normal(size=len(t)), 900, 9000) * np.exp(-t * 19) * .75 + bp(q.normal(size=len(t)), 250, 900) * np.exp(-t * 34) * .6) * v
def kick(v, j): t = T(.5); return (np.sin(2 * np.pi * np.cumsum(44 + 130 * np.exp(-t * 46)) / SR) * np.exp(-t * 8.5) + bp(np.random.RandomState(j).normal(size=len(t)), 1200, 6000) * np.exp(-t * 260) * .35) * v
def anvil(v, j): return (fx(('opengameart/clang-1', 'opengameart/clang-4', 'impact-sounds/impactMetal_heavy_002')[j % 3], (.8, .62, .6)[j % 3], 250) if 1 else 0) * v
def tick(v, j): return fx('opengameart/clock_tick-1', (1., .86)[j % 2], 700, None, .09) * v
def shake(v, j): q = np.random.RandomState(j + 77); t = T(.09); return bp(q.normal(size=len(t)), 5200, 13000) * np.clip(t / .012, 0, 1) * np.exp(-t * 46) * v
def slam(v, j): x = mxx('cinematic-hits/cinematic-slam-massive') * .7 + fit(mxx('cinematic-hits/cinematic-drum-massive'), len(mxx('cinematic-hits/cinematic-slam-massive'))) * .8; t = T(len(x) / SR); return (x + st(np.sin(2 * np.pi * np.cumsum(33 + 60 * np.exp(-t * 7)) / SR) * np.exp(-t * 2.4)) * .7) * v
def beat(v, j): t = T(.3); return np.sin(2 * np.pi * np.cumsum(41 + 40 * np.exp(-t * 26)) / SR) * np.exp(-t * 13) * v
def pat(s, bars, at=0): return [(at + 4 * b + i * 4 / len(p), {'X': 1., 'x': .72, 'o': .5, '.': 0}[c], *a) for b in bars for p, *a in [(s,)] for i, c in enumerate(p) if c != '.']
rng = lambda a, b, k=1: range(a - 1, b, k)                                                            # 마디 a 부터 b 까지(1부터 센다)


# ── 곡들
def bass_ost(chs, pattern, oct=2): return [(4 * b + i * 4 / len(pattern), 4 / len(pattern) * .72, P(c + str(oct)) + iv, v) for b, c in chs for i, (iv, v) in enumerate(pattern) if v]
deep = lambda p: p + 12 if p < 26 else p
def spicc(s, nm, notes, g, send=-13, pan=.5, hi=5200):
    """짧게 튀기는 현: 빠른 현 묶음과 첼로, 활이 줄을 무는 소리"""
    x = s.ens(notes, 48, hum=.006) + .8 * s.sf(notes, 42, hum=.006) + .5 * s.sf(notes, 43, hum=.008); s.add(nm, x, g, pan, send, 55, hi, ((60, 0), (180, 1), (420, -2), (1500, 3), (3500, 2), (9000, 0))); t = T(.05); b = np.random.RandomState(3).normal(size=len(t)); b = bp(b, 1400, 6800) * np.exp(-t * 90); s.add(nm + '활', s.hits([(a, (v / 110) ** 2, .35 + .3 * (i % 2)) for i, (a, d, p, v) in enumerate(notes)], lambda v, j: b * v), g - 13, pan, send)
def strings(s, nm, notes, g, cc=(), send=-7, hi=6500, pan=.5, syn=-9): x = s.ens(notes, 49, 0, cc); y = s.osc(notes, 'saw', 7, .07, .35, .35, 2100, vib=.16, wide=.95, cc=cc or None); y = eqz(y, ((80, -4), (250, 1), (500, -1), (1100, 2), (2600, -2), (6000, -10))); s.add(nm, x / (x.std() + 1e-9) + y / (y.std() + 1e-9) * db(syn), g, pan, send, 60, hi)
def horns(s, nm, notes, g, cc=(), send=-7, pan=.42, low=1, bright=0.): x = s.ens(notes, 60, 0, cc, .010, .3) + .7 * s.sf(notes, 60, 1, cc, .012); x = x + .6 * s.sf(notes, 57, 0, cc, .012) if low else x; x = np.tanh(x / (np.abs(x).max() + 1e-9) * (1.2 + bright * 2)); s.add(nm, x, g, pan, send, 70, 4200 + 4000 * bright)
def choir(s, nm, notes, g, cc=(), send=-5): x = s.ens(notes, 52, 0, cc, .02, .8) + .5 * s.sf(notes, 53, 0, cc, .02); s.add(nm, x, g, .5, send, 110, 7000)
def piano(s, nm, notes, g, felt=0, send=-9, **k): x = s.sf(notes, 0, hum=.009); s.add(nm, x, g, .5, send, None, 4600 if felt else None, ((60, 0), (250, 1.5 if felt else 0), (2000, 0), (5000, -2 if felt else 0), (9000, 0)), **k)
def sub(s, nm, notes, g): s.add(nm, s.osc(notes, 'sin', 1, 0, .03, .12, 20000, wide=0) + .25 * s.osc(notes, 'saw', 1, 0, .03, .12, 160, wide=0), g, .5, -40)


def title():
    s = Song('mu_title', 64, 24, seed=3); C = ['D3 A3 D4', 'D3 A3 E4'] * 2 + ['D3 A3 F4', 'Bb2 F3 D4', 'G2 D3 Bb3', 'A2 E3 A3', 'D3 A3 F4', 'F2 C3 A3', 'G2 D3 Bb3', 'A2 D3 A3', 'D3 A3 F4 D5', 'Bb2 F3 D4 F4', 'F2 C3 A3 F4', 'E3 C4 G4 C5', 'G2 D3 Bb3 G4', 'F2 D3 A3 F4', 'Bb2 F3 D4 Bb4', 'A2 E3 A3 E4', 'D3 A3 F4', 'D3 A3 D4', 'D3 A3', 'D3 A3']; pad = blk([(4, c) for c in C], v=66)
    cc = ((0, .35), (16, .45), (30, .62), (44, .72), (48, .85), (62, .95), (76, 1.), (81, .7), (90, .4), (96, .3)); strings(s, '현', pad, -4, cc)
    roots = ['D2'] * 4 + ['D2', 'Bb1', 'G1', 'A1', 'D2', 'F1', 'G1', 'A1', 'D2', 'Bb1', 'F1', 'E1', 'G1', 'F1', 'Bb1', 'A1', 'D2', 'D2', 'D2', 'D2']; low = blk([(4, c) for c in roots], v=78); s.add('낮은 현', s.ens(low, 43, 0, cc) + .8 * s.sf(low, 42, 0, cc, .02), -6, .55, -10, 34, 1800); sub(s, '바닥', blk([(4, c) for c in roots], v=60), -13)
    piano(s, '피아노', mel('r:2 A4:2 D5:2.5 E5:.5 F5:1 A5:4 r:2 G5:2', 0, 62) + mel('D3+A3:4 r:4 D3+A3:4', 0, 46) + mel('r:4 D5:1 E5:1 F5:2 A5:4', 80, 52) + mel('D2+D3:4', 48, 80) + mel('r:1 A4:1 F5:2 E5:4 D5:8', 84, 44) , -5, 1, -6)
    s.add('홀로 첼로', s.sf(mel(TH1, 16, 84, 1.03, -12) + mel(TH2, 32, 90, 1.03, -12), 42, 0, ((16, .4), (19, .8), (22, .95), (30, .6), (33, .8), (38, 1.), (47, .7)), .02, vib=52) + .4 * s.sf(mel(TH1, 16, 70, 1.03, -12) + mel(TH2, 32, 74, 1.03, -12), 49, 1, (), .02), -2.5, .42, -7, 60, 5200)
    M2 = 'D4:2.5 E4:.5 F4:1 | A4:3 G4:1 | F4:1.5 E4:.5 D4:1 C4:1 | C4:2 E4:2 | D4:2.5 E4:.5 F4:1 | A4:3 G4:1 | F4:1.5 E4:.5 D4:1 C4:1 | D4:2 C#4:2 | D4:6'; horns(s, '호른', mel(TH1, 16, 40) [:0] + mel(M2, 48, 92, 1.03), -3, ((48, .6), (52, .8), (64, .9), (74, 1.), (80, .75), (86, .2)), bright=.25); hi = mel(M2, 48, 88, 1.03, 12); strings(s, '높은 현', hi, -4, ((48, .5), (56, .8), (68, 1.), (78, .9), (86, .1)), hi=9000)
    choir(s, '합창', blk([(4, c) for c in C[12:20]], 48, 80), -8, ((48, .3), (60, .7), (74, 1.), (80, .4))); s.add('팀파니', s.sf([(a, .5, P(p), v) for a, p, v in ((47, 'A2', 60), (47.5, 'A2', 80), (48, 'D2', 110), (56, 'F2', 90), (63.5, 'G2', 80), (64, 'G2', 105), (72, 'Bb2', 100), (76, 'A2', 90), (78, 'A2', 80), (78.5, 'A2', 86), (79, 'A2', 95), (79.5, 'A2', 104), (80, 'D2', 115))], 47), -9, .55, -8)
    s.add('큰북', s.hits([(48, .9), (52, .5), (56, .7), (60, .55), (64, .95), (68, .6), (72, .85), (75, .5), (76, .8), (78, .6), (79, .7), (80, 1.)], big), -5, .5, -9); s.add('부풂', s.noise([(44, 48, 1., 3), (60, 64, .6, 3), (76, 80, 1., 3)], 1800, 9000), -20, .5, -8); s.add('바람', s.noise([(0, 48, .5, .3), (48, 96, .5, -.3)], 160, 900), -21, .5, -12); s.add('먼 쇠', s.hits([(8, .5, .2), (24, .4, .8), (86, .5, .3)], lambda v, j: fast(anvil(v, j), .5)), -22, .5, -2); return master(s, -16.5, low=1., air=3., t60=3.4)


def sneak():
    s = Song('mu_sneak', 80, 20, seed=4); q = s.r; bars = range(20); pu = [(4 * b + i * .5, .3, P('D2') + (0 if b % 8 < 6 else 1 if b % 8 == 6 else -2), (92, 50, 64, 46, 84, 48, 70, 54)[i]) for b in bars for i in range(8)]
    s.add('맥박', s.osc(pu, 'saw', 3, .06, .004, .05, 210, .8, 1.7, 16, .5), -3, .5, -18, 40, 1500); s.add('맥박2', s.osc([(a + .25, d, p + 12, v * .5) for a, d, p, v in pu[::2]], 'sq', 2, .1, .003, .04, 420, .5, 1.5, 20, .9), -15, .62, -9, dly=.75); sub(s, '심장', [(4 * b + o, .4, P('D1') + (0 if b % 8 < 6 else 1 if b % 8 == 6 else -2), v) for b in bars for o, v in ((0, 96), (2.5, 62))], -9)
    C = ['D3 A3 E4', 'D3 A3 E4', 'D3 Bb3 F4', 'D3 Bb3 F4', 'D3 A3 E4', 'D3 A3 E4', 'Eb3 Bb3 G4', 'C3 G3 Eb4']; pad = [n for b in range(0, 20) for n in blk([(4, C[b % 8])], 4 * b, 60)]; cc = [(4 * b + o, g) for b in range(0, 20, 2) for o, g in ((0, .25), (5, .8), (7.9, .25))]; strings(s, '낮은 물결', shift(pad, 0, -12), -9, cc, -6, 1500)
    H = mel('D5:1 E5:1 F5:1 A5:5', 0, 74); m = shift(H, 16) + shift(H, 44, -12) + mel('A5:1 F5:1 E5:1 D5:5', 64, 70); s.add('뜯는 소리', s.sf(m, 46) + .7 * s.sf(m, 92) + .5 * s.sf(shift(m, 0, 12), 11), -8, .38, -3, 200, 5000, dly=.75); s.add('낮은 뜯기', s.sf([(4 * b + o, .5, P('D2') + iv, v) for b in range(2, 20, 2) for o, iv, v in ((0, 0, 84), (1.5, 7, 60), (3, 5, 52), (5.5, 3, 62))], 45) + s.sf([(4 * b + o, .5, P('D2') + iv, v) for b in range(2, 20, 2) for o, iv, v in ((0, 0, 84), (1.5, 7, 60), (3, 5, 52), (5.5, 3, 62))], 43), -9, .6, -7, 45, 2600)
    s.add('시계', s.hits([(4 * b + i, .8 if i % 2 == 0 else .55, .3 + .4 * (i % 2)) for b in bars for i in range(4)], tick), -17, .5, -9); s.add('흔듦', s.hits([(4 * b + i * .25, (.7, .25, .4, .3)[i % 4] * (1 if b % 4 > 1 else .55), .7) for b in bars for i in range(16)], shake), -21, .5, -12)
    s.add('먼 쇠', s.hits([(14, .7, .2), (38, .6, .85), (62.5, .7, .3), (75, .5, .7)], lambda v, j: fast(anvil(v, j), .42)), -17, .5, 0); s.add('숨', s.noise([(12, 16, .8, 2), (28, 32, 1., 2.5), (44, 48, .7, 2), (60, 64, 1., 2.5), (76, 80, .9, 2.5)], 300, 2400), -20, .5, -6); s.add('밑북', s.hits([(0, .8), (16, .6), (32, .8), (48, .6), (64, .8), (30, .35), (30.5, .4), (31, .5), (62, .4), (62.75, .5), (63.5, .6)], big), -10, .5, -5); return master(s, -21, low=1.5, dark=1.5, t60=3.2, glue=.6)


OST1 = [(0, 112), (0, 62), (1, 80), (0, 60), (3, 100), (0, 62), (1, 78), (0, 64), (0, 108), (0, 62), (1, 80), (0, 60), (-2, 98), (0, 62), (1, 78), (0, 66)]
def fight1():
    s = Song('mu_fight1', 124, 36, seed=5); R_ = {**{b: 'D' for b in range(36)}, 14: 'Bb', 15: 'C', 18: 'Bb', 19: 'C', 26: 'Bb', 27: 'C', 30: 'G', 31: 'A', 34: 'Bb', 35: 'C'}; on = [b for b in range(36) if not 20 <= b < 24]; lowo = lambda b: 1 if R_[b] in ('Bb', 'A', 'G') else 2
    o = [n for b in on for n in bass_ost([(b, R_[b])], OST1, lowo(b))]; spicc(s, '밑현', o, -2.5); spicc(s, '밑현 위', shift([n for n in o if n[0] >= 48], 0, 12, -14), -7, pan=.62)
    sb = [(4 * b + i * .5, .4, deep(P(R_[b] + str(lowo(b) - 1))), (104, 64, 80, 66, 98, 66, 84, 74)[i]) for b in on if b >= 4 for i in range(8)]; s.add('톱니 저음', np.tanh(s.osc(sb, 'saw', 3, .08, .004, .05, 260, .7, 2., 12, .5) * 1.6), -5, .5, -22, 36, 3200); sub(s, '바닥', [(4 * b, 3.6, deep(P(R_[b] + str(lowo(b) - 1))), 80) for b in on if b >= 4], -11)
    s.add('큰북', s.hits(pat('X.....x.X.......', on) + pat('........X...x.x.', rng(4, 36, 4)) + [(80, 1), (88, .8)], big), -1.5, .5, -10); s.add('북', s.hits([(a, v, .35 + .3 * (i % 2)) for i, (a, v) in enumerate(pat('x.oox.o.x.ooxox.', [b for b in on if b % 2 == 0]) + pat('x.oox.o.xoxoXoxX', [b for b in on if b % 2]))], taiko), -4, .5, -11); s.add('테', s.hits(pat('..o...o...o...oo', [b for b in on if b >= 12]), rim), -15, .64, -12); s.add('작은북', s.hits(pat('....X.......X..o', [b for b in on if b >= 12]), snare), -9, .5, -9); s.add('쇠', s.hits([(4 * b + 2, .8, .3 + .4 * (b % 4 > 1)) for b in on if b % 2 and b >= 8], anvil), -15, .5, -5)
    ST = 'D4!:.5 E4:.5 F4:.5 A4!:2.5 r:4'; H = [n for b in (4, 6, 8, 10, 24, 28, 32) for n in mel(ST, 4 * b, 100, .9)]; horns(s, '금관', H + shift(H, 0, -12) + shift([(a, d, P('Bb3') if p == P('F4') else p, v) for a, d, p, v in H if a >= 96], 0, 0), -3, bright=.7); up = blk([(8, 'D4 F4 A4'), (4, 'D4 F4 Bb4'), (4, 'E4 G4 C5'), (8, 'F4 A4 D5'), (4, 'F4 Bb4 D5'), (4, 'G4 C5 E5')], 48, 92)
    up2 = blk([(8, 'D4 F4 A4 D5'), (4, 'D4 F4 Bb4 D5'), (4, 'E4 G4 C5 E5'), (4, 'F4 A4 D5'), (2, 'F4 A4 D5'), (2, 'E4 A4 D5'), (4, 'D4 G4 Bb4'), (4, 'E4 A4 C#5'), (8, 'F4 A4 D5 F5'), (4, 'F4 Bb4 D5 F5'), (4, 'G4 C5 E5 G5')], 96, 100); strings(s, '윗현', up + up2, -4, ((48, .5), (62, .9), (64, .6), (79, 1.), (80, .0), (96, .7), (110, 1.), (112, .8), (126, 1.), (128, .85), (143.8, 1.)), hi=8500); hl = mel('A5:4 G5:4 F5:4 E5:4 D5:4 A5:4 Bb5:4 C6:4', 48, 84) + mel('D6:4 C6:4 Bb5:4 C6:4 A5:4 A5:4 Bb5:4 C#6:4 D6:8 F6:4 E6:4', 96, 92); s.add('떨리는 현', s.ens(hl, 44, 0, (), .02), -9, .55, -7, 300, 9000)
    choir(s, '합창', [n for n in up2], -10, ((96, .5), (120, .9), (143, 1.))); s.add('숨 고름', s.osc(blk([(8, 'D2 A2'), (8, 'D2 Bb2')], 80, 80), 'saw', 7, .1, 1., .4, 320, .6, wide=1.), -8, .5, -7); s.add('시계', s.hits([(80 + i * .5, .9 if i % 2 == 0 else .5, .3 + .4 * (i % 2)) for i in range(32)], tick), -12, .5, -8); s.add('부풂', s.noise([(12, 16, .6, 3), (44, 48, .9, 3), (88, 96, 1., 2.6), (140, 144, .6, 3)], 900, 9000), -13, .5, -9); s.add('쾅', s.hits([(96, 1.), (0, .7), (48, .7)], slam), -6, .5, -7); s.add('심벌', s.sf([(a, 3, 49, v) for a, v in ((0, 90), (48, 96), (64, 80), (96, 112), (112, 90), (128, 100))], 48, 128), -14, .5, -8); return master(s, -14, low=1.5, air=.5, t60=2.3)


def fight2():
    s = Song('mu_fight2', 148, 44, seed=6); sec = lambda b: 'G' if b < 16 else ('Eb' if b % 8 in (0, 1, 2) else 'F' if b % 8 == 3 else 'G') if b < 24 else 'G' if b < 28 else ('G', 'G', 'Eb', 'F', 'C', 'C', 'D', 'D')[(b - 28) % 8]; O = {'G': 1, 'Eb': 2, 'F': 1, 'C': 2, 'D': 2}; brk = range(24, 28); on = [b for b in range(44) if b not in brk]; TR = [(0, 116), (0, 58), (0, 58), (7, 104), (0, 58), (6, 70), (3, 108), (1, 74)]     # 3+3+2
    o = [n for b in on for n in bass_ost([(b, sec(b))], TR, O[sec(b)] + 0)]; spicc(s, '밑현', shift(o, 0, 12), -3, hi=6000); g8 = [(4 * b + i * .25, .2, P(sec(b) + str(O[sec(b)])), (112, 40, 52, 44, 60, 40, 108, 44, 52, 42, 58, 44, 110, 46, 70, 52)[i]) for b in on for i in range(16)]; s.add('톱니 저음', np.tanh(s.osc(g8, 'saw', 3, .1, .003, .035, 330, .9, 2.3, 18, .6) * 1.7), -4, .5, -20, 36, 4500); sub(s, '바닥', [(4 * b + o_, 1.3, P(sec(b) + str(O[sec(b)])), 90) for b in on for o_ in (0, 1.5, 3)], -11)
    s.add('큰북', s.hits(pat('X.....X.....X...', on) + pat('x.x.x.x.xxxxXXXX', [27]), big), -2, .5, -11); s.add('북', s.hits([(a, v, .3 + .4 * (i % 2)) for i, (a, v) in enumerate(pat('XooxooX.ooxoX.xo', [b for b in on if b % 4 != 3]) + pat('XooxooXoxoxoXxXx', [b for b in on if b % 4 == 3]))], lambda v, j: taiko(v, j, 1.16)), -4, .5, -12); s.add('작은북', s.hits(pat('....x.......x.oo', [b for b in on if b >= 8]), snare), -8, .5, -10); s.add('흔듦', s.hits(pat('xooxooxoxooxooxo', [b for b in on if b >= 8]), shake), -17, .66, -14); s.add('쇠', s.hits([(4 * b + 3, .9, .25 + .5 * (b % 4 == 1)) for b in on if b % 2], anvil), -13, .5, -6)
    IN = 'G4!:.75 F4:.75 Eb4:.5 Bb3!:2 r:4'; H = [n for b in (4, 6, 12, 14) for n in mel(IN, 4 * b, 102, .92)] + [n for b in (28, 36) for n in mel('G4:3 A4:1 Bb4:2 D5:2 Eb5:4 C5:2 A4:2 | G4:3 A4:1 G4:2 Eb4:2 D4:8', 4 * b, 104, 1.)]; horns(s, '금관', H + shift(H, 0, -12), -2.5, bright=.8)
    ch = [n for b in range(16, 24) for n in blk([(4, {'G': 'G3 Bb3 D4 G4', 'Eb': 'G3 Bb3 Eb4 G4', 'F': 'A3 C4 F4 A4'}[sec(b)])], 4 * b, 94)] + [n for b in range(28, 44) for n in blk([(4, {'G': 'G3 D4 G4 Bb4', 'Eb': 'G3 Eb4 G4 Bb4', 'F': 'A3 C4 F4 A4', 'C': 'G3 C4 Eb4 G4', 'D': 'A3 D4 F#4 A4'}[sec(b)])], 4 * b, 98)]; strings(s, '윗현', ch, -5, ((64, .6), (95, 1.), (96, .1), (112, .8), (144, .8), (175.9, 1.)), hi=8500); choir(s, '합창', [n for n in ch if n[0] >= 112], -8, ((112, .6), (140, 1.), (144, .7), (175.9, 1.)))
    s.add('떨리는 현', s.ens(mel('D5:8 Eb5:8 D5:8 F5:8', 32, 80) + mel('G5+Eb6:12 A5+F6:4 G5+D6:16', 64, 90) + mel('Bb5+D6:8 G5+Eb6:4 A5+F6:4 G5+Eb6:8 F#5+D6:8', 112, 94) + mel('Bb5+D6:8 G5+Eb6:4 A5+F6:4 G5+G6:8 A5+F#6:8', 144, 98), 44, 0, (), .02), -8, .5, -8, 300, 9500); s.add('솟구침', s.osc([(96, 16, P('G2'), 90), (96, 16, P('D3'), 80)], 'saw', 7, .22, 5., .1, 900, .6, wide=1., cc=((96, .1), (111.5, 1.), (112, 0))), -9, .5, -8); s.add('심장', s.hits([(96 + i * 2 + o_, v) for i in range(6) for o_, v in ((0, 1.), (.5, .7))], beat), -8, .5, -20)
    s.add('부풂', s.noise([(28, 32, .6, 3), (60, 64, .9, 3), (100, 112, 1., 2.4), (172, 176, .6, 3)], 900, 10000), -13, .5, -9); s.add('쾅', s.hits([(112, 1.), (64, .7), (96, .8)], slam), -6, .5, -7); s.add('심벌', s.sf([(a, 3, 49, v) for a, v in ((0, 90), (32, 80), (64, 100), (112, 112), (128, 84), (144, 100), (160, 84))], 48, 128), -14, .5, -9); return master(s, -14, low=1.5, air=.5, t60=2.0)


def tense():
    s = Song('mu_tense', 60, 16, seed=7); hi = blk([(16, 'A5 Bb5'), (16, 'A5 D6'), (16, 'Bb5 E6'), (16, 'A5 Bb5 F6')], 0, 70); cc = [(b * 8 + o, g) for b in range(8) for o, g in ((0, .35), (4.5, .85), (7.9, .35))]; x = s.ens(hi, 49, 0, cc, .05, .9); s.add('가는 현', eqz(x, ((400, -20), (900, -4), (2500, 2), (6000, 4), (12000, 0))), -5, .5, -4, 500); s.add('떨리는 현', s.sf(shift(hi, .5), 44, 0, [(b * 16 + o, g) for b in range(4) for o, g in ((0, .15), (10, .7), (15.9, .15))], .03), -13, .6, -5, 500)
    s.add('휘파람 현', s.osc(mel('D6:8 E6:8 F6:8 A6:16 r:8 A6:4 F6:4 E6:8', 0, 70), 'sin', 3, .05, 1.2, .8, 20000, wide=.9, vib=.22) + s.noise([(0, 32, .02, .5), (32, 64, .02, -.5)], 3500, 9000), -14, .45, -2, 800); s.add('심장', s.hits([(b + o, v) for b in range(0, 64, 2) for o, v in ((0, 1.), (.33, .6))], beat), -9, .5, -24)
    low = blk([(16, 'D2'), (16, 'D2'), (16, 'Eb2'), (16, 'D2')], 0, 70); l2 = [(b * 16 + o, g) for b in range(4) for o, g in ((0, .3), (8, .8), (15.9, .3))]; s.add('낮은 현', s.ens(low, 43, 0, l2) + s.sf(shift(low, 0, 7), 42, 0, l2, .03) * .5, -9, .55, -7, 34, 900); s.add('그르렁', s.osc(low, 'saw', 5, .13, 3., 1., 150, .9, wide=.9), -13, .5, -12, 32); s.add('거꾸로 피아노', s.sf(mel('D3+D4+A4:6', 0, 80), 0)[:0] if 0 else revswell(s, [(12, 'D3 A3 E4'), (28, 'D3 A3 F4'), (44, 'Eb3 Bb3 G4'), (60, 'D3 A3 E4')]), -11, .5, -3)
    s.add('시계', s.hits([(i, .8 if i % 2 == 0 else .5, .35 + .3 * (i % 2)) for i in range(64)], tick), -21, .5, -8); s.add('먼 쇠', s.hits([(20, .6, .15), (37, .5, .85), (54, .6, .3)], lambda v, j: fast(anvil(v, j), .36)), -19, .5, 1); s.add('바람', s.noise([(0, 32, .6, .4), (32, 64, .6, -.4)], 200, 1100), -23, .5, -12); return master(s, -23, low=1., dark=1., t60=3.8, glue=.5)
def revswell(s, L):
    """피아노 화음을 거꾸로 돌려 부풀어 오르게 한다. 끝이 박에 딱 맞는다"""
    x = np.zeros((s.n, 2))
    for at, c in L: q = Song('x', 60 / s.b, 2, tail=3.); y = q.sf(blk([(6, c)], 0, 96), 0)[:int(4.2 * s.b * SR * 1.)]; y = y[::-1] * (np.linspace(0, 1, len(y)) ** 1.6)[:, None]; i = int(at * s.b * SR) - len(y); y = y[max(0, -i):]; i = max(0, i); x[i:i + len(y)] += y
    return x


def air():
    s = Song('mu_air', 120, 32, seed=8); C = [('D', 'D3 F3 A3 D4'), ('Bb', 'D3 F3 Bb3 D4'), ('F', 'C3 F3 A3 C4'), ('C', 'E3 G3 C4 E4')]; at = lambda b: C[(b if b < 20 else b - 20) // 2 % 4]; brk = range(16, 20); on = [b for b in range(32) if b not in brk]; q = s.r
    ar = [(4 * b + i * .25, .18, P(at(b)[1].split()[(0, 2, 1, 3, 2, 1, 3, 2)[i % 8]]) + 12 * (i % 16 >= 8), (96, 56, 70, 58, 86, 54, 74, 60)[i % 8]) for b in range(32) for i in range(16)]; env_ = ((0, .5), (32, .8), (64, .35), (79, .9), (80, .75), (112, 1.), (127.9, .5)); a = s.osc(ar, 'saw', 2, .12, .003, .05, 900, .9, 1.8, 14, .9, cc=env_); s.add('물결', a, -7, .42, -9, 180, 9000, dly=.75); s.add('물결2', s.osc(shift(ar, 0, 12), 'sq', 1, 0, .002, .03, 1600, .4, 1., 20, 0, cc=env_), -17, .7, -7, 400, dly=.75)
    lo = lambda b: P(at(b)[0] + ('1' if at(b)[0] in ('F', 'Bb') else '2')) - (12 if at(b)[0] in ('D', 'C') else 0); bs = [(4 * b + i * .5 + .0, .42, lo(b) + (12 if i % 4 == 3 else 0), (100, 82, 90, 86)[i % 4]) for b in on for i in range(8)]; d = np.ones(s.n); t = s.T()
    for b in on:
        for k in (0, 1, 2, 3): i = int((4 * b + k) * s.b * SR); m = int(.22 * SR); d[i:i + m] = np.minimum(d[i:i + m], np.linspace(.15, 1, m) ** .8)[:len(d[i:i + m])]
    s.add('달리는 저음', np.tanh(s.osc(bs, 'saw', 3, .09, .004, .05, 300, .9, 2., 10, .4) * 1.6) * d[:, None], -3.5, .5, -24, 36, 3800); sub(s, '바닥', [(8 * b, 7.6, lo(2 * b), 80) for b in range(16) if 2 * b not in brk], -11); s.add('찬 북', s.hits([(4 * b + k, 1. if k % 2 == 0 else .85) for b in on for k in range(4)], kick), -4, .5, -26); s.add('손뼉', s.hits([(4 * b + k, .9) for b in on if b >= 8 for k in (1, 3)], snare), -10, .5, -8); s.add('흔듦', s.hits(pat('oxoxoxoxoxoxoxxx', [b for b in on if b >= 4]), shake), -17, .62, -14)
    s.add('북', s.hits(pat('X..x..x.X..x..xx', [b for b in on if b % 4 == 3 or b >= 20]), taiko), -8, .5, -10); s.add('큰북', s.hits([(0, .9), (32, .9), (64, .7), (80, 1.), (96, .8), (112, .9)], big), -5, .5, -8); pad = [n for b in range(0, 32, 2) for n in blk([(8, at(b)[1])], 4 * b, 76)]; x = s.osc(pad, 'saw', 7, .11, .5, .5, 1300, .3, wide=1., cc=env_) * (.35 + .65 * d)[:, None]; s.add('넓은 톱니', x, -9, .5, -8, 160, 6000); strings(s, '현', shift(pad, 0, 12), -8, ((0, .3), (32, .7), (64, .3), (80, .8), (127.9, .6)), hi=8000)
    T2 = 'D4:3 E4:1 F4:4 | D5:6 C5:2 | A4:3 G4:1 F4:4 | G4:4 E4:4'; m = mel(T2, 32, 96, 1.02) + mel(T2, 80, 104, 1.02); horns(s, '호른', m, -2.5, ((32, .7), (62, .9), (80, .85), (110, 1.), (114, .3)), bright=.5); strings(s, '윗현', shift([n for n in m if n[0] >= 80], 0, 12), -5, hi=9500); s.add('날개', s.noise([(0, 64, 1., .1), (64, 128, 1., -.1)], 90, 1400) * (np.sin(np.pi * t / s.b * 4) ** 4)[:, None], -15, .5, -14); s.add('무전 삑', s.osc(mel('D6:.25 r:.25 A6:.25 r:7.25', 64, 60) + mel('D6:.25 r:.25 A6:.25 r:7.25', 8, 40), 'sin', 1, 0, .002, .02, 20000, wide=0), -20, .7, -4, dly=.75)
    s.add('부풂', s.noise([(28, 32, .7, 3), (68, 80, 1., 2.6), (124, 128, .7, 3)], 700, 10000), -12, .5, -9); s.add('쾅', s.hits([(80, 1.), (0, .5)], slam), -7, .5, -7); s.add('심벌', s.sf([(a, 3, 49, v) for a, v in ((32, 84), (80, 108), (96, 80), (112, 90))], 48, 128), -15, .5, -8); return master(s, -14.5, low=1.5, air=1., t60=2.4)


def sad():
    s = Song('mu_sad', 64, 24, loop=0, tail=7., seed=9); A = lambda c: [P(x) for x in c.split()]; ch = ['D3 A3 F4', 'Bb2 F3 D4', 'F2 C3 A3', 'C3 G3 E4', 'D3 A3 F4', 'Bb2 F3 D4', 'G2 D3 Bb3', 'A2 E3 C#4', 'D3 A3 F4', 'F2 C3 A3', 'G2 D3 Bb3', 'D3 A3 F4', 'Bb2 F3 D4', 'A2 F3 C4', 'G2 D3 Bb3', 'F2 D3 A3', 'Bb2 F3 D4', 'C3 G3 E4', 'A2 E3 D4', 'A2 E3 C#4', 'D3 A3 F4', 'Bb2 F3 D4', 'D3 A3', 'D2 A2 D3']; L = []
    for b, c in enumerate(ch):
        a = A(c); full = 12 <= b < 20; v = 50 + 10 * full - (6 if b > 19 else 0); pt = [(0, 0), (.5, 1), (1, 2), (1.5, 1)] + ([(2, 2), (2.5, 1), (3, 2), (3.5, 1)] if full else [(2, 2)]) if len(a) > 2 and b < 22 else [(0, 0), (1, 1)]; L += [(4 * b + o, 4 - o, a[i], v + (8 if o == 0 else 0) - 4 * (i == 1)) for o, i in pt if i < len(a)]
    top = mel('r:2 A4:2 | D5:3 C5:1 | A4:4 | G4:3 E4:1', 0, 58) + mel(TH1, 48, 78, 1., 12)[:0] + mel('D5:2.5 E5:.5 F5:1 | A5:3 G5:1 | F5:1.5 E5:.5 D5:1 C5:1 | A4:4 | D5:2.5 E5:.5 F5:1 | G5:3 E5:1 | D5:2 E5:2 | C#5:4', 48, 80) + mel('A4:2 F4:1 E4:1 | D4:4 | r:2 A5:2 | D5:4', 80, 54); piano(s, '피아노', L + top, -2, 1, -8)
    ce = mel(TH1, 16, 86, 1.03, -12) + mel(TH2, 32, 92, 1.03, -12) + mel('D4:4 C4:2 A3:2 | Bb3:3 A3:1 G3:2 A3:2 | Bb3:2 D4:2 C4:2 E4:2 | D4:4 C#4:4 | D4:6 r:2', 48, 84, 1.03); cv = ((16, .35), (18.5, .75), (20, .9), (23, .8), (27, .7), (31, .4), (32, .5), (36, 1.), (42, .85), (47, .4), (48, .5), (60, .85), (68, .95), (78, .7), (86, .0)); c1 = s.sf(ce, 42, 0, cv, .022, vib=58); s.add('첼로', c1 + .35 * s.sf(ce, 49, 1, cv, .03) + .0, -1, .44, -6.5, 55, 9000, ((60, 0), (200, 1.5), (900, -1.5), (2500, 1), (6000, -3)))
    pad = blk([(4, c) for c in ch[8:21]], 32, 56); strings(s, '현', pad, -9, ((32, .15), (46, .5), (60, .85), (76, .95), (84, .2), (86, 0)), -4, 3800); s.add('높은 현', s.ens(mel('A5:8 F5:4 G5:4 | F5:4 E5:4 | D5:4 C#5:4', 48, 66), 49, 0, ((48, .1), (64, .7), (79, .6), (80, .1)), .03), -14, .58, -3, 300, 7000); sub(s, '바닥', [(4 * b, 3.8, A(ch[b])[0] - 12 * (A(ch[b])[0] > 42), 60) for b in range(12, 21)], -17); s.add('숨', s.noise([(0, 60, .4, .2), (60, 96, .4, -.6)], 200, 1400), -29, .5, -10); return master(s, -19.5, low=.5, air=3., t60=3.2, glue=.45)


def final():
    s = Song('mu_final', 132, 44, seed=10); H2 = ['D', 'F', 'Bb', 'A', 'D', 'F', 'D', 'A']; H3 = ['D', 'F', 'Bb', 'C', 'G', 'A']; root = lambda b: 'D' if b < 8 else H2[(b - 8) // 2] if b < 24 else ('D', 'D', 'F', 'F', 'D', 'D', 'Bb', 'A')[b - 24] if b < 32 else H3[(b - 32) // 2]; V = {'D': 'D3 A3 D4 F4', 'Bb': 'D3 Bb3 D4 F4', 'G': 'D3 G3 Bb3 D4', 'A': 'C#3 A3 C#4 E4', 'F': 'C3 A3 C4 F4', 'C': 'C3 G3 C4 E4'}; ot = lambda c: 1 if c in ('Bb', 'G', 'A', 'F') else 2; brk = range(24, 32); dr = [b for b in range(44) if b not in brk]
    OS = [(0, 114), (0, 60), (0, 74), (0, 62), (3, 104), (0, 62), (1, 78), (0, 64), (0, 110), (0, 60), (0, 74), (7, 88), (8, 104), (7, 80), (3, 78), (1, 70)]; o = [n for b in range(44) if b not in range(24, 28) for n in bass_ost([(b, root(b))], [(iv if root(b) == 'D' or iv in (0, 7) else 12 if iv == 8 else 7, v - 14 * (b in brk)) for iv, v in OS], ot(root(b)))]; spicc(s, '밑현', o, -3); spicc(s, '밑현 위', shift(o, 0, 12, -12), -6, pan=.6)
    sb = [(4 * b + i * .5, .42, P(root(b) + str(ot(root(b)) - (root(b) in 'DC'))), (108, 66, 84, 68, 102, 68, 88, 78)[i]) for b in dr for i in range(8)]; s.add('톱니 저음', np.tanh(s.osc(sb, 'saw', 3, .08, .004, .05, 280, .7, 2., 12, .5) * 1.7), -5, .5, -22, 36, 3600); sub(s, '바닥', [(4 * b, 3.8, deep(P(root(b) + '1')), 90) for b in range(44)], -10)
    s.add('큰북', s.hits(pat('X...x.x.X...x...', dr) + pat('X.......x.......', brk) + pat('X.x.X.xxXxXxXXXX', [31, 43]), big), -1, .5, -9); s.add('북', s.hits([(a, v, .3 + .4 * (i % 2)) for i, (a, v) in enumerate(pat('XoxoXooxXoxoXoxx', [b for b in dr if b % 2 == 0]) + pat('XoxoXooxXxoxXxXX', [b for b in dr if b % 2]))], taiko), -3.5, .5, -10); s.add('작은북', s.hits(pat('....X..o....X.oo', [b for b in dr if b >= 8]) + pat('oooooooooooooooo', [30]) + pat('xxxxxxxxXXXXXXXX', [31]), snare), -8, .5, -8); s.add('쇠', s.hits([(4 * b + 2, .9, .3 + .4 * (b % 4 > 1)) for b in dr if b % 2 == 0], anvil), -13, .5, -4); s.add('팀파니', s.sf([(4 * b + o_, .5, P(root(b) + ('2')), v) for b in range(44) if b % 2 == 0 for o_, v in ((0, 118), (6.5, 78), (7, 88), (7.5, 98))], 47), -8, .56, -8)
    call = [n for b in (0, 2, 4, 6) for n in mel('D4!:.5 E4:.5 F4:.5 A4!:2.5 r:4', 4 * b, 106, .92)]; dbl = lambda L, at: [(at + a * 2, d * 2, p, v) for a, d, p, v in L]; t1, t2 = dbl(mel(TH1, 0, 104, 1.02), 32), dbl(mel(TH2.replace('D4:4', 'C#4:4'), 0, 108, 1.02), 64); F3 = 'D4:2.5 E4:.5 F4:1 | A4:3 G4:1 | F4:1.5 E4:.5 D4:1 C4:1 | E4:2 G4:2 | D5:2.5 C5:.5 Bb4:1 | A4:4'; t3 = dbl(mel(F3, 0, 112, 1.02), 128); back = mel('A3:8 C4:2 D4:2 E4:1 F4:3 G4:2 A4:6 F4:2 E4:1 D4:1 C#4:4', 96, 100); back3 = mel('A3:8 C4:2 D4:2 E4:1 F4:3 G4:2 Bb4:6 F4:2 E4:1 D4:1 E4:4 G4:4 Bb4:4 A4:4 E4:2 C#4:2', 128, 104)
    horns(s, '금관', call + shift(call, 0, -12) + t1 + t2 + t3, -1.5, bright=.7); s.add('나팔', s.ens(shift(t2, 0, 12)[:0] + shift(t3, 0, 0), 56, 0, (), .012, .4) + .6 * s.sf(t3, 61, 0, (), .012), -6, .56, -8, 150, 7500); back = shift(back, 0, -12); horns(s, '되감은 금관', back + shift(back3, 0, -12), -3.5, pan=.6, bright=.5); s.add('튜바', s.sf(shift(back, 0, -12) + shift(back3, 0, -24), 58), -8, .5, -10, 40, 1500)
    hs = shift(t1, 0, 12) + shift(t2, 0, 12) + shift(t3, 0, 12) + shift(t3, 0, 24, -10); strings(s, '윗현', hs, -3, ((32, .6), (60, .9), (92, 1.), (96, .3), (128, .9), (175.9, 1.)), hi=9500); s.add('되감은 유리', s.sf(shift(back3, 0, 24) + shift(back, 0, 36), 98) + s.sf(shift(back3, 0, 24) + shift(back, 0, 36), 9) * .5, -14, .4, -4, 400)
    cc = [(4 * b, V[root(b)], 8 if b + 1 < 44 and root(b + 1) == root(b) else 4) for b in range(8, 44) if b % 2 == 0 or root(b) != root(b - 1)]; pd = [n for a, c, d in cc for n in blk([(d, c)], a, 100)]; strings(s, '가운데 현', pd, -7, ((32, .5), (64, .8), (95, 1.), (96, .5), (127, .9), (128, .9), (175.9, 1.)), hi=6000); choir(s, '합창', shift([n for n in pd if n[0] >= 64], 0, 12), -4, ((64, .7), (94, 1.), (96, .4), (126, .95), (128, .95), (175.9, 1.))); s.add('끊는 합창', s.ens([(4 * b + o_, .35, P(x), v) for b in range(24, 32) for o_, v in ((0, 112), (1.5, 92), (3, 100)) for x in V[root(b)].split()], 52), -6, .5, -5, 120, 6500)
    s.add('부풂', s.noise([(28, 32, .7, 3), (60, 64, .6, 3), (112, 128, 1., 2.4), (172, 176, .7, 3)], 900, 10000), -12, .5, -8); s.add('쾅', s.hits([(0, .8), (32, .9), (96, .9), (128, 1.)], slam), -5, .5, -6); s.add('심벌', s.sf([(a, 3, 49, v) for a, v in ((0, 96), (32, 108), (48, 84), (64, 104), (80, 88), (128, 118), (144, 98), (160, 104))], 48, 128), -13, .5, -7); return master(s, -13, low=1.5, air=.5, t60=2.8)


def end():
    s = Song('mu_end', 60, 15, loop=0, tail=8., seed=11); ch = ['D3 A3 F#4', 'B2 F#3 D4', 'G2 D3 B3', 'A2 E3 C#4', 'D3 A3 F#4', 'F#2 C#3 A3', 'G2 D3 B3', 'A2 E3 A3', 'B2 F#3 D4 F#4', 'G2 D3 B3 G4', 'F#2 D3 A3 F#4', 'A2 E3 A3 E4', 'D3 A3 F#4 D5', 'G2 D3 B3 D4', 'D2 A2 D3 F#3 A3']; L = []
    for b, c in enumerate(ch[:12]): a = [P(x) for x in c.split()]; L += [(4 * b + o, 4 - o, a[i], 54 + 6 * (o == 0)) for o, i in ((0, 0), (.5, 1), (1, 2), (1.5, 1), (2, 2), (2.5, 1), (3, 2), (3.5, 1))]
    L += blk([(4, 'D2 D3 A3'), (4, 'G2 D3'), (8, 'D2 A2 D3')], 48, 58); top = 'D5:2.5 E5:.5 F#5:1 | A5:3 F#5:1 | G5:1.5 F#5:.5 E5:1 D5:1 | E5:4 | D5:2.5 E5:.5 F#5:1 | C#6:3 A5:1 | B5:1.5 A5:.5 G5:1 F#5:1 | E5:4'; piano(s, '피아노', L + mel(top, 0, 74) + mel('D5:1 E5:1 F#5:2 | B5:4 | A5:8', 48, 58), -2, 1, -7)
    ce = mel('B3:2.5 C#4:.5 D4:1 | B3:3 D4:1 | A3:1.5 B3:.5 D4:1 E4:1 | D4:2 C#4:2 | D4:4 | B3:2 D4:2 | A3:7', 32, 88, 1.03); cv = ((16, .3), (32, .55), (44, 1.), (50, .8), (58, .5), (62, 0)); s.add('첼로', s.sf(mel('F#3:4 A3:4 G3:4 E3:4', 16, 70, 1.03) + ce, 42, 0, cv, .02, vib=56) + .35 * s.sf(ce, 49, 1, cv, .03), -3, .44, -6, 55, 5600); strings(s, '현', blk([(4, c) for c in ch[4:14]], 16, 66) + blk([(6, ch[14])], 56, 60), -5, ((16, .2), (32, .6), (46, 1.), (50, .9), (58, .5), (62, .15)), -5, 6500); strings(s, '윗현', mel('D5:2.5 E5:.5 F#5:1 | B5:3 A5:1 | F#5:1.5 E5:.5 D5:1 A5:1 | B5:2 C#6:2 | D6:6', 32, 84, 1.03), -6, ((32, .4), (44, 1.), (50, .8), (56, 0)), hi=9000); horns(s, '호른', mel('F#4:4 G4:4 A4:4 B4:2 A4:2 F#4:4 G4:4 F#4:6', 32, 76), -9, ((32, .3), (46, .9), (52, .6), (61, .1)))
    choir(s, '합창', blk([(4, c) for c in ch[8:13]], 32, 76), -12, ((32, .2), (46, .9), (52, .2))); sub(s, '바닥', [(4 * b, 3.8, P(ch[b].split()[0]) - 12 * (P(ch[b].split()[0]) > 42), 66) for b in range(6, 14)] + [(56, 6, P('D2'), 60)], -13); s.add('북', s.hits([(32, .6), (40, .5), (46, .45), (47, .55), (48, .8)], big), -10, .5, -5); s.add('부풂', s.noise([(44, 48, .7, 3)], 2000, 9000), -24, .5, -6); return master(s, -17, low=.8, air=2.5, t60=3.4, glue=.6)


MU = dict(mu_title=title, mu_sneak=sneak, mu_fight1=fight1, mu_fight2=fight2, mu_tense=tense, mu_air=air, mu_sad=sad, mu_final=final, mu_end=end)
