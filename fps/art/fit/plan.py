"""평면도: python plan.py 맵 x0 x1 z0 z1 바닥높이 나올그림 [미터당점]. 벽(1.3m 높이로 자름), 창, 문, 소품, 걷는 자리, 이야기 자리를 1m 눈금 위에 그린다"""
import sys, re, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mapio import *; from PIL import Image, ImageDraw
n, x0, x1, z0, z1, fl, out = sys.argv[1], *map(float, sys.argv[2:7]), sys.argv[7]; k = float(sys.argv[8]) if len(sys.argv) > 8 else 60; m = Map(n); V, F = m.solid(False); st = .1; xs = np.arange(x0, x1, st); zs = np.arange(z0, z1, st); X, Z = np.meshgrid(xs, zs); A = np.full(X.shape + (3,), 255, np.uint8)
f = np.array([m.free(a, b) for a, b in zip(X.ravel()[::1], Z.ravel()[::1])]).reshape(X.shape); A[f <= .34] = (255, 235, 215)
I = Image.fromarray(A).resize((int((x1 - x0) * k), int((z1 - z0) * k)), Image.NEAREST); d = ImageDraw.Draw(I); p = lambda x, z: ((x - x0) * k, (z - z0) * k)
for x in range(int(np.ceil(x0)), int(x1) + 1): d.line([p(x, z0), p(x, z1)], fill=(215, 215, 215) if x % 5 else (120, 120, 220)); d.text(p(x + .03, z0 + .02), str(x), fill=(200, 0, 0))
for z in range(int(np.ceil(z0)), int(z1) + 1): d.line([p(x0, z), p(x1, z)], fill=(215, 215, 215) if z % 5 else (120, 120, 220)); d.text(p(x0 + .03, z + .02), str(z), fill=(200, 0, 0))
def cut(h):
    """높이 h 의 단면 선"""
    T = V[F]; y = T[..., 1] - (fl + h); q = (y.min(1) < 0) & (y.max(1) > 0) & (T[..., 0].max(1) > x0) & (T[..., 0].min(1) < x1) & (T[..., 2].max(1) > z0) & (T[..., 2].min(1) < z1); L = []
    for t, u in zip(T[q], y[q]):
        E = [t[i] + (t[j] - t[i]) * (u[i] / (u[i] - u[j])) for i, j in ((0, 1), (1, 2), (2, 0)) if u[i] * u[j] < 0]
        if len(E) == 2: L.append((E[0][[0, 2]], E[1][[0, 2]]))
    return L
for h, c, w in ((2.0, (120, 190, 255), 5), (.3, (255, 170, 60), 3), (1.3, (0, 0, 0), 2)):
    for a, b in cut(h): d.line([p(*a), p(*b)], fill=c, width=w)
for q in m.j['props']:
    P, *_ = m.prop(q); lo_, hi_ = P.min(0), P.max(0); h = m.hidden(q)
    for i, M in enumerate(m.ats(q)):
        if i in h: continue
        c = np.array([[lo_[0], 0, lo_[2]], [hi_[0], 0, lo_[2]], [hi_[0], 0, hi_[2]], [lo_[0], 0, hi_[2]]]) @ M[:3, :3].T + M[:3, 3]
        if not (x0 < M[0, 3] < x1 and z0 < M[2, 3] < z1 and fl - .5 < M[1, 3] < fl + 2.6): continue
        d.polygon([p(a, b) for a, _, b in c], outline=(0, 130, 0)); d.text(p(M[0, 3], M[2, 3]), f'{q[:11]}{i} {M[1, 3] - fl:.1f}', fill=(0, 100, 0), anchor='mm')
S = open(ROOT + '/js/missions.js').read(); s = S[S.index(n + ': {'):]; s = s[:s.index('exit')]
for a, b in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)(?:, -?[\d.]+)?', s): a, b = float(a), float(b); d.ellipse([p(a, b)[0] - 4, p(a, b)[1] - 4, p(a, b)[0] + 4, p(a, b)[1] + 4], outline=(255, 0, 0))
for c in range(1, 10):
    s = open(f'{ROOT}/js/ch{c}.js').read(); w = {'metro': [], 'yard': [], 'village': [], 'warehouse': []}
    if f"'{n}'" not in s: continue
    for a, b in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)[\],]', s):
        a, b = float(a), float(b); d.ellipse([p(a, b)[0] - 3, p(a, b)[1] - 3, p(a, b)[0] + 3, p(a, b)[1] + 3], outline=(200, 0, 220))
I.save(out); print(out, I.size)
