"""세간을 짓는 도구. 좌표는 게임 축(y 가 위). 물건은 바닥 가운데가 0, 앞이 +z 다.
모서리는 모두 깎고, 넓은 면의 법선을 깎인 면과 함께 써서 둥글게 보이게 한다(점 24개로 끝난다)."""
import numpy as np
from math import sin, cos, pi, radians, hypot, ceil
TAU = 2 * pi; A = lambda *v: np.array(v, float)
def lin(c):
    """'#rrggbb' 를 선형 빛깔로"""
    if not isinstance(c, str): return np.array(c, float)
    v = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
def rot(y=0, x=0, z=0):
    a, b, c = map(radians, (y, x, z)); Y = np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]]); X = np.array([[1, 0, 0], [0, cos(b), -sin(b)], [0, sin(b), cos(b)]]); Z = np.array([[cos(c), -sin(c), 0], [sin(c), cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
class Mesh:
    """점, 법선, 무늬 자리(미터 또는 0~1), 삼각형"""
    def __init__(s, P, N, T, I): s.P, s.N, s.T, s.I = np.asarray(P, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), np.asarray(T, float).reshape(-1, 2), np.asarray(I, int).reshape(-1, 3)
    def mv(s, x=0, y=0, z=0, r=None, k=None):
        P, N = s.P, s.N
        if k is not None: k = np.broadcast_to(np.asarray(k, float), 3); P = P * k; N = N / k; N = N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
        if r is not None: P, N = P @ r.T, N @ r.T
        return Mesh(P + A(x, y, z), N, s.T, s.I)
    def bend(s, f):
        """점을 옮긴 다음 법선을 다시 잰다"""
        s.P = np.array([f(*p) for p in s.P]); return s.renorm()
    def renorm(s, deg=40):
        return smooth(s.P, s.I, s.T, deg)
def cat(L): o = 0; I = []; [I.append(m.I + (o := o)) or (o := o + len(m.P)) for m in L]; return Mesh(np.concatenate([m.P for m in L]), np.concatenate([m.N for m in L]), np.concatenate([m.T for m in L]), np.concatenate(I))
def smooth(P, I, T=None, deg=40):
    """같은 자리의 면끼리 꺾인 각이 작으면 법선을 잇는다"""
    P = np.asarray(P, float); I = np.asarray(I, int); T = np.zeros((len(P), 2)) if T is None else np.asarray(T, float); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); u = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-15); key = np.unique(np.round(P * 5000).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); c = I.reshape(-1); kc = key[c]; fc = np.repeat(np.arange(len(I)), 3); od = np.argsort(kc, kind='stable'); st = np.searchsorted(kc[od], np.arange(key.max() + 2)); N = np.zeros((len(c), 3)); cs = cos(radians(deg))
    for k in range(key.max() + 1):
        q = od[st[k]:st[k + 1]]; f = fc[q]; G = (u[f] @ u[f].T) > cs; N[q] = G @ n[f]
    N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15; V = np.concatenate([P[c], N, T[c]], 1); _, ix, inv = np.unique(np.round(V, 4), axis=0, return_index=True, return_inverse=True); return Mesh(V[ix, :3], V[ix, 3:6], V[ix, 6:], inv.reshape(-1, 3))
def box(w, h, d, r=.004, x=0, y=0, z=0):
    """모서리를 깎은 상자. 가운데가 (x, y, z)"""
    H = A(w, h, d) / 2; r = 0 if max(w, h, d) < .07 or min(w, h, d) < .009 else min(r, *(H * .45)); P, N, T, I = [], [], [], []; ix = {}
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (1, -1):
            q = []
            for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3); p[a] = s * H[a]; p[b] = i * (H[b] - r); p[c] = j * (H[c] - r); n = np.zeros(3); n[a] = s; q.append(len(P)); ix[(a, s, i, j)] = len(P); P.append(p); N.append(n); T.append((p[2], p[1]) if a == 0 else (p[0], p[2]) if a == 1 else (p[0], p[1]))
            I += [(q[0], q[1], q[2]), (q[0], q[2], q[3])] if s > 0 else [(q[0], q[2], q[1]), (q[0], q[3], q[2])]
    if r > 1e-6:
        def at(sg, f): b, c = (f + 1) % 3, (f + 2) % 3; return ix[(f, sg[f], sg[b], sg[c])]
        def tri(a, b, c):
            n = np.cross(np.array(P[b]) - P[a], np.array(P[c]) - P[a]); I.append((a, b, c) if n @ (np.array(P[a]) + P[b] + P[c]) > 0 else (a, c, b))
        for e in range(3):                                                                           # 모서리 열둘
            b, c = (e + 1) % 3, (e + 2) % 3
            for i in (1, -1):
                for j in (1, -1): s0 = [0] * 3; s0[b], s0[c] = i, j; s1 = list(s0); s0[e], s1[e] = -1, 1; tri(at(s0, b), at(s1, b), at(s1, c)); tri(at(s0, b), at(s1, c), at(s0, c))
        for i in (1, -1):
            for j in (1, -1):
                for k in (1, -1): s0 = [i, j, k]; tri(at(s0, 0), at(s0, 1), at(s0, 2))
    return Mesh(P, N, T, I).mv(x, y, z)
