"""wires.py 가 놓친 전깃줄: 전봇대 앞뒤의 가는 관을 줄(j.wires)로 바꾼다. wire2.py [go]"""
import sys; from mvsign import *; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
m = M('yard'); P = m.P; T = m.I.reshape(-1, 3).copy().astype(int); G = np.concatenate([np.full(g[2] // 3, k) for k, g in enumerate(m.a['groups'])]); nm = np.array([g[0] for g in m.a['groups']]); al = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]) & np.isin(nm[G], ['pipe', 'steel', 'dark']); W = []; n = 0; drop = []
_, vi = np.unique(np.round(P * 1000).astype(int), axis=0, return_inverse=True); vi = vi.reshape(-1); t = vi[T[al]]; N = vi.max() + 1; C = connected_components(coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), shape=(N, N)), directed=False)[1]; ids = np.where(al)[0]; cc = C[t[:, 0]]; o = np.argsort(cc, kind='stable'); L = np.split(o, np.where(np.diff(cc[o]))[0] + 1)
for q in L:
    tr = ids[q]; p = P[np.unique(T[tr])]
    if len(q) < 6 or p[:, 1].min() < 3.2: continue
    c = p.mean(0); u, s, v = np.linalg.svd(p - c, full_matrices=False); x = (p - c) @ v[0]; ln = np.ptp(x)
    if ln < .8: continue
    b = np.sort(np.unique(np.round(x, 2))); cuts = np.split(np.sort(x), np.where(np.diff(np.sort(x)) > .06)[0] + 1); cen = []; rad = []
    for z in cuts: k = (x >= z[0] - 1e-6) & (x <= z[-1] + 1e-6); g = p[k]; cen.append(g.mean(0)); rad.append(np.linalg.norm(g - g.mean(0), axis=1).max())
    if len(cen) < 2 or max(rad) > .014: continue
    n += 1; drop += tr.tolist(); W += [[*cen[i], *cen[i + 1], float(np.mean(rad))] for i in range(len(cen) - 1)]
    if n < 14: print(nm[G[tr[0]]], '길이', round(float(ln), 1), '굵기', round(float(np.mean(rad)), 3), c.round(1), len(cen))
print('줄', n, '토막', len(W), '삼각형', len(drop))
if 'go' in sys.argv: T[drop, 1] = T[drop, 0]; T[drop, 2] = T[drop, 0]; o, l = m.a['ix']; bb = T.reshape(-1).astype('<u4').tobytes(); m.b[o:o + len(bb)] = bb; m.j['wires'] += [[round(float(v), 4) for v in w] for w in W]; m.save()
