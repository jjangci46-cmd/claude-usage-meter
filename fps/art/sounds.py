"""소리를 전부 계산으로 만든다. python sounds.py snd [이름 정규식]  → art/snd/*.mp3 를 만들고 data/snd.mp3 + data/snd.json 한 묶음으로 잇는다"""
import sys, os, subprocess, numpy as np; from scipy.signal import butter, sosfilt, fftconvolve
out = sys.argv[1]; os.makedirs(out, exist_ok=True); SR = 44100; R = np.random.RandomState(21); T = lambda d: np.arange(int(d * SR)) / SR
def bp(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x)
    return x
N = lambda n: R.normal(size=int(n)); norm = lambda x, p=.95: x / (np.abs(x).max() + 1e-9) * p
def pad(x, d): n = int(d * SR); return np.pad(x, (0, max(0, n - len(x))))[:max(n, len(x))]
def add(a, b, t, g=1.): i = int(t * SR); n = max(len(a), i + len(b)); a = np.pad(a, (0, n - len(a))); a[i:i + len(b)] += b * g; return a
def ir(d=2.3, lo=1.9, hi=.75, early=1., seed=3):
    """창고의 울림: 바닥, 벽, 지붕의 첫 반사와 촘촘한 꼬리"""
    r = np.random.RandomState(seed); t = T(d); x = np.zeros(len(t))
    for ms, g in ((9, .5), (17, .42), (28, .40), (41, .36), (52, .30), (69, .30), (88, .25), (113, .22), (141, .17)): x[int(ms * .001 * SR * r.uniform(.94, 1.06))] += g * early * r.choice([-1, 1])
    for a, b, rt in ((60, 260, lo), (260, 900, lo * .85), (900, 2800, (lo + hi) / 2), (2800, 9000, hi)): x += bp(r.normal(size=len(t)), a, b) * 10 ** (-3 * t / rt) * np.clip(t / .035, 0, 1) * .055
    return x
IR, IRs = ir(), ir(1.1, .8, .4, .7, 5)
def room(x, g, i=IR): w = fftconvolve(x, i) * g; w[:len(x)] += x; return w
def click(f, d, q=1., n=.5): t = T(d); return sum(np.sin(2 * np.pi * f * k * t + R.rand() * 6) * np.exp(-t * (q * 60 * (1 + i * .6))) / (1 + i * .5) for i, k in enumerate((1, 1.51, 2.37, 3.13, 4.41))) * .4 + bp(N(len(t)), 1500) * np.exp(-t * q * 170) * n
def shot(v):
    r = np.random.RandomState(100 + v); t = T(.34); k = r.uniform(.94, 1.06); n = r.normal(size=len(t)); blast = bp(n, 180, 7800) * (np.exp(-t * 74 * k) + .30 * np.exp(-t * 21)); crack = bp(r.normal(size=len(t)), 2200, 15000) * np.exp(-t * 260) * 1.6; f = 118 * k * np.exp(-t * 9) + 46; low = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 19) * 1.5; pop = np.zeros(len(t)); m = int(.0011 * SR); pop[:m] = np.linspace(3.2, -2.6, m); x = np.tanh((blast * 1.7 + crack + low + bp(pop, 60, 9000) * 1.6) * 1.25)
    act = click(1750 * k, .05, 1.5) * .15; act2 = click(1250 * k, .07, 1.1) * .20; x = add(x, act, .024); x = add(x, act2, .066); y = room(x, .30); y = np.tanh(y * 1.35); return norm(y * np.linspace(1, 1, len(y)))[:int(1.9 * SR)]
def far(v):
    r = np.random.RandomState(200 + v); t = T(.4); x = bp(r.normal(size=len(t)), 130, 2600) * np.exp(-t * 42) + np.sin(2 * np.pi * np.cumsum(92 * np.exp(-t * 7) + 48) / SR) * np.exp(-t * 16) * 1.1 + bp(r.normal(size=len(t)), 1500, 6000) * np.exp(-t * 130) * .5; x = np.tanh(x * 1.3); return norm(room(x, .62), .9)[:int(2.0 * SR)]
