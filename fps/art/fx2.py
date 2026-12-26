"""이야기 모드의 효과음. python fx2.py [이름 정규식] → fx/*.mp3 를 만들고 data/fx2.mp3 + data/fx2.json({이름: [시작 바이트, 길이 바이트, 초, 고리 시작 초(고리만)]}) 한 묶음으로 잇는다
진짜 녹음(CC0: 총, 헬기, 비행기, 차 사고, 금속, 시계)을 뼈대로 하고 낮은 층, 엔진, 울림은 계산이다. 고리는 한 바퀴의 앞뒤를 고리 그대로 이어 붙여 담아서, 압축이 앞에 빈칸을 붙여도 이음매가 없다"""
from base2 import *
sys.argv += [''] ; r = np.random.RandomState(90); nz = lambda d, ch=0, rr=None: (rr or r).normal(size=(int(round(d * SR)), 2) if ch else int(round(d * SR)))
st2 = lambda x, w=.5: x if x.ndim > 1 else np.stack([x, np.roll(x, int(.0004 * SR * w))], 1)
def E(n, a, d): t = T(n); return np.clip(t / max(a, 1e-4), 0, 1) * np.exp(-np.maximum(0, t - a) * d)
def ring(x, D):
    """D 초에 딱 맞는 고리: 넘치는 뒤를 앞에 포개 넣는다(같은 힘으로 넘어가기)"""
    n = int(round(D * SR)); c = len(x) - n; f = np.sqrt(np.linspace(0, 1, c)); f = f[:, None] if x.ndim > 1 else f; y = x[:n].copy(); y[:c] = x[:c] * f + x[n:] * f[::-1]; return y
def rnoise(D, lo, hi, ch=1, o=2): return ring(bp(nz(D + 1.5, ch), lo, hi, o)[int(.5 * SR):], D)            # 고리로 도는 잡음
def cadd(a, b, t, g=1.):
    """고리에 더하기: 끝을 넘으면 앞으로 돌아온다"""
    n = len(a); b = st2(b) if a.ndim > 1 else mono(b); i = int(round(t * SR)); ix = (i + np.arange(len(b))) % n; np.add.at(a, ix, b * g); return a
def tone(D, f, fm=0., fr=1.): f = round(f * D) / D; fr = max(1, round(fr * D)) / D; t = np.arange(int(round(D * SR))) / SR; return 2 * np.pi * f * t + (fm * np.sin(2 * np.pi * fr * t))
rmsn = lambda x: x / (np.sqrt((x ** 2).mean()) + 1e-9)
def eq(x, pts):
    X = x if x.ndim > 1 else x[:, None]; f = np.fft.rfftfreq(len(X), 1 / SR); g = 10 ** (np.interp(np.log(np.maximum(f, 20)), np.log([p[0] for p in pts]), [p[1] for p in pts]) / 20); y = np.fft.irfft(np.fft.rfft(X, axis=0) * g[:, None], len(X), axis=0); return y if x.ndim > 1 else y[:, 0]     # 고리에도 쓸 수 있다(원으로 도는 이퀄라이저)
@lru_cache(None)
def IR(k):
    if k == 'cabin': return rir((14, 3.0, 2.5), (6, 1.6, 1.2), (7.2, 1.2, 1.4), (.92, .88, .78, .5), (.75, .55, .35, .16), .9, 31, 1.4)          # 비행기 뱃속: 길고 좁은 쇠통
    if k == 'big': n = 4.2; t = T(n); rr = np.random.RandomState(5); x = sum(bp(rr.normal(size=(len(t), 2)), a, b) * np.exp(-t * 6.9 / q)[:, None] * g for a, b, q, g in ((None, 250, 4.2, 1.), (250, 1200, 3.4, .8), (1200, 5000, 2.2, .5))) * np.clip(t / .03, 0, 1)[:, None]; return x / np.sqrt((x ** 2).sum() / 2) * .5
    return IRS(k)
def wet(x, k, g):
    h = IR(k).copy(); h[0] = 0; x = st2(x, 0); y = np.stack([fftconvolve(x[:, c], h[:, c]) for c in (0, 1)], 1) * g; y[:len(x)] += x; return y
def end(x, d): n = min(len(x), int(d * SR)); x = x.copy(); f = np.linspace(1, 0, n) ** 1.5; x[-n:] = (x[-n:].T * f).T; return x
rec = lambda n, k=1., lo=None, hi=None: rmsn(bp(fast(raw(f'{FX}/{n}.mp3', 1), k), lo, hi))
mx = lambda n, k=1., lo=None, hi=None: (lambda x: norm(bp(fast(x, k), lo, hi), 1))(raw(f'{MX}/{n}.flac'))
M = lambda n, k=1., d=None, lo=None, hi=None: fx(n, k, lo, hi, d)
soft = lambda x, k=1.: np.tanh(x * k)
def punch(x, low=-8., mid=6., hi=4., drv=1.5, f=62, dec=None):
    """작은 스피커에서도 들리게: 배 밑의 저음에 쏠린 힘을 가슴과 귀 쪽으로 옮기고 눌러 두껍게"""
    x = eq(x, ((20, low - 6), (f * .7, low), (f * 1.5, 0), (220, mid), (1100, mid), (2600, hi), (9000, hi * .6), (20000, 0))); return np.tanh(x / (np.sqrt((x[:int(.35 * SR)] ** 2).mean()) + 1e-9) * drv * .55) * (1 if dec is None else (dec[0] + (1 - dec[0]) * np.exp(-np.maximum(0, np.arange(len(x)) / SR - .03) * dec[1]))[:, None])
