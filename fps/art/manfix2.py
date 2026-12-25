"""구워 놓은 병사의 이음새 둘째: 허벅지와 정강이 띠를 다리에 붙이고, 팔꿈치 보호대는 아래팔에만 붙인다. 병사를 다시 구우면 manfix.py 다음에 돌린다"""
import sys, bpy, numpy as np; sys.path.insert(0, '/tmp/claude-0/s/027124233555/scratchpad'); from mand import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
m = Man(); assert m.j.get('fix') == 1; BN = m.j['bones']; J = np.array(m.j['J']).reshape(-1, 3); jt = lambda n: J[BN.index(n)]
for M_ in ('body', 'far', 'mini'):
    P = m.P(M_); mt = m.g(M_, 'm', 'u1')[:, 0]; BI = m.g(M_, 'b', 'u1', 4); BW = m.g(M_, 'bw', 'u1', 4); base = BVHTree.FromPolygons(P.tolist(), m.part(M_, 'base').tolist()); n = e = 0
    for part in ('holster', 'knee', 'thighp', 'shinp'):
        T = m.part(M_, part); V, C, ct = comps(T, P)
        for c in np.unique(C):
            q = V[C == c]
            if mt[q][0] not in (7, 6): continue
            k = 'L' if P[q][:, 0].mean() > 0 else 'R'; top, kn, ft = jt('thigh' + k), jt('shin' + k), jt('foot' + k)
            for i in q:
                a, b = (top, kn) if P[i, 1] > kn[1] else (kn, ft); d = b - a; t = np.clip((P[i] - a) @ d / (d @ d), 0, 1); o = a + d * t; r = P[i] - o; L = np.linalg.norm(r)
                if L < 1e-4: continue
                h = base.ray_cast(Vector(o), Vector(r / L), .2)[3]
                if h and L > h + .0055: P[i] = o + r / L * (h + .0055); n += 1
    T = m.part(M_, 'fguard'); V, C, ct = comps(T, P)
    for c in np.unique(C):
        q = V[C == c]; k = 'L' if P[q][:, 0].mean() > 0 else 'R'; ia, fo = BN.index('arm' + k), BN.index('fore' + k); w = ((BI[q] == ia) * BW[q].astype(int)).sum()
        if w: BI[q] = fo; BW[q] = [255, 0, 0, 0]; e += len(q)
    m.setP(M_, P); m.put(M_, 'b', BI.reshape(-1)); m.put(M_, 'bw', BW.reshape(-1)); print(M_, '띠 점', n, '팔꿈치 점', e)
m.j['fix'] = 2; m.save()
