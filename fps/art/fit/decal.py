"""벽, 바닥, 지붕, 천장에 헌 자국을 자리마다 다르게 붙인다. 면에 맞춰 잘라 내고 그 면의 빛 지도 자리를 물려받는다. python decal.py 맵 작업폴더 → 맵_dec.npz"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mapio import *; from math import *
name, W = sys.argv[1:3]; m = Map(name); CE = json.load(open(W + '/at/wearcells.json')); R = np.random.RandomState(dict(yard=3, village=4, metro=5, warehouse=6)[name]); bj = f'{W}/{name}_box.json'; os.path.exists(bj) and m.cut(json.load(open(bj)).get('cut', []))
A = lambda *v: np.array(v, float); T = m.P[m.I]; nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nrm, axis=1) / 2; nrm = nrm / (2 * ar[:, None] + 1e-15); ce = T.mean(1); lo, hi = T.min(1), T.max(1); vn = m.N[m.I[:, 0]]; nrm = np.where(((nrm * vn).sum(1) < 0)[:, None], -nrm, nrm); V2 = m.U2[m.I]; SOFTM = np.isin(m.mat, SOFT + ('hid',))
# 종류: (폭, 높이, 붙는 높이[바닥에서], 알파, 돌려도 되나)
K = dict(crack=(1.1, 1.1, (.9, 2.2), .9, 0), web=(.7, .7, (.5, 2.0), .8, 1), drip=(.8, 1.45, None, .75, 0), rust=(.45, .95, None, .9, 0), peel=(.62, .62, (.25, 2.1), 1., 1), brick=(1.0, .8, (.3, 1.6), 1., 0), ring=(.9, .9, (.4, 2.2), .8, 1), mold=(1.1, .85, (.25, .55), .9, 0), scuff=(1.0, .5, (.35, .9), .7, 0), hand=(.45, .55, (1.05, 1.35), .8, 0), holes=(.7, .7, (1.2, 1.9), 1., 1), torn=(.34, .44, (1.3, 1.75), 1., 0), oil=(1.2, 1.2, None, .85, 1), skid=(1.5, 3.6, None, .8, 1), pool=(3.2, 3.2, None, .8, 1), moss=(1.6, 1.6, None, .9, 1), patch=(1.7, 1.2, None, .95, 1), seam=(6., .30, None, .8, 0))
VAR = dict(crack=['crack0', 'crack1', 'crack2', 'crack3'], web=['crack4'], drip=['drip0', 'drip1', 'drip2', 'drip3'], rust=['rust0', 'rust1'], peel=['peel0', 'peel1', 'peel2', 'peel3', 'peel4'], brick=['brick0', 'brick1'], ring=['ring0', 'ring1', 'ring2'], mold=['mold0', 'mold1'], oil=['oil0', 'oil1', 'oil2'], skid=['skid0', 'skid1'], torn=['torn0', 'torn1', 'torn2'])
IN = dict(crack=14, web=5, peel=22, drip=10, scuff=16, hand=10, holes=9, torn=9, ring=5); BL = dict(crack=16, web=6, drip=24, rust=14, mold=12, peel=12, holes=6, torn=5, brick=0); FLR = dict(oil=34, web=16, ring=18, skid=8); VI = dict(crack=44, web=12, drip=20, peel=16, holes=5, hand=4); RF = dict(pool=22, moss=26, patch=20, seam=14, ring=18)
# 재질: (면의 종류, 붙일 것, 넓이 1m² 에 몇 개, 빛깔)
SET = dict(plain=('w', IN, .17), paintw=('w', IN, .15), plaster=('w', IN, .12), trw=('w', dict(scuff=5, hand=3), .02), block=('w', BL, .10), brick=('w', dict(drip=5, mold=3, crack=2, rust=2), .07), fence=('w', dict(drip=6, mold=4, crack=3, torn=1, rust=1), .06), conc=('w', dict(crack=4, drip=6, rust=3, mold=3, ring=2, web=1), .10), wtile=('w', dict(drip=5, rust=3, torn=1), .05), tileb=('w', dict(drip=5, rust=3), .06), iron=('w', dict(rust=6, drip=3), .035), lino=('f', dict(ring=4, scuff=3, oil=1), .06), floor=('f', FLR, .05), yard=('f', dict(oil=4, web=3, ring=2, skid=3), .025), road=('f', dict(oil=3, skid=5), .02), terr=('f', dict(ring=3, scuff=2), .02), roof=('f', RF, .075), ceil=('c', dict(ring=1), .02), cpan=('c', dict(ring=1), .012), adobe=('w', VI, .055), stucco=('w', VI, .08), limew=('w', VI, .08), ochre=('w', VI, .08), clay=('w', VI, .12), mudroof=('f', dict(ring=5, web=6, patch=0), .03), panel=('w', dict(rust=1, scuff=2, hand=1), .02), contain=('w', dict(rust=3), .02), containr=('w', dict(rust=3), .02), containg=('w', dict(rust=3), .02), containw=('w', dict(rust=3), .03))
TINT = dict(adobe=(1.0, .80, .58), clay=(1.0, .82, .62), stucco=(1.0, .86, .68), limew=(1., .88, .72), ochre=(1.0, .78, .52)); P, N, U, V, C, I = [], [], [], [], [], []; meta = []; o = 0; cnt = {}; last = {}
def clip(poly, ax, s, lim):
    """다각형을 s*x[ax] <= lim 으로 자른다"""
    out = []; n = len(poly)
    for i in range(n):
        a, b = poly[i], poly[(i + 1) % n]; da, db = s * a[ax] - lim, s * b[ax] - lim
        if da <= 0: out.append(a)
        if da * db < 0: t = da / (da - db); out.append(a + (b - a) * t)
    return out
def stamp(c, n, up, w, h, cell, tint, al, flip, dep=.05):
    global o
    x = np.cross(up, n); x /= np.linalg.norm(x) + 1e-12; up = np.cross(n, x); r = hypot(w, h) / 2 + dep; q = np.where((~SOFTM) & (lo < c + r).all(1) & (hi > c - r).all(1) & (nrm @ n > .82))[0]; u0, v0, u1, v1 = CE[cell]; got = 0
    for t in q:
        d = T[t] - c; L = np.stack([d @ x, d @ up, d @ n], 1)
        if np.abs(L[:, 2]).min() > dep: continue
        poly = [np.concatenate([L[k], V2[t][k]]) for k in range(3)]
        for ax, s, lim in ((0, 1, w / 2), (0, -1, w / 2), (1, 1, h / 2), (1, -1, h / 2), (2, 1, dep), (2, -1, dep)):
            poly = clip(poly, ax, s, lim)
            if len(poly) < 3: break
        if len(poly) < 3: continue
        g = np.array(poly); a = 0
        for k in range(1, len(g) - 1): e1, e2 = g[k, :2] - g[0, :2], g[k + 1, :2] - g[0, :2]; a += abs(e1[0] * e2[1] - e1[1] * e2[0]) / 2
        if a < 2e-4: continue
        nn = nrm[t]; p = c + g[:, :1] * x + g[:, 1:2] * up + g[:, 2:3] * n + nn * .0016; s_ = g[:, 0] / w + .5; s_ = 1 - s_ if flip else s_; t_ = .5 - g[:, 1] / h; P.append(p); N.append(np.tile(nn, (len(p), 1))); U.append(np.stack([u0 + (u1 - u0) * s_, v0 + (v1 - v0) * t_], 1)); V.append(g[:, 3:5]); C.append(np.tile([*tint, al], (len(p), 1))); tr = [(o, o + k, o + k + 1) for k in range(1, len(g) - 1)]
        z = np.cross(p[1] - p[0], p[2] - p[0]) @ nn; I.extend(tr if z > 0 else [(a_, c_, b_) for a_, b_, c_ in tr]); o += len(p); got += a
    return got
KP = np.array(json.load(open(bj))['extra'].get('keep', []), float).reshape(-1, 6) if os.path.exists(bj) else np.zeros((0, 6)); VF, FF = m.solid(False); RY = Rays(VF, FF); X0, X1, Z0, Z1 = m.nav['x0'] - 3, m.nav['x0'] + m.nav['w'] * m.nav['st'] + 3, m.nav['z0'] - m.nav['h'] * m.nav['st'] - 3, m.nav['z0'] + 3
for mat, (kind, mix, den) in SET.items():
    s = m.mat == mat
    if not s.any(): continue
    s &= (np.abs(nrm[:, 1]) < .25) if kind == 'w' else (nrm[:, 1] > .9) if kind == 'f' else (nrm[:, 1] < -.9); s &= (ce[:, 0] > X0) & (ce[:, 0] < X1) & (ce[:, 2] > Z0) & (ce[:, 2] < Z1); k = np.where(s)[0]
    if not len(k): continue
    a = ar[k]; n = int(a.sum() * den); n = min(n, 420); names = [q for q in mix if mix[q] > 0]; pr = np.array([mix[q] for q in names], float); pr /= pr.sum(); made = 0
    for t in k[R.choice(len(k), n * 3, p=a / a.sum())]:
        if made >= n: break
        r1, r2 = R.rand(2); r1, r2 = (1 - r1, 1 - r2) if r1 + r2 > 1 else (r1, r2); p = T[t][0] + (T[t][1] - T[t][0]) * r1 + (T[t][2] - T[t][0]) * r2; nn = nrm[t]; ty = names[R.choice(len(names), p=pr)]; w, h, band, al, rt = K[ty]; sc = R.uniform(.65, 1.45); w, h = w * sc, h * sc
        if kind == 'w':
            f, _ = RY.cast([p + nn * .15], [0, -1, 0]); g = p[1] - float(f[0]) if np.isfinite(f[0]) else p[1]
            if band: p[1] = g + R.uniform(*band)
            elif ty in ('drip', 'rust'):
                u, _ = RY.cast([p + nn * .02], [0, 1, 0]); u = float(u[0]); p[1] = p[1] + min(u, 2.2) - h / 2 - (.0 if u < 2.2 else R.uniform(0, .5)) if ty == 'drip' else p[1]
            d, tt = RY.cast([p + nn * .2], -nn)                                                       # 옮긴 자리에도 벽이 있나
            if not (.12 < d[0] < .30): continue
            if ty in ('torn', 'hand') and len(KP) and ((p > KP[:, :3] - .28) & (p < KP[:, 3:] + .28)).all(1).any(): continue   # 걸어 둔 물건 뒤로 삐져나오지 않게
            up = A(0, 1, 0)
            if rt: q = R.uniform(-.6, .6); up = A(0, 1, 0) * cos(q) + np.cross(nn, A(0, 1, 0)) * sin(q)
        else:
            q = R.uniform(0, 6.28) if rt else (0 if R.rand() < .5 else pi / 2); 
            if ty == 'skid': q = R.normal(0, .12) + (0 if mat == 'road' and p[2] > -61.8 else pi / 2 * R.randint(2))
            up = A(sin(q), 0, cos(q))
        cell = VAR.get(ty, [ty]); q = last.get(ty, []); cell = [c for c in cell if not any(c == c2 and np.linalg.norm(p - p2) < 7 for c2, p2 in q)] or cell      # 같은 그림이 가까이 겹치지 않게
        if any(np.linalg.norm(p - p2) < .6 * max(w, h) + .25 for _, p2 in q): continue
        cell = cell[R.randint(len(cell))]; tn = TINT.get(mat, (1, 1, 1)) if ty in ('peel', 'crack', 'web', 'holes', 'drip') else (1, 1, 1); b = R.uniform(.60, .80) if ty != 'peel' or mat in ('block', 'conc') else R.uniform(.76, .98); got = stamp(p, nn, up, w, h, cell, np.array(tn) * b, al * R.uniform(.55, 1.), R.rand() < .5)
        if got > .12 * w * h: made += 1; last.setdefault(ty, []).append((cell, p)); cnt[mat] = cnt.get(mat, 0) + 1
P, N, U, V, C = map(np.concatenate, (P, N, U, V, C)); I = np.array(I)
# 24m 칸마다 한 덩어리
c = P[I].mean(1); key = np.floor(c[:, 0] / 24).astype(int) * 1000 + np.floor(c[:, 2] / 24).astype(int) + (c[:, 1] > 3.6) * 100000 * (name == 'metro'); od = np.argsort(key, kind='stable'); I = I[od]; key = key[od]; nP, nN, nU, nV, nC, nI, CH = [], [], [], [], [], [], []; v0 = i0 = 0
for q in np.unique(key): J = I[key == q]; u, inv = np.unique(J, return_inverse=True); nP.append(P[u]); nN.append(N[u]); nU.append(U[u]); nV.append(V[u]); nC.append(C[u]); nI.append(inv.reshape(-1, 3) + v0); CH.append([v0, len(u), i0, J.size]); v0 += len(u); i0 += J.size
np.savez(f'{W}/{name}_dec.npz', P=np.concatenate(nP), N=np.concatenate(nN), U=np.concatenate(nU), V=np.concatenate(nV), C=np.concatenate(nC), I=np.concatenate(nI).reshape(-1), chunk=json.dumps(CH)); print(name, '자국', sum(cnt.values()), cnt, '삼각형', len(I), '점', v0)
