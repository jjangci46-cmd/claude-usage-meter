"""소리 만들기. python sounds.py 받는폴더 [이름 정규식]  → 폴더/*.mp3 를 만들고 data/snd.mp3 + data/snd.json 한 묶음으로 잇는다
총소리, 여운, 먼 총소리는 진짜 총을 녹음한 The Free Firearm Sound Library(CC0), 발소리와 쇳소리 일부는 Kenney 와 OpenGameArt 등의 CC0 녹음, 나머지는 계산이다.
녹음 자리: GUNSRC = github.com/blkpanfa/sidekick-sounds 의 gun, FXSRC = npm game-sound-effects 의 public/sounds, MXSRC = npm @fastmotion/sfx 의 sounds. VOX = voices.py 가 만든 목소리 폴더"""
import sys, os, re, json, subprocess, numpy as np; from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve; from functools import lru_cache
out = sys.argv[1]; os.makedirs(out, exist_ok=True); SR = 44100; R = np.random.RandomState(21); T = lambda d: np.arange(int(d * SR)) / SR; E = os.environ.get
GUN, FX, MX, VOX = E('GUNSRC', '/home/user/blkpanfa/sidekick-sounds/gun'), E('FXSRC', 'fx'), E('MXSRC', 'mx'), E('VOX', '')
def bp(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x, 0)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x, 0)
    return x
N = lambda n: R.normal(size=int(n)); norm = lambda x, p=.95: x / (np.abs(x).max() + 1e-9) * p; st = lambda x: x if x.ndim > 1 else np.stack([x, x], 1); mono = lambda x: x.mean(1) if x.ndim > 1 else x
def add(a, b, t, g=1.):
    i = int(t * SR); n = max(len(a), i + len(b)); a = np.concatenate([a, np.zeros((n - len(a), *a.shape[1:]))]); b = st(b) if a.ndim > 1 else mono(b); a[i:i + len(b)] += b * g; return a
def fit(x, n): n = int(n); return x[:n] if len(x) >= n else np.concatenate([x, np.zeros((n - len(x), *x.shape[1:]))])
@lru_cache(None)
def raw(p, ch=2): b = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', p, '-f', 'f32le', '-ac', str(ch), '-ar', str(SR), '-'], stdout=subprocess.PIPE, check=True).stdout; x = np.frombuffer(b, np.float32).astype(float); return x.reshape(-1, 2) if ch == 2 else x
def fast(x, k):
    """빠르기와 음높이를 함께 바꾼다"""
    i = np.arange(int(len(x) / k)) * k; return np.interp(i, np.arange(len(x)), x) if x.ndim < 2 else np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
def fx(n, k=1., lo=None, hi=None, d=None):
    """CC0 녹음 하나: 앞의 빈 곳을 자르고 음높이와 높낮이를 다듬는다"""
    p = f'{MX}/{n}.flac'; x = raw(p if os.path.exists(p) else f'{FX}/{n}.mp3', 1); i = np.nonzero(np.abs(x) > .03 * np.abs(x).max())[0][0]; x = bp(fast(x[max(0, i - 20):], k), lo, hi); x = x[:int(d * SR)] * np.linspace(1, 0, min(len(x), int(d * SR))) ** .7 if d else x; return norm(x, 1)
def rir(dim, src, lis, refl, t60, n, seed=3, late=.8, top=1.):
    """방의 울림: 상자 모양 방의 거울상으로 첫 반사를, 대역마다 다른 길이의 잡음으로 꼬리를 만든다. 첫 칸의 딱 소리(직접음)는 담을 때 뺀다"""
    r = np.random.RandomState(seed); m = int(n * SR); h = np.zeros((m, 2)); t = np.arange(m) / SR; B = ((None, 250), (250, 1000), (1000, 4000), (4000, None))
    for (lo, hi), a, rt in zip(B, refl, t60):
        e = np.zeros((m, 2))
        for nx in range(-6, 7):
            for ny in range(-4, 5):
                for nz in range(-4, 5):
                    for q in range(8):
                        qx, qy, qz = q & 1, q >> 1 & 1, q >> 2; c = abs(nx - qx) + abs(nx) + abs(ny - qy) + abs(ny); cz = abs(nz - qz) + abs(nz)
                        if c + cz == 0: continue
                        d = np.array([(1 - 2 * qx) * src[0] + 2 * nx * dim[0] - lis[0], (1 - 2 * qy) * src[1] + 2 * ny * dim[1] - lis[1], (1 - 2 * qz) * src[2] + 2 * nz * dim[2] - lis[2]]); L = np.linalg.norm(d); s = L / 343
                        if s > .15 or s * SR + 40 > m: continue
                        g = a ** (c + cz) * (top ** max(0, cz - 1)) / max(1., L); az = d[0] / (np.hypot(d[0], d[1]) + 1e-6); i = s * SR * r.uniform(.995, 1.005); e[int(i + 13 * max(0, az)), 0] += g * np.sqrt(.5 - .42 * az); e[int(i + 13 * max(0, -az)), 1] += g * np.sqrt(.5 + .42 * az)
        w = (t > .05) & (t < .15); z = r.normal(size=(m, 2)) * (10 ** (-3 * t / rt))[:, None] * np.clip((t - .008) / .05, 0, 1)[:, None]; z *= late * np.sqrt((e[w] ** 2).sum() / ((z[w] ** 2).sum() + 1e-12) + 1e-9); h += bp(e + z, lo, hi, 1)
    h /= np.sqrt((h ** 2).sum() / 2); h *= np.clip((n - t) / (n * .25), 0, 1)[:, None]; h[:int(.0012 * SR)] = 0; h[0] = 1.; return h * .5
@lru_cache(None)
def IRS(k):
    if k == 'hall': return rir((25, 45, 8.4), (11, 20, 1.5), (12.2, 21.5, 1.6), (.93, .90, .84, .66), (2.5, 2.0, 1.4, .6), 2.4, 3)
    if k == 'room': return rir((8.6, 7.4, 3.1), (4.6, 3.3, 1.5), (3.9, 3.0, 1.6), (.80, .78, .72, .60), (.55, .48, .42, .28), .8, 5, 1.6)
    if k == 'mid': return rir((27, 17, 5.4), (12, 8, 1.5), (13.4, 9, 1.6), (.90, .86, .80, .62), (1.6, 1.4, 1.1, .5), 1.7, 7, 2.2)
    if k == 'metro': return rir((44, 19, 4.3), (20, 9, 1.5), (21.5, 10, 1.6), (.96, .95, .92, .76), (2.5, 2.8, 2.2, .9), 2.9, 9, 3.2)
    if k == 'alley': x = rir((3.6, 40, 9), (1.6, 18, 1.5), (2.1, 19, 1.6), (.86, .80, .72, .5), (.8, .6, .45, .25), 1.1, 11, .5, .05); ech = ((.135, .20), (.236, .15), (.41, .10), (.66, .05))
    else: x = rir((34, 60, 30), (16, 28, 1.5), (17.5, 29, 1.6), (.84, .78, .66, .42), (1.5, 1.2, .8, .35), 1.9, 13, .35, .02); ech = ((.092, .30), (.162, .26), (.247, .20), (.385, .15), (.56, .09), (.83, .05))
    r = np.random.RandomState(17)
    for a, g in ech: n = int(.20 * SR); u = np.arange(n) / SR; y = r.normal(size=(n, 2)) * (np.clip(u / (.008 + .05 * a), 0, 1) * np.exp(-u * (30 - 22 * min(a, .8))))[:, None]; x = fit(add(x, bp(y, 120, 3800 * np.exp(-a * 3) + 500), a, g * .042), len(x))
    return x
