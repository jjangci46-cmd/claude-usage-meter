"""소리를 전부 계산으로 만든다. python sounds.py 출력폴더"""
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
S = {**{f'shot{i}': shot(i) for i in range(4)}, **{f'far{i}': far(i) for i in range(4)}, **{f'snap{i}': snap(i) for i in range(4)}, **{f'{k}{i}': hit(k, i) for k in ('con', 'met', 'wod') for i in range(3)}, **{f'shell{i}': shell(i) for i in range(4)}, **{f'step{i}': step(i) for i in range(6)}, 'flesh': flesh(), 'head': flesh(1), 'fall': fall(), 'drop': gundrop(),
     'dry': mech([(0, click(2300, .05, 1.8), .8), (.012, click(1500, .04, 2.), .5)], .12), 'magout': mech([(0, click(1900, .04, 2.), .7), (.03, rub(.16, 700, 5200), .55), (.15, click(900, .06, 1.2), .35)], .34), 'magin': mech([(0, rub(.10, 700, 4800), .45), (.075, click(760, .09, 1.), 1.), (.082, bp(N(.06 * SR), 150, 1600) * np.exp(-T(.06) * 70), .9), (.12, click(1700, .05, 1.8), .35)], .34), 'bolt': mech([(0, click(1500, .05, 1.6), .7), (.018, bp(N(.06 * SR), 300, 5200) * np.exp(-T(.06) * 60), .8), (.045, click(1050, .10, .9), 1.)], .3), 'cloth': mech([(0, rub(.32, 400, 3000), .6), (.10, rub(.2, 900, 5000), .35)], .45, .04), 'hurt': norm(np.tanh(bp(N(.25 * SR), 60, 700) * np.exp(-T(.25) * 26) * 2 + np.sin(2 * np.pi * 74 * T(.25)) * np.exp(-T(.25) * 16)), .85), 'amb': amb(), 'tense': tense()}
for k, x in S.items():
    x = np.asarray(x, float); 
    if k not in ('amb', 'tense'): n = min(len(x) // 4, int(.05 * SR)); x = x.copy(); x[-n:] *= np.linspace(1, 0, n)
    p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '112k' if k.startswith(('shot', 'far')) else '80k', f'{out}/{k}.mp3'], input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); assert p.returncode == 0
print(len(S), '개', sum(os.path.getsize(f'{out}/{f}') for f in os.listdir(out)) // 1024, 'KB')
