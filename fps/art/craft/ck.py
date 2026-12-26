# 탈것과 장비 모형을 짓는 도구. 좌표는 게임과 같다: x 왼쪽, y 위, z 앞, 미터. (사람이 앞을 볼 때 왼쪽이 +x)
# 조각 하나 = dict(v 점, n 법선, t 삼각형, c 색, m (거칠기, 금속, 결 번호), uv). 덩어리(Mesh 이름)마다 조각을 모아 put() 으로 넣고 save() 로 내보낸다
import bpy, numpy as np, math, json, gzip, base64, sys, os
from mathutils import Vector, Matrix, geometry
from mathutils.bvhtree import BVHTree
TAU = math.pi * 2; TINY = [0] # 이보다 작은 상자는 모서리를 깎지 않는다
# 결 번호: 0 칠한 쇠, 1 맨 쇠, 2 고무·플라스틱, 3 천(나일론), 4 미끄럼 방지판, 5 누빈 방음천, 6 총의 검은 쇠, 7 스스로 빛남, 8 겉판(그림), 9 나무, 10 가죽
PAINT, METAL, RUB, CLOTH, GRIT, QUILT, GUN, GLOW, SKIN, WOOD, FOAM = range(11)
def hexc(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def mat(col, rough=.6, metal=0., kind=0): return (hexc(col) if isinstance(col, str) else tuple(col), rough, metal, kind)
def piece(v, t, m, deg=38, n=None, uv=None, col=None):
    v = np.asarray(v, float).reshape(-1, 3); t = np.asarray(t, int).reshape(-1, 3)
    a = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1); t = t[a > 1e-12]
    if n is None: v, n, t, src = smooth(v, t, deg); uv = None if uv is None else np.asarray(uv)[src]; col = None if col is None else np.asarray(col)[src]
    k = len(v); c, r, me, kd = m; return dict(v=v, n=np.asarray(n, float), t=t, c=np.tile(c, (k, 1)) if col is None else np.asarray(col, float), m=np.tile((r, me, kd), (k, 1)).astype(float), uv=np.zeros((k, 2)) if uv is None else np.asarray(uv, float))
def smooth(v, t, deg=38):
    # 같은 자리의 면끼리 꺾인 각이 작으면 법선을 잇는다. 넓은 면이 이긴다(면적으로 무게)
    key = np.round(v * 20000).astype(np.int64); _, id = np.unique(key, axis=0, return_inverse=True); id = id.ravel(); F = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); A = np.linalg.norm(F, axis=1, keepdims=True); U = F / np.maximum(A, 1e-20)
    G = {}
    for f, tri in enumerate(t):
        for i in tri: G.setdefault(id[i], []).append(f)
    k = math.cos(math.radians(deg)); V, N, T, S, M = [], [], [], [], {}
    for f, tri in enumerate(t):
        o = []
        for i in tri:
            L = G[id[i]]; w = [g for g in L if U[g] @ U[f] > k]; s = F[w].sum(0); s = s / max(np.linalg.norm(s), 1e-20); h = (id[i], i if 0 else 0, *np.round(s * 500).astype(int))
            j = M.get(h)
            if j is None: j = M[h] = len(V); V.append(v[i]); N.append(s); S.append(i)
            o.append(j)
        T.append(o)
    return np.array(V), np.array(N), np.array(T, int).reshape(-1, 3), np.array(S, int)
def xf(p, M):
    L = p if isinstance(p, list) else [p]; M = np.array(M, float); R = M[:3, :3]; I = np.linalg.inv(R).T; d = np.linalg.det(R); out = []
    for q in L:
        n = q['n'] @ I.T; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-20); out.append({**q, 'v': q['v'] @ R.T + M[:3, 3], 'n': n, 't': q['t'][:, ::-1] if d < 0 else q['t']})
    return out if isinstance(p, list) else out[0]
def mv(p, x=0, y=0, z=0): return xf(p, np.array(Matrix.Translation((x, y, z))))
def rot(p, ax, deg, at=(0, 0, 0)): a = Vector(at); return xf(p, np.array(Matrix.Translation(a) @ Matrix.Rotation(math.radians(deg), 4, ax.upper()) @ Matrix.Translation(-a)))
def mir(p): return xf(p, np.diag((-1, 1, 1, 1)))
def both(p): L = p if isinstance(p, list) else [p]; return L + mir(L)
def seg(a, b): # z 축을 a→b 로 옮기는 행렬(가운데가 원점)
    a, b = Vector(a), Vector(b); d = b - a; q = Vector((0, 0, 1)).rotation_difference(d.normalized()) if d.length else None; return np.array(Matrix.Translation((a + b) / 2) @ q.to_matrix().to_4x4()), d.length