def bang_(n=2.4, big=1., seed=1, lo=30, crack=1., far_=0.):
    """폭발: 앞의 찢는 충격, 배를 치는 저음, 구르는 불덩이, 진짜 총성을 아주 느리게 돌린 몸통, 떨어지는 파편"""
    q = np.random.RandomState(seed); t = T(n); w = q.normal(size=(len(t), 2)); p = np.zeros(len(t)); m = int(.0016 * SR); p[:m] = np.linspace(4., -3.4, m)
    x = bp(w, 45, 900) * (np.exp(-t * 7 / big) + .45 * np.exp(-t * 2.1 / big))[:, None] * 1.8 + bp(w[::-1], 900, 6500) * (np.exp(-t * 22) + .12 * np.exp(-t * 4 / big))[:, None] * 1.0 * crack
    x += (sweep(95 / big ** .5, lo, 7, 2.6 / big, n) * 2.6)[:, None] + bp(p, 120)[:, None] * 1.5 * crack; x += fit(fast(take(rif + 'springfield-1917-3006-mid-shot1')[0], .42 / big ** .3), len(t)) * 3.0 + fit(fast(take(sho + 'nova-mid-shot1')[0], .33 / big ** .3), len(t)) * 2.6
    gust = bp(q.normal(size=len(t)), None, 6); gust = 1 + .5 * gust / gust.std() * np.clip(t / .3, 0, 1) * np.exp(-t * 1.2); x = soft(fat(x, .20, 4, 18) * gust[:, None], 1.15)
    return bp(x, None, 20000 * (1 - far_) + 420 * far_) if far_ else x
def debris(n, k, seed=3, a=.3, sp=.7, lo=900, hi=4800):
    q = np.random.RandomState(seed); x = np.zeros((int(n * SR), 2))
    for _ in range(k): y = click(q.uniform(lo, hi), .06, 1.8, 1.); p = q.uniform(.15, .85); i = a + abs(q.normal()) * sp; x = fit(add(x, np.stack([y * p, y * (1 - p)], 1), min(i, n - .1), q.uniform(.04, .22)), len(x))
    return x
# ── 헬기
def heli_in():
    D = 6.; bl = 17; n = int(D * SR); x = np.zeros((n, 2)); q = np.random.RandomState(1); trk = (1., .86, .95, .80)                          # 날개 넷이 조금씩 다르게 친다
    for i in range(int(D * bl)):
        t = T(.16); h = sweep(74, 34, 26, 17, .16) * 1.5 + bp(q.normal(size=len(t)), 45, 240) * np.exp(-t * 26) * 1.1 + bp(q.normal(size=len(t)), 300, 1500) * np.exp(-((t - .012) / .012) ** 2) * .22; cadd(x, st2(h, 6 * np.sin(i)), i / bl, trk[i % 4] * q.uniform(.94, 1.05))
    x = rmsn(x); air = rmsn(rnoise(D, 70, 700)) * .55 + rmsn(rnoise(D, 700, 3200)) * .16; b = np.arange(n) / SR; air *= (1 + .35 * np.sin(2 * np.pi * bl * b - .8) + .25 * np.sin(2 * np.pi * 2 / D * b))[:, None]
    wh = sum(np.sin(tone(D, f, m, 3.)) * g for f, m, g in ((612, 1.2, .16), (1224, 1.6, .10), (1838, 2., .06), (2960, 1.4, .07), (5320, 2.2, .022))) * (1 + .22 * np.sin(2 * np.pi * bl * b)); tb = rmsn(rnoise(D, 2600, 7200)) * .07
    y = x * .62 + air * .75 + wh[:, None] * .55 + tb
    for i, (at, g) in enumerate(((.7, .05), (1.9, .035), (3.05, .05), (4.4, .04), (5.3, .03))): cadd(y, np.stack([(s := M('impact-sounds/impactTin_medium_00%d' % (i % 5), .8, .2, 300, 5000)) * .3, s], 1), at, g)
    y = y + .25 * eq(y, ((20, -60), (120, -60), (180, 0), (420, 2), (700, -60), (22000, -60))); return norm(soft(eq(y, ((20, -10), (45, -3), (100, 0), (260, 3), (900, 3), (4000, 1), (20000, -6))), .6), .72), D
def bestloop(x, lo, hi):
    """녹음에서 가장 잘 맞물리는 한 바퀴의 길이를 찾는다"""
    m = mono(x); e = bp(m, None, 1200); w = int(.35 * SR); a = e[:w]; best = max(range(int(lo * SR), min(len(m) - w, int(hi * SR)), 12), key=lambda k: (a * e[k:k + w]).sum() / (np.sqrt((e[k:k + w] ** 2).sum()) + 1e-6)); return best
def heli_out():
    x = rec('opengameart/helicopter-1', .98, 28)[int(.4 * SR):]; k = bestloop(x, 5., 8.); D = k / SR; c = int(.35 * SR); y = ring(x[:k + c], D); lo = eq(y, ((20, 4), (90, 3), (200, 0), (1500, 0), (5000, -4), (20000, -14))); L = np.stack([lo, .72 * lo + .28 * np.roll(lo, int(.011 * SR))], 1); L = np.stack([L[:, 0] * .92 + .2 * np.roll(L[:, 1], int(.019 * SR)), L[:, 1]], 1)
    b = np.arange(len(y)) / SR; tb = sum(np.sin(tone(D, f, 1.2, 2.)) * g for f, g in ((980, .03), (2210, .022), (3140, .012))); h = np.fft.irfft(np.fft.rfft(L, axis=0) * np.fft.rfft(ringfit(IR('yard'), len(L)), axis=0), len(L), axis=0); return norm(soft(L * .8 + h * .22 + tb[:, None], .55), .85), D
def ringfit(h, n): o = np.zeros((n, 2)); [o.__setitem__(slice(0, len(p)), o[:len(p)] + p) for p in np.split(h, range(n, len(h), n))]; return o
def heli_fall():
    n = 4.6; t = T(n); u = t / n; q = np.random.RandomState(8); f = 17 * (1 + .25 * u) * (1 + .10 * np.sin(2 * np.pi * 1.4 * t)); ph = np.cumsum(f) / SR; b = np.abs(np.sin(np.pi * ph)) ** 5; x = bp(q.normal(size=(len(t), 2)), 40, 320) * b[:, None] * 2.2; w = 612 * (1 - .45 * u ** 1.6) * (1 + .03 * np.sin(2 * np.pi * 5 * t)); p = 2 * np.pi * np.cumsum(w) / SR; wh = (np.sin(p) * .5 + np.sin(2.01 * p) * .35 + np.sin(4.8 * p) * .18) * (.4 + .6 * u)
    wd = bp(q.normal(size=(len(t), 2)), 180, 2600) * (u ** 1.5 * (1 + .4 * np.sin(2 * np.pi * 1.4 * t)))[:, None] * 1.5; x = x + wh[:, None] * .7 + wd; pan = .5 + .38 * np.sin(2 * np.pi * 1.4 * t); x *= np.stack([1.4 * (1 - pan), 1.4 * pan], 1)
    for at, nm, k, g in ((.0, 'opengameart/clang-2', .5, 1.4), (.05, 'sci-fi-sounds/explosionCrunch_003', .8, 1.6), (.9, 'rpg-audio/creak2', .45, .8), (1.7, 'opengameart/clang-3', .4, .9), (2.4, 'rpg-audio/creak3', .4, .9), (3.1, 'impact-sounds/impactTin_medium_001', .4, .7), (3.6, 'rpg-audio/creak1', .5, .8)): x = fit(add(x, st2(M(nm, k)), at, g), len(t))
    return norm(end(soft(x, .55), .03), .92)