def snap(v):
    r = np.random.RandomState(300 + v); t = T(.22); p = np.zeros(len(t)); m = int(.00045 * SR); p[:m] = np.linspace(1, -1, m); x = bp(p, 700) * 3 + bp(r.normal(size=len(t)), 2600, 13000) * np.exp(-t * 95) * .55 + bp(r.normal(size=len(t)), 900, 3600) * np.exp(-((t - .05) / .035) ** 2) * .18; return norm(room(np.tanh(x * 1.5), .12, IRs), .85)[:int(.7 * SR)]
def hit(k, v):
    r = np.random.RandomState(400 + v * 7 + len(k)); t = T(.4); n = r.normal(size=len(t))
    if k == 'con':
        x = bp(n, 500, 7000) * np.exp(-t * 85) + bp(r.normal(size=len(t)), 120, 700) * np.exp(-t * 45) * .8
        for _ in range(9): x = add(x, click(r.uniform(2200, 5200), .03, 2.5, .8), r.uniform(.05, .28), r.uniform(.05, .16))[:len(t)]
    elif k == 'met': f = r.uniform(620, 1150); x = sum(np.sin(2 * np.pi * f * m * t + r.rand() * 6) * np.exp(-t * (9 + 9 * i)) / (1 + i * .4) for i, m in enumerate((1, 1.58, 2.24, 2.92, 4.07, 5.43))) * .34 + bp(n, 1500, 12000) * np.exp(-t * 130) * 1.1; f2 = np.cumsum(2600 * np.exp(-t * 3.2) + 900) / SR; x += np.sin(2 * np.pi * f2) * np.exp(-((t - .10) / .08) ** 2) * .10 * (v % 2)
    else: x = bp(n, 220, 3200) * np.exp(-t * 70) * 1.2 + np.sin(2 * np.pi * 210 * t) * np.exp(-t * 40) * .7 + bp(r.normal(size=len(t)), 2500, 9000) * np.exp(-t * 150) * .5
    return norm(room(np.tanh(x), .16, IRs), .8)[:int(.8 * SR)]
def flesh(head=0): t = T(.2); x = bp(N(len(t)), 90, 1100) * np.exp(-t * 48) * 1.4 + np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t * 14) + 50) / SR) * np.exp(-t * 28); x += (click(2100, .2, 1.1, .7) * .55)[:len(t)] if head else 0; return norm(np.tanh(x * 1.2), .8)
def shell(v):
    r = np.random.RandomState(500 + v); x = np.zeros(int(.42 * SR)); at = 0.; g = 1.
    for i in range(4): t = T(.16); f = r.uniform(3700, 4700); y = sum(np.sin(2 * np.pi * f * m * t + r.rand() * 6) * np.exp(-t * (34 + 22 * j)) / (1 + j * .5) for j, m in enumerate((1, 1.47, 2.09, 2.71))); y += bp(r.normal(size=len(t)), 5000) * np.exp(-t * 400) * .5; x = add(x, y, at, g); at += r.uniform(.05, .09) * (1 - i * .15); g *= .45
    return norm(room(x, .07, IRs), .55)[:int(.7 * SR)]
def step(v):
    r = np.random.RandomState(600 + v); t = T(.22); heel = bp(r.normal(size=len(t)), 70, 480) * np.exp(-t * 58) * 1.5 + bp(r.normal(size=len(t)), 900, 4200) * np.exp(-t * 120) * .35; toe = bp(r.normal(size=len(t)), 400, 5200) * np.exp(-((t - .012) / .02) ** 2) * .22; x = add(heel, toe, .055); x = add(x, bp(r.normal(size=int(.1 * SR)), 1500, 7000) * np.hanning(int(.1 * SR)) * .08, .03); return norm(room(x, .10, IRs), .7)[:int(.5 * SR)]