# 모서리를 깎고 법선은 넓은 면을 따르는 상자: 44면으로 둥근 모서리처럼 보인다
def box(w, h, d, at=(0, 0, 0), m=None, r=.008):
    s = np.array((w, h, d)) / 2; r = min(r, *(s * .8)); r = 0 if TINY[0] and r <= .004 and np.sort(s)[1] < TINY[0] else r; V, N, I = [], [], {}
    for a in range(3):
        for sg in (-1, 1):
            b, c = (a + 1) % 3, (a + 2) % 3
            for u in (-1, 1):
                for v in (-1, 1): p = np.zeros(3); p[a] = sg * s[a]; p[b] = u * (s[b] - r); p[c] = v * (s[c] - r); n = np.zeros(3); n[a] = sg; I[(a, sg, u, v)] = len(V); V.append(p); N.append(n)
    T = []; V = np.array(V); N = np.array(N)
    def tri(i, j, k):
        f = np.cross(V[j] - V[i], V[k] - V[i]); T.append((i, j, k) if f @ (N[i] + N[j] + N[k]) > 0 else (i, k, j))
    def g(a, sg, q): b, c = (a + 1) % 3, (a + 2) % 3; return I[(a, sg, q[b], q[c])]
    for a in range(3):
        for sg in (-1, 1): q = [I[(a, sg, u, v)] for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; tri(q[0], q[1], q[2]); tri(q[0], q[2], q[3])
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for u in (-1, 1):
            for v in (-1, 1): e = [{b: u, c: v, a: w_} for w_ in (-1, 1)]; p1, p2, p3, p4 = g(b, u, e[0]), g(b, u, e[1]), g(c, v, e[1]), g(c, v, e[0]); tri(p1, p2, p3); tri(p1, p3, p4)
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): q = {0: x, 1: y, 2: z}; tri(g(0, x, q), g(1, y, q), g(2, z, q))
    return piece(V + np.array(at), T, m, n=N)
def bar(a, b, w, h, m, r=.004): M, l = seg(a, b); return xf(box(w, h, l, m=m, r=r), M)
def lathe(P, m, sg=24, ax='z', at=(0, 0, 0), deg=38, arc=TAU, a0=0, keep=0): # P: (반지름, 축 자리) 줄. keep 이면 적은 차례 그대로(바깥→안 이면 축 쪽을 본다)
    P = np.array(P, float); n = len(P); full = abs(arc - TAU) < 1e-6; k = sg if full else sg + 1; V = []
    if not keep and (np.diff(P[:, 1]) * (P[1:, 0] + P[:-1, 0])).sum() < 0: P = P[::-1]
    for i in range(k): a = a0 + arc * i / sg; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in P]
    T = []
    for i in range(sg):
        i2 = (i + 1) % k
        for j in range(n - 1): a, b, c, d = i * n + j, i2 * n + j, i2 * n + j + 1, i * n + j + 1; T += [(a, b, c), (a, c, d)]
    V = np.array(V); V = V[:, [2, 0, 1]] if ax == 'x' else V[:, [1, 2, 0]] if ax == 'y' else V
    return piece(V + np.array(at), T, m, deg)
def cyl(r, l, at, m, ax='z', sg=20, r2=None, b=None): # 양 끝을 살짝 깎은 원통
    r2 = r if r2 is None else r2; b = (0 if r < .011 and sg <= 12 else min(.004, r * .25, l * .3)) if b is None else b; h = l / 2; return lathe([(0, -h), (r - b, -h), (r, -h + b), (r2, h - b), (r2 - b, h), (0, h)], m, sg, ax, at, 50 if b else 38)