def heli_warn():
    D = 1.2; x = np.zeros(int(D * SR)); q = T(.17)
    for i in range(4): f = (1480, 1110)[i % 2]; p = 2 * np.pi * f * q; cadd(x, (np.sin(p) + .5 * np.sin(2 * p) + .4 * np.sin(3 * p) + .2 * np.sin(5 * p)) * np.clip(q / .004, 0, 1) * np.clip((.17 - q) / .01, 0, 1), i * .3)
    return norm(eq(soft(x, 1.1), ((20, -40), (400, -16), (900, 0), (3200, 0), (6000, -12), (20000, -40))), .5), D
def crash():
    n = 11.; t = T(n); x = np.zeros((len(t), 2)); q = np.random.RandomState(4)
    def P(y, at, g, p=.5): nonlocal x; x = fit(add(x, st2(y) * np.array([2 * (1 - p), 2 * p]), at, g), len(t))
    P(bang_(2.6, 1.5, 9, 24, .7), 0, 1.5); P(M('opengameart/car_crash-1', .62), .0, 1.6, .4); P(M('opengameart/car_crash-2', .5), .16, 1.3, .65)
    for at, nm, k, g, p in ((.0, 'impact-sounds/impactMetal_heavy_000', .5, 1.4, .5), (.09, 'opengameart/clang-2', .42, 1., .3), (.30, 'impact-sounds/impactPlate_heavy_001', .42, 1.2, .7), (.42, 'sci-fi-sounds/explosionCrunch_001', .7, 1.2, .5), (.62, 'impact-sounds/impactGlass_heavy_002', .8, .9, .25), (.70, 'impact-sounds/impactGlass_heavy_000', .7, .8, .75), (.95, 'opengameart/clang-3', .38, .8, .6), (1.2, 'rpg-audio/creak2', .35, 1., .35), (1.55, 'impact-sounds/impactTin_medium_003', .45, .6, .7), (1.9, 'rpg-audio/creak3', .3, .8, .6), (2.5, 'opengameart/chain-2', .7, .35, .3), (3.0, 'impact-sounds/impactMetal_light_002', .5, .25, .7), (3.9, 'rpg-audio/creak1', .35, .3, .4)): P(M(nm, k), at, g, p)
    b = np.abs(np.sin(np.pi * np.cumsum(np.interp(t, (0, 1.1, 1.3), (13, 4, 0))) / SR)) ** 8 * (t < 1.15); x += bp(q.normal(size=(len(t), 2)), 60, 1800) * b[:, None] * 2.2                             # 날개가 땅을 치며 멎는다
    x += debris(n, 60, 11, .5, 1.1); x = punch(x, low=-7, mid=6, hi=4, drv=1.6); lp = np.interp(t, (0, .55, 1.6, 4), (1, .75, .22, .08))[:, None]; x = x * lp + bp(x, None, 380) * (1 - lp) * 1.3; x *= np.interp(t, (0, 2.2, 4.6, 6), (1, .7, .16, .0))[:, None]                                        # 귀가 먹어 간다
    s = (np.sin(2 * np.pi * 3870 * t) + .5 * np.sin(2 * np.pi * 4630 * t + 1) + .22 * np.sin(2 * np.pi * 7100 * t)) * np.interp(t, (0, .5, 1.3, 3.5, 10.8), (0, .02, .16, .13, 0)); w = bp(nz(n, 1, q), None, 130) * np.interp(t, (0, 1.5, 3, 9, 11), (0, .2, .5, .35, 0))[:, None]; f = sum(M('opengameart/campfire-1', .6, None, None, 700)[:int(9 * SR)][:1] for _ in (0,)); return norm(x + s[:, None] * np.array([1., .9]) + w, .97)
# ── 회전식 기관총
def gat_spin_(ph, q, k=1.):
    p = 2 * np.pi * ph; return np.sin(p) * .5 + np.sin(2 * p + .4) * .34 + np.sin(3 * p) * .30 + np.sin(6 * p + 1) * .22 + np.sin(9.02 * p) * .10
def gat_spin():
    D = 2.; n = int(D * SR); ph = np.arange(n) / SR * 150; q = np.random.RandomState(2); x = gat_spin_(ph, q) + rmsn(rnoise(D, 700, 5200, 0)) * .30 * (1 + .5 * np.sin(2 * np.pi * 50 * np.arange(n) / SR)); 
    for i in range(int(D * 50)): cadd(x, thud(1200, 5200, 260, .015), i / 50, .20 * q.uniform(.7, 1.2))
    return norm(eq(soft(x, .8), ((20, -30), (90, -6), (200, 0), (3000, 0), (9000, -8), (20000, -20))), .5), D
def gat_up():
    n = .85; t = T(n); u = t / n; f = 150 * (1 - np.exp(-u * 4.2)) / (1 - np.exp(-4.2)); ph = np.cumsum(f) / SR; x = gat_spin_(ph, r) * np.clip(u * 3, .1, 1) + bp(nz(n), 700, 5200) * .22 * u; x = add(x, M('mechanical/mechanical-switch-heavy', .9), 0, .9)[:len(t)]; x += (np.mod(ph / 3, 1) < .06) * nz(n) * .35; return norm(eq(soft(x, .8), ((20, -30), (90, -6), (200, 0), (3000, 0), (9000, -8), (20000, -20))), .5)
def gat_down():
    n = 1.9; t = T(n); f = 150 * np.exp(-t * 1.9); ph = np.cumsum(f) / SR; e = np.clip(1 - t / n, 0, 1) ** 1.2; x = gat_spin_(ph, r) * e + bp(nz(n), 500, 3800) * .22 * e * np.exp(-t * 2); x += (np.mod(ph / 3, 1) < .05) * nz(n) * .4 * e; x = add(x, M('mechanical/mechanical-latch-heavy', .7), 1.62, .35)[:len(t)]; return norm(end(eq(soft(x, .8), ((20, -30), (90, -6), (200, 0), (3000, 0), (9000, -8), (20000, -20))), .1), .5)