def mech(L, d, g=.10):
    x = np.zeros(int(d * SR))
    for t0, k, a in L: x = add(x, k, t0, a)
    return norm(room(x, g, IRs), .75)[:int((d + .25) * SR)]
rub = lambda d, lo=600, hi=4200: bp(N(d * SR), lo, hi) * np.hanning(int(d * SR))
def fall(): x = np.zeros(int(.9 * SR)); L = [(0, bp(N(.2 * SR), 50, 420) * np.exp(-T(.2) * 26), 1.6), (.12, bp(N(.2 * SR), 60, 700) * np.exp(-T(.2) * 30), 1.1), (.26, rub(.25), .35), (.18, click(820, .1, .8), .22), (.30, click(1400, .08, 1.2), .16)]; return mech(L, .9, .14)
def gundrop(): return mech([(0, click(640, .16, .6), .9), (.02, bp(N(.1 * SR), 200, 3000) * np.exp(-T(.1) * 50), .8), (.13, click(980, .12, .9), .5), (.24, click(1500, .08, 1.2), .22)], .5, .14)
def amb():
    d = 24; n = d * SR; t = np.arange(n) / SR; x = bp(N(n), 30, 140, 2) * .55 + bp(N(n), 200, 900, 1) * .05; w = 1 + .5 * np.sin(2 * np.pi * t / 12 + 1) + .3 * np.sin(2 * np.pi * t / 8); x += bp(N(n), 300, 1400) * .035 * w; hum = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((60, .05), (120, .045), (180, .014), (240, .012))); x += hum * .5
    for at in (3.1, 9.4, 15.2, 20.3): q = T(1.4); f = R.uniform(240, 420); y = np.sin(2 * np.pi * np.cumsum(f * (1 + .05 * np.sin(2 * np.pi * 5 * q)) * (1 + .2 * q)) / SR) * np.exp(-((q - .5) / .28) ** 2) * bp(N(len(q)), 100, 900) * .55; x = add(x, room(y, 1.1)[:int(3 * SR)], at, .32)[:n]
    k = int(1.5 * SR); f = np.linspace(0, 1, k); x[:k] = x[:k] * np.sqrt(f) + x[-k:] * np.sqrt(1 - f); return norm(x[:-k], .5)
def tense():
    d = 16; n = d * SR; t = np.arange(n) / SR; x = np.zeros(n)
    for f, a in ((36.7, .8), (55, .45), (73.4, .3), (77.8, .16)): x += np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * t / 8)) * a * (.7 + .3 * np.sin(2 * np.pi * t / 16 + f))
    for i in range(16):
        for o, g in ((0, 1.), (.28, .55)): q = T(.5); x = add(x, np.sin(2 * np.pi * np.cumsum(58 * np.exp(-q * 12) + 34) / SR) * np.exp(-q * 11), i + o, g * 1.1)[:n]
    x += bp(N(n), 2000, 5000) * .02 * (np.mod(t * 4, 1) < .08); return norm(np.tanh(x * .7), .7)
def gun(v, low=118, end=46, ld=19, la=1.5, bd=74, ba=1.7, hi=7800, ck=1.6, cd=260, drive=1.25, act=(1750, 1250), aa=.18, g=.05, dur=.55, seed=100):
    """총소리 한 발(울림은 거의 뺀 것). low 낮은 울림의 시작 음높이, ld 그것이 사라지는 빠르기, bd 폭풍, ck 찢는 소리"""
    r = np.random.RandomState(seed + v); t = T(dur); k = r.uniform(.94, 1.06); n = r.normal(size=len(t)); blast = bp(n, 150, hi) * (np.exp(-t * bd * k) + .30 * np.exp(-t * bd * .28)); crack = bp(r.normal(size=len(t)), 2200, 15000) * np.exp(-t * cd) * ck; f = low * k * np.exp(-t * 9) + end; lo = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * ld) * la; pop = np.zeros(len(t)); m = int(.0011 * SR); pop[:m] = np.linspace(3.2, -2.6, m); x = np.tanh((blast * ba + crack + lo + bp(pop, 60, 9000) * 1.6) * drive)
    for q, (fr, at) in enumerate(zip(act, (.024, .066))): x = add(x, click(fr * k, .05 + .02 * q, 1.5 - .4 * q) * aa, at)
    return norm(np.tanh(room(x, g, IRs) * 1.3))[:int((dur + .25) * SR)]