def rod(a, b, r, m, sg=10, r2=None): M, l = seg(a, b); return xf(cyl(r, l, (0, 0, 0), m, 'z', sg, r2), M)
def ball(r, at, m, sg=20, sc=(1, 1, 1), a0=0, a1=math.pi, n=None): n = n or max(4, sg // 2); return mv(xf(lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(a0, a1, n + 1)], m, sg, 'y', deg=80), np.diag((*sc, 1))), *at)
def torus(R, r, at, m, ax='y', sg=28, s2=10, arc=TAU, a0=0):
    full = abs(arc - TAU) < 1e-6; P = []
    for i in range(sg + (0 if full else 1)): a = a0 + arc * i / sg; P.append((R * math.cos(a), R * math.sin(a), 0))
    p = tube(P, r, m, s2, closed=full, spline=0); M = {'z': np.eye(4), 'x': np.array(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1.))), 'y': np.array(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1.)))}[ax]; return mv(xf(p, M), *at)
def crv(P, n): # 캣멀롬으로 부드럽게
    P = np.array(P, float); Q = np.vstack((2 * P[0] - P[1], P, 2 * P[-1] - P[-2])); out = []; L = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate(((0,), np.cumsum(L))); s /= s[-1]
    for u in np.linspace(0, 1, n):
        i = min(len(P) - 2, max(0, np.searchsorted(s, u, 'right') - 1)); t = (u - s[i]) / max(s[i + 1] - s[i], 1e-9); a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
def frames(P, closed=False, up=None):
    n = len(P); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12); u = np.array(up if up is not None else ((0, 1, 0) if abs(T[0][1]) < .8 else (1, 0, 0)), float); U = []
    for i in range(n): u = (np.array(up, float) if up is not None else u); u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); U.append(u)
    U = np.array(U); return T, U, np.cross(T, U)
def sweep(sec, P, m, closed=False, up=None, cap=True, deg=38, sc=None): # 단면 (옆, 위) 을 길을 따라 민다
    P = np.array(P, float); T, U, W = frames(P, closed, up); sec = np.array(sec, float); k, n = len(sec), len(P); sc = np.ones(n) if sc is None else sc; V = np.concatenate([P[i] + sc[i] * (sec[:, :1] * W[i] + sec[:, 1:] * U[i]) for i in range(n)]); F = []
    for i in range(n if closed else n - 1):
        i2 = (i + 1) % n
        for j in range(k): j2 = (j + 1) % k; a, b, c, d = i * k + j, i * k + j2, i2 * k + j2, i2 * k + j; F += [(a, b, c), (a, c, d)]
    ar = .5 * np.sum(sec[:, 0] * np.roll(sec[:, 1], -1) - np.roll(sec[:, 0], -1) * sec[:, 1])
    if cap and not closed:
        tr = tess([sec]); F += [(b, a, c) if ar > 0 else (a, b, c) for a, b, c in tr]; e = (n - 1) * k; F += [(a + e, b + e, c + e) if ar > 0 else (b + e, a + e, c + e) for a, b, c in tr]
    if ar < 0: F = [(b, a, c) for a, b, c in F[:2 * k * (n if closed else n - 1)]] + F[2 * k * (n if closed else n - 1):]
    F = [(a, c, b) for a, b, c in F] ; return piece(V, F, m, deg)
def tess(L): # 구멍 있는 다각형 나누기. 앞면이 +z(반시계)
    pts = [Vector((p[0], p[1], 0)) for q in L for p in q]; o = 0; R = []; tr = geometry.tessellate_polygon([[Vector((p[0], p[1], 0)) for p in q] for q in L]); out = []
    for a, b, c in tr:
        s = (pts[b] - pts[a]).cross(pts[c] - pts[a]).z
        if abs(s) > 1e-14: out.append((a, b, c) if s > 0 else (a, c, b))
    return out
def circ(r, sg=10, x=0, y=0, a0=0): return [(x + r * math.cos(a0 + TAU * i / sg), y + r * math.sin(a0 + TAU * i / sg)) for i in range(sg)]
def tube(P, r, m, sg=10, closed=False, spline=0, up=None, cap=True): P = crv(P, spline) if spline else np.array(P, float); return sweep(circ(r, sg), P, m, closed, up, cap, 60)
def rnd(P, r, k=4): # 다각형 모서리를 둥글게. r 은 하나 또는 점마다
    P = [np.array(p[:2], float) for p in P]; n = len(P); R = r if hasattr(r, '__len__') else [r] * n; out = []
    for i in range(n):
        a, p, b = P[i - 1], P[i], P[(i + 1) % n]; la, lb = np.linalg.norm(a - p), np.linalg.norm(b - p); q = min(R[i], la * .49, lb * .49)
        if q < 1e-5: out.append(tuple(p)); continue
        s, e = p + (a - p) / la * q, p + (b - p) / lb * q
        for j in range(k + 1): t = j / k; out.append(tuple((1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e))
    return out
def inset(P, d): # 볼록에 가까운 다각형을 안으로 d 만큼
    P = np.array(P, float); ar = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); s = 1 if ar > 0 else -1; e = np.roll(P, -1, 0) - P; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); nn = np.stack((-e[:, 1], e[:, 0]), 1) * s; a = np.roll(nn, 1, 0); q = a + nn; q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); c = np.maximum((q * nn).sum(1, keepdims=True), .35); return P + q / c * d