def room(x, g, k='room'):
    h = IRS(k).copy(); h[0] = 0; h = h if x.ndim > 1 else h[:, :1]; w = np.stack([fftconvolve(st(x)[:, c], h[:, c]) for c in range(h.shape[1])], 1) * g; w[:len(x)] += x if x.ndim > 1 else x[:, None]; return w if x.ndim > 1 else w[:, 0]
def click(f, d, q=1., n=.5): t = T(d); return sum(np.sin(2 * np.pi * f * k * t + R.rand() * 6) * np.exp(-t * (q * 60 * (1 + i * .6))) / (1 + i * .5) for i, k in enumerate((1, 1.51, 2.37, 3.13, 4.41))) * .4 + bp(N(len(t)), 1500) * np.exp(-t * q * 170) * n
sweep = lambda a, b, k, d, n: np.sin(2 * np.pi * np.cumsum((a - b) * np.exp(-T(n) * k) + b) / SR) * np.exp(-T(n) * d) * np.clip(T(n) / .0012, 0, 1)
thud = lambda lo, hi, k, d=.08: bp(N(d * SR), lo, hi) * np.exp(-T(d) * k)
rub = lambda d, lo=600, hi=4200: bp(N(d * SR), lo, hi) * np.hanning(int(d * SR))
# ── 총. 진짜 녹음(가까운 마이크)을 뼈대로, 몸통을 두껍게 하고 낮은 울림과 기계 소리를 겹친다
@lru_cache(None)
def take(p, kind='near'):
    x = bp(raw(f'{GUN}/{p}.flac'), 32); a = np.abs(x).max(1); i = int(a.argmax()); j = max(0, i - int(.012 * SR)); k = j + int(np.nonzero(a[j:i + 1] > .03 * a.max())[0][0]); return x[max(0, k - 18):] / a.max(), i - k
def fat(x, p, cap=9., f=70):
    """작아진 뒷부분을 끌어올려 소리를 두껍게 한다"""
    e = np.maximum(sosfiltfilt(butter(1, f, 'low', fs=SR, output='sos'), np.abs(x).max(1) if x.ndim > 1 else np.abs(x)), 1e-5); g = np.minimum((e / e.max()) ** -p, cap); return x * (g[:, None] if x.ndim > 1 else g)
def fill(x, n, d, r):
    """녹음의 음색 그대로 잦아드는 촘촘한 몸통"""
    e = np.exp(-T(n) * d)[:, None] * r.normal(size=(int(n * SR), 2)); return np.stack([fftconvolve(x[:, c], e[:, c]) for c in (0, 1)], 1) if x.ndim > 1 else fftconvolve(x, e[:, 0])
def gun(L, v, n=.62, k=1., drv=4.5, dens=.52, sub=(120, 48, 16, .8), thump=(70, 230, 34, .5), low=.5, mid=0., air=.6, body=(26, .9), act=(), loud=2.2):
    """L 녹음들, k 음높이, dens 두께, sub 낮은 울림(시작 음높이, 끝, 사라지는 빠르기, 녹음과 견준 세기), thump 공기가 밀리는 소리, body 녹음의 음색으로 채운 몸통(사라지는 빠르기, 세기), act 노리쇠"""
    x, _ = take(L[v % len(L)]); x = fit(fast(x, k * (1, .972, 1.024)[v % 3]), n * SR); t = T(n); w = slice(0, int(.1 * SR)); rms = lambda y: np.sqrt((mono(y)[w] ** 2).mean() if y.ndim < 2 else (y[w] ** 2).mean()) + 1e-9
    r = np.random.RandomState(100 + v); x = np.tanh(x * drv); m = int(.045 * SR); b = bp(fill(x[:m] * np.linspace(1, 0, m)[:, None], min(n, 8 / body[0]), body[0], r)[:len(x)], 130, None, 1); b = fit(b, len(x)) * np.clip(t / .004, 0, 1)[:, None]
    x = fat(x, dens, 14); x *= np.clip((.125 - t) / .045, 0, 1)[:, None]; x = x / rms(x) + b / rms(b) * body[1]; lo = bp(x, None, 170, 1).mean(1); x = bp(x, 170, None, 1) + lo[:, None]; x = x + low * bp(x, 70, 260, 1) + mid * bp(x, 350, 1100, 1) + air * bp(x, 3800, None, 1); x /= rms(x)
    th = bp(r.normal(size=len(t)), *thump[:2]) * np.exp(-t * thump[2]); s = sweep(sub[0] * (1, .97, 1.03)[v % 3], sub[1], 20, sub[2], n); x = x + (s / rms(s) * sub[3] + th / rms(th) * thump[3])[:, None]
    p = np.zeros(len(t)); p[:int(.0009 * SR)] = np.linspace(3.4, -3., int(.0009 * SR)); x = x + bp(p, 200)[:, None] * (1 - .35 * (sub[1] < 60)); x = np.tanh(x * .25 * loud)                                             # 맨 앞의 딱 끊어지는 충격
    for nm, at, g, pk in act: y = fx(nm, pk * r.uniform(.96, 1.04), 700); x = fit(add(x, np.stack([y * .8, y], 1), at * r.uniform(.94, 1.06), g * 1.2), len(x))
    return norm(x, .97)
def tail(p, n, skip=.040, dens=.16, lp=9000, k=1.):
    """쏜 뒤 벌판에서 되돌아오는 메아리만. 중간 거리 녹음의 진짜 메아리"""
    x, i = take(p); x = fast(x, k)[int(i / k) + int(skip * SR):]; x = fit(x, n * SR); t = T(n); x = fat(bp(x, 45, lp), dens, 4, 12) * (np.clip(t / .018, 0, 1) * np.clip((n - t) / (n * .4), 0, 1) ** 1.3)[:, None]; return norm(x, .9)
def far(p, ch, n=1.7, k=1., low=.7, dens=.07, drv=3.):
    """남이 쏜 소리. 중간 거리 녹음 그대로에 메아리가 붙어 있다"""
    x, _ = take(p); x = fit(fast(x, k)[:, ch], n * SR); t = T(n); x = np.tanh(x * drv) / np.tanh(drv); m = int(.03 * SR); b = fit(fill(x[:m], .5, 15, np.random.RandomState(ch + len(p))), len(x)); w = slice(0, int(.08 * SR)); b *= np.sqrt((x[w] ** 2).mean() / (b[w] ** 2).mean()) * .85; x = fat(x, dens, 5, 45) * np.interp(t, (0, .055, .085), (1, 1, .42)) + b; x += low * bp(x, 60, 240, 1); x += sweep(95, 46, 14, 15, n) * .45; return norm(np.tanh(x * 1.25) * np.clip((n - t) / (n * .45), 0, 1) ** 1.2, .92)
