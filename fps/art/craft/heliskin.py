# 헬기 겉판 그림: r 밝기, g 거칠기, b 높이. 가로가 앞뒤(-8.4~5.1m), 세로가 배에서 등까지의 둘레
from heli import *
from PIL import Image, ImageDraw, ImageFilter
W, H = 4096, 1024; rng = np.random.default_rng(11)
def blur(a, sx, sy=None):
    sy = sx if sy is None else sy
    for ax, s in ((1, sx), (0, sy)):
        if s < .3: continue
        n = int(s * 3) + 1; k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2); k /= k.sum(); f = np.fft.rfft(np.pad(a, [(n, n) if i == ax else (0, 0) for i in (0, 1)], 'edge'), axis=ax); m = a.shape[ax] + 2 * n; kk = np.zeros(m); kk[:2 * n + 1] = k; kk = np.roll(kk, -n); f *= np.fft.rfft(kk).reshape((-1, 1) if ax == 0 else (1, -1)); b = np.fft.irfft(f, m, axis=ax); a = b[n:-n] if ax == 0 else b[:, n:-n]
    return a
def noise(sx, sy, seed): r = np.random.default_rng(seed); a = blur(r.standard_normal((H, W)), sx, sy); return a / a.std()
U = lambda z: (z + 8.4) / 13.5 * W
S = {}
def sv(z, y): # 옆면의 높이 → 세로 자리
    k = round(z, 2); h = S.get(k)
    if h is None: q = hullat(z); s = np.concatenate(((0,), np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1)))); S[k] = h = (q, s / s[-1])
    q, s = h; return float(np.interp(y, q[4:20, 1], s[4:20])) * H
line = Image.new('L', (W, H), 0); D = ImageDraw.Draw(line); riv = Image.new('L', (W, H), 0); R = ImageDraw.Draw(riv); lite = Image.new('L', (W, H), 0); LT = ImageDraw.Draw(lite); dark = Image.new('L', (W, H), 0); DD = ImageDraw.Draw(dark); drip = Image.new('L', (W, H), 0); DP = ImageDraw.Draw(drip)
def rows(P, off, step=9.5, r=1.5):
    P = np.array(P, float); L = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate(((0,), np.cumsum(L))); n = max(1, int(s[-1] / step))
    for i in range(n + 1):
        t = s[-1] * i / n; x, y = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1]); j = min(len(L) - 1, max(0, np.searchsorted(s, t) - 1)); d = (P[j + 1] - P[j]) / max(L[j], 1e-6)
        for o in off: a, b = x - d[1] * o, y + d[0] * o; R.ellipse((a - r, b - r, a + r, b + r), fill=255)
def seam(P, off=(-8, 8), w=3): D.line([tuple(p) for p in P], fill=255, width=w, joint='curve'); rows(P, off) if off else None
def hz(y, z0, z1, off=(-8, 8), w=3): P = [(U(z), sv(z, y if not callable(y) else y(z))) for z in np.linspace(z0, z1, 26)]; seam(P, off, w); DP.line([(a, b - 3) for a, b in P], fill=150, width=5)
def vt(z, v0=0., v1=1., off=(-8, 8), w=3): seam([(U(z), v0 * H), (U(z), v1 * H)], off, w)
for z in (3.98, 2.50, 1.24, -1.03, -2.10, -2.98, -3.90, -4.85, -5.80, -6.70, -7.45): vt(z)
for z in (.6, -.2, -.6): vt(z, 0, .30)
for z in (.3, -.45, -1.6): vt(z, .74, 1)
hz(.93, 3.9, -2.95); hz(2.56, 2.5, -2.95); hz(1.52, -1.05, -2.98, (-8,)); hz(lambda z: 1.52 + (z + 2.98) * -.10, -2.98, -7.4, (-7,)); hz(lambda z: 1.98 + (z + 2.98) * -.03, -2.98, -7.4, (7,)); D.line([(U(4.9), 14), (U(-7.5), 14)], fill=200, width=2)
P = [(U(z), sv(z, y)) for z, y in ((3.74, 1.55), (3.70, 1.74), (3.10, 2.50), (2.56, 2.52), (2.55, 1.10), (3.62, 1.08), (3.74, 1.55))]; seam(P, (-7,), 3)
def hatch(z, y, w, h, n=3): # 점검구: 둥근 네모와 나사
    a, b = U(z), sv(z, y); D.rounded_rectangle((a - w, b - h, a + w, b + h), 9, outline=230, width=2); [R.ellipse((x - 2.2, q - 2.2, x + 2.2, q + 2.2), fill=255) for x in np.linspace(a - w + 7, a + w - 7, n) for q in (b - h + 7, b + h - 7)]; DP.line([(a - w, b - h), (a + w, b - h)], fill=200, width=5)
