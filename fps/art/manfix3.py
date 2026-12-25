"""구워 놓은 병사의 이음새 셋째: 다리에 두른 띠가 바지와 똑같이 휘도록 가장 가까운 바지 점의 무게를 물려받고, 팔꿈치에서 벌어지는 덮개는 뺀다. manfix2.py 다음에 돌린다"""
import sys, bpy, numpy as np; sys.path.insert(0, '/tmp/claude-0/s/027124233555/scratchpad'); from mand import *; from scipy.spatial import cKDTree; from mathutils.bvhtree import BVHTree; from mathutils import Vector
m = Man(); assert m.j.get('fix') in (2, 3); BN = m.j['bones']; J = np.array(m.j['J']).reshape(-1, 3)
for M_ in ('body', 'far', 'mini'):
    P = m.P(M_); mt = m.g(M_, 'm', 'u1')[:, 0]; BI = m.g(M_, 'b', 'u1', 4); BW = m.g(M_, 'bw', 'u1', 4); N = m.g(M_, 'n', '<i2', 3) / 32767; BT = m.part(M_, 'base'); n = d = 0; side = {}
    for k in 'LR': # 바지에서 그쪽 다리에만 붙은 면
        w = sum(np.where(BI == BN.index(x + k), BW.astype(int), 0).sum(1) for x in ('thigh', 'shin')); t = BT[(w[BT] > 128).all(1) & (mt[BT] == 1).all(1)]; v = np.unique(t); side[k] = (v, cKDTree(P[v]), BVHTree.FromPolygons(P.tolist(), t.tolist()))
    for part in ('holster', 'knee', 'thighp', 'shinp'):
        T = m.part(M_, part); V, C, ct = comps(T, P)
        for c in np.unique(C):
            q = V[C == c]
            if mt[q][0] not in (7, 6): continue
            k = 'L' if np.median(P[q][:, 0]) > 0 else 'R'; v, K, bvh = side[k]; top, kn, ft = J[BN.index('thigh' + k)], J[BN.index('shin' + k)], J[BN.index('foot' + k)]
            for i in q:
                a, b = (top, kn) if P[i, 1] > kn[1] else (kn, ft); u = b - a; o = a + u * np.clip((P[i] - a) @ u / (u @ u), 0, 1); r = P[i] - o; L = np.linalg.norm(r); co, no, _, ds = bvh.find_nearest(Vector(P[i])); g = np.array(co) - o; R_ = np.linalg.norm(g)
                if ds > .009 or L > R_ + .008: P[i] = np.array(co) + g / max(R_, 1e-6) * .0045
            i = v[K.query(P[q])[1]]; BI[q] = BI[i]; BW[q] = BW[i]; n += len(q)
    a, cn = m.j[M_]['parts']['fguard']; A = m.T(M_); T = A[a // 3:(a + cn) // 3]; V, C, ct = comps(T, P)
    for c in np.unique(C):
        q = V[C == c]; k = 'L' if P[q][:, 0].mean() > 0 else 'R'; e = J[BN.index('fore' + k)]; w = J[BN.index('hand' + k)]; u = (w - e) / np.linalg.norm(w - e); t = (P[q] - e) @ u
        if t.min() < -.004: s = np.where(ct == c)[0]; A[a // 3 + s] = A[a // 3 + s][:, :1]; d += len(s)
    m.setP(M_, P); m.put(M_, 'b', BI.reshape(-1)); m.put(M_, 'bw', BW.reshape(-1)); m.put(M_, 'ix', A.reshape(-1).astype('<u4' if m.j[M_]['w'] == 4 else '<u2')); print(M_, '띠 점', n, '뺀 덮개 면', d)
m.j['fix'] = 3; m.save()
