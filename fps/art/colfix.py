"""구워 놓은 지하철역과 사막 마을의 작은 실수 고치기: 기둥 이음 홈을 가늘게, 터널 기둥의 노란 판을 평평한 면 안으로, 떠 있던 마른 통나무를 눕힌다. 맵을 다시 구우면 다시 돌린다"""
import sys, numpy as np; from math import *; sys.path.insert(0, '/tmp/claude-0/s/027124233555/scratchpad'); from mvsign import M
m = M('metro'); assert 'colfix' not in m.j; P = m.P; T = m.I.reshape(-1, 3); G = m.a['groups']; n = [0, 0]
def comps(mat):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    t = np.concatenate([T[g[1] // 3:(g[1] + g[2]) // 3] for g in G if g[0] == mat]); V, i = np.unique(np.round(P[t.reshape(-1)] * 2000).astype(int), axis=0, return_inverse=True); i = i.reshape(-1, 3); e = np.concatenate([i[:, [0, 1]], i[:, [1, 2]]]); C = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2), directed=False)[1][i[:, 0]]
    for c in np.unique(C): yield np.unique(t[C == c])
for q in comps('rubber'):
    p = P[q]; e = p.max(0) - p.min(0)
    if e[1] > 1.2 and max(e[0], e[2]) < .03: c = (p.max(0) + p.min(0)) / 2; P[q] = np.stack([c[0] + (p[:, 0] - c[0]) * .42, p[:, 1], c[2] + (p[:, 2] - c[2]) * .42], 1); n[0] += 1
for q in comps('tact'):
    p = P[q]; e = p.max(0) - p.min(0)
    if .12 < e[1] < .16 and p[:, 1].min() > .9 and .9 < e[0] < 1. and e[2] < .02: c = (p[:, 0].max() + p[:, 0].min()) / 2; P[q, 0] = c + (p[:, 0] - c) * .33 / .475; n[1] += 1
print('홈', n[0], '노란 판', n[1]); o, k = m.a['pf']; m.b[o:o + k * 4] = P.astype('<f4').tobytes(); m.j['colfix'] = 1; m.save()
v = M('village'); L = v.j['props']['dead_tree_trunk_02']; a = radians(-8.9); R = np.array([[cos(a), -sin(a), 0], [sin(a), cos(a), 0], [0, 0, 1]]); at = []
for i in range(0, len(L['at']), 16): A = np.array(L['at'][i:i + 16], float).reshape(4, 4).T; B = A.copy(); B[:3, :3] = A[:3, :3] @ R; s = B[:3, :3] @ np.array([-1.74, 0, 0]); B[1, 3] = -s[1] - .05; at += [round(float(x), 5) for x in B.T.reshape(-1)]; print(B.round(3).tolist())
L['at'] = at; v.j['colfix'] = 1; v.save()