def gshot(i, q): x = GUNS[f'g_rifle{i % 3}'](); y = x[:int(.16 * SR)] * np.exp(-T(.16) * 24)[:, None]; return fast(y, q.uniform(.86, .93))
def gat_fire():
    D = 1.6; R_ = 45; q = np.random.RandomState(6); x = np.zeros((int(D * SR), 2)); L = [gshot(i, q) for i in range(9)]
    for i in range(int(D * R_)): cadd(x, L[q.randint(9)], (i + q.uniform(-.05, .05)) / R_, q.uniform(.75, 1.05)); cadd(x, sweep(96, 46, 30, 34, .07), i / R_, .55)
    b = np.arange(len(x)) / SR; x = rmsn(x) + rmsn(rnoise(D, 200, 1800)) * .32 + gat_spin_(b * 150, q)[:, None] * .14
    for i in range(14): cadd(x, shell(i % 4)[:int(.2 * SR)], q.uniform(0, D), .10)
    return norm(soft(eq(x, ((20, -14), (45, -4), (90, -5), (150, 0), (300, 3), (900, 5), (2500, 6), (7000, 5), (16000, -4))), .85), .92), D
def gat_start():
    n = .30; q = np.random.RandomState(7); x = np.zeros((int(n * SR), 2)); at = 0.; i = 0
    while at < n - .02: x = fit(add(x, gshot(i, q), at, .7 + .3 * min(1, at / .1)), len(x)); x = fit(add(x, st2(sweep(110, 46, 30, 30, .08)), at, .6), len(x)); at += 1 / (30 + 15 * min(1, at / .12)); i += 1
    return norm(end(soft(eq(rmsn(x), ((20, -14), (45, -4), (90, -5), (150, 0), (300, 3), (900, 5), (2500, 6), (7000, 5), (16000, -4))), .85), .02), .92)
def gat_end(): x = GUNS['tail_out'](); x = fit(x, 1.9 * SR) * .9; x = fit(add(x, st2(gat_down()), .02, .35), len(x)); x = fit(add(x, wet(M('impact-sounds/impactMetal_light_001', 1.3, .2), 'yard', .5), .05, .15), len(x)); return norm(end(x, .4), .75)
# ── 박격포
def mortar_drop(): return mech([(0, M('mechanical/mechanical-slider-heavy', .8, .3, 200), .8), (.05, M('opengameart/wrench-1', .7, .3, 200, 5000), .3), (.30, M('impact-sounds/impactMetal_medium_004', .55, .3), .9), (.31, thud(120, 700, 40, .15), .8)], .55, .7)
def mortar_fire():
    n = 1.9; t = T(n); q = np.random.RandomState(12); tube = sum(np.sin(2 * np.pi * f * t + p) * np.exp(-t * d) * g for f, d, g, p in ((148, 11, 1., 0), (297, 16, .5, 1), (445, 22, .3, 2), (610, 30, .16, .4))); x = bang_(n, .75, 13, 38, .55) * .9 + (tube * 1.5 + sweep(130, 42, 14, 6.5, n) * 1.6 + bp(q.normal(size=len(t)), 180, 2600) * np.exp(-t * 26) * 1.6)[:, None]; x = fit(wet(soft(x, .9), 'yard', .5), len(t)); return norm(end(punch(x, dec=(0.16, 5.5)), .7), .96)
def mortar_whistle():
    n = 2.4; t = T(n); u = t / n; q = np.random.RandomState(14); f = 2350 * (1 - u) ** .8 * .55 + 780 - 250 * u ** 3; vib = 1 + .010 * np.sin(2 * np.pi * 19 * t) + .006 * np.sin(2 * np.pi * 31 * t); p = 2 * np.pi * np.cumsum(f * vib) / SR; a = np.sin(p) + .28 * np.sin(2 * p + 1) + .10 * np.sin(3 * p); nb = bp(q.normal(size=len(t)), 500, 4500); nb = nb * np.sin(p * .98); g = np.exp((u - 1) * 3.6) * np.clip((n - t) / .03, 0, 1) * (.5 + .5 * u); x = a * .8 + nb * .9 + bp(q.normal(size=len(t)), 200, 1500) * .5 * u; return norm(fit(wet(x * g, 'yard', .35), len(t)), .8)
def mortar_hit(): x = bang_(3.0, 1.15, 21, 28, 1.) + debris(3., 70, 22, .3, .9) * 1.3; q = T(3.); x += bp(nz(3., 1), 1400, 7000) * (np.exp(-((q - .7) / .35) ** 2) * .06)[:, None]; return norm(end(punch(fit(wet(x, 'yard', .35), len(q)), mid=7, hi=9, dec=(0.2, 3.4)), .8), .97)
def mortar_far(k=0): x = bang_(3.6, 1.5, 31 + k, 26, .12, .93 - .02 * k); n = len(x); x = fit(wet(x, 'yard', .9), n) + .5 * np.roll(bp(x, None, 300), int(.21 * SR), 0) * (np.arange(n) > int(.21 * SR))[:, None]; return norm(end(punch(fast(x, 1 - .1 * k), low=-6, mid=5, hi=2, f=50, dec=(0.35, 2.2)), 1.4), .85)
# ── 공중 지원기: 기내에서 듣는 둔탁한 소리
def inside(x, wetk=.9, lp=1500): y = wet(x, 'cabin', wetk); return eq(y, ((20, -6), (45, 0), (90, 3), (240, 1.5), (700, -2), (lp, -9), (lp * 2.5, -22), (20000, -50)))
def ac_in():
    D = 8.; b = np.arange(int(D * SR)) / SR; x = np.zeros(len(b)); 
    for f, g in ((68, 1.), (68.25, .8), (68.5, .5), (136, .5), (136.5, .4), (204, .28), (272.5, .16), (341, .10), (17, .35)): x += np.sin(tone(D, f, .5, .25) + f) * g                                 # 프로펠러 넷이 어긋나며 웅웅거린다
    y = st2(rmsn(x), 0) * .8 + rmsn(rnoise(D, 40, 420)) * .55 + rmsn(rnoise(D, 420, 2400)) * .13 + rmsn(rnoise(D, 2400, 8000)) * .018 + (np.sin(tone(D, 398)) * .035 + np.sin(tone(D, 796, .5, 1)) * .012)[:, None]; y[:, 1] = np.roll(y[:, 1], int(.007 * SR))
    for i, (at, g) in enumerate(((1.1, .06), (3.4, .05), (5.9, .06))): cadd(y, np.stack([s := M('rpg-audio/creak%d' % (i + 1), .5, .6, 120, 1500), s * .5], 1), at, g)
    return norm(soft(y, .6), .6), D