def quiet(v): r = np.random.RandomState(900 + v); t = T(.3); x = bp(r.normal(size=len(t)), 220, 2600) * np.exp(-t * 60) * 1.1 + np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t * 20) + 60) / SR) * np.exp(-t * 34) * .9 + bp(r.normal(size=len(t)), 3000, 9000) * np.exp(-t * 120) * .28; x = add(x, click(1900 * r.uniform(.95, 1.05), .05, 1.4) * .5, .018); x = add(x, click(1250, .07, 1.) * .55, .058); return norm(room(np.tanh(x * 1.2), .10, IRs), .62)[:int(.6 * SR)]
def tail(out_, big, seed):
    """쏜 뒤의 울림만. 안: 촘촘한 울림, 밖: 건물에서 되돌아오는 메아리"""
    r = np.random.RandomState(seed); t = T(.12); x = bp(r.normal(size=len(t)), 90, 3200 if not big else 2200) * np.exp(-t * (44 if not big else 26)) + np.sin(2 * np.pi * np.cumsum(90 * np.exp(-t * 8) + 40) / SR) * np.exp(-t * 18) * (1. if not big else 1.8)
    if not out_: w = fftconvolve(x, IR if not big else ir(2.9, 2.6, .8, 1.1, 8)); w[:int(.012 * SR)] *= np.linspace(0, 1, int(.012 * SR)); return norm(w, .9)[:int((2.0 if not big else 2.8) * SR)]
    d = 2.6 if not big else 3.4; w = np.zeros(int(d * SR))
    for ms, g, lp in ((62, .8, 3000), (118, .75, 2400), (190, .5, 1900), (265, .62, 1700), (380, .42, 1300), (540, .34, 1000), (760, .24, 800), (1050, .15, 600)): y = bp(x, None, lp); y = np.convolve(y, np.hanning(int(.012 * SR)) / 200, 'same') if ms > 200 else y; w = add(w, y, ms * .001 * r.uniform(.95, 1.05), g)
    q = T(d); w = w[:len(q)] + bp(r.normal(size=len(q)), 70, 900) * np.exp(-q * (2.6 if not big else 1.8)) * np.clip(q / .08, 0, 1) * .10; return norm(w, .85)
def farg(v, lo=92, d=16, hi=2600, cr=.5, g=.62, seed=250, L=2.0): r = np.random.RandomState(seed + v); t = T(.5); x = bp(r.normal(size=len(t)), 110, hi) * np.exp(-t * (42 if d > 14 else 28)) + np.sin(2 * np.pi * np.cumsum(lo * np.exp(-t * 7) + 44) / SR) * np.exp(-t * d) * 1.1 + bp(r.normal(size=len(t)), 1500, 6000) * np.exp(-t * 130) * cr; return norm(room(np.tanh(x * 1.3), g), .9)[:int(L * SR)]
def boom(near=1):
    r = np.random.RandomState(71); t = T(1.6); x = bp(r.normal(size=len(t)), 40, 5200 if near else 900) * (np.exp(-t * 14) + .4 * np.exp(-t * 4)) * 1.8 + np.sin(2 * np.pi * np.cumsum(76 * np.exp(-t * 5) + 26) / SR) * np.exp(-t * 4.2) * 2.2 + bp(r.normal(size=len(t)), 2500, 14000) * np.exp(-t * 90) * (1.8 if near else .1); x = np.tanh(x * 1.6)
    if near:
        for _ in range(34): x = add(x, click(r.uniform(1400, 5200), .05, 2., .9), .25 + abs(r.normal()) * .7, r.uniform(.02, .10))
    return norm(room(x, .5, ir(2.9, 2.4, .7, 1., 9)), .97)[:int(3.2 * SR)]
