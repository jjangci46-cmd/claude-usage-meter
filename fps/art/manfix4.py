"""구워 놓은 병사의 이음새 넷째: 허리에서 1~4cm 떠서 튜브처럼 보이던 허리띠를 옷에 붙이고, 거기 달린 주머니와 권총집도 같이 당긴다. manfix3.py 다음에 한 번만 돌린다"""
import sys, bpy, numpy as np; sys.path.insert(0, '/home/user/claude-usage-meter/fps/art/after'); from mand import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
KW = 7; m = Man(); assert m.j.get('fix') == 3
for M_ in ('body', 'far', 'mini'):
    P = m.P(M_); mt = m.g(M_, 'm', 'u1')[:, 0]; T = m.part(M_, 'base'); T = np.concatenate([T[(mt[T] < 2).all(1)], m.part(M_, 'hip')]); bv = BVHTree.FromPolygons(P.tolist(), T.tolist())
    def rad(a, y):
        d = Vector((np.cos(a), 0, np.sin(a))); h = bv.ray_cast(Vector((0, y, 0)) + d * .45, -d, .45); return .45 - h[3] if h[0] else None
    A = np.linspace(0, 2 * np.pi, 73)[:-1]; TAB = {}
    for y in np.arange(.935, 1.031, .01):
        r = np.array([rad(a, y) or np.nan for a in A]); ok = np.isfinite(r); r = np.interp(A, A[ok], r[ok], period=2 * np.pi); r = np.max([np.roll(r, k) for k in (-1, 0, 1)], 0); TAB[round(y, 3)] = r
    ys = np.array(sorted(TAB)); R = np.stack([TAB[round(y, 3)] for y in ys]); R = R.max(0)                      # 띠가 지나는 높이에서 가장 볼록한 곳
    V = np.unique(m.part(M_, 'belt')); a = np.arctan2(P[V, 2], P[V, 0]) % (2 * np.pi); r = np.hypot(P[V, 0], P[V, 2]); base = np.interp(a, A, R, period=2 * np.pi); d = r - base; new = base + np.where(d > 0, np.minimum(d, .0045 + np.minimum(d, .05) * .06), d); sh = r - new; f = new / r
    order = np.argsort(a); sa, ss = a[order], sh[order]; bins = np.linspace(0, 2 * np.pi, 37); S = np.array([ss[(sa >= bins[i]) & (sa < bins[i + 1])].max(initial=0) for i in range(36)]); c = (bins[:-1] + bins[1:]) / 2
    P[V, 0] *= f; P[V, 2] *= f; N = m.g(M_, 'n', '<i2', 3) / 32767; y0 = P[V][:, 1]; mid = (y0.min() + y0.max()) / 2; hf = (y0.max() - y0.min()) / 2; P[V, 1] = mid + (y0 - mid) * .82; o_ = (d > -.002) & (mt[V] == KW); N[V[o_]] = np.stack([np.cos(a[o_]), np.zeros(o_.sum()) + (y0[o_] - mid) / hf * .22, np.sin(a[o_])], 1); N[V] /= np.linalg.norm(N[V], axis=1, keepdims=True); m.setN(M_, N); # 얇고 납작한 띠로 보이게 겉면의 법선을 옆으로 눕힌다
    print(M_, '띠 점', len(V), '당긴 거리(mm)', np.round(np.percentile(sh * 1000, [0, 25, 50, 75, 100]), 1), end=' ')
    for part in ('beltp', 'holster'):
        t = m.part(M_, part); v, C, _ = comps(t, P); n = 0
        for k in np.unique(C):
            q = v[C == k]; p = P[q].mean(0); 
            if P[q][:, 1].max() < .90 and part == 'holster' and M_ == 'body': pass
            g = np.arctan2(p[2], p[0]) % (2 * np.pi); s = np.interp(g, c, S, period=2 * np.pi) * .85; P[q, 0] -= np.cos(g) * s; P[q, 2] -= np.sin(g) * s; n += 1
        print(part, n, end=' ')
    print(); m.setP(M_, P)
m.j['fix'] = 4; m.save()