def quiet(v):
    r = np.random.RandomState(900 + v); n = .42; t = T(n); x = bp(take(f'rifle/savage-10-300blk-near-shot{v % 2 + 1}')[0], 140, 1500, 2); x = fat(fit(x, n * SR), .3) * np.exp(-t * 17)[:, None]; x = norm(x, 1) + (bp(r.normal(size=len(t)), 240, 2400) * np.exp(-t * 55) * .30 + sweep(150, 58, 24, 30, n) * .26)[:, None]; x = np.tanh(x * 1.6)
    for nm, at, g, k in (('rpg-audio/metalLatch', .012, .34, .92), ('opengameart/reload-3', .046, .42, .86)): x = add(x, fx(nm, k * r.uniform(.96, 1.05), 500), at, g)
    return norm(x, .62)
def thump(v):
    r = np.random.RandomState(700 + v); n = .5; t = T(n); x = sweep(150, 62, 16, 13, n) * 1.7 + bp(r.normal(size=len(t)), 90, 1300) * np.exp(-t * 34) * 1.3 + bp(r.normal(size=len(t)), 1400, 6000) * np.exp(-t * 120) * .35; x = st(x) + .35 * fit(take('shotgun/charles-daly-12ga-near-shot1')[0], len(x)) * np.exp(-t * 30)[:, None]; x = add(x, fx('opengameart/spring-2', .7, 300), .03, .22); return norm(np.tanh(x * 1.3), .97)
AR = lambda g=.13: (('opengameart/lever-1', .021, g, 1.05), ('rpg-audio/metalLatch', .055, g * 1.1, .82))
auto, pis, rev, rif, sho = 'automatic/', 'pistol/', 'revolver/', 'rifle/', 'shotgun/'; near = lambda p, *n: [f'{p}-near-shot{i}' for i in n]; G3 = lambda nm, L, **k: {f'g_{nm}{i}': (lambda i=i: gun(L, i, **k)) for i in range(3)}
GUNS = {**G3('rifle', near(rif + 'ar-15', 1, 2), body=(24, 0.95), sub=(126, 52, 22, .78), low=.5, mid=.2, air=.9, act=AR()),
        **G3('lmg', near(rif + 'ar-15', 2, 1), body=(21, 1.05), k=.90, dens=.55, sub=(112, 46, 19, .95), low=.7, mid=.5, air=.6, act=(('rpg-audio/metalLatch', .018, .20, .74), ('opengameart/hammer-3', .050, .15, .8)), loud=2.4),
        **G3('ak', near(auto + 'ak-47', 1, 2, 3), body=(20, 1.05), sub=(104, 44, 19, .95), thump=(60, 210, 26, .65), low=.9, mid=.6, air=.4, act=(('opengameart/hammer-1', .026, .24, 1.0), ('rpg-audio/metalLatch', .068, .18, .66)), loud=2.4),
        **G3('battle', near(rif + 'springfield-1917-3006', 1, 2), body=(17, 1.1), n=.74, sub=(100, 42, 16, .9), thump=(55, 200, 22, .65), low=.0, mid=1.0, air=1.6, act=AR(.15), loud=2.5),
        **G3('dmr', near(rif + 'mosin-nagant', 1, 2, 3), body=(15, 1.1), n=.78, sub=(98, 40, 14, 1.0), thump=(55, 200, 20, .7), low=.3, mid=1.0, air=1.2, act=(('opengameart/hammer-2', .034, .20, 1.1), ('rpg-audio/metalLatch', .085, .16, .7)), loud=2.5),
        **G3('sniper', near(rif + 'tikka', 1, 2) + near(rif + 'arisaka', 1), body=(10.5, 1.25), n=1.0, dens=.58, sub=(92, 36, 11, 1.1), thump=(45, 180, 14, .75), low=.0, mid=1.4, air=2.2, loud=2.7),
        **G3('heavy', near(rif + 'springfield-1917-3006', 2, 1), body=(7.5, 1.4), n=1.15, k=.74, dens=.6, sub=(80, 28, 8, 1.35), thump=(38, 150, 11, .9), low=.0, mid=1.4, air=2.6, loud=3.0),
        **G3('smg', near(auto + 'carl-gustav-m45', 1, 2, 3), body=(38, 0.75), n=.42, k=1.06, dens=.46, sub=(158, 70, 30, .55), thump=(90, 280, 46, .4), low=.6, mid=.1, air=.5, act=(('rpg-audio/metalLatch', .018, .20, 1.1), ('opengameart/lever-2', .046, .15, 1.3)), loud=2.0),
        **G3('pdw', near(auto + 'ppsh', 1, 3, 4), body=(44, 0.65), n=.40, k=1.10, dens=.44, sub=(176, 78, 34, .42), thump=(100, 300, 52, .35), low=.4, mid=0., air=.7, act=(('opengameart/lever-2', .016, .17, 1.5), ('rpg-audio/metalLatch', .040, .14, 1.4)), loud=1.9),
        **G3('shotgun', near(sho + 'mossberg', 1, 2) + near(sho + 'model-12', 1), body=(12, 1.25), n=.95, dens=.58, sub=(88, 34, 11.5, 1.15), thump=(45, 190, 15, .85), low=.2, mid=1.0, air=1.1, loud=2.8),
        **G3('auto12', near(sho + 'nova', 1, 2) + near(sho + 'charles-daly-12ga', 1), body=(16, 1.15), n=.80, k=1.05, dens=.54, sub=(98, 40, 14, 1.0), thump=(55, 210, 20, .75), low=.2, mid=.9, air=1.2, act=(('opengameart/hammer-1', .045, .20, .85), ('rpg-audio/metalLatch', .105, .16, .62)), loud=2.5),
        **G3('pistol', near(pis + 'walther-ppq', 1, 2, 3), body=(38, 0.7), n=.40, dens=.46, sub=(170, 72, 32, .5), thump=(95, 300, 48, .4), low=.7, mid=.3, air=.4, act=(('opengameart/lever-2', .020, .20, 1.25), ('rpg-audio/metalLatch', .048, .16, 1.15)), loud=2.0),
        **G3('pistol45', near(pis + '1911-45', 1, 2), body=(28, 0.9), n=.46, dens=.5, sub=(130, 54, 23, .8), thump=(75, 240, 36, .6), low=.8, mid=.4, air=.4, act=(('opengameart/lever-1', .024, .22, 1.0), ('rpg-audio/metalLatch', .058, .18, .9)), loud=2.2),
        **G3('magnum', near(rev + 'smith-wesson-642', 1, 2), body=(18, 1.1), n=.66, k=.94, dens=.54, sub=(112, 42, 13, 1.0), thump=(60, 210, 24, .7), low=.6, mid=.2, air=2.4, loud=2.5),
        **G3('fifty', near(pis + '1911-45', 2, 1), body=(15, 1.15), n=.72, k=.80, dens=.58, sub=(98, 36, 11, 1.1), thump=(50, 190, 20, .8), low=.6, mid=.5, air=1.6, act=(('opengameart/hammer-2', .034, .24, 1.1), ('rpg-audio/metalLatch', .085, .20, .7)), loud=2.7),
        **G3('lever', near(rif + 'marlin-336', 1, 2) + near(rif + 'model-1894', 1), body=(14, 1.15), n=.86, k=.97, dens=.56, sub=(102, 40, 13, 1.0), thump=(55, 205, 19, .75), low=.5, mid=.9, air=1.0, loud=2.5),
        **G3('double', near(sho + 'charles-daly-12ga', 1, 2) + near(sho + 'model-12', 2), body=(9.5, 1.35), n=1.1, k=.92, dens=.60, sub=(82, 30, 9.5, 1.25), thump=(42, 175, 13, .9), low=.4, mid=1.0, air=1.3, loud=2.9),
        **G3('bullpup', near(auto + 'ak-47', 4) + near(rif + 'sks', 2, 4), body=(27, .9), n=.56, k=1.13, dens=.50, sub=(134, 56, 25, .72), thump=(75, 240, 38, .5), low=.3, mid=.7, air=.8, act=(('rpg-audio/metalLatch', .016, .24, 1.0), ('opengameart/lever-1', .044, .20, .88)), loud=2.2),
        **G3('uzi', near(pis + 'walther-ppq', 3, 1) + near(auto + 'carl-gustav-m45', 2), body=(31, .85), n=.46, k=.90, dens=.50, sub=(142, 60, 25, .72), thump=(78, 250, 38, .55), low=.9, mid=.6, air=.2, act=(('opengameart/hammer-1', .014, .22, 1.15), ('rpg-audio/metalLatch', .062, .20, .8)), loud=2.1),
        **{f'g_quiet{i}': (lambda i=i: quiet(i)) for i in range(3)}, **{f'g_launch{i}': (lambda i=i: thump(i)) for i in range(3)},
        'tail_out': lambda: tail(rif + 'ar-15-mid-shot1', 2.3, dens=.30), 'tail_ak': lambda: tail(auto + 'ak-47-mid-shot1', 2.4, dens=.30), 'tail_outb': lambda: tail(rif + 'tikka-mid-shot1', 3.2, dens=.34), 'tail_outg': lambda: tail(sho + 'nova-mid-shot1', 2.7, dens=.32), 'tail_outs': lambda: tail(auto + 'carl-gustav-m45-mid-shot2', 1.8, dens=.26)}
