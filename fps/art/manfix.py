"""구워 놓은 병사(data/man.json)의 이음새를 손본다: 조끼 어깨끈을 앞판 위로 내려 붙인다. 병사를 다시 구우면 다시 돌린다"""
import sys, bpy, numpy as np; sys.path.insert(0, '/tmp/claude-0/s/027124233555/scratchpad'); from mand import *; from mathutils.bvhtree import BVHTree; from mathutils import Vector
m = Man(); assert not m.j.get('fix'), '이미 했다'
for M_ in ('body', 'far', 'mini'):
    P = m.P(M_); N = m.g(M_, 'n', '<i2', 3) / 32767; T = m.part(M_, 'pc'); mt = m.g(M_, 'm', 'u1')[:, 0]; V, C, ct = comps(T, P); fr = [c for c in np.unique(C) if mt[V[C == c]][0] == 19 and P[V[C == c]][:, 2].min() > .05][0]; bv = BVHTree.FromPolygons(P.tolist(), T[ct == fr].tolist()); n = 0
    for c in np.unique(C):
        q = V[C == c]
        if mt[q][0] != 6: continue
        p = P[q]; k = (p[:, 2] > .09) & (p[:, 1] < 1.545); t = np.clip((1.545 - p[k][:, 1]) / (1.545 - 1.470), 0, 1); a = p[k].copy(); th = np.where(np.abs(a[:, 0] - np.median(p[:, 0])) > .029, .001, .0085); a[:, 1] -= .068 * t ** 1.4; a[:, 0] *= 1 - .10 * t
        for i in range(len(a)):
            h = bv.ray_cast(Vector((a[i, 0], a[i, 1], .5)), Vector((0, 0, -1)), 1.)[0]
            if h is not None: a[i, 2] = a[i, 2] + (h[2] + th[i] - a[i, 2]) * min(1, t[i] * 1.6)
            elif t[i] > .3: a[i, 2] += .012 * t[i]
        P[q[k]] = a; n += int(k.sum()); f = T[ct == c]; w = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); g = np.zeros_like(P)
        for j in range(3): np.add.at(g, f[:, j], w)
        g = g[q] / np.maximum(np.linalg.norm(g[q], axis=1), 1e-9)[:, None]; s = np.sign((g * N[q]).sum(1)); s[s == 0] = 1; N[q] = N[q] * .5 + g * s[:, None] * .5; N[q] /= np.linalg.norm(N[q], axis=1)[:, None]
    m.setP(M_, P); m.setN(M_, N); print(M_, '옮긴 점', n)
m.j['fix'] = 1; m.save()