def prism(P, d, m, bev=.004, holes=(), ax='z', at=(0, 0, 0), deg=30): # 옆모습을 두께 d 로. 앞뒤 모서리를 깎는다. ax: 두께 방향. 'x' 면 점은 (z, y), 'y' 면 (x, z), 'z' 면 (x, y)
    P = np.array(P, float)
    if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0: P = P[::-1]
    H = []
    for h in holes:
        h = np.array(h, float); H.append(h[::-1] if np.sum(h[:, 0] * np.roll(h[:, 1], -1) - np.roll(h[:, 0], -1) * h[:, 1]) > 0 else h)
    bev = min(bev, d * .45); L = [P] + H; Li = [inset(P, bev)] + [inset(h, -bev) for h in H]; V, F, h = [], [], d / 2; o = 0
    allp = np.vstack(Li); n = len(allp); tr = tess(Li); V += [(x, y, h) for x, y in allp]; F += tr; V += [(x, y, -h) for x, y in allp]; F += [(a + n, c + n, b + n) for a, b, c in tr]
    o = 2 * n; st = 0
    for q, qi in zip(L, Li):
        k = len(q); V += [(x, y, h - bev) for x, y in q] + [(x, y, -h + bev) for x, y in q]
        for i in range(k):
            j = (i + 1) % k; a, b, c, e = o + i, o + j, o + k + i, o + k + j; F += [(a, c, e), (a, e, b), (st + i, a, b), (st + i, b, st + j), (n + st + i, n + st + j, e), (n + st + i, e, c)]
        o += 2 * k; st += k
    V = np.array(V); M = {'z': [0, 1, 2], 'x': [2, 1, 0], 'y': [0, 2, 1]}[ax]; V = V[:, M]
    if ax != 'z': F = [(a, c, b) for a, b, c in F]
    return piece(V + np.array(at), F, m, deg)
def grid(f, nu, nv, m, two=0, deg=60, cu=False): # f(u,v)→점. two: 뒷면 두께
    V = np.array([f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]); T = []
    for i in range(nu):
        for j in range(nv): a, b, c, d = i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1; T += [(a, b, c), (a, c, d)]
    p = piece(V, T, m, deg)
    if two:
        q = {**p, 'v': p['v'] - p['n'] * two, 'n': -p['n'], 't': p['t'][:, ::-1]}; return [p, q]
    return p
def rivet(at, n, m, r=.005, h=.45, sg=6): # 여섯 면짜리 낮은 못대가리. 법선을 벌려 둥글게 보인다
    n = np.array(n, float); n /= np.linalg.norm(n); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); V, N, T = [np.array(at) + n * r * h], [n], []
    for i in range(sg): a = TAU * i / sg; d = u * math.cos(a) + w * math.sin(a); V.append(np.array(at) + d * r); q = d * .9 + n * .45; N.append(q / np.linalg.norm(q)); T.append((0, 1 + i, 1 + (i + 1) % sg))
    return piece(V, T, m, n=N)
def rivets(a, b, n, step, m, r=.005): a, b = np.array(a, float), np.array(b, float); k = max(1, int(round(np.linalg.norm(b - a) / step))); return [rivet(a + (b - a) * i / k, n, m, r) for i in range(k + 1)]
def bolt(at, n, m, r=.007, h=.005): # 육각 볼트 머리
    n = np.array(n, float); n /= np.linalg.norm(n); a = np.array(at, float); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(n, u); V, N, T = [], [], []
    for i in range(6): t = TAU * i / 6; V.append(a + n * h + (u * math.cos(t) + w * math.sin(t)) * r); N.append(n)
    T += [(0, i, i + 1) for i in range(1, 5)]
    for i in range(6): t = TAU * (i + .5) / 6; d = u * math.cos(t) + w * math.sin(t); p, q = V[i], V[(i + 1) % 6]; o = len(V); V += [p, q, q - n * h, p - n * h]; N += [d] * 4; T += [(o, o + 2, o + 1), (o, o + 3, o + 2)]
    return piece(V, T, m, n=N)