def bang(): r = np.random.RandomState(72); t = T(.6); x = bp(r.normal(size=len(t)), 300, 15000) * np.exp(-t * 40) * 2.4 + np.sin(2 * np.pi * np.cumsum(180 * np.exp(-t * 14) + 60) / SR) * np.exp(-t * 16) * 1.2; return norm(room(np.tanh(x * 2), .5), .97)[:int(2.2 * SR)]
def ring(): t = T(6.); return norm((np.sin(2 * np.pi * 3950 * t) + .5 * np.sin(2 * np.pi * 4720 * t + 1) + .25 * np.sin(2 * np.pi * 6100 * t)) * np.exp(-t * .75) * np.clip(t / .03, 0, 1), .5)
def hiss(): d = 5.; n = int(d * SR); t = np.arange(n) / SR; return norm(bp(N(n), 1400, 9000) * (.8 + .2 * np.sin(2 * np.pi * 7 * t)) * np.exp(-t * .35) * np.clip(t / .05, 0, 1) + bp(N(n), 200, 900) * .5 * np.exp(-t * .5), .6)
def whoosh(d=.26, lo=500, hi=3800): t = T(d); return norm(bp(N(len(t)), lo, hi) * np.hanning(len(t)) ** 1.6, .55)
def sirene(): d = 6.4; t = T(d); f = 520 + 260 * (.5 - .5 * np.cos(2 * np.pi * t / 3.2)); p = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(p) + .45 * np.sin(2 * p) + .3 * np.sin(3 * p); return norm(room(np.tanh(x * 1.4), .5, ir(2.4, 1.8, .6, 1., 12))[:len(t)], .5)
def night():
    d = 24; n = d * SR; t = np.arange(n) / SR; x = bp(N(n), 30, 160, 2) * .5 + bp(N(n), 250, 1100, 1) * .05 * (1 + .6 * np.sin(2 * np.pi * t / 12)); g = (np.mod(t * 3.6, 1) < .55) * (np.mod(t, 6) < 4.2); x += np.sin(2 * np.pi * 4300 * t) * np.sin(2 * np.pi * 31 * t) ** 2 * np.convolve(g, np.ones(300) / 300, 'same') * .035; g2 = (np.mod(t * 2.1 + .3, 1) < .4) * (np.mod(t + 2, 8) < 5); x += np.sin(2 * np.pi * 3650 * t) * np.sin(2 * np.pi * 24 * t) ** 2 * np.convolve(g2, np.ones(300) / 300, 'same') * .02; x += sum(np.sin(2 * np.pi * f * t) * a for f, a in ((60, .03), (120, .03)))
    k = int(1.5 * SR); f = np.linspace(0, 1, k); x[:k] = x[:k] * np.sqrt(f) + x[-k:] * np.sqrt(1 - f); return norm(x[:-k], .45)
def rain():
    d = 13.5; n = int(d * SR); t = np.arange(n) / SR; r = np.random.RandomState(9); x = bp(r.normal(size=n), 900, 9000, 1) * .30 * (1 + .12 * np.sin(2 * np.pi * t / 6)) + bp(r.normal(size=n), 180, 900, 1) * .22
    for _ in range(520): q = T(.03); f = r.uniform(900, 4200); x = add(x, np.sin(2 * np.pi * f * (1 + 3 * q) * q) * np.exp(-q * 190), r.uniform(0, d - .1), r.uniform(.05, .32))[:n]
    k = int(1.5 * SR); f = np.linspace(0, 1, k); x[:k] = x[:k] * np.sqrt(f) + x[-k:] * np.sqrt(1 - f); return norm(x[:-k], .55)