def ac25():
    t = T(.55); q = np.random.RandomState(41); x = st2(sweep(120, 44, 24, 13, .55) * 2.0 + bp(q.normal(size=len(t)), 70, 520) * np.exp(-t * 30) * 1.6) + fit(fast(GUNS['g_ak1'](), .72), len(t)) * np.exp(-t * 26)[:, None] * 1.3; y = fit(inside(x, .8, 1900), int(.8 * SR)); y = add(y, M('impact-sounds/impactMetal_light_003', .8, .14, 600), .05, .16 * np.abs(y).max()); return norm(end(punch(y, low=-3, mid=9, hi=8, drv=1.7, dec=(0.05, 9)), .3), .85)
def ac40():
    n = 1.1; t = T(n); q = np.random.RandomState(42); x = st2(sweep(96, 34, 15, 7.5, n) * 2.6 + bp(q.normal(size=len(t)), 45, 420) * np.exp(-t * 15) * 2.) + fit(fast(GUNS['g_sniper0'](), .55), len(t)) * np.exp(-t * 11)[:, None] * 1.6; y = fit(inside(x, 1., 1500), int(1.5 * SR)); y = add(y, M('impact-sounds/impactMetal_heavy_002', .7, .3, 200), .11, .30 * np.abs(y).max()); y = add(y, wet(M('impact-sounds/impactBell_heavy_001', 1.1, .5, 500), 'cabin', .6), .52, .10 * np.abs(y).max()); return norm(end(punch(y, low=-4, mid=9, hi=7, drv=1.7, dec=(0.35, 7)), .5), .93)
def ac105():
    n = 2.0; t = T(n); q = np.random.RandomState(43); x = bang_(n, 1.3, 44, 22, .35) * 1.2 + st2(sweep(70, 22, 8, 3.6, n) * 3.2 + bp(q.normal(size=len(t)), 30, 260) * np.exp(-t * 7) * 2.2) + fit(fast(GUNS['g_heavy0'](), .42), len(t)) * 1.6; y = fit(inside(x, 1.1, 1100), int(2.6 * SR)); y = add(y, wet(M('impact-sounds/impactMetal_heavy_004', .45, .6, 90), 'cabin', .8), .16, .35 * np.abs(y).max()); y = add(y, wet(M('rpg-audio/creak2', .5, .8, 100, 2000), 'cabin', .8), .5, .14 * np.abs(y).max()); return norm(end(punch(y, low=-8, mid=8, hi=6, drv=1.9, f=50, dec=(0.25, 2.6)), .8), .97)
def ac40_load(): return norm(end(inside(mech([(0, M('mechanical/mechanical-slider-heavy', .9, .3, 150), .7), (.22, M('impact-sounds/impactMetal_heavy_001', .8, .3), .9), (.30, M('mechanical/mechanical-lock-heavy', .7, .25), .9), (.33, thud(120, 900, 40, .15), .8)], .7), .5, 3200)[:int(1. * SR)], .3), .65)
def ac105_load(): return norm(end(inside(mech([(0, M('rpg-audio/metalLatch', .6, .3), .7), (.25, M('mechanical/mechanical-slider-heavy', .55, .6, 100), .9), (.75, M('impact-sounds/impactMetal_heavy_003', .5, .5), 1.2), (.77, thud(60, 500, 24, .25), 1.2), (1.15, M('mechanical/mechanical-lock-heavy', .5, .5), 1.1), (1.17, thud(80, 700, 30, .2), .9), (1.17, M('opengameart/clang-4', .5, .5), .4)], 1.6), .6, 2800)[:int(2.0 * SR)], .5), .75)
def ac25_hit(): n = .9; x = bang_(n, .55, 51, 48, .8) + debris(n, 26, 52, .08, .25) * 1.2; return norm(end(punch(eq(fit(wet(x, 'yard', .4), int(n * SR)), ((20, -10), (60, 0), (2500, -1), (6000, -7), (20000, -24))), low=-5, mid=9, hi=9, dec=(0.12, 7)), .4), .85)
def ac40_hit(): n = 2.0; x = bang_(n, .95, 53, 34, .7) + debris(n, 44, 54, .2, .5); return norm(end(punch(eq(fit(wet(x, 'yard', .5), int(n * SR)), ((20, -3), (50, 1), (2500, -2), (6000, -9), (20000, -26))), low=-6, mid=8, dec=(0.2, 3.8)), .8), .93)
def ac105_hit(): n = 4.2; x = bang_(n, 1.9, 55, 22, .6) + debris(n, 90, 56, .5, 1.1) * .9; x = x + .5 * np.roll(bp(x, None, 260), int(.31 * SR), 0) * (np.arange(len(x)) > int(.31 * SR))[:, None]; return norm(end(punch(eq(fit(wet(x, 'yard', .7), int(n * SR)), ((20, 2), (45, 2), (2000, -2), (5000, -10), (20000, -28))), low=-9, mid=9, hi=5, drv=1.8, f=50, dec=(0.25, 1.8)), 1.8), .97)
# ── 드론, 트럭, 로켓
def drone():
    D = 3.; b = np.arange(int(D * SR)) / SR; y = np.zeros((len(b), 2)); q = np.random.RandomState(61)
    for i, (f, p) in enumerate(((203, .2), (211, .8), (219, .35), (226, .65))):
        ph = tone(D, f, 1.6, 1.33 + i / 3); s = sum(np.sin(ph * h + q.rand() * 6) * g for h, g in ((1, .5), (2, 1.), (3, .55), (4, .5), (5, .22), (6, .25), (8, .16), (11, .08), (14, .05))); y += s[:, None] * np.array([1 - p, p])
    air = rmsn(rnoise(D, 1500, 9000)) * (1 + .4 * np.sin(tone(D, 210)))[:, None]; return norm(soft(eq(rmsn(y) + air * .34, ((20, -40), (150, -10), (400, 0), (3000, 0), (9000, -4), (20000, -18))), .6), .5), D