SLIM = [1.]                                                                                        # 작은 둥근 물건(반지름 13cm 안)의 모 수에 곱한다
def lathe(L, seg=24, a0=0, a1=TAU, cap=False):
    """L: (반지름, 높이) 줄. 같은 점을 두 번 넣으면 모서리가 선다. 축은 y"""
    L = np.array(L, float); seg = max(8, round(seg * SLIM[0])) if SLIM[0] < 1 and L[:, 0].max() < .13 and seg > 8 else seg; full = abs(a1 - a0 - TAU) < 1e-6; n = seg + 1; d = np.diff(L, axis=0); ln = np.hypot(d[:, 0], d[:, 1]); nn = np.stack([d[:, 1], -d[:, 0]], 1) / (ln[:, None] + 1e-12); N2 = np.zeros_like(L)
    for i in range(len(L)):
        v = np.zeros(2)
        if i > 0 and ln[i - 1] > 1e-7: v = v + nn[i - 1]
        if i < len(L) - 1 and ln[i] > 1e-7: v = v + nn[i]
        N2[i] = v / (np.linalg.norm(v) + 1e-12)
    t = a0 + (a1 - a0) * np.arange(n) / seg; P = np.stack([np.outer(L[:, 0], np.cos(t)), np.repeat(L[:, 1:2], n, 1), np.outer(L[:, 0], np.sin(t))], -1); N = np.stack([np.outer(N2[:, 0], np.cos(t)), np.repeat(N2[:, 1:2], n, 1), np.outer(N2[:, 0], np.sin(t))], -1); s = np.concatenate([[0], np.cumsum(ln)]); rm = max(L[:, 0].max(), 1e-3); T = np.stack([np.repeat((t * rm)[None], len(L), 0), np.repeat(s[:, None], n, 1)], -1); I = []
    for i in range(len(L) - 1):
        if ln[i] < 1e-7: continue
        for j in range(seg):
            a, b, c, e = i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j
            if L[i, 0] > 1e-6: I.append((a, c, b))
            if L[i + 1, 0] > 1e-6: I.append((a, e, c))
    return Mesh(P, N, T, I)
def cyl(r, h, seg=20, r2=None, b=.0, x=0, y=0, z=0, ax='y'):
    """원기둥. 밑이 y=0 이고 b 만큼 모서리를 굴린다"""
    r2 = r if r2 is None else r2; b = min(b, r * .5, r2 * .5, h * .45); L = [(0, 0), (r, 0), (r, 0), (r2, h), (r2, h), (0, h)] if b < 1e-4 else [(0, 0), (r - b, 0), (r - b, 0), (r - b * .3, b * .3), (r, b), (r2, h - b), (r2 - b * .3, h - b * .3), (r2 - b, h), (r2 - b, h), (0, h)]; m = lathe(L, seg)
    if ax == 'x': m = m.mv(r=rot(0, 0, -90))
    if ax == 'z': m = m.mv(r=rot(0, 90, 0))
    return m.mv(x, y, z)