def join(L):
    L = [q for p in L for q in (p if isinstance(p, list) else [p])]; o, T = 0, []
    for q in L: T.append(q['t'] + o); o += len(q['v'])
    return {**{k: np.concatenate([q[k] for q in L]) for k in ('v', 'n', 'c', 'm', 'uv')}, 't': np.concatenate(T)}
def dice(p, L): # 긴 모서리를 반씩 잘라, 넓은 면 가운데에도 빛을 담을 점을 만든다. 모서리마다 따로 정하므로 이웃과 어긋나지 않는다
    v, n, c, m, uv, t = (p[k] for k in ('v', 'n', 'c', 'm', 'uv', 't'))
    for _ in range(12):
        E = np.stack((t, np.roll(t, -1, 1)), 2).reshape(-1, 2); long = (np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1) > L).reshape(-1, 3)
        if not long.any(): break
        S = np.sort(E, 1); u, inv = np.unique(S[long.ravel()], axis=0, return_inverse=True); id = np.full(len(E), -1); id[long.ravel()] = inv.ravel() + len(v); id = id.reshape(-1, 3); f = lambda a: np.concatenate((a, (a[u[:, 0]] + a[u[:, 1]]) / 2)); v, n, c, m, uv = map(f, (v, n, c, m, uv)); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); o = [t[~long.any(1)]]
        for q, i in zip(t[long.any(1)], id[long.any(1)]):
            k = (i >= 0).sum()
            while k == 1 and i[0] < 0 or k == 2 and i[2] >= 0: q, i = np.roll(q, -1), np.roll(i, -1)
            a, b, d = q; x, y, z = i
            if k == 1: o.append([(a, x, d), (x, b, d)])
            elif k == 2: o.append([(x, b, y), (a, x, y), (a, y, d)] if np.linalg.norm(v[a] - v[y]) < np.linalg.norm(v[x] - v[d]) else [(x, b, y), (a, x, d), (x, y, d)])
            else: o.append([(a, x, z), (x, b, y), (z, y, d), (x, y, z)])
        t = np.concatenate([np.asarray(e, int).reshape(-1, 3) for e in o])
    return dict(v=v, n=n, c=c, m=m, uv=uv, t=t)
def fine(p, L): # 이 조각만 더 잘게
    return [{**q, 'L': L} for q in flat(p if isinstance(p, list) else [p])]
def quad(w, h, at, m, d=-1): # 앞뒤 어느 쪽을 보는 얇은 판 하나
    x, y, z = at; a, b = w / 2, h / 2; return piece([(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z)], [(0, 2, 1), (0, 3, 2)] if d < 0 else [(0, 1, 2), (0, 2, 3)], m)
def flat(L):
    o = []
    for p in L: o += flat(p) if isinstance(p, list) else [p]
    return o