def truck():
    D = 3.; f = 39; q = np.random.RandomState(63); x = np.zeros((int(D * SR), 2)); amp = (1., .82, .93, .78, .97, .85)
    for i in range(int(D * f)): t = T(.09); k = i % 6; y = sweep(88, 40, 34, 26, .09) * 1.3 + bp(q.normal(size=len(t)), 90, 900) * np.exp(-t * 55) * .9 + bp(q.normal(size=len(t)), 1300, 4200) * np.exp(-t * 170) * .5; cadd(x, st2(y), (i + q.uniform(-.03, .03)) / f, amp[k] * q.uniform(.92, 1.08))
    b = np.arange(len(x)) / SR; tb = np.sin(tone(D, 1130, 1.5, 1)) * .05 + np.sin(tone(D, 2380, 2, .7)) * .03; x = rmsn(x) + rmsn(rnoise(D, 60, 500)) * .35 + rmsn(rnoise(D, 900, 5000)) * .10 + tb[:, None]
    for at in (.4, 1.3, 1.45, 2.5): cadd(x, M('impact-sounds/impactTin_medium_002', .6, .25, 200, 3500), at, .22)
    return norm(soft(eq(x, ((20, -18), (40, -7), (90, -3), (180, 4), (700, 5), (2000, 2), (5000, -3), (9000, -12), (20000, -30))), .7), .72), D
def truck_stop():
    n = 2.3; t = T(n); q = np.random.RandomState(64); v = np.clip(1 - t / 1.35, 0, 1) ** .7; f = 760 + 420 * v + 25 * np.sin(2 * np.pi * 37 * t); p = 2 * np.pi * np.cumsum(f * (1 + .02 * bp(q.normal(size=len(t)), None, 40) * 8)) / SR; sq = (np.sin(p) + .6 * np.sin(2.02 * p + 1) + .35 * np.sin(3.1 * p)) * v ** .4 * (t < 1.35) * np.clip(t / .05, 0, 1); gr = bp(q.normal(size=(len(t), 2)), 350, 5200) * (v ** .8 * (1 + .6 * (q.rand(len(t)) < .01)))[:, None]; eng = sum(np.sin(2 * np.pi * np.cumsum((39 * (.35 + .65 * v)) * h) / SR) / h for h in (1, 2, 3, 5)) * (.4 + .6 * v)
    x = sq[:, None] * .22 + gr * .9 + eng[:, None] * .5
    for i in range(50): a = q.uniform(0, 1.4); x = fit(add(x, click(q.uniform(1500, 5200), .03, 3., 1.), a, q.uniform(.05, .3)), len(t))
    for at, nm, k, g in ((1.30, 'rpg-audio/creak1', .55, .8), (1.34, 'impact-sounds/impactTin_medium_000', .4, .9), (1.36, 'impact-sounds/impactMetal_heavy_000', .4, .6), (1.55, 'rpg-audio/creak3', .6, .4)): x = fit(add(x, st2(M(nm, k)), at, g), len(t))
    h = bp(q.normal(size=len(t)), 2200, 9500) * (t > 1.5) * np.exp(-np.maximum(0, t - 1.5) * 6); x += h[:, None] * .35; return norm(end(fit(wet(soft(x, .8), 'yard', .3), len(t)), .5), .88)
def rocket():
    n = 1.9; t = T(n); q = np.random.RandomState(65); tc = 1.25; d = np.hypot(3., (t - tc) * 95); g = 3. / d; dop = 1 / (1 + (t - tc) * 95 / d * 95 / 343 * 1.); f = 210 * dop; p = 2 * np.pi * np.cumsum(f) / SR; nb = q.normal(size=(len(t), 2)); cr = 1 + 1.2 * np.abs(bp(q.normal(size=len(t)), 20, 160)) * 4; x = bp(nb, 120, 1600) * 1.3 + bp(nb, 1600, 9500) * (.55 * np.clip(dop - .4, 0, 2))[:, None]; x = x * cr[:, None] + (np.sin(p) * .5 + np.sin(2 * p) * .35)[:, None]
    hs = np.sin(2 * np.pi * np.cumsum(1750 * dop) / SR) * .22 + np.sin(2 * np.pi * np.cumsum(2610 * dop) / SR) * .12; x += hs[:, None]; pan = np.clip(.5 + (t - tc) * 95 / d * .42, 0, 1); x *= (g ** .85)[:, None] * np.stack([1.4 * np.sqrt(1 - pan), 1.4 * np.sqrt(pan)], 1); return norm(end(fit(wet(soft(rmsn(x) * .5, 1.2), 'yard', .4), len(t)), .3), .92)
def rocket_fire():
    n = 1.5; t = T(n); q = np.random.RandomState(66); x = st2(sweep(140, 48, 14, 9, n) * 1.8 + bp(q.normal(size=len(t)), 90, 1500) * np.exp(-t * 18) * 1.8) + bp(q.normal(size=(len(t), 2)), 400, 9000) * (np.clip(t / .03, 0, 1) * np.exp(-t * 3.4))[:, None] * 1.3 + fit(take(sho + 'nova-mid-shot1')[0], len(t)) * 1.4; return norm(end(fit(wet(soft(x, .9), 'yard', .45), len(t)), .5), .95)
def flare():
    n = 2.8; x = np.zeros((int(n * SR), 2)); q = np.random.RandomState(67)
    for i in range(8): t = T(1.1); y = sweep(190, 80, 30, 26, 1.1) * 1.4 + bp(q.normal(size=len(t)), 300, 3500) * np.exp(-t * 30) * 1.2 + bp(q.normal(size=len(t)), 1800, 10000) * np.clip(t / .05, 0, 1) * np.exp(-t * 3.2) * .32; p = .25 + .5 * (i % 2); x = fit(add(x, np.stack([y * (1 - p), y * p], 1), .04 + i * .16 + q.uniform(-.01, .01), q.uniform(.75, 1)), len(x))
    return norm(end(soft(eq(fit(wet(x, 'cabin', .4), len(x)), ((20, -10), (80, 0), (4000, 0), (9000, -6), (20000, -20))), .9), .8), .85)