def tube(pts, r, seg=8, n=None, closed=False, cap=True):
    """점을 따라가는 관. n 이 있으면 부드러운 곡선으로 다시 나눈다"""
    Q = np.array(pts, float)
    if n: Q = spline(Q, n, closed)
    m = len(Q); d = np.gradient(Q, axis=0) if not closed else np.roll(Q, -1, 0) - np.roll(Q, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-12; up = A(0, 1, 0) if abs(d[0][1]) < .9 else A(1, 0, 0); u = np.cross(d[0], up); u /= np.linalg.norm(u); P, N, T, I = [], [], [], []; s = 0; rr = np.asarray(r, float); rr = np.full(m, rr) if rr.ndim == 0 else rr if len(rr) == m else np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(rr)), rr)
    for i in range(m):
        u = u - d[i] * (u @ d[i]); u /= np.linalg.norm(u) + 1e-12; v = np.cross(d[i], u); s += np.linalg.norm(Q[i] - Q[i - 1]) if i else 0
        for j in range(seg + 1): t = j / seg * TAU; k = u * cos(t) + v * sin(t); P.append(Q[i] + k * rr[i]); N.append(k); T.append((t * rr[i], s))
    w = seg + 1
    for i in range(m - 1 + closed):
        for j in range(seg): a, b = i * w + j, ((i + 1) % m) * w + j; I += [(a, a + 1, b), (a + 1, b + 1, b)]
    if cap and not closed:
        for i, sg in ((0, -1), (m - 1, 1)):
            o = len(P); P.append(Q[i]); N.append(d[i] * sg); T.append((0, 0))
            for j in range(seg + 1): P.append(P[i * w + j]); N.append(d[i] * sg); T.append((0, 0))
            for j in range(seg): I.append((o, o + 1 + j, o + 2 + j) if sg > 0 else (o, o + 2 + j, o + 1 + j))
    return Mesh(P, N, T, I)
def spline(Q, n, closed=False):
    Q = np.array(Q, float); m = len(Q); O = []; g = lambda i: Q[i % m] if closed else Q[min(max(i, 0), m - 1)]; k = m if closed else m - 1; c = n if closed else n - 1
    for q in range(n): t = q / c * k; i = min(int(t), k - 1); f = t - i; a, b, e, d = g(i - 1), g(i), g(i + 1), g(i + 2); O.append(.5 * ((2 * b) + (-a + e) * f + (2 * a - 5 * b + 4 * e - d) * f * f + (-a + 3 * b - 3 * e + d) * f ** 3))
    return np.array(O)
def sheet(f, nu, nv, two=False, tk=0., face=None):
    """f(u, v) → 점. 천과 종이처럼 얇은 것. two 면 뒷면도"""
    P = np.array([f(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)], float); T = np.array([(i / nu, j / nv) for j in range(nv + 1) for i in range(nu + 1)]); w = nu + 1; G = P.reshape(nv + 1, w, 3); du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-12; I = [q for j in range(nv) for i in range(nu) for a in [j * w + i] for q in ((a, a + 1, a + w + 1), (a, a + w + 1, a + w))]; m = Mesh(P, N.reshape(-1, 3), T, I)
    if not two:                                                                                       # 닫힌 통이면 법선이 바깥을 보게 한다. face 가 있으면 그쪽을 보게 한다
        c = P - P.mean(0); k = ((m.N * c).sum(1) / (np.linalg.norm(c, axis=1) + 1e-9)).mean() if face is None else (m.N @ np.array(face, float)).mean(); return Mesh(P, -m.N, T, np.array(I)[:, ::-1]) if k < (-.25 if face is None else 0) else m
    return cat([m, Mesh(P - m.N * tk, -m.N, T, np.array(I)[:, ::-1])])
def quad(w, h, x=0, y=0, z=0, r=None):
    """앞(+z)을 보는 네모. 무늬 자리는 0~1 (v 는 위가 1)"""
    return Mesh([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 0, 1)] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)]).mv(x, y, z, r)
