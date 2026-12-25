"""수류탄 쥔 손: 공을 손바닥 쪽으로 올려 붙이고, 가운뎃손가락부터 새끼손가락까지 공을 감아쥐게 굽힌다. 한 번만 돌린다 (poses.py 를 다시 돌리면 다시)"""
import json, os, numpy as np
from scipy.spatial.transform import Rotation as R
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data/'); F = D + 'w/poses.json'; W0 = json.load(open(F)); p = W0['L']['nade']; j = json.load(open(D + 'glove.json')); N = j['bones']; par = j['par']; H = np.array(j['head'], float); W = N.index('wrist'); at = np.array(p['at']); obj = np.array(p['obj']); assert not p.get('fit')
S = np.array([-.007, .021, -.002]); obj = obj + S; loc = [np.array(r).reshape(3, 3) for r in p['loc']]; order = [W, 0] + [i for i in range(1, len(N)) if i != W]
def fk():
    Q = {}; T = {}
    for i in order:
        h = H[i if i else W]
        if i == W: Q[i] = loc[i]; T[i] = -Q[i] @ h + at
        else: Q[i] = Q[par[i]] @ loc[i]; T[i] = Q[par[i]] @ h + T[par[i]] - Q[i] @ h
    return Q, T
pos = lambda Q, T, i, h: Q[i] @ h + T[i] - at - obj
for f in (2, 3, 4, 5):
    ids = [N.index(f'finger{f}-{k}') for k in (1, 2, 3)]
    for k in (0, 1, 2):
        i = ids[k]; nxt = H[ids[k + 1]] if k < 2 else H[i] + (H[i] - H[ids[1]]) / np.linalg.norm(H[i] - H[ids[1]]) * .024; best = None
        for a in np.arange(-.25 if k == 0 else 0., [.30, 1.15, .95][k], .02):
            sv = loc[i].copy(); Q, T = fk(); P = Q[par[i]]; loc[i] = P.T @ R.from_rotvec([0, -a, 0]).as_matrix() @ P @ sv; Q, T = fk(); q = pos(Q, T, i, nxt); loc[i] = sv; rr = max(.012, np.sqrt(max(0, .032 ** 2 - q[1] ** 2))) + .0115; d = np.hypot(q[0], q[2]) - rr
            if best is None or abs(d) < abs(best[0]) - 1e-5: best = (d, a, q)
        Q, T = fk(); P = Q[par[i]]; loc[i] = P.T @ R.from_rotvec([0, -best[1], 0]).as_matrix() @ P @ loc[i]; print(f, k + 1, '굽힘', round(best[1], 2), '남은 틈(mm)', round(best[0] * 1000, 1), (best[2] * 1000).round())
p['loc'] = [m.round(5).ravel().tolist() for m in loc]; p['obj'] = obj.round(5).tolist(); p['fit'] = 1; json.dump(W0, open(F, 'w'), separators=(',', ':'))