def lock(): D = .5; b = np.arange(int(D * SR)) / SR; g = (np.mod(b * 8, 1) < .55).astype(float); g = np.convolve(np.r_[g[-200:], g, g[:200]], np.hanning(201) / 100.5, 'same')[200:-200]; x = (np.sin(tone(D, 1960)) + .4 * np.sin(tone(D, 3920)) + .3 * np.sin(tone(D, 5880))) * g; return norm(x, .4), D
# ── 문 폭약
def charge_put(): return mech([(0, M('rpg-audio/cloth1', 1.1, .3), .5), (.12, M('opengameart/zipper-1' if 0 else 'foley/foley-fabric-slide', 1.2, .25, 500), .6), (.36, M('impact-sounds/impactPlate_medium_001', .8, .2), .8), (.37, thud(110, 900, 40, .12), .9), (.55, M('mechanical/mechanical-ratchet-light', 1., .3), .5), (.95, M('mechanical/mechanical-switch-heavy', 1.1, .15), .8), (1.10, np.sin(2 * np.pi * 2350 * T(.07)) * np.hanning(int(.07 * SR)) ** .3, .32), (1.22, np.sin(2 * np.pi * 2350 * T(.07)) * np.hanning(int(.07 * SR)) ** .3, .32)], 1.4, .75)
def charge_tick(): t = T(.12); return norm(add((np.sin(2 * np.pi * 2350 * t) + .35 * np.sin(2 * np.pi * 4700 * t) + .2 * np.sin(2 * np.pi * 7050 * t)) * np.clip(t / .002, 0, 1) * np.clip((.075 - t) / .012, 0, 1), click(1800, .03, 3.), 0, .4), .55)
def charge_boom():
    n = 2.4; x = bang_(n, .85, 71, 40, 1.25) * 1.1; x = fit(add(x, st2(M('impact-sounds/impactMetal_heavy_003', .55)), .01, .9), len(x)); x = fit(add(x, st2(M('impact-sounds/impactPlank_medium_003', .55)), .02, .9), len(x)); x = fit(add(x, st2(M('opengameart/clang-2', .55)), .28, .55), len(x)); x = fit(add(x, st2(M('impact-sounds/impactPlate_heavy_000', .6)), .62, .4), len(x)) + debris(n, 60, 72, .15, .6) * 1.4; return norm(end(punch(fit(wet(soft(x, .9), 'mid', .55), len(x)), mid=7, hi=11, drv=1.8, dec=(0.15, 5)), .8), .97)
# ── 되감는 손목시계
def rew_click(): return mech([(0, M('mechanical/mechanical-switch-heavy', 1.5, .1, 500), .9), (.002, click(3400, .08, 1.), .7), (.045, M('opengameart/lever-2', 1.7, .06, 800), .7), (.05, sum(np.sin(2 * np.pi * f * T(.45)) * np.exp(-T(.45) * d) * g for f, d, g in ((2870, 11, .16), (4310, 15, .10), (6150, 22, .06))), .8)], .5, .75)
def rew_wind():
    n = 1.5; t = T(n); q = np.random.RandomState(81); x = np.zeros((len(t), 2)); at = 0.; i = 0; tk = [M('mechanical/mechanical-ratchet-heavy', 2.2, .035, 700)[::-1], click(2600, .03, 2.4)[::-1], click(3500, .025, 2.6)[::-1]]
    while at < n - .1: u = at / n; y = tk[i % 3]; p = .5 + .35 * np.sin(i * .7); x = fit(add(x, np.stack([y * (1 - p), y * p], 1), at, (.4 + .8 * u) * q.uniform(.8, 1.1)), len(t)); at += .075 * (1 - u) ** 1.4 + .011; i += 1        # 태엽 톱니가 점점 빨라진다
    s = sum(np.sin(2 * np.pi * np.cumsum(f * (.55 + .95 * (t / n) ** 2)) / SR + f) * g for f, g in ((930, .20), (1397, .14), (2217, .10), (3313, .06))) * (t / n) ** 1.6; w = bp(q.normal(size=(len(t), 2)), 500, 7000) * ((t / n) ** 2.4)[:, None] * .5; b = np.sin(2 * np.pi * np.cumsum(38 + 60 * (t / n) ** 2) / SR) * (t / n) * .6; x = x * 1.1 + (s + b)[:, None] + w; x *= np.clip((n - t) / .012, 0, 1)[:, None]; h = wet(x[::-1], 'mid', .5)[:len(t)][::-1]; return norm(soft(h, .9), .85)     # 거꾸로 돌린 울림: 소리보다 먼저 부풀어 오른다
# ── 무전기 켜고 끄기, 심장, 장면 넘김
def radio_on(): t = T(.16); x = bp(nz(.16), 500, 3600) * np.exp(-t * 26) * .7; x = add(x, M('mechanical/mechanical-switch-light', 1.3, .05), 0, .6); x = add(x, np.sin(2 * np.pi * 1750 * T(.03)) * np.hanning(int(.03 * SR)), .012, .5); return norm(bp(x, 350, 5000)[:int(.18 * SR)], .5)
def radio_off(): t = T(.24); x = bp(nz(.24), 450, 3500) * (np.exp(-t * 15) + .9 * (t < .09)) * .6; x = add(x, M('mechanical/mechanical-switch-light', 1.1, .05), .10, .5); return norm(end(bp(x, 350, 5000), .1)[:int(.26 * SR)], .5)
def heart():
    x = fx('opengameart/heartbeat-1', 1.05, None, 260); x = x[:int(.75 * SR)]; t = T(len(x) / SR); y = x * .9; y = add(y, sweep(68, 40, 26, 15, .3), .0, .9); y = add(y, sweep(82, 48, 30, 20, .22), .25, .55); return norm(end(soft(eq(st2(y), ((20, -6), (50, -2), (110, 4), (400, 6), (20000, 0))), 2.2), .15), .92)
