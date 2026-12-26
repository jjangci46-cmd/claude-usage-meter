"""손이 실제로 감싸게 고쳐 쥔다. 물건 둘레를 칸으로 나눠 '겉까지의 거리' 판을 만들고, 손목의 자리와 각, 마디 열아홉의 각을 한꺼번에 풀어
파고들지 않으면서 손바닥과 손가락 안쪽이 닿는 자세를 찾는다. poses.py 가 첫 자세를 잡은 뒤 부른다"""
import numpy as np; from math import radians; from scipy.ndimage import map_coordinates; from scipy.spatial import cKDTree
from hand import rot, nz
from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh


def tri(F): return np.array([(f[0], f[k], f[k + 1]) for f in F for k in range(1, len(f) - 1)], np.int64)
class Field:
    """물건 겉까지의 거리(안쪽이 음수). 칸 크기 s mm"""
    def __init__(s, meshes, lo, hi, step=2.5):
        V, T, n = [], [], 0
        for v, f in meshes: V.append(np.asarray(v, float)); T.append(tri(f) + n); n += len(v)
        V, T = np.concatenate(V), np.concatenate(T); lo, hi = np.array(lo, float), np.array(hi, float); s.lo, s.st = lo, step; c = V[T]; m = ((c.max(1) > lo - 30) & (c.min(1) < hi + 30)).all(1); c = c[m]; s.n = np.ceil((hi - lo) / step).astype(int) + 1; G = np.stack(np.meshgrid(*[lo[i] + np.arange(s.n[i]) * step for i in range(3)], indexing='ij'), -1).reshape(-1, 3)
        P = []; e = np.maximum(np.linalg.norm(c[:, 1] - c[:, 0], axis=1), np.linalg.norm(c[:, 2] - c[:, 0], axis=1)); ar = np.linalg.norm(np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]), axis=1) / 2; r = np.random.RandomState(1); k = np.minimum(np.ceil(ar / 1.6).astype(int) + 1, 4000); i = np.repeat(np.arange(len(c)), k); a = r.rand(len(i), 2); f = a.sum(1) > 1; a[f] = 1 - a[f]; P = c[i, 0] + (c[i, 1] - c[i, 0]) * a[:, :1] + (c[i, 2] - c[i, 0]) * a[:, 1:]; E = np.concatenate([c[:, [0, 1]], c[:, [1, 2]], c[:, [2, 0]]]); l = np.linalg.norm(E[:, 1] - E[:, 0], axis=1); k = np.ceil(l / 1.6).astype(int) + 1; i = np.repeat(np.arange(len(E)), k); P = np.concatenate([P, E[i, 0] + (E[i, 1] - E[i, 0]) * r.rand(len(i), 1)]); d = cKDTree(P).query(G, distance_upper_bound=40., workers=2)[0]; d = np.minimum(d, 40.)
        sc = rtcs.EmbreeScene(); TriangleMesh(sc, V[T].astype(np.float32)); fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); near = np.nonzero(d < 30)[0]; vote = np.zeros(len(near)); D = nz(np.array([(1, .13, .21), (-1, .17, .11), (.12, 1, .19), (.21, -1, .13), (.17, .12, 1), (.11, .23, -1), (.6, .7, .5), (-.6, .5, -.7), (.7, -.6, .55)]))
        for q in D: o = G[near].astype(np.float32); h = sc.run(o, np.tile(q, (len(o), 1)).astype(np.float32)); hit = h >= 0; vote[hit] += np.where((fn[h[hit]] * q).sum(1) > 0, 1, -1)
        d[near[vote > 1.5]] *= -1; s.d = d.reshape(s.n)
    def __call__(s, P): return map_coordinates(s.d, ((P - s.lo) / s.st).T, order=1, mode='nearest')
    def union(s, o): r = object.__new__(Field); r.lo, r.st, r.n, r.d = s.lo, s.st, s.n, np.minimum(s.d, o.d); return r


LIM = {1: [(-.25, 1.0), (-.6, .75), (-.15, .95), (-.15, 1.15)]}                                       # 엄지: 뿌리 굽힘, 벌림, 가운데, 끝
RAD = {1: (12.5, 10.8, 9.6), 2: (11.2, 10.0, 8.6), 3: (11.4, 10.2, 8.7), 4: (10.6, 9.5, 8.2), 5: (9.4, 8.2, 7.3)}