def whistle(): d = 1.1; t = T(d); f = 1500 * np.exp(-t * .95) + 260; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 23 * t))) / SR) * .5 + bp(N(len(t)), 500, 3200) * .35; return norm(x * (t / d) ** 2.2 * np.clip((d - t) / .04, 0, 1), .8)
def radio(): t = T(.42); x = bp(N(len(t)), 500, 2900, 2) * (.35 + .65 * (np.mod(t * 9, 1) < .6)) * np.clip((.40 - t) / .02, 0, 1); x = add(x, np.sin(2 * np.pi * 1850 * T(.05)) * .5, .0); x = add(x, np.sin(2 * np.pi * 1380 * T(.06)) * .45, .36)[:len(t)]; return norm(np.tanh(x * 1.6), .55)
def thump(v):
    r = np.random.RandomState(700 + v); t = T(.5); x = np.sin(2 * np.pi * np.cumsum(150 * np.exp(-t * 16) + 62) / SR) * np.exp(-t * 15) * 1.7 + bp(r.normal(size=len(t)), 90, 1300) * np.exp(-t * 38) * 1.3 + bp(r.normal(size=len(t)), 1400, 6000) * np.exp(-t * 120) * .35; x = add(x, click(900 * r.uniform(.95, 1.05), .08, 1.) * .3, .05)[:len(t)]; return norm(room(np.tanh(x * 1.3), .06, IRs), 1.1)[:int(.65 * SR)]
def thunder():
    r = np.random.RandomState(10); t = T(7.); e = np.zeros(len(t))
    for a, g, k in ((0, 1., 5.), (.35, .7, 2.6), (.9, .9, 1.6), (1.9, .6, 1.1), (3.1, .35, .9)): e += np.where(t > a, np.exp(-(t - a) * k), 0) * g * np.clip((t - a) / .04, 0, 1)
    return norm(np.tanh((bp(r.normal(size=len(t)), 28, 170, 2) * 3.4 + bp(r.normal(size=len(t)), 150, 1100, 1) * .5 * np.exp(-t * 1.6)) * e * (1 + .4 * bp(r.normal(size=len(t)), None, 9))), .95)
def day():
    d = 24; n = d * SR; t = np.arange(n) / SR; x = bp(N(n), 60, 420, 2) * .4 * (1 + .55 * np.sin(2 * np.pi * t / 12 + 1) + .3 * np.sin(2 * np.pi * t / 8)) + bp(N(n), 40, 110, 2) * .45; r = np.random.RandomState(5)
    for at in (2.2, 2.5, 2.9, 7.7, 8.1, 13.4, 13.6, 13.9, 18.8, 19.3): q = T(.12); f = r.uniform(3200, 4600); x = add(x, np.sin(2 * np.pi * np.cumsum(f * (1 + .25 * np.sin(2 * np.pi * 14 * q))) / SR) * np.hanning(len(q)), at, .05)[:n]
    k = int(1.5 * SR); f = np.linspace(0, 1, k); x[:k] = x[:k] * np.sqrt(f) + x[-k:] * np.sqrt(1 - f); return norm(x[:-k], .4)