class Craft:
    def __init__(s): s.P = {}; s.node = {}; s.par = {}; s.noocc = set()
    def put(s, name, *L): s.P.setdefault(name, []).extend(flat(L))
    def at(s, name, x, y, z, parent=''): s.node[name] = (x, y, z); s.par[name] = parent
    def world(s, name):
        p = np.zeros(3)
        while name: p += np.array(s.node.get(name, (0, 0, 0))); name = s.par.get(name, '')
        return p
    def tris(s): return {k: sum(len(q['t']) for q in v) for k, v in s.P.items()}
    # 꼭짓점마다 여섯 방향의 빛이 얼마나 들어오는지. 가려진 광선은 맞은 자리의 값 × 색을 되튐으로 받는다
    # group: {덩어리: 함께 가리는 덩어리들}. where: {덩어리: 놓인 자리 마디}
    def light(s, group=None, where=None, rays=72, bounce=3, eps=.004, L=.14, emit=None): # emit: 빛나는 것마다 (점 n×3, 점 하나의 무게). 거기서 오는 빛의 양을 G 에 따로 담는다
        where = where or {}; J = {k: join([dice(p, p.get('L') or (L if not isinstance(L, dict) else L.get(k, .14))) for p in v]) for k, v in s.P.items()}; rng = np.random.default_rng(5); i = np.arange(rays) + .5; z = np.sqrt(1 - i / rays); ph = i * 2.399963; R = np.stack((np.sqrt(i / rays) * np.cos(ph), np.sqrt(i / rays) * np.sin(ph), z), 1); s.J = J; sets = {}
        for k in J: sets.setdefault(tuple(sorted((group or {}).get(k, [k]))), []).append(k)
        for g, ks in sets.items():
            names = list(dict.fromkeys([*ks, *g])); off = {k: s.world(where.get(k, '')) for k in names}; Vb, Tb, o, base = [], [], 0, {}
            for k in names: q = J[k]; Vb.append(q['v'] + off[k]); Tb.append(q['t'] + o); base[k] = o; o += len(q['v'])
            V, T = np.concatenate(Vb), np.concatenate(Tb); N = np.concatenate([J[k]['n'] for k in names]); C = np.concatenate([J[k]['c'] for k in names]) ** 2.2; alb = np.clip(C @ (.3, .6, .1), .02, .7); bvh = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(map(int, t)) for t in T], all_triangles=True)
            key = np.unique(np.round(np.hstack((V * 2000, N * 20))).astype(np.int64), axis=0, return_index=True, return_inverse=True); ui, inv = key[1], key[2].ravel(); K = len(ui); H = np.full((K, rays), -1, np.int32); bad = np.zeros(K, bool); G0 = np.zeros((K, len(emit or ()))); T0 = np.zeros((K, 6)); rc = bvh.ray_cast
            for a, vi in enumerate(ui):
                n = N[vi]; ax = np.array((0, 1., 0) if abs(n[1]) < .9 else (1., 0, 0)); u = np.cross(ax, n); u /= np.linalg.norm(u); w = np.cross(n, u); t = (vi * 7.13) % TAU; ct, st = math.cos(t), math.sin(t); D = (R[:, :1] * ct - R[:, 1:2] * st) * u + (R[:, :1] * st + R[:, 1:2] * ct) * w + R[:, 2:] * n; p = V[vi] + n * eps; pv = Vector(p); bk = 0; W = np.abs(D) ** 3; W /= W.sum(1, keepdims=True)
                for r in range(rays):
                    h = rc(pv, Vector(D[r]))
                    if h[0] is not None:
                        H[a, r] = h[2]
                        if h[1].dot(Vector(D[r])) > 0: bk += 1
                bad[a] = bk > rays * .30; f = H[a] == -1; q = W[f]; d = D[f]; T0[a] = np.stack([(q[:, i // 2] * ((d[:, i // 2] > 0) == (i % 2 == 0))).sum() for i in range(6)]) / rays
                for e_, (pts, wt) in enumerate(emit or ()):
                    dv = pts - p; dl = np.linalg.norm(dv, axis=1); co = (dv @ n) / dl; q_ = 0.
                    for j in np.nonzero(co > 0)[0]:
                        if rc(pv, Vector(dv[j] / dl[j]), dl[j] - .004)[0] is None: q_ += co[j] / max(dl[j], .03) ** 2
                    G0[a, e_] = q_ * wt
            Tc = T0.copy(); hit = H >= 0; Gc = G0.copy()
            if emit:
                for b in range(bounce): Fv = Gc[inv][T].mean(1) * alb[T].mean(1)[:, None]; Gc = G0 + (Fv[np.where(hit, H, 0)] * hit[..., None]).sum(1) / rays
                Gc = Gc[inv]
            for b in range(bounce): Fv = Tc[inv][T].mean(1) * alb[T].mean(1)[:, None]; Tc = T0 + (Fv[np.where(hit, H, 0)] * hit[..., None]).sum(1) / rays
            # 다른 덩어리 속에 묻힌 점은 재지 못한다. 이어진 이웃 가운데 드러난 점의 값을 물려받는다
            Tc = Tc[inv]; ok = ~bad[inv]; E = np.concatenate((T, np.roll(T, -1, 1)), 1).reshape(-1, 2) if 0 else np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate((E, E[:, ::-1])); E = E[(N[E[:, 0]] * N[E[:, 1]]).sum(1) > .3]
            for _ in range(8):
                if ok.all(): break
                e = E[ok[E[:, 1]] & ~ok[E[:, 0]]]
                if not len(e): break
                A = np.zeros_like(Tc); w_ = np.zeros(len(Tc)); np.add.at(A, e[:, 0], Tc[e[:, 1]]); np.add.at(w_, e[:, 0], 1); g_ = w_ > 0; Tc[g_] = A[g_] / w_[g_, None]; ok |= g_
            for k in ks:
                J[k]['T'] = Tc[base[k]:base[k] + len(J[k]['v'])]
                if emit: J[k]['G'] = Gc[base[k]:base[k] + len(J[k]['v'])]
            print('빛', ks, K, '점', flush=True)
    # 멀리서 쓸 성긴 모양(<이름>_lo). 점마다의 색과 빛은 가장 가까운 원래 점에서 옮긴다
    def lod(s, R):
        from mathutils.kdtree import KDTree
        for k, ratio in R.items():
            q = s.J[k]; v, t = weld(q); me = bpy.data.meshes.new('lo'); me.from_pydata([tuple(p) for p in v], [], [tuple(map(int, f)) for f in t]); me.update(); o = bpy.data.objects.new('lo', me); bpy.context.collection.objects.link(o); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio; m.use_collapse_triangulate = True; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); V = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', V); V = V.reshape(-1, 3); T = np.empty(len(e.loop_triangles) * 3, int); e.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); bpy.data.objects.remove(o)
            F = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); A = np.linalg.norm(F, axis=1); T, F = T[A > 1e-10], F[A > 1e-10]; F /= np.linalg.norm(F, axis=1, keepdims=True); kd = KDTree(len(q['v'])); [kd.insert(p, i) for i, p in enumerate(q['v'])]; kd.balance(); near = [np.array([n[1] for n in kd.find_n(p, 14)]) for p in V]; idx = np.empty((len(T), 3), int)
            for f, tri in enumerate(T):
                for j, i in enumerate(tri): c = near[i]; d = np.linalg.norm(q['v'][c] - V[i], axis=1); idx[f, j] = c[np.argmin(d * 3 - (q['n'][c] @ F[f]) * max(.02, d.min() * 2 + .01))]
            ii = idx.ravel(); n = q['n'][ii].copy(); fn = np.repeat(F, 3, 0); bad = (n * fn).sum(1) < .25; n[bad] = fn[bad]; s.J[k + '_lo'] = dict(v=V[T.ravel()], n=n, t=np.arange(len(ii)).reshape(-1, 3), **{a: q[a][ii] for a in ('c', 'm', 'uv', 'T', 'G') if a in q}); print('성긴', k, len(q['t']), '→', len(T), flush=True)
    def save(s, path, uvs=1.0, extra=None):
        B, mesh = bytearray(), {}
        def add(a):
            while len(B) % 4: B.append(0)
            o = len(B); B.extend(a.tobytes()); return [o, a.size]
        tot = 0
        for k, q in s.J.items():
            v = q['v']; lo, hi = v.min(0), v.max(0); kk = float(max((hi - lo).max(), 1e-4)); A = np.hstack((np.round((v - lo) / kk * 65535), np.round(q['n'] * 127) + 200, np.round(q['c'] * 255), np.round(np.clip(q['m'], 0, None) * (255, 255, 1)), np.round(np.sqrt(np.clip(q['T'], 0, 1)) * 255), np.round(np.clip(q['uv'], 0, 1) * 65535), *((np.round(np.sqrt(np.clip(q['G'] / 2, 0, 1)) * 255),) if 'G' in q else ()))).astype(np.int64); U, ix, inv = np.unique(A, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
            T = inv[q['t']]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; o = np.full(len(U), -1); seen = np.unique(T.ravel(), return_index=True); order = seen[0][np.argsort(seen[1])]; o[order] = np.arange(len(order)); T = o[T]; U = U[order]; n = len(U); tot += len(T); w = 2 if n < 65536 else 4
            n4 = np.zeros((n, 4), np.int8); n4[:, :3] = U[:, 3:6] - 200; col = np.zeros((n, 4), np.uint8); col[:, :3] = U[:, 6:9]; col[:, 3] = U[:, 11]; tt = np.zeros((n, 4), np.uint8), np.zeros((n, 4), np.uint8); tt[0][:, :3] = U[:, 12:15]; tt[1][:, :3] = U[:, 15:18]; tt[0][:, 3] = U[:, 9]; tt[1][:, 3] = U[:, 10]
            mesh[k] = dict(n=n, k=kk, lo=[round(float(x), 5) for x in lo], p=add(U[:, :3].astype(np.uint16)), nn=add(n4), c=add(col), a=add(tt[0]), b=add(tt[1]), ix=add(T.ravel().astype(np.uint16 if w == 2 else np.uint32)), w=w)
            if 'G' in q: gg = np.zeros((n, 4), np.uint8); gg[:, :U.shape[1] - 20] = U[:, 20:]; mesh[k]['g'] = add(gg)
            if q['uv'].any(): mesh[k]['uv'] = add(U[:, 18:20].astype(np.uint16))
        j = dict(mesh=mesh, node={k: [*[round(x, 4) for x in v], s.par.get(k, '')] for k, v in s.node.items()}, **(extra or {}), gz=base64.b64encode(gzip.compress(bytes(B), 9, mtime=0)).decode()); json.dump(j, open(path, 'w'), separators=(',', ':')); print(path, os.path.getsize(path) // 1024, 'KB', '삼각형', tot, {k: len(q['t']) for k, q in s.J.items()}, flush=True)

FONTS = {}
def text(t, h, m, at=(0, 0, 0), font=None, lift=.0006, res=2, bold=0, align='CENTER', wide=1): # 글자. xy 평면에 서고 +z 를 본다. h 는 글자 높이(대략)
    f = font or os.environ.get('KFONT'); ft = FONTS.get(f) or FONTS.setdefault(f, bpy.data.fonts.load(f)); cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.font = ft; cu.size = h * 1.35; cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = res; cu.offset = bold; o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); i = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', i); i = i.reshape(-1, 3); bpy.data.objects.remove(o); v *= h / np.ptp(v[:, 1]); v[:, 0] *= wide; v[:, 1] -= (v[:, 1].max() + v[:, 1].min()) / 2; v[:, 2] = lift; c = np.cross(v[i[:, 1]] - v[i[:, 0]], v[i[:, 2]] - v[i[:, 0]])[:, 2]; i = np.where((c < 0)[:, None], i[:, ::-1], i); return mv(piece(v, i, m, n=np.tile((0, 0, 1.), (len(v), 1))), *at)
def wrap(p, R, y=0, a=0): # xy 평면의 조각을 반지름 R 의 원통에 감는다. a: 가운데의 방위(도, 0 이 +z, + 는 +x 쪽)
    o = []
    for q in flat([p]): q = dice(q, max(.012, R * .13)) if np.ptp(q['v'][:, 0]) > R * .13 else q; v = q['v']; t = v[:, 0] / R + math.radians(a); r = R + v[:, 2]; n = q['n']; s, c = np.sin(t), np.cos(t); o.append({**q, 'v': np.stack((r * s, v[:, 1] + y, r * c), 1), 'n': np.stack((n[:, 0] * c + n[:, 2] * s, n[:, 1], -n[:, 0] * s + n[:, 2] * c), 1)})
    return o
def around(p, a): return rot(flat(p) if isinstance(p, list) else [p], 'y', a) # 도. +z 에서 +x 쪽으로 돈다

# 블렌더로 파내기: 조각들을 합친 덩어리에서 칼 모양들을 차례로 뺀다. 면마다 어디서 온 면인지(재질 번호) 남는다
def cut(base, cutters, solver='EXACT'):
    def obj(p, i, name):
        v, t = p; me = bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], [tuple(map(int, f)) for f in t]); [me.materials.append(M[j]) for j in range(len(M))]; me.polygons.foreach_set('material_index', [i] * len(me.polygons)); me.update(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
    M = [bpy.data.materials.get(f'm{i}') or bpy.data.materials.new(f'm{i}') for i in range(6)]; o = obj(base, 0, 'base')
    for i, (p, mi) in enumerate(cutters):
        q = obj(p, mi, f'cut{i}'); m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = q; m.solver = solver; m.material_mode = 'INDEX'; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me; bpy.data.meshes.remove(old); bpy.data.objects.remove(q)
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); T = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get('vertices', T); I = np.empty(len(me.loop_triangles), int); me.loop_triangles.foreach_get('material_index', I); bpy.data.objects.remove(o); return V.reshape(-1, 3), T.reshape(-1, 3), I
def weld(p, d=1e-5): # 칼과 몸통은 물이 새지 않아야 한다
    v = p['v']; _, ix, inv = np.unique(np.round(v / d).astype(np.int64), axis=0, return_index=True, return_inverse=True); t = inv.ravel()[p['t']]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return v[ix], t