class Grip:
    def __init__(s, h):
        s.h = h; b = h.bones.index; s.own = np.argmax(h.W, 1); s.W = h.W; s.VH = np.concatenate([h.V, np.ones((len(h.V), 1))], 1); s.jt = {f: [b(f'finger{f}-{k}') for k in (1, 2, 3)] for f in range(1, 6)}; N = np.zeros_like(h.V); fn = np.cross(h.V[h.F[:, 1]] - h.V[h.F[:, 0]], h.V[h.F[:, 2]] - h.V[h.F[:, 0]]); [np.add.at(N, h.F[:, k], fn) for k in range(4)]; N = nz(N); s.N = N if ((h.V - h.V.mean(0)) * N).sum() > 0 else -N
        s.pads = {}
        for f in range(1, 6):
            for k in (0, 1, 2): i = s.jt[f][k]; v = nz(h.tail[i] - h.head[i]); bk = -nz(np.cross(h.ax[i], v)); t = (h.V - h.head[i]) @ v / np.linalg.norm(h.tail[i] - h.head[i]); s.pads[f, k] = np.nonzero((s.own == i) & (s.N @ bk < -.55) & (t > .15) & (t < (.85 if k < 2 else .95)))[0]
        w = b('wrist'); q = (h.V - h.head[w]) @ np.stack([h.d, h.k, h.n], 1); pm = (s.N @ h.n > .6); body = np.isin(s.own, [w] + [b(f'metacarpal{k}') for k in (1, 2, 3, 4)] + [b('finger1-1')])
        s.zone = dict(heel=np.nonzero(pm & body & (q[:, 0] > 8) & (q[:, 0] < 45) & (q[:, 1] < 4))[0], thenar=np.nonzero(pm & body & (q[:, 0] > 15) & (q[:, 0] < 70) & (q[:, 1] > 8))[0], mid=np.nonzero(pm & body & (q[:, 0] > 50) & (q[:, 0] < 95))[0], pad=np.nonzero(pm & body & (q[:, 0] > 92))[0], web=np.nonzero(body & (np.linalg.norm(h.V - (h.head[b('finger1-2')] * .5 + h.head[b('finger2-1')] * .5), axis=1) < 20))[0]); s.arm_mask = s.own != 0
    def fk(s, x):
        """x: 손목 옮김 셋, 돌림 셋, 손가락(2~5) 마다 굽힘 셋과 벌림, 엄지 다섯"""
        h = s.h; h.ang[:] = 0
        for j, f in enumerate((2, 3, 4, 5)): a = x[6 + j * 4:10 + j * 4]; q = s.jt[f]; h.ang[q[0], 0], h.ang[q[1], 0], h.ang[q[2], 0], h.ang[q[0], 1] = a
        a = x[22:27]; q = s.jt[1]; h.ang[q[0]] = a[0], a[1], a[4]; h.ang[q[1], 0] = a[2]; h.ang[q[2], 0] = a[3]; r = np.linalg.norm(x[3:6]); R = rot(x[3:6], r) if r > 1e-12 else np.eye(3); h.Rg = R @ s.R0; w = s.pw; h.Tg = R @ (s.T0 - w) + w + x[:3]; M = h.fk(); return M
    def skin(s, M): B = np.stack([np.concatenate([R, T[:, None]], 1).ravel() for R, T in M]); return np.einsum('vij,vj->vi', (s.W @ B).reshape(-1, 3, 4), s.VH)
    def get(s):
        h = s.h; x = np.zeros(27)
        for j, f in enumerate((2, 3, 4, 5)): q = s.jt[f]; x[6 + j * 4:10 + j * 4] = h.ang[q[0], 0], h.ang[q[1], 0], h.ang[q[2], 0], h.ang[q[0], 1]
        q = s.jt[1]; x[22:27] = h.ang[q[0], 0], h.ang[q[0], 1], h.ang[q[1], 0], h.ang[q[2], 0], h.ang[q[0], 2]; s.R0, s.T0 = h.Rg.copy(), h.Tg.copy(); s.pw = s.R0 @ h.head[h.bones.index('wrist')] + s.T0; return x


