"""4부 하늘. python skies4.py hole|winter|void 출력.webp 출력.npy"""
import sys, numpy as np
from numpy import sin, cos, pi, exp
from scipy.ndimage import map_coordinates, gaussian_filter, zoom
from PIL import Image
W = 2048; r = np.random.RandomState(8); NZ = gaussian_filter(r.rand(64, 64, 64), .8, mode='wrap'); NZ = (NZ - NZ.mean()) / NZ.std()
rgb = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
def n3(p, f): return map_coordinates(NZ, (p * f).reshape(-1, 3).T % 64, order=1, mode='grid-wrap').reshape(p.shape[:-1])
def fbm(p, f, o=5): return sum(n3(p + i * 7.3, f * 2.03 ** i) * .52 ** i for i in range(o))
u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(W // 2) + .5) / (W // 2)); a = (u - .5) * 2 * pi; t = v * pi; D = np.stack([sin(a) * sin(t), cos(t), cos(a) * sin(t)], -1); Y = D[..., 1]; S = lambda x, a_, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a_) / (b - a_), 0, 1))
def ramp(y, st): return np.stack([np.interp(y, [s[0] for s in st], [rgb(s[1])[k] * s[2] for s in st]) for k in range(3)], -1)
def stars(c, n, k=1.0, col=None):
    for i in range(n):
        y = r.uniform(.02, 1); a_ = r.uniform(-pi, pi); X, Z = int((a_ / (2 * pi) + .5) * W) % W, int(np.arccos(y) / pi * W / 2); b = r.uniform(.2, 1) ** 3 * 2.4 * k; c[Z, X] += b * np.array([1, 1, 1.1]); r.rand() < .12 and c[Z, (X + 1) % W].__iadd__(b * .5)
    return c
def hole():
    e = np.radians(36); C = np.array([0, sin(e), cos(e)]); X = np.array([1., 0, 0]); U = np.cross(C, X); ang = np.arccos(np.clip(D @ C, -1, 1)); th = np.arctan2(D @ U, D @ X); c = ramp(Y, [(-.2, '#1a0c14', .5), (0, '#4a1a20', 1.0), (.10, '#381426', .9), (.35, '#160c22', .9), (1, '#05040c', 1)])
    sw = th + 2.6 * np.log(ang + .05); q = np.stack([cos(sw) * 2.2, sin(sw) * 2.2, ang * 4.0], -1); n = fbm(q, 1.9); n2 = fbm(q + 3, 4.2, 4); R0 = .40; cl = S(n + .35 * n2, -.2, 1.5) * exp(-((ang - R0) / .50) ** 2) * (ang > R0 * .8); c = c * (1 - .75 * cl[..., None]) + cl[..., None] * (rgb('#ff3a24') * 1.7 * exp(-((ang - R0) / .16) ** 2)[..., None] + rgb('#8a2a6a') * .9)
    rim = exp(-(np.abs(ang - R0 - .02 * n) / .020)) ; c += rim[..., None] * np.array([7, 1.9, .9]) * .9; ins = S(ang, R0 * 1.0, R0 * .90); inn = np.array([.004, .002, .008]) + (S(fbm(np.stack([cos(sw * 1) * ang * 9, sin(sw) * ang * 9, ang * 0 + 2], -1), 1.6), .6, 2.2) * .10)[..., None] * rgb('#ff5a4a'); c = c * (1 - ins[..., None]) + inn * ins[..., None]
    f = fbm(D * np.array([1, 2.6, 1]), 2.6); k = S(f, .1, 1.7) * S(Y, -.02, .10) * (1 - ins) * (1 - np.exp(-((ang - R0) / .25) ** 2)); return c * (1 - .5 * k[..., None]) + k[..., None] * rgb('#5a2430') * .42
def winter():
    c = ramp(Y, [(-.2, '#1a2a4a', .6), (0, '#3a5a8a', .85), (.12, '#1e3668', .85), (.45, '#0c1a40', .9), (1, '#040a1e', 1)]); c = stars(c, 5200)
    for k, (y0, h) in enumerate(((.42, '#4affb0'), (.56, '#7a8aff'))): w = y0 + .10 * sin(a * 2.3 + k * 2) + .05 * sin(a * 5.1 + 1 + k); b = np.where(Y > w, exp(-(Y - w) / .22), exp((Y - w) / .025)) * np.clip(.55 + .55 * fbm(np.stack([a * 3.2, a * 0 + k, a * 0], -1), 1.4, 4), 0, 2) * S(np.abs(a), 2.9, 1.2); c += b[..., None] * rgb(h) * .42
    M_ = np.array([-.5, .62, -.45]); M_ /= np.linalg.norm(M_); g = np.arccos(np.clip(D @ M_, -1, 1)); c += (S(g, .052, .046) * 3.0)[..., None] * np.array([1, 1, 1.1]) + (exp(-g / .14) * .30)[..., None] * rgb('#a8c8ff'); return c
def void():
    c = ramp(Y, [(-1, '#000004', 1), (-.3, '#0a0a1c', 1), (0, '#1c1a3a', 1.0), (.2, '#0e0c24', 1), (1, '#030208', 1)]); c = stars(c, 7000, 1.2); n = fbm(D, 2.2, 6); b = np.exp(-((D @ np.array([.42, .72, -.55])) / .24) ** 2); k = S(n, .0, 2.2) * b; c += k[..., None] * rgb('#8a7ac8') * .9 + (S(fbm(D + 4, 3.6), .4, 2.4) * b)[..., None] * rgb('#ff9a7a') * .35
    e = np.radians(30); C = np.array([.0, sin(e), cos(e)]); g = np.arccos(np.clip(D @ C, -1, 1)); X = np.array([1., 0, 0]); U = np.cross(C, X); th = np.arctan2(D @ U, D @ X); cr = .30 + .012 * np.sign(sin(th * 9)) * (np.abs(sin(th * 4 + 1)) > .5); d = S(g, cr, cr - .012); tex = .72 + .22 * np.clip(fbm(D, 9.0, 5), -2, 2) + .0; ln = (np.abs(((D @ U) * 46) % 1 - .5) < .20) * (np.abs(D @ X) < .22) * .45; crack = S(np.abs((D @ X) + .05 * fbm(D, 6.0, 4)), .012, .004); moon = (np.array([1.0, .94, .80]) * 1.15 * (tex - ln * .8)[..., None]) * (1 - crack)[..., None]; c = c * (1 - d[..., None]) + moon * d[..., None]; return c + (exp(-np.maximum(0, g - .30) / .10) * .35 * (1 - d))[..., None] * rgb('#ffe2b0')
def dawn():
    c = ramp(Y, [(-.2, '#5a5058', .9), (0, '#ffb070', 1.5), (.06, '#ff9a78', 1.3), (.16, '#c88aa0', 1.0), (.36, '#6a86c0', .95), (1, '#2a4a8a', .9)]); M_ = np.array([-.35, .16, .92]); M_ /= np.linalg.norm(M_); g = np.arccos(np.clip(D @ M_, -1, 1)); c += (S(g, .055, .045) * 3.4)[..., None] * np.array([1, .86, .62]) + (exp(-g / .22) * 1.1)[..., None] * rgb('#ffb060'); f = fbm(D * np.array([1, 4.2, 1]), 2.0, 6); k = S(f, .1, 1.9) * S(Y, .02, .14); lit = .6 + 1.0 * exp(-g / .6); return c * (1 - .55 * k[..., None]) + (k * lit)[..., None] * rgb('#ffc8a8') * .75
n, o, q = sys.argv[1:4]; c = np.clip(dict(hole=hole, winter=winter, void=void, dawn=dawn)[n](), 0, 4).astype(np.float32); np.save(q, c[::1].astype(np.float16)); d = (r.rand(W // 2, W, 1) - r.rand(W // 2, W, 1)) * .7; im = (np.sqrt(c / 4) * 255 + d + .5).clip(0, 255).astype(np.uint8); Image.fromarray(im).save(o, quality=90, method=5); Image.fromarray((np.clip(c, 0, 1) ** .4545 * 255).astype(np.uint8)).resize((1024, 512)).save(q.replace('.npy', '.jpg')); import os; print(n, c.mean((0, 1)).round(3), os.path.getsize(o) // 1024, 'KB')