def F3(nm, L, **k): return {f'far_{nm}{i}': (lambda i=i: far(L[i % len(L)], i // len(L) % 2, **k)) for i in range(3)}
mids = lambda p, *n: [f'{p}-mid-shot{i}' for i in n]
FARS = {**F3('rifle', mids(rif + 'ar-15', 1, 2)), **F3('ak', mids(auto + 'ak-47', 1, 2), low=1.0, k=.97), **F3('battle', mids(rif + 'springfield-1917-3006', 1, 2), low=.9), **F3('dmr', mids(rif + 'mosin-nagant', 1, 2, 3), low=1.0, n=2.0), **F3('sniper', mids(rif + 'tikka', 1, 2), n=2.4, k=.94, low=1.1, dens=.10), **F3('smg', mids(auto + 'carl-gustav-m45', 1, 2, 3), n=1.3, low=.5), **F3('pdw', mids(auto + 'ppsh', 1, 2, 3), n=1.2, k=1.04, low=.3), **F3('shotgun', mids(sho + 'nova', 1, 2) + mids(sho + 'mossberg', 1), n=2.0, k=.96, low=1.0, dens=.09)}
def snap(v):
    r = np.random.RandomState(300 + v); t = T(.22); p = np.zeros(len(t)); m = int(.00045 * SR); p[:m] = np.linspace(1, -1, m); x = bp(p, 700) * 3 + bp(r.normal(size=len(t)), 2600, 13000) * np.exp(-t * 95) * .55 + bp(r.normal(size=len(t)), 900, 3600) * np.exp(-((t - .05) / .035) ** 2) * .30; x = add(x, fx('opengameart/whip-1', 1.25 + .1 * v, 1500, None, .10), 0, .28); return norm(np.tanh(x * 1.5), .85)[:int(.3 * SR)]
# ── 맞는 소리
def con(v):
    r = np.random.RandomState(400 + v); x = np.zeros(int(.5 * SR)); x = add(x, fx(f'impact-sounds/impactMining_00{v}', 1.1), 0, .7); x = add(x, thud(500, 7500, 80, .2), 0, .9); x = add(x, thud(110, 600, 42, .2), 0, 1.0)
    for _ in range(11): x = add(x, click(r.uniform(2200, 5600), .03, 2.6, .9), r.uniform(.05, .36), r.uniform(.04, .15))
    return norm(np.tanh(x * 1.3), .85)[:int(.6 * SR)]
def met(v):
    x = np.zeros(int(.5 * SR)); x = add(x, fx(f'impact-sounds/impactMetal_medium_00{v}', 1.0), 0, .9); x = add(x, fx(f'impact-sounds/impactMetal_light_00{v}', .92 + .06 * v), .002, .5); x = add(x, thud(1500, 12000, 110, .1), 0, .8); x = add(x, fx(('opengameart/clang-1', 'opengameart/clang-3', 'opengameart/hammer-3')[v], 1.3, 300, None, .5), 0, .35)
    if v == 1: q = T(.42); x = add(x, np.sin(2 * np.pi * np.cumsum(3100 * np.exp(-q * 2.6) + 850 + 60 * np.sin(2 * np.pi * 34 * q)) / SR) * np.hanning(len(q)) ** .8 * .28, .02) # 튕겨 나가는 소리
    return norm(np.tanh(x * 1.2), .85)
def wod(v): x = np.zeros(int(.4 * SR)); x = add(x, fx(f'impact-sounds/impactPlank_medium_00{(0, 2, 4)[v]}', 1.25, 90, None, .3), 0, .9); x = add(x, thud(500, 5200, 95, .12), 0, .8); x = add(x, fx('opengameart/twig_snap-1', 1.2, 600, None, .12) if os.path.exists(f'{FX}/opengameart/twig_snap-1.mp3') else thud(1500, 7000, 120), .004, .4); return norm(np.tanh(x * 1.2), .85)
def flesh(v): x = np.zeros(int(.26 * SR)); x = add(x, fx(f'impact-sounds/impactPunch_heavy_00{v}', 1.25, 45, None, .2), 0, 1.); x = add(x, fx(('opengameart/squish-1', 'opengameart/squish-3', 'opengameart/squish-4')[v], .9, 500, 5200, .14), .004, .42); x = add(x, thud(180, 1500, 60, .12), 0, .7); x = add(x, thud(2000, 8000, 170, .04), 0, .45); return norm(np.tanh(x * 1.6), .9)
def helm(v): x = flesh(v) * .55; x = add(x, fx('opengameart/clang-4', (.80, .9)[v % 2], 900, None, .16), 0, .8); x = add(x, sum(np.sin(2 * np.pi * f * T(.2)) * np.exp(-T(.2) * d) for f, d in ((1480 + 90 * v, 26), (2630, 34), (4120, 48))) * .3, .001); x = add(x, thud(300, 1800, 70, .08), 0, .7); return norm(np.tanh(x * 1.4), .92)
def glass(v): x = np.zeros(int(.85 * SR)); x = add(x, fx(f'impact-sounds/impactGlass_heavy_00{(0, 2, 3, 1)[v]}', (.95, 1.05, 1.12, .9)[v], 300, None, .5), 0, 1.); x = add(x, thud(2600, 9500, 70, .10), 0, .9); x = add(x, fx(f'impact-sounds/impactGlass_light_00{(0, 1, 4, 0)[v]}', (1.15, 1.3, .95, 1.5)[v], 900, None, .4), .10 + .03 * v, .45); x = add(x, fx(f'impact-sounds/impactGlass_light_00{(4, 0, 1, 1)[v]}', (1.5, .9, 1.4, 1.1)[v], 900, None, .4), .24 + .04 * v, .30); return norm(np.tanh(x * 1.5), .95)
def plate(v): x = np.zeros(int(.3 * SR)); x = add(x, fx(f'impact-sounds/impactPlate_heavy_00{(0, 2)[v % 2]}', 1.15, 120, None, .18), 0, .9); x = add(x, thud(140, 900, 48, .14), 0, 1.); x = add(x, thud(2500, 9000, 140, .05), 0, .5); return norm(np.tanh(x * 1.5), .9)
def shield(v): x = np.zeros(int(.6 * SR)); x = add(x, fx(('opengameart/clang-1', 'opengameart/clang-2')[v % 2], 1.18, 120, None, .5), 0, .9); x = add(x, fx(f'impact-sounds/impactMetal_heavy_00{v}', .9), 0, .8); x = add(x, thud(1500, 9000, 100, .1), 0, .6); return norm(np.tanh(x * 1.3), .92)
# 화면에 붙은 알림: 작고 짧게. 총소리의 첫 충격이 지난 뒤에 들리도록 게임이 30ms 늦게 낸다
def hitm(): x = np.zeros(int(.075 * SR)); x = add(x, thud(320, 1100, 80, .06), 0, .5); x = add(x, thud(2700, 6200, 95, .055), 0, 1.5); x = add(x, sweep(3150, 2500, 60, 70, .06) * .35, 0); return norm(np.tanh(x * 1.5), .85)
def headm(): x = np.zeros(int(.20 * SR)); x = add(x, hitm(), 0, .6); x = add(x, sum(np.sin(2 * np.pi * f * T(.19)) * np.exp(-T(.19) * d) * g for f, d, g in ((2210, 27, .5), (3470, 36, .35), (5230, 55, .2))), .001); x = add(x, fx('opengameart/hammer-5', 1.1, 2500, None, .05), 0, .5); return norm(np.tanh(x * 1.2), .85)
def killm(): x = np.zeros(int(.26 * SR)); x = add(x, sweep(165, 72, 24, 19, .24) * .8, 0); x = add(x, thud(300, 1200, 60, .08), 0, .5); x = add(x, thud(2700, 6200, 90, .055), 0, 1.3); x = add(x, thud(1900, 5200, 70, .08), .058, 1.2); x = add(x, sweep(1250, 760, 30, 42, .11) * .5, .058); return norm(np.tanh(x * 1.5), .9)
def shell(v):
    r = np.random.RandomState(500 + v); x = np.zeros(int(.42 * SR)); at = 0.; g = 1.
    for i in range(4): t = T(.16); f = r.uniform(3700, 4700); y = sum(np.sin(2 * np.pi * f * m * t + r.rand() * 6) * np.exp(-t * (34 + 22 * j)) / (1 + j * .5) for j, m in enumerate((1, 1.47, 2.09, 2.71))); y += bp(r.normal(size=len(t)), 5000) * np.exp(-t * 400) * .5; x = add(x, y, at, g); at += r.uniform(.05, .09) * (1 - i * .15); g *= .45
    return norm(x, .55)[:int(.5 * SR)]
# ── 발소리: 콘크리트, 쇠, 나무, 모래, 타일. 뒤꿈치와 앞꿈치, 바닥에 쓸리는 알갱이
def step(k, v):
    r = np.random.RandomState(600 + v * 11 + len(k)); J = lambda a, b: r.uniform(a, b); ns = lambda d: r.normal(size=int(d * SR)); de = lambda x, d: x * np.exp(-np.arange(len(x)) / SR * d); x = np.zeros(int(.34 * SR)); toe = J(.055, .085)
    grit = lambda n, lo, hi, g, a, b: [add_(de(bp(ns(.012), lo * J(.8, 1.2), hi), 420), J(a, b), g * J(.3, 1)) for _ in range(n)]
    def add_(y, t, g): nonlocal x; x = add(x, y, t, g)
    if k == 'con': add_(fx(f'impact-sounds/footstep_concrete_00{v}', J(.92, 1.08)), 0, 1.); add_(de(bp(ns(.12), 260, 2200), 62), 0, .55); add_(de(bp(ns(.10), 1500, 6500), 95), .004, .22); add_(fx(f'impact-sounds/footstep_concrete_00{(v + 2) % 5}', J(1.15, 1.3)), toe, .45); add_(bp(ns(.10), 1300, 6200) * np.hanning(int(.10 * SR)), toe - .02, .16); grit(7, 2500, 9000, .20, .01, .17)
    if k == 'til': add_(fx(f'impact-sounds/footstep_concrete_00{v}', J(1.05, 1.2)), 0, .8); add_(sweep(1150 * J(.9, 1.1), 760, 60, 95, .08), 0, .55); add_(de(bp(ns(.06), 1800, 8000), 150), 0, .55); add_(sweep(1500 * J(.9, 1.1), 980, 60, 120, .06), toe, .28); add_(de(bp(ns(.05), 2200, 8000), 170), toe, .26); grit(3, 3500, 11000, .10, .02, .14)
    if k == 'met': add_(fx(f'impact-sounds/impactMetal_heavy_00{v}', J(.85, 1.0), None, None, .2), 0, .75); add_(fx(f'impact-sounds/impactTin_medium_00{v}', J(.6, .72), None, 2600, .2), .002, .5); add_(thud(70, 300, 40, .14), 0, .8); add_(fx(f'impact-sounds/impactMetal_medium_00{(v + 1) % 5}', J(.8, .95), None, 3000, .14), toe, .28)
    if k == 'wod': add_(fx(f'impact-sounds/footstep_wood_00{v}', J(1.1, 1.35)), 0, 1.); add_(fx(f'impact-sounds/impactWood_light_00{v}', J(.8, .95), None, 3000, .12), 0, .42); add_(de(bp(ns(.08), 700, 4200), 90), 0, .25); add_(fx(f'impact-sounds/footstep_wood_00{(v + 2) % 5}', J(1.4, 1.6)), toe, .4); grit(2, 1800, 6000, .10, .03, .15)
    if k == 'snd': add_(thud(60, 260, 46, .12), 0, .8); add_(fx(f'impact-sounds/footstep_grass_00{v}', J(.8, .95), 200), 0, .5); add_(bp(ns(.17), 900, 7500) * np.hanning(int(.17 * SR)) ** .7, .0, .34); add_(bp(ns(.12), 1500, 9000) * np.hanning(int(.12 * SR)), toe, .24); grit(22, 2500, 10000, .22, .0, .22)
    return norm(np.tanh(x * 1.2), .42 if k == 'snd' else .8)
def gear(v): x = np.zeros(int(.3 * SR)); x = add(x, fx(('rpg-audio/clothBelt', 'rpg-audio/clothBelt2', 'rpg-audio/beltHandle1')[v], .9, 250, 9000, .26), 0, .8); x = add(x, fx(f'rpg-audio/cloth{v + 1}', 1.2, 200, 5000, .26), 0, .6); return norm(x, .6)
def mech(L, d, p=.8):
    x = np.zeros(int(d * SR))
    for t0, k, a in L: x = add(x, k, t0, a)
    return norm(np.tanh(x * 1.1), p)[:int((d + .1) * SR)]
def fall(): return mech([(0, fx('impact-sounds/impactSoft_heavy_001', 1.2), 1.), (0, fx('impact-sounds/impactPunch_heavy_004', .9), .9), (.02, fx('rpg-audio/dropLeather', .85), .8), (.13, thud(60, 700, 30, .2), 1.0), (.16, fx('rpg-audio/cloth1', .9), .45), (.20, fx('rpg-audio/metalClick', .7, 400), .25), (.30, fx('impact-sounds/footstep_concrete_002', .8), .4)], .9, .95)
def gundrop(): return mech([(0, fx('impact-sounds/impactMetal_heavy_001', .9), .9), (.01, fx('opengameart/reload-2', 1.1, 400, None, .3), .5), (.14, fx('impact-sounds/impactMetal_medium_002', .9), .5), (.24, fx('opengameart/lever-1', .9), .3)], .55)
def door(k):
    """나무 방문: 손잡이와 경첩, 걸쇠가 걸리며 닫히는 소리, 걷어차서 걸쇠가 부서지며 열리는 소리 (Kenney CC0 녹음을 겹친다)"""
    if k == 'open': return mech([(0, fx('rpg-audio/metalLatch', 1.05, 200, 7000, .20), .55), (.05, fx('rpg-audio/doorOpen_1', 1.02, 60, 7000), 1.), (.16, fx('rpg-audio/creak2', 1.15, 200, 4200, .55), .28), (.05, thud(110, 420, 40, .12), .22)], .9, .7)
    if k == 'shut': return mech([(0, fx('rpg-audio/doorClose_4', .98, 50, 6500), 1.), (.0, thud(78, 380, 34, .16), .7), (.05, fx('rpg-audio/metalClick', .9, 300, 7000, .14), .4)], .6, .75)
    return mech([(0, fx('impact-sounds/impactPlank_medium_003', .72, None, 6500), 1.), (0, fx('impact-sounds/impactWood_heavy_002', .70), 1.), (0, thud(62, 520, 26, .24), 1.1), (.012, fx('impact-sounds/impactMetal_medium_003', .9, 300, 8000, .16), .4), (.05, fx('rpg-audio/doorOpen_2', 1.2, 80, 6000), .5), (.17, fx('impact-sounds/impactWood_heavy_004', .82), .55), (.18, thud(70, 400, 30, .18), .5)], .95, .95)
def boom(near=1):
    r = np.random.RandomState(71); n = 2.6; t = T(n); w = r.normal(size=(len(t), 2)); x = bp(w, 38, 5200 if near else 700) * (np.exp(-t * 13) + .35 * np.exp(-t * 3.6))[:, None] * 1.8 + (sweep(80, 26, 5, 3.8, n) * 2.4)[:, None] + bp(w[::-1], 2500, 14000) * np.exp(-t * 85)[:, None] * (1.8 if near else .05); x += fit(fast(take(rif + 'springfield-1917-3006-mid-shot1')[0], .46), len(t)) * (3.2 if near else 1.2) + fit(fast(take(sho + 'nova-mid-shot1')[0], .40), len(t)) * (2.6 if near else 1.4); x = np.tanh(fat(x, .18, 4, 20) * 1.1)
    if near:
        for _ in range(46): y = click(r.uniform(1400, 5200), .05, 2., .9); a = r.uniform(.2, .8); x = add(x, np.stack([y * a, y * (1 - a)], 1), .28 + abs(r.normal()) * .75, r.uniform(.03, .16))
    return norm(fit(x, len(t)) if near else bp(fit(x, len(t)), None, 900), .97)
def bang(): r = np.random.RandomState(72); n = 1.3; t = T(n); x = bp(r.normal(size=(len(t), 2)), 300, 15000) * np.exp(-t * 38)[:, None] * 2.2 + (sweep(180, 60, 14, 15, n) * 1.2)[:, None] + fit(take(pis + 'walther-ppq-mid-shot1')[0], len(t)) * 1.6; return norm(np.tanh(x * 2), .97)
def ring(): t = T(6.); return norm((np.sin(2 * np.pi * 3950 * t) + .5 * np.sin(2 * np.pi * 4720 * t + 1) + .25 * np.sin(2 * np.pi * 6100 * t)) * np.exp(-t * .75) * np.clip(t / .03, 0, 1), .5)
def hiss(): d = 5.; n = int(d * SR); t = np.arange(n) / SR; return norm(bp(N(n), 1400, 9000) * (.8 + .2 * np.sin(2 * np.pi * 7 * t)) * np.exp(-t * .35) * np.clip(t / .05, 0, 1) + bp(N(n), 200, 900) * .5 * np.exp(-t * .5), .6)
def sirene(): d = 6.4; t = T(d); f = 520 + 260 * (.5 - .5 * np.cos(2 * np.pi * t / 3.2)); p = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(p) + .45 * np.sin(2 * p) + .3 * np.sin(3 * p); return norm(np.tanh(x * 1.4), .5)
def whistle(): d = 1.1; t = T(d); f = 1500 * np.exp(-t * .95) + 260; x = np.sin(2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 23 * t))) / SR) * .5 + bp(N(len(t)), 500, 3200) * .35; return norm(x * (t / d) ** 2.2 * np.clip((d - t) / .04, 0, 1), .8)
def radio(): t = T(.42); x = bp(N(len(t)), 500, 2900, 2) * (.35 + .65 * (np.mod(t * 9, 1) < .6)) * np.clip((.40 - t) / .02, 0, 1); x = add(x, np.sin(2 * np.pi * 1850 * T(.05)) * .5, .0); x = add(x, np.sin(2 * np.pi * 1380 * T(.06)) * .45, .36)[:len(t)]; return norm(np.tanh(x * 1.6), .55)
def tense():
    d = 16; n = d * SR; t = np.arange(n) / SR; x = np.zeros(n)
    for f, a in ((36.6875, .8), (55, .45), (73.375, .3), (77.8125, .16)): x += np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * t / 8)) * a * (.7 + .3 * np.sin(2 * np.pi * t / 16 + f))   # 16초에 딱 떨어지는 음높이라 이음매가 안 튄다
    for i in range(16):
        for o, g in ((0, 1.), (.28, .55)): q = T(.5); x = add(x, np.sin(2 * np.pi * np.cumsum(58 * np.exp(-q * 12) + 34) / SR) * np.exp(-q * 11), i + o, g * 1.1)[:n]
    x += bp(N(n), 2000, 5000) * .02 * (np.mod(t * 4, 1) < .08); return norm(np.tanh(x * .7), .7)