def cine(k):
    n = (4.5, 5., 6.)[k]; t = T(n); q = np.random.RandomState(91 + k); s = sweep((86, 64, 110)[k], (31, 26, 23)[k], (5, 3, 1.6)[k], (1.6, 1.2, .9)[k], n); x = st2(s * 1.7) + bp(q.normal(size=(len(t), 2)), 35, 260) * np.exp(-t * (5, 3.4, 2.4)[k])[:, None] * .9 + bp(q.normal(size=(len(t), 2)), 300, 2600) * np.exp(-t * 28)[:, None] * .5
    for nm, sp, g, at in ((('cinematic-hits/cinematic-drum-massive', .8, .9, 0), ('impacts/impact-deep-hard', .7, .5, 0)), (('cinematic-hits/cinematic-metal-massive', .72, .9, 0), ('cinematic-hits/cinematic-drum-big', .6, .6, 0)), (('cinematic-hits/cinematic-slam-massive', .6, .9, 0), ('booms-and-bass/boom-drop-strong', .7, .8, 0), ('cinematic-hits/cinematic-thunder-big', .55, .35, .05)))[k]: x = fit(add(x, st2(mx(nm, sp)), at, g), len(t))
    if k == 2: x += st2(sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) * g for f, d, g in ((523.3, 1.1, .05), (784.9, 1.4, .04), (1567, 2., .025), (2093, 2.6, .02), (311.1, 1.2, .07))))
    if k == 1:                                                                                          # 낮은 금관이 부풀었다 가라앉는 듯한 층
        for f, a, p in ((36.71, 1., .5), (73.42, .9, .35), (73.9, .7, .65), (110.1, .5, .5), (146.8, .35, .4)): w = 2 * np.mod(np.cumsum(f * (1 + .004 * np.sin(2 * np.pi * 4.6 * t) - .010 * np.exp(-t * 9))) / SR, 1) - 1; w = bp(w, 34, 900) * .6 + bp(w, 34, 2600) * .5 * np.exp(-((t - .35) / .35) ** 2); x += (w * a * np.clip(t / .09, 0, 1) * np.exp(-np.maximum(0, t - .5) * 1.5) * .8)[:, None] * np.array([1.4 * (1 - p), 1.4 * p])
        x += st2(sum(np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) * g for f, d, g in ((73.4, 1., .5), (110, 1.3, .22), (155.6, 1.7, .14), (233, 2.4, .08))))
    return norm(end(fit(wet(punch(x, low=-3, mid=10, hi=9, drv=1.5, f=45), 'big', .55), len(t)), 1.6), .97)
def rise():
    n = 2.6; t = T(n); u = t / n; q = np.random.RandomState(99); x = bp(q.normal(size=(len(t), 2)), 120, 2400) * (u ** 3.2)[:, None] + st2(np.sin(2 * np.pi * np.cumsum(36 + 40 * u ** 2) / SR) * u ** 2 * .9); y = mx('reverse-whooshes/reverse-whoosh-long-strong', .8); y = y[-min(len(y), len(t)):]; x[-len(y):] += st2(y) * .8; h = wet(mx('cinematic-hits/cinematic-metal-big', .7), 'big', .8)[:len(t)][::-1]; x[-len(h):] += norm(h, 1) * .5; x = eq(x, ((20, -6), (80, -2), (250, 5), (2000, 7), (8000, 3), (20000, 0))); return norm(x * np.clip((n - t) / .015, 0, 1)[:, None], .85)
FX2 = dict(x_heli_in=heli_in, x_heli_out=heli_out, x_heli_fall=heli_fall, x_heli_warn=heli_warn, x_crash=crash, x_gat_up=gat_up, x_gat_spin=gat_spin, x_gat_down=gat_down, x_gat_start=gat_start, x_gat_fire=gat_fire, x_gat_end=gat_end, x_mortar_drop=mortar_drop, x_mortar_fire=mortar_fire, x_mortar_whistle=mortar_whistle, x_mortar_hit=mortar_hit, x_mortar_far=mortar_far, x_mortar_far2=lambda: mortar_far(1),
           x_ac_in=ac_in, x_ac25=ac25, x_ac40=ac40, x_ac105=ac105, x_ac40_load=ac40_load, x_ac105_load=ac105_load, x_ac25_hit=ac25_hit, x_ac40_hit=ac40_hit, x_ac105_hit=ac105_hit, x_flare=flare, x_lock=lock, x_drone=drone, x_truck=truck, x_truck_stop=truck_stop, x_rocket=rocket, x_rocket_fire=rocket_fire, x_charge_put=charge_put, x_charge_tick=charge_tick, x_charge_boom=charge_boom, x_rew_click=rew_click, x_rew_wind=rew_wind, x_radio_on=radio_on, x_radio_off=radio_off, x_heart=heart, x_cine1=lambda: cine(0), x_cine2=lambda: cine(1), x_cine3=lambda: cine(2), x_rise=rise)
PAD = .08
def save(name, x, D, f, sr=SR, br=None):
    if D:
        n = len(x); p = int(PAD * sr); x = np.concatenate([x[-p:], x, x[:p]])
    c = 1 if x.ndim < 2 or np.abs(x[:, 0] - x[:, 1]).max() < 1e-4 else 2; x = x if c == 2 else mono(x); p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(sr), '-ac', str(c), '-i', '-', '-b:a', br or ('128k' if c == 2 else '80k'), f], input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); assert p.returncode == 0
def pack(names, src, dst, info):
    J, B = {}, b''
    for k in names: b = open(f'{src}/{k}.mp3', 'rb').read(); J[k] = [len(B), len(b), *info[k]]; B += b
    open(dst + '.mp3', 'wb').write(B); json.dump(J, open(dst + '.json', 'w'), separators=(',', ':')); return len(B)
if __name__ == '__main__' or 1:
    if os.path.basename(sys.argv[0]) == 'fx2.py':
        fi = 'fx/info.json'; I = json.load(open(fi)) if os.path.exists(fi) else {}; pat = sys.argv[1]
        for k, f in FX2.items():
            if k in I and not (pat and re.match(pat, k)): continue
            y = f(); x, D = y if isinstance(y, tuple) else (y, 0); assert np.isfinite(x).all(), k; np.save(f'fx/{k}.npy', x.astype(np.float32)); save(k, x, D, f'fx/{k}.mp3'); I[k] = [round(len(x) / SR, 5), PAD] if D else [round(len(x) / SR, 2)]; json.dump(I, open(fi, 'w')); print(k, I[k], '최대 %.2f rms %.3f' % (np.abs(x).max(), x.std()), flush=True)
        if all(k in I for k in FX2): print(len(FX2), '개', pack(FX2, 'fx', WT + '/data/fx2', I) // 1024, 'KB')