def flat(w, d, x=0, y=0, z=0, a=0): return quad(w, d).mv(x, y, z, rot(a) @ rot(0, -90))
def extrude(poly, dp, b=.003, holes=(), smooth_deg=30):
    """(x, y) 다각형을 z 로 밀어 낸다. 앞뒤 모서리를 b 만큼 깎는다"""
    import bpy; from mathutils.geometry import tessellate_polygon; from mathutils import Vector
    def area(L): L = np.array(L); return .5 * np.sum(L[:, 0] * np.roll(L[:, 1], -1) - np.roll(L[:, 0], -1) * L[:, 1])
    R = [list(poly) if area(poly) > 0 else list(poly)[::-1]] + [list(h) if area(h) < 0 else list(h)[::-1] for h in holes]
    def inset(L, b):
        L = np.array(L, float); p, q = np.roll(L, 1, 0), np.roll(L, -1, 0); e0 = L - p; e1 = q - L; e0 /= np.linalg.norm(e0, axis=1)[:, None] + 1e-12; e1 /= np.linalg.norm(e1, axis=1)[:, None] + 1e-12; n0 = np.stack([-e0[:, 1], e0[:, 0]], 1); n1 = np.stack([-e1[:, 1], e1[:, 0]], 1); m = n0 + n1; m /= np.maximum((m * n0).sum(1), .35)[:, None]; return L + m * b
    P, I = [], []; off = []; b = min(b, dp * .45)
    for L in R:
        Q = inset(L, b) if b > 0 else np.array(L, float); o = len(P); off.append((o, len(L))); P += [(x, y, dp / 2) for x, y in Q] + [(x, y, dp / 2 - b) for x, y in L] + [(x, y, -dp / 2 + b) for x, y in L] + [(x, y, -dp / 2) for x, y in Q]; n = len(L)
        for k in range(3):
            if k != 1 and b <= 0: continue
            for i in range(n): a, c = o + k * n + i, o + k * n + (i + 1) % n; I += [(a, a + n, c + n), (a, c + n, c)]
    fl = [[Vector((*P[o + i][:2], 0)) for i in range(n)] for o, n in off]; idx = [o + i for o, n in off for i in range(n)]; bk = [o + 3 * n + i for o, n in off for i in range(n)]
    for t in tessellate_polygon(fl):
        a, c, e = t; s = np.cross(np.array(P[idx[c]]) - P[idx[a]], np.array(P[idx[e]]) - P[idx[a]])[2]; a, c, e = (a, c, e) if s > 0 else (a, e, c); I += [(idx[a], idx[c], idx[e]), (bk[a], bk[e], bk[c])]
    P = np.array(P); return smooth(P, I, P[:, :2], smooth_deg)
def rpoly(w, h, r, n=5):
    """모서리가 둥근 네모"""
    r = min(r, w * .49, h * .49); return [(sx * (w / 2 - r) + r * cos(t), sy * (h / 2 - r) + r * sin(t)) for sx, sy, t0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 1.5 * pi)) for i in range(n + 1) for t in [t0 + i / n * pi / 2]]
def pillow(w, h, d, e=.45, nu=10, nv=8, puff=1.):
    """솜이 든 자루, 방석, 베개: 가장자리가 얇고 가운데가 볼록하다"""
    L = []
    for s in (1, -1):
        def f(u, v, s=s): x, z = u * 2 - 1, 1 - v * 2; k = (max(0, 1 - abs(x) ** 3) * max(0, 1 - abs(z) ** 3)) ** e; q = 1 - .06 * (1 - abs(x) ** 2) * abs(z) - .0; return x * w / 2 * (1 - .05 * z * z), s * h / 2 * k * puff + h / 2, z * d / 2 * (1 - .05 * x * x)
        m = sheet(f, nu, nv, two=False); m = Mesh(m.P, m.N, m.T, m.I) if s > 0 else Mesh(m.P, -m.N, m.T, m.I[:, ::-1]); L.append(m)
    return cat(L)