def seg(a, b, c, d):
    """선분 짝들 사이의 거리 (여러 짝을 한꺼번에)"""
    u, v, w = b - a, d - c, a - c; dot = lambda p, q: (p * q).sum(-1); A, B, C_, D, E = dot(u, u), dot(u, v), dot(v, v), dot(u, w), dot(v, w); q = A * C_ - B * B; s = np.where(q > 1e-9, np.clip((B * E - C_ * D) / np.maximum(q, 1e-9), 0, 1), 0.); t = np.clip((B * s + E) / C_, 0, 1); s = np.clip((B * t - D) / A, 0, 1); return np.linalg.norm(w + u * s[:, None] - v * t[:, None], axis=1)
PAIR = [(f, k, f + 1, k, -.6, 1.5, .30) for f in (2, 3, 4) for k in (1, 2)] + [(f, k, f + 1, l, -.2, 1.5, 0.) for f in (2, 3, 4) for k, l in ((1, 2), (2, 1))] + [(1, l, f, k, 0., 1.4, 0.) for f in (2, 3) for k in range(3) for l in (1, 2)]   # 서로 뚫으면 안 되는 마디 짝: 손가락, 마디, 손가락, 마디, 틈, 밀기, 당기기
PR = np.array([RAD[f][k] + RAD[g][l] - e for f, k, g, l, e, _, _ in PAIR]); PP, PL = np.array([p[5] for p in PAIR]), np.array([p[6] for p in PAIR]); PI = np.array([(p[0] - 1, p[1], p[2] - 1, p[3]) for p in PAIR]).T