thud = lambda lo, hi, k, d=.08: bp(N(d * SR), lo, hi) * np.exp(-T(d) * k)
G3 = lambda n, **k: {f'{n}{i}': (lambda i=i: gun(i, **k)) for i in range(3)}
S = {**{f'g_launch{i}': (lambda i=i: thump(i)) for i in range(3)}, **G3('g_dmr', low=102, end=40, ld=12.5, la=2.1, bd=50, ba=2.05, hi=7000, ck=2.2, cd=195, drive=1.5, act=(1300, 940), aa=.22, dur=.68, seed=150), **G3('g_rifle', seed=100), **G3('g_ak', low=104, end=42, ld=15, la=1.9, bd=62, ba=1.9, hi=6200, ck=1.3, act=(1350, 980), aa=.24, seed=120), **G3('g_battle', low=100, end=40, ld=13, la=2.1, bd=54, ba=2.0, hi=6800, ck=1.9, cd=210, drive=1.45, act=(1500, 1050), aa=.2, dur=.6, seed=110), **G3('g_smg', low=150, end=62, ld=30, la=1.0, bd=104, ba=1.5, hi=8600, ck=1.1, cd=300, act=(2100, 1500), aa=.26, dur=.4, seed=140), **G3('g_shotgun', low=88, end=34, ld=9.5, la=2.5, bd=38, ba=2.1, hi=4600, ck=1.0, cd=190, drive=1.6, aa=0., dur=.8, seed=160), **G3('g_sniper', low=96, end=36, ld=9, la=2.3, bd=40, ba=2.0, hi=6800, ck=2.6, cd=170, drive=1.7, aa=0., dur=.85, seed=180),
     **G3('g_heavy', low=78, end=27, ld=6.4, la=2.9, bd=28, ba=2.4, hi=6200, ck=3.0, cd=130, drive=2.1, act=(900, 640), aa=.30, dur=1.05, seed=190),
     **G3('g_pistol', low=170, end=70, ld=34, la=.9, bd=112, ba=1.6, hi=9000, ck=1.4, cd=280, act=(2400, 1700), aa=.26, dur=.38, seed=200), **G3('g_pistol45', low=128, end=54, ld=25, la=1.4, bd=84, ba=1.7, hi=7000, ck=1.0, act=(2000, 1400), aa=.26, dur=.42, seed=220), **G3('g_magnum', low=108, end=40, ld=13, la=2.0, bd=52, ba=2.0, hi=7400, ck=2.0, cd=200, drive=1.6, act=(1700, 1150), aa=.2, dur=.6, seed=240), **{f'g_quiet{i}': (lambda i=i: quiet(i)) for i in range(3)},
     'tail_in': lambda: tail(0, 0, 1), 'tail_inb': lambda: tail(0, 1, 2), 'tail_out': lambda: tail(1, 0, 3), 'tail_outb': lambda: tail(1, 1, 4), **{f'far{i}': (lambda i=i: far(i)) for i in range(4)}, **{f'farb{i}': (lambda i=i: farg(i, 74, 9, 1900, .3, .7, 260, 2.6)) for i in range(2)}, **{f'farp{i}': (lambda i=i: farg(i, 130, 26, 3400, .6, .5, 280, 1.6)) for i in range(2)}, **{f'snap{i}': (lambda i=i: snap(i)) for i in range(4)}, **{f'{k}{i}': (lambda k=k, i=i: hit(k, i)) for k in ('con', 'met', 'wod') for i in range(3)}, **{f'shell{i}': (lambda i=i: shell(i)) for i in range(4)}, **{f'step{i}': (lambda i=i: step(i)) for i in range(6)}, 'flesh': lambda: flesh(), 'head': lambda: flesh(1), 'fall': fall, 'drop': gundrop,
     'dry': lambda: mech([(0, click(2300, .05, 1.8), .8), (.012, click(1500, .04, 2.), .5)], .12), 'magout': lambda: mech([(0, click(1900, .04, 2.), .7), (.03, rub(.16, 700, 5200), .55), (.15, click(900, .06, 1.2), .35)], .34), 'magin': lambda: mech([(0, rub(.10, 700, 4800), .45), (.075, click(760, .09, 1.), 1.), (.082, bp(N(.06 * SR), 150, 1600) * np.exp(-T(.06) * 70), .9), (.12, click(1700, .05, 1.8), .35)], .34), 'bolt': lambda: mech([(0, click(1500, .05, 1.6), .7), (.018, bp(N(.06 * SR), 300, 5200) * np.exp(-T(.06) * 60), .8), (.045, click(1050, .10, .9), 1.)], .3), 'cloth': lambda: mech([(0, rub(.32, 400, 3000), .6), (.10, rub(.2, 900, 5000), .35)], .45, .04), 'hurt': lambda: norm(np.tanh(bp(N(.25 * SR), 60, 700) * np.exp(-T(.25) * 26) * 2 + np.sin(2 * np.pi * 74 * T(.25)) * np.exp(-T(.25) * 16)), .85),
     'pumpb': lambda: mech([(0, rub(.10, 500, 4200), .5), (.07, click(820, .09, 1.1), 1.), (.075, thud(200, 2600, 60), .8)], .26), 'pumpf': lambda: mech([(0, rub(.10, 600, 4800), .5), (.08, click(980, .10, 1.), 1.), (.086, thud(180, 2200, 55), .9), (.11, click(1900, .04, 2.), .4)], .30), 'boltb': lambda: mech([(0, click(1700, .05, 1.8), .6), (.05, rub(.16, 900, 6000), .45), (.20, click(1150, .08, 1.3), .9)], .36), 'boltf': lambda: mech([(0, rub(.14, 900, 6000), .45), (.13, click(1000, .08, 1.2), .8), (.22, click(1500, .06, 1.6), .9)], .38), 'shellin': lambda: mech([(0, rub(.07, 700, 4200), .4), (.05, click(1250, .06, 1.6), .8), (.055, thud(200, 1800, 80, .05), .6)], .2), 'cover': lambda: mech([(0, click(900, .08, 1.), .8), (.02, thud(200, 3000, 50), .7), (.09, click(1500, .05, 1.6), .4)], .3), 'swap': lambda: mech([(0, rub(.22, 300, 2800), .6), (.16, click(1300, .05, 1.8), .35)], .34, .04), 'pin': lambda: mech([(0, click(3200, .05, 1.6), .6), (.10, click(2300, .10, 1.), .7), (.12, rub(.08, 1500, 7000), .3)], .3, .04), 'lever': lambda: mech([(0, click(2700, .12, .8), .8), (.05, click(3500, .08, 1.2), .4)], .24), 'bounce': lambda: mech([(0, click(1450, .12, .9), .9), (.005, thud(200, 2400, 70), .8)], .3, .14),
     'boom': lambda: boom(1), 'boomfar': lambda: boom(0), 'bang': bang, 'ring': ring, 'hiss': hiss, 'swish': whoosh, 'stab': lambda: norm(bp(N(.16 * SR), 120, 2400) * np.exp(-T(.16) * 40) * 1.5 + np.sin(2 * np.pi * 120 * T(.16)) * np.exp(-T(.16) * 34), .8), 'nvg': lambda: mech([(0, click(2100, .04, 2.), .7), (.05, np.sin(2 * np.pi * np.cumsum(np.linspace(900, 7400, int(.5 * SR))) / SR) * np.hanning(int(.5 * SR)) * .25, .6)], .6, .02), 'tick': lambda: mech([(0, click(3000, .03, 2.6), .7)], .06, .02), 'pick': lambda: mech([(0, rub(.12, 800, 6000), .5), (.09, click(1600, .05, 1.8), .5)], .22, .03), 'beep': lambda: norm(np.concatenate([np.sin(2 * np.pi * f * T(.09)) * np.hanning(int(.09 * SR)) ** .4 for f in (1320, 1760)]), .35), 'siren': sirene, 'amb': amb, 'ambout': day, 'rain': rain, 'thunder': thunder, 'whistle': whistle, 'radio': radio, 'ambnight': night, 'tense': tense}
if len(sys.argv) > 2: import re; S = {k: f for k, f in S.items() if re.match(sys.argv[2], k)}
S = {k: f() for k, f in S.items()}
for k, x in S.items():
    x = np.asarray(x, float); 
    if k not in ('amb', 'tense', 'ambout', 'ambnight', 'siren', 'rain'): n = min(len(x) // 4, int(.05 * SR)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n)
    p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '112k' if k.startswith(('g_', 'far', 'tail', 'boom', 'bang')) else '80k', f'{out}/{k}.mp3'], input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); assert p.returncode == 0
print(len(S), '개', sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out)) // 1024, 'KB')
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); J, B = {}, b''; import json
for f in sorted(os.listdir(out)): b = open(f'{out}/{f}', 'rb').read(); J[f[:-4]] = [len(B), len(b)]; B += b
open(f'{D}/snd.mp3', 'wb').write(B); json.dump(J, open(f'{D}/snd.json', 'w'), separators=(',', ':'))