for q in ((-1.95, 1.20, 34, 26), (-2.55, 2.20, 46, 30, 4), (-3.4, 1.30, 40, 24), (-3.45, 2.25, 30, 20), (-4.4, 1.75, 52, 26, 4), (-5.3, 1.75, 34, 22), (-6.2, 1.85, 30, 18), (-7.1, 1.9, 24, 14), (4.35, 1.62, 30, 18), (3.2, .80, 40, 16, 4), (1.7, .84, 36, 18), (-1.6, .80, 44, 18, 4), (2.42, 1.20, 12, 40, 2)): hatch(*q)
a, b = U(-2.45), sv(-2.45, 1.75); [DD.rounded_rectangle((a - 30, b - 24 + i * 10, a + 30, b - 19 + i * 10), 2, fill=255) for i in range(5)]; a, b = U(-3.9), sv(-3.9, 1.95); [DD.rounded_rectangle((a - 22, b - 14 + i * 8, a + 22, b - 10 + i * 8), 2, fill=255) for i in range(4)]
for z, y in ((2.0, 1.45), (-1.35, 1.40), (-3.1, 1.62), (3.05, 1.40), (-5.6, 1.60)): # 글자처럼 보이는 작은 자국(읽을 수 있는 표식은 없다)
    a, b = U(z), sv(z, y); [LT.rectangle((a + i * 5, b + j * 9, a + i * 5 + 3, b + j * 9 + 5), fill=int(rng.integers(120, 210))) for j in range(2) for i in range(int(rng.integers(6, 12))) if rng.random() > .15]
for _ in range(900): # 문턱과 발 디디는 곳의 벗겨진 자국
    z = rng.normal(.1, .75) if rng.random() < .6 else rng.normal(2.6, .3); y = .90 + abs(rng.normal(0, .06)) * (1 if rng.random() < .3 else -1); a, b = U(z), sv(min(4.5, z), max(.7, y)); w = rng.exponential(5) + 1; LT.line([(a, b), (a + w * rng.choice((-1, 1)), b + rng.normal(0, 2))], fill=int(rng.integers(60, 200)), width=int(rng.integers(1, 3)))
A = lambda i: np.asarray(i, float) / 255
ln, rv, lt, dk, dp = A(line.filter(ImageFilter.GaussianBlur(.7))), A(riv.filter(ImageFilter.GaussianBlur(.8))), A(lite.filter(ImageFilter.GaussianBlur(.5))), A(dark.filter(ImageFilter.GaussianBlur(.6))), A(drip)
yy, xx = np.mgrid[0:H, 0:W]; zz = xx / W * 13.5 - 8.4; vv = yy / H
streak = np.zeros((H, W)); n = np.clip(noise(1.6, 26, 3), 0, 3); src = dp * np.clip(noise(5, .3, 4) * .8, 0, 2); k = src.copy(); acc = np.zeros(W) # 이음매에서 아래(배 쪽)로 흘러내린 때
for y in range(H - 1, -1, -1): acc = acc * .978 + k[y]; streak[y] = acc
streak = blur(np.clip(streak / 6, 0, 1.4) * (.45 + .4 * n), .8, 1.5); big = noise(170, 70, 5); mid = noise(34, 22, 6); fine = noise(1.1, 1.1, 7); run = noise(140, 3, 8)
soot = np.exp(-((vv - .80) / .13) ** 2) * np.clip((-1.6 - zz) / .8, 0, 1) * np.exp(-np.clip(-2.4 - zz, 0, 9) / 2.6); belly = np.clip((.17 - vv) / .17, 0, 1); touch = np.clip(noise(26, 15, 12) - 1.15, 0, 1.2) # 다시 칠한 얼룩

# 색이 조금씩 다른 덧칠과 갈아 끼운 판
patch_ = np.zeros((H, W)); pr = np.random.default_rng(21)
for _ in range(34): a, b, w, h = pr.integers(500, 3700), pr.integers(180, 900), pr.integers(26, 130), pr.integers(18, 80); patch_[max(0, b - h):b + h, max(0, a - w):a + w] = pr.normal(0, .085)
patch_ = blur(patch_, 1.2); fade = noise(300, 40, 31)
r = 1 + big * .060 + mid * .055 + fine * .022 + run * .040 + fade * .035 + patch_ - ln * .62 - rv * .16 - np.clip(blur(ln, 9) * 1.5, 0, .26) - streak * .30 - soot * (.42 + .10 * run) - belly * .14 * (1 + mid * .4) + lt * .95 - dk * .75 + (touch > .05) * .07; r = np.clip(r, .05, 1.9)
g = .5 + big * .03 + mid * .035 + streak * .10 + soot * .12 - lt * .30 - (touch > .05) * .06 + fine * .015; b = .5 - ln * .38 + blur(rv, .4) * .30 + big * .02 + mid * .012 - dk * .3 + fine * .004
# 못 줄 사이가 살짝 우는 얇은 판
b += .055 * blur(np.sin(xx / 58) * np.sin(yy / 44 + big), 3); # 코끝에서는 둘레가 한 점으로 모이므로 무늬를 거둔다
nose = np.clip((zz - 4.25) / .5, 0, 1); r = r + (1 - r) * nose; b = b + (.5 - b) * nose; out = np.dstack((r * .5, g, b)); Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)).save(sys.argv[1], quality=86, method=6); print(os.path.getsize(sys.argv[1]) // 1024, 'KB')