def fit(h, F, touch=(2, 3, 4, 5), zones=dict(mid=1.), thumb=None, tips=None, gap=1.0, move=.10, turn=8., pen=1.6, keep=1.2, hold=(), arm=None, still=False, it=60, say=True, curl=None, pins=(), Ft=None, fore=0., low=None):
    """F 거리판. touch 닿아야 하는 손가락. zones 닿아야 하는 손바닥 자리와 세기. thumb=(자리, 방향, 세기) 엄지 끝마디의 목표. tips={손가락: (자리, 방향, 세기)}. hold 는 그대로 둘 손가락. keep 첫 자세를 지키려는 힘. curl={손가락: 각 셋} 바라는 굽힘. low 는 손목이 이 높이 위로 올라가지 않게(눈앞의 가늠자를 가리지 않는다). pins=((손바닥 자리 이름, 목표점, 세기),)"""
    g = Grip(h); x0 = g.get(); c0 = x0.copy(); b = h.bones.index
    for f, a in (curl or {}).items():
        j = 6 + (f - 2) * 4 if f > 1 else 22; n = len(a); x0[j:j + n] = a; c0[j:j + n] = a
    LO, HI = np.full(27, -60.), np.full(27, 60.); LO[3:6], HI[3:6] = -1.2, 1.2
    for j in range(4): LO[6 + j * 4:10 + j * 4] = (-.30, 0., 0., -.24); HI[6 + j * 4:10 + j * 4] = (1.62, 1.85, 1.25, .24)
    LO[22:27] = (-.45, -.75, -.10, -.25, -.5); HI[22:27] = (1.05, .75, 1.0, 1.25, .5); x0 = np.clip(x0, LO + 1e-4, HI - 1e-4); free = np.ones(27, bool)
    if still: free[:6] = False
    for f in hold: j = 6 + (f - 2) * 4 if f > 1 else 22; free[j:j + (4 if f > 1 else 5)] = False
    own = g.own; sk = (own != 0) | (np.linalg.norm(h.V - h.head[b('wrist')], axis=1) < fore); ix = np.nonzero(sk)[0];                 # fore: 손목에서 이만큼 안의 아래팔도 물건을 뚫지 않게
    tgt = dict(tips or {}); thumb and tgt.__setitem__(1, thumb); smin = lambda q, k=1.6: -k * np.log(np.exp(-np.clip(q, -20, 40) / k).mean() + 1e-12)
    def res(y, full=False):
        x = x0.copy(); x[free] = y; M = g.fk(x); V = g.skin(M); q = F(V[ix]); r = [np.minimum(q - gap, 0) * pen * .5, np.minimum(q + 2.0, 0) * pen]; D = np.zeros(len(V)); D[ix] = q; q0 = D; D = Ft(V) if Ft is not None else D
        for f in touch: r.append(np.array([np.clip(smin(D[g.pads[f, k]]) - gap - .4, 0, 25) * w for k, w in ((0, .7), (1, 1.4), (2, 2.0))]))
        for z, w in zones.items(): r.append(np.array([np.clip(smin(D[g.zone[z]], 2.) - gap - .3, 0, 30) * w * 1.8]))
        for z, at, w in pins: r.append((V[g.zone[z]].mean(0) - at) * .25 * w)
        J = {f: [M[g.jt[f][k]][0] @ h.head[g.jt[f][k]] + M[g.jt[f][k]][1] for k in range(3)] + [M[g.jt[f][2]][0] @ h.tail[g.jt[f][2]] + M[g.jt[f][2]][1]] for f in range(1, 6)}
        JJ = np.array([J[f] for f in range(1, 6)]); ds = seg(JJ[PI[0], PI[1]], JJ[PI[0], PI[1] + 1], JJ[PI[2], PI[3]], JJ[PI[2], PI[3] + 1]) - PR; r.append(np.minimum(ds, 0) * PP + np.maximum(ds - 1.5, 0) * PL)
        for f, (at, way, w) in tgt.items(): i = g.jt[f][2]; p = M[i][0] @ (h.head[i] * .35 + h.tail[i] * .65) + M[i][1]; v = M[i][0] @ nz(h.tail[i] - h.head[i]); at is not None and r.append((p - at) * .22 * w); r.append((v - nz(np.array(way, float))) * 6. * w)
        for j in range(4): a = x[6 + j * 4:10 + j * 4]; r.append(np.array([(a[2] - (.12 + .52 * a[1])) * 3.2, a[3] * 2.2, max(0, a[1] - 1.5) * 4]))
        r.append(np.diff(x[6:22].reshape(4, 4)[:, 1]) * 1.6 * (1 if len(touch) > 2 else .3)); r.append(np.diff(x[6:22].reshape(4, 4)[:, 0]) * 1.2); dx = (x - c0); r.append(np.concatenate([dx[:3] * move, dx[3:6] * turn, dx[6:22] * keep, dx[22:27] * keep * (1. if 1 in tgt else 2.5)]))
        if low is not None: r.append(np.array([max(0, (h.Rg @ h.head[b('wrist')] + h.Tg)[2] - low) * .55]))
        if arm is not None: v = h.Rg @ nz(h.head[0] - h.head[b('wrist')]); a = nz(np.array(arm, float)); r.append(np.array([max(0, .80 - v @ a) * 14.]))
        return (V, q0) if full else np.concatenate(r)
    # 레벤버그-마쿼트: 모르는 수가 스물일곱뿐이라 정규식을 바로 푼다
    y, lo, hi, n = x0[free].copy(), LO[free], HI[free], 0; sc = np.where(np.arange(27) < 3, 1e-3, 1e-5)[free]; r = res(y); c = r @ r; lam = 1e-2; slow = 0; cap = np.where(np.arange(27) < 3, 14., .40)[free]
    while n < it:
        n += 1; Jt = np.empty((len(y), len(r)))
        for i in range(len(y)): e = sc[i] if y[i] + sc[i] < hi[i] else -sc[i]; z = y.copy(); z[i] += e; Jt[i] = (res(z) - r) / e
        A, gr = Jt @ Jt.T, Jt @ r; u = ~(((y <= lo + 1e-6) & (gr > 0)) | ((y >= hi - 1e-6) & (gr < 0))); Au, gu = A[np.ix_(u, u)], gr[u]; stuck = True         # 끝에 닿아 더 갈 수 없는 각은 빼고 푼다
        for _ in range(8):
            p = np.zeros(len(y)); p[u] = np.linalg.solve(Au + np.diag(np.diag(Au) * lam + 1e-6), gu); p *= min(1, 1 / max(np.max(np.abs(p) / cap), 1e-9)); z = np.clip(y - p, lo, hi); q = res(z); d = q @ q
            if d < c: slow = slow + 1 if (c - d) < 4e-3 * c else 0; stuck = False; y, r, c, lam = z, q, d, max(lam * .3, 1e-6); break
            lam *= 5
        if stuck or slow > 2: break
    x = x0.copy(); x[free] = y; V, D = res(y, True)
    if say: print('  다듬기', round(c / 2, 1), '파고듦', round(D[ix].min(), 1), '깊은 점', int((D[ix] < -1.5).sum()), '손끝', [round(float(D[g.pads[f, 2]].min()), 1) for f in range(1, 6)], '가운데', [round(float(D[g.pads[f, 1]].min()), 1) for f in range(1, 6)], '옮김', x[:3].round(0), '돌림', np.degrees(x[3:6]).round(0), '횟수', n, flush=True)
    g.fk(x); return h