def slab(w, t, d, r=.05):
    """개어 놓은 천: 네 귀가 둥글고 가장자리가 반원으로 접힌 납작한 판"""
    e = t * .42; X, Z_ = w / 2 - e - r, d / 2 - e - r; O = [(sx * X + r * cos(radians(a)), sz * Z_ + r * sin(radians(a)), cos(radians(a)), sin(radians(a))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in (a0, a0 + 45, a0 + 90)]; n = len(O); P, T = [], []
    for a in (-75, -25, 25, 70): c, q = e * cos(radians(a)), t / 2 * (1 + sin(radians(a))); P += [(x + u * c, q, z + v * c) for x, z, u, v in O]; T += [(.5 + (x + u * (c + max(0, -a) * .0006)) / w * .94, .5 - (z + v * (c + (e * 1.4 if a < 0 else 0))) / d * .80) for x, z, u, v in O]
    P.append((0, t * 1.0, 0)); T.append((.5, .5)); I = [q for k in range(3) for j in range(n) for a, b in [(k * n + j, k * n + (j + 1) % n)] for q in ((a, b + n, b), (a, a + n, b + n))] + [(3 * n + j, 4 * n, 3 * n + (j + 1) % n) for j in range(n)]; return smooth(P, I, T, 80)
def thin(m, e):
    """겉모양이 e(m) 넘게 달라지지 않는 만큼 삼각형을 줄인다. 점은 있던 것 가운데 고르므로 법선과 무늬 자리는 그대로다"""
    import meshoptimizer as mo; P = m.P.astype(np.float32).copy(order='C'); ix = m.I.astype(np.uint32).reshape(-1).copy(); ext = float((P.max(0) - P.min(0)).max()) or 1.; dst = np.zeros_like(ix); n = int(mo.simplify(dst, ix, P, target_index_count=36, target_error=float(e / ext)))
    if n < 36 or n > .9 * len(ix): return m
    u, inv = np.unique(dst[:n], return_inverse=True); return Mesh(m.P[u], m.N[u], m.T[u], inv.reshape(-1, 3))
class Bag:
    """물건을 모으는 자루. cell: 무늬판의 칸 이름"""
    def __init__(s, atlas): s.at = atlas; s.L = []; s.M = [np.eye(4)]; s.R = np.random.RandomState(1); s.boxes = []; s.foot = []; s.keeps = []; s.tag = 'x'; s.err = .0009
    def push(s, x=0, y=0, z=0, a=0, r=None, k=1.): T = np.eye(4); T[:3, :3] = (r if r is not None else rot(a)) * k; T[:3, 3] = x, y, z; s.M.append(s.M[-1] @ T); return s
    def pop(s): s.M.pop(); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.pop()
    def add(s, m, c='#ffffff', ro=.6, me=0., cell='flat', fit=None, cls=0, full=False):
        """m: 모양, c: 빛깔(무늬에 곱한다), cell: 무늬 칸. full 이면 무늬 자리 0~1 을 칸 전체로, 아니면 미터로 보고 칸 안의 아무 데나 붙인다"""
        if len(m.I) > 44: m = thin(m, s.err)
        M = s.M[-1]; P = m.P @ M[:3, :3].T + M[:3, 3]; R = M[:3, :3]; k = np.linalg.norm(R[:, 0]); N = m.N @ (R / k).T; u0, v0, u1, v1, sz = s.at[cell]; T = m.T
        if not full:
            lo, hi = T.min(0), T.max(0); e = hi - lo; q = np.minimum(1., .96 / np.maximum(e / sz, 1e-9)); T = (T - lo) / sz * q; rm = np.maximum(0, .98 - T.max(0)); T = T + .01 + s.R.rand(2) * rm
        U = np.stack([u0 + (u1 - u0) * np.clip(T[:, 0], .002, .998), v0 + (v1 - v0) * np.clip(1 - T[:, 1], .002, .998)], 1); n = len(P); s.L.append(dict(P=P, N=N, U=U, C=np.broadcast_to(lin(c), (n, 3)).copy(), K=np.tile([ro, me], (n, 1)), Q=np.full(n, cls, np.uint8), I=m.I, tag=s.tag)); return s
    def solid(s, w, h, d, x=0, y=0, z=0, mat='wood', walk=True):
        """총알과 걸음이 부딪히는 상자. (x, y, z) 는 밑면 가운데"""
        M = s.M[-1]; s.boxes.append(dict(c=(M @ A(x, y + h / 2, z, 1))[:3], R=M[:3, :3].copy(), h=A(w, h, d) / 2, mat=mat, walk=walk, tag=s.tag)); return s
    def shade(s, w, d, x=0, y=0, z=0, m=.25, k=.6):
        """바닥에 닿는 그늘"""
        M = s.M[-1]; p = M @ A(x, y, z, 1); s.foot.append([*p[:3], np.arctan2(M[0, 2], M[2, 2]), w / 2, d / 2, m, k]); return s
    def keep(s, w, h, x=0, y=0, z=0):
        """여기에는 js/dress.js 가 게시판이나 배관을 달지 않는다"""
        M = s.M[-1]; p = np.array([(M @ A(x + a * w / 2, y + c * h / 2, z + e, 1))[:3] for a in (-1, 1) for c in (-1, 1) for e in (-.05, .12)]); s.keeps.append([*p.min(0).round(3).tolist(), *p.max(0).round(3).tolist()]); return s
