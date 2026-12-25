"""컨테이너 문짝의 자리를 맵 자료에서 찾아 적는다. parts.js 가 거기에 고무 테, 골, 손잡이, 걸쇠, 경첩을 붙인다. 맵을 다시 만들면 다시 돌린다"""
from mvsign import *
from scipy.spatial import cKDTree
MT = ('contain', 'containr', 'containg', 'containw')
for n in ('yard', 'warehouse'):
    m = M(n); L = []; st = np.unique(np.concatenate([m.I[o:o + c] for a, o, c in [g[:3] for g in m.a['groups']] if a == 'steel'])); ST = m.P[st]; KT = cKDTree(ST)
    allc = np.unique(np.concatenate([m.I[o:o + c] for a, o, c in [g[:3] for g in m.a['groups']] if a in MT])); PC = m.P[allc]; KC = cKDTree(PC)
    for k, mat in enumerate(MT):
        if mat not in [g[0] for g in m.a['groups']]: continue
        F = []
        for q in m.quads(mat):
            if len(q) != 4: continue
            p = m.P[q]; e = p.max(0) - p.min(0)
            if abs(np.hypot(e[0], e[2]) - 1.18) < .05 and 1.9 < e[1] < 2.8: F.append(p)
        used = set()
        for i, p in enumerate(F):
            if i in used: continue
            c = p.mean(0); j = min((j for j in range(len(F)) if j != i and j not in used), key=lambda j: np.linalg.norm(F[j].mean(0) - c), default=None)
            if j is None or np.linalg.norm(F[j].mean(0) - c) > .09: continue
            used |= {i, j}; C = (c + F[j].mean(0)) / 2; b = p[p[:, 1] < c[1]]; u = b[1] - b[0]; u[1] = 0; w = np.linalg.norm(u); u /= w; nr = np.array([u[2], 0, -u[0]])
            near = ST[KT.query_ball_point(C, 1.4)]; s = (near - C) @ nr; s = s[(abs(s) > .03) & (abs(s) < .08)]; nr = nr * (1 if (s > 0).sum() >= (s < 0).sum() else -1)
            ends = []
            for e in (-1, 1): # 경첩은 컨테이너 모서리 기둥 쪽이다
                E = C + u * e * w / 2; v = PC[KC.query_ball_point([E[0], C[1], E[2]], 1.5)]; r = v - C; off = v[(np.hypot(v[:, 0] - E[0], v[:, 2] - E[2]) < .30) & (abs(r @ nr) > .06)]; ends.append(len(off))
            if ends[0] > ends[1]: pass
            else: u = -u
            L.append([*np.round(C, 3).tolist(), *np.round([u[0], u[2], nr[0], nr[2]], 4).tolist(), k])
    m.j.setdefault('parts', {})['cdoor'] = L; print(n, '문짝', len(L), L[:3]); m.save()