# ── 바탕 소리: 진짜 바람, 새, 귀뚜라미, 비 녹음을 좌우 다르게 이어 붙여 고리로 만든다
def bed(n, name, d, k=1., lo=None, hi=None):
    m = int(d * SR); c = int(1.2 * SR); f = np.sqrt(np.linspace(0, 1, c)); o = np.zeros((m + c, 2)); x = bp(fast(raw(f'{FX}/opengameart/{name}.mp3', 1), k), lo, hi); x = x / (x.std() + 1e-9); L = len(x) - c
    for ch in (0, 1):
        at, i = 0, 0
        while at < m + c: y = np.roll(x, -int(L * (.37 * ch + .21 * i)))[:]; y = y[c // 2:len(y) - c // 2].copy(); y[:c] *= f; y[-c:] *= f[::-1]; e = min(len(y), m + c - at); o[at:at + e, ch] += y[:e]; at += len(y) - c; i += 1
    return o * n
def ringup(x, d, p):
    c = len(x) - int(d * SR); f = np.sqrt(np.linspace(0, 1, c))[:, None]; x = x.copy(); x[:c] = x[:c] * f + x[-c:] * f[::-1]; return norm(x[:-c], p)
def spots(x, L, k, seed):
    r = np.random.RandomState(seed)
    for at, nm, g, sp, lo, hi in L: y = room(np.stack([(s := fx(nm, sp, lo, hi)) * (a := r.uniform(.15, .85)), s * (1 - a)], 1) * .5, 1.3, k); x = fit(add(x, y, at, g), len(x))
    return x
def hum(d, L, c=1.2): t = np.arange(int(d * SR) + int(c * SR)) / SR; return np.stack([sum(np.sin(2 * np.pi * f * t + p * f) * a for f, a in L) for p in (0, .7)], 1)
D = 24.; wn = lambda lo, hi, o=2: bp(R.normal(size=(int((D + 1.2) * SR), 2)), lo, hi, o); wv = lambda a, b, p=0: (1 + a * np.sin(2 * np.pi * np.arange(int((D + 1.2) * SR)) / SR / b + p))[:, None]
AMB = dict(amb=lambda: ringup(spots(norm(wn(30, 130)) * .5 * wv(.2, 12) + bed(.045, 'wind-4', D, .8, 60, 420) * wv(.5, 8, 1) + hum(D, ((60, .035), (120, .03), (180, .01), (300, .005))), ((3.1, 'rpg-audio/creak1', .10, .55, 120, 1800), (9.4, 'opengameart/clang-2', .05, .55, 100, 900), (15.2, 'rpg-audio/creak2', .10, .5, 120, 1600), (20.3, 'impact-sounds/impactTin_medium_002', .07, .7, 100, 1800)), 'hall', 3), D, .5),
           ambout=lambda: ringup(spots(bed(.11, 'wind-4', D, .9, 50, 2400) * wv(.45, 12, 1) + norm(wn(35, 120)) * .30, ((2.2, 'opengameart/bird-1', .055, 1., 900, 6000), (8.1, 'opengameart/crow-1', .05, .95, 500, 3500), (8.9, 'opengameart/crow-1', .035, .92, 500, 3000), (13.4, 'opengameart/bird-4', .05, 1., 900, 6000), (17.6, 'opengameart/clang-2', .035, .6, 100, 900), (19.0, 'opengameart/bird-2', .035, 1.05, 900, 6000)), 'yard', 4), D, .45),
           ambdes=lambda: ringup(spots(bed(.13, 'wind-4', D, .74, 45, 1500) * wv(.6, 8, 2) + bed(.05, 'wind-2', D, 1.2, 200, 1800) * wv(.7, 12) + norm(wn(3200, 9000, 1)) * .05 * wv(.8, 6, 1), ((4.0, 'rpg-audio/cloth3', .10, .7, 80, 1500), (11.0, 'rpg-audio/cloth4', .07, .75, 80, 1800), (16.5, 'opengameart/crow-1', .03, .85, 500, 2600), (20.0, 'rpg-audio/creak3', .05, .7, 200, 1800)), 'alley', 5), D, .45),
           ambnight=lambda: ringup(spots(bed(.05, 'crickets-1', D, 1., 1200) + bed(.022, 'crickets-2', D, .98, 1500) + bed(.055, 'wind-4', D, .8, 45, 900) * wv(.4, 12) + norm(wn(35, 120)) * .22, ((6.0, 'opengameart/dog-1', .020, .9, 250, 1500), (17.5, 'opengameart/dog-1', .016, .88, 250, 1300)), 'yard', 6), D, .42),
           ambmetro=lambda: ringup(spots(norm(wn(28, 95)) * .55 * wv(.25, 8) + norm(wn(160, 900, 1)) * .16 + norm(wn(900, 3600, 1)) * .03 + hum(D, ((50, .02), (100, .035), (200, .014), (300, .008))), ((2.6, 'everyday-props/props-drip', .13, .9, 300, None), (5.9, 'everyday-props/props-drip', .09, 1.05, 300, None), (9.8, 'opengameart/clang-3', .05, .45, 70, 600), (14.1, 'everyday-props/props-drip', .12, .95, 300, None), (18.3, 'rpg-audio/creak1', .05, .4, 80, 900), (21.2, 'everyday-props/props-drip', .10, 1.1, 300, None)), 'metro', 7), D, .5),
           rain=lambda: ringup(bed(.10, 'rain-1', 13., 1., 120) + bed(.05, 'rain-3', 13., 1., 900), 13., .55))
def thunder(): r = np.random.RandomState(10); x = fit(fast(raw(f'{FX}/opengameart/thunder-1.mp3'), .72), 6. * SR); t = T(6.); return norm(np.tanh(norm(x, 1.) * 1.3 + bp(r.normal(size=(len(t), 2)), 28, 120) * (np.exp(-t * .9) * np.clip(t / .05, 0, 1))[:, None] * .5), .95)
M = lambda n, k=1., d=None, lo=None, hi=None: fx(n, k, lo, hi, d)
MECH = {'dry': lambda: mech([(0, M('opengameart/lever-2', 1.3, .06), .8), (.008, click(1500, .04, 2.), .35)], .14, .6), 'magout': lambda: mech([(0, M('rpg-audio/metalLatch', 1.05, .1), .7), (.03, M('mechanical/mechanical-slider-light', 1.2, .22, 400), .5), (.05, rub(.16, 700, 5200), .25), (.16, M('foley/foley-plastic-touch', .8), .5)], .36), 'magin': lambda: mech([(0, M('foley/foley-plastic-slide', 1.2, .12, 300), .5), (.070, M('opengameart/reload-3', .82), 1.), (.074, thud(150, 1500, 60, .08), .9), (.12, M('rpg-audio/metalLatch', .9, .12), .35)], .36), 'bolt': lambda: mech([(0, M('mechanical/mechanical-slider-heavy', 1.6, .1, 300), .4), (.015, M('opengameart/reload-3', 1.05), .7), (.045, M('mechanical/mechanical-latch-heavy', 1.0, .16), .9), (.048, thud(200, 1800, 60, .07), .6)], .32), 'cloth': lambda: mech([(0, M('rpg-audio/cloth2', 1.), .8), (.08, M('rpg-audio/clothBelt', 1., .3), .25)], .45, .7), 'hurt': lambda: norm(np.tanh(add(add(sweep(120, 55, 18, 15, .3) * 1.2, flesh(1), 0, .8), M('opengameart/breath-2', .8, .28), .05, .30)), .85),
        'pumpb': lambda: mech([(0, M('mechanical/mechanical-slider-heavy', 1.4, .1, 200), .6), (.062, M('mechanical/mechanical-lock-heavy', .9, .14), .9), (.066, thud(180, 2200, 55), .7)], .28), 'pumpf': lambda: mech([(0, M('mechanical/mechanical-slider-heavy', 1.6, .1, 200), .6), (.078, M('mechanical/mechanical-latch-heavy', .84, .16), 1.), (.082, thud(170, 2000, 50), .8), (.11, M('rpg-audio/metalLatch', 1.1, .1), .3)], .32), 'boltb': lambda: mech([(0, M('rpg-audio/metalLatch', .9, .1), .6), (.05, M('mechanical/mechanical-slider-light', 1.1, .17, 500), .6), (.20, M('mechanical/mechanical-lock-heavy', 1.05, .14), .8)], .38), 'boltf': lambda: mech([(0, M('mechanical/mechanical-slider-light', 1.3, .15, 500), .6), (.13, M('opengameart/reload-3', .95), .8), (.22, M('mechanical/mechanical-latch-light', .95, .14), .9)], .40), 'shellin': lambda: mech([(0, rub(.07, 700, 4200), .3), (.045, M('opengameart/reload-3', 1.15), .8), (.05, thud(180, 1500, 75, .06), .5)], .22), 'cover': lambda: mech([(0, M('mechanical/mechanical-lock-heavy', .8, .16), .8), (.02, thud(200, 2600, 50), .6), (.09, M('rpg-audio/metalLatch', .85, .12), .5)], .32),
        'swap': lambda: mech([(0, M('rpg-audio/cloth4', 1.05), .7), (.05, M('rpg-audio/beltHandle1', .9, .2), .35), (.16, M('opengameart/lever-1', 1.05, .14), .5)], .38, .7), 'pin': lambda: mech([(0, M('opengameart/hammer-4', 1.3, .05), .35), (.02, click(3200, .05, 1.6), .4), (.10, click(2300, .10, 1.), .6), (.12, rub(.08, 1500, 7000), .3)], .3, .7), 'lever': lambda: mech([(0, click(2700, .12, .8), .8), (.0, M('opengameart/spring-3', 1.5, .12), .4), (.05, click(3500, .08, 1.2), .4)], .24), 'bounce': lambda: mech([(0, M('impact-sounds/impactMetal_light_001', .75, .2), .9), (.003, thud(200, 2400, 70), .7)], .3), 'swish': lambda: norm(M('whooshes/whoosh-fast-soft', 1.1, .32), .6), 'stab': lambda: norm(add(flesh(0), M('rpg-audio/knifeSlice', 1.1, .2), 0, .6), .85), 'nvg': lambda: mech([(0, M('opengameart/lever-2', 1.4, .06), .7), (.05, np.sin(2 * np.pi * np.cumsum(np.linspace(900, 7400, int(.5 * SR))) / SR) * np.hanning(int(.5 * SR)) * .25, .6)], .6, .7), 'tick': lambda: mech([(0, click(3000, .03, 2.6), .7)], .06, .7), 'pick': lambda: mech([(0, M('rpg-audio/clothBelt2', 1.1, .22), .6), (.09, M('opengameart/lever-1', 1.2, .12), .6)], .26, .7), 'beep': lambda: norm(np.concatenate([np.sin(2 * np.pi * f * T(.09)) * np.hanning(int(.09 * SR)) ** .4 for f in (1320, 1760)]), .35)}
i5 = lambda n, f, c=3: {f'{n}{i}': (lambda i=i: f(i)) for i in range(c)}
S = {**GUNS, **FARS, **{f'ir_{k}': (lambda k=k: norm(np.tanh(IRS(k)[60:] / np.sqrt((IRS(k)[60:int(.5 * SR)] ** 2).mean()) * .16), .95)) for k in ('hall', 'room', 'mid', 'metro', 'alley', 'yard')}, **i5('snap', snap, 4), **i5('con', con), **i5('met', met), **i5('wod', wod), **i5('flesh', flesh), **i5('helm', helm, 2), **i5('plate', plate, 2), **i5('glass', glass, 4), **i5('shield', shield, 2), 'dooropen': lambda: door('open'), 'doorshut': lambda: door('shut'), 'doorkick': lambda: door('kick'), 'hitm': hitm, 'headm': headm, 'killm': killm, **i5('shell', shell, 4), **{f'st_{k}{i}': (lambda k=k, i=i: step(k, i)) for k in ('con', 'met', 'wod', 'snd', 'til') for i in range(5)}, **i5('gear', gear), 'fall': fall, 'drop': gundrop, **MECH, 'boom': lambda: boom(1), 'boomfar': lambda: boom(0), 'bang': bang, 'ring': ring, 'heart': lambda: (lambda x: norm(x * np.clip((len(x) - np.arange(len(x))) / (.08 * SR), 0, 1), .9))(fx('opengameart/heartbeat-1', 1.25, None, 400)), 'hiss': hiss, 'siren': sirene, 'thunder': thunder, 'whistle': whistle, 'radio': radio, 'tense': tense, **AMB}
if __name__ == '__main__':
    LOOP = {*AMB, 'tense', 'siren', 'heart'}; todo = [k for k in S if len(sys.argv) < 3 or re.match(sys.argv[2], k)]
    for k in todo:
        x = np.asarray(S[k](), float)
        if k not in LOOP and not k.startswith('ir_'): n = min(len(x) // 4, int(.05 * SR)); x = x.copy(); x[-n:] = (x[-n:].T * np.linspace(1, 0, n)).T
        c = x.ndim; rate = {'g': '160k', 't': '112k', 'i': '112k'}.get(k[0] if k[:2] in ('g_', 'ir') or k.startswith('tail') else '', '80k' if k in AMB else '112k' if c == 2 else '96k' if k.startswith('far') else '72k'); p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', str(c), '-i', '-', '-b:a', rate, f'{out}/{k}.mp3'], input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); assert p.returncode == 0
    miss = [k for k in S if not os.path.exists(f'{out}/{k}.mp3')]; assert not miss, f'만들지 않은 소리가 있다: {miss}'
    keep = {*S}; L = [(k, f'{out}/{k}.mp3') for k in S if os.path.exists(f'{out}/{k}.mp3')] + ([(f[:-4], f'{VOX}/{f}') for f in sorted(os.listdir(VOX)) if f.endswith('.mp3')] if VOX else []); D_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data'); J, B = {}, b''
    for k, f in sorted(L): b = open(f, 'rb').read(); J[k] = [len(B), len(b)]; B += b
    DST = E('DST', D_); open(f'{DST}/snd.mp3', 'wb').write(B); json.dump(J, open(f'{DST}/snd.json', 'w'), separators=(',', ':')); print(len(todo), '개 새로,', len(J), '개 묶음', len(B) // 1024, 'KB')
