"""지하철 손잡이 고리(팔각형으로 구워진 것)를 맵 자료에서 빼고 가운데, 축, 반지름만 j.parts.ring 에 적는다. 둥근 고리는 js/parts.js 가 놓는다. 전차선 두 줄은 j.wires 로 옮긴다. 맵을 다시 구우면 다시 돌린다. straps.py [go]"""
import sys, json, gzip, base64, numpy as np
from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
F = '/home/user/claude-usage-meter/fps/data/map/metro.json'; j = json.load(open(F)); a = j['arch']; b = bytearray(gzip.decompress(base64.b64decode(j['gz']))); g = lambda k, t: np.frombuffer(b, t, a[k][1], a[k][0]).copy(); P = g('pf', '<f4').reshape(-1, 3); I = g('ix', '<u4').astype(np.int64); T = I.reshape(-1, 3); assert not (j.get('parts') or {}).get('ring')
wires = []; ring = []; drop = []
for q in a['groups']:
    if q[0] != 'strap': continue
    tr = np.arange(q[1] // 3, (q[1] + q[2]) // 3); A = P[T[tr]]
    if A[..., 1].min() > 4: # 전차선
        z = A[..., 2]; k = z.mean(1) > z.mean(); wires += [[-45., 4.70, float(z[s].mean()), 45., 4.70, float(z[s].mean()), .008] for s in (k, ~k)]; drop.append(tr); continue
    V = np.unique(T[tr]); mp = np.full(len(P), -1); mp[V] = np.arange(len(V)); pr = cKDTree(P[V]).query_pairs(.001, output_type='ndarray'); e = np.concatenate([pr, mp[T[tr]][:, [0, 1]], mp[T[tr]][:, [1, 2]]]); C = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(V),) * 2), directed=False)[1]; ct = C[mp[T[tr][:, 0]]]
    for c in np.unique(C):
        p = P[V[C == c]]; 
        if np.ptp(p[:, 1]) > .30 or len(p) < 24: continue
        m = (p.max(0) + p.min(0)) / 2; m = p.mean(0); u, s, vt = np.linalg.svd(p - m); n = vt[2]; d = np.linalg.norm((p - m) - ((p - m) @ n)[:, None] * n, axis=1); tb = (d.max() - d.min()) / 2; R = (d.max() + d.min()) / 2; ring.append([*m, *n, R, tb]); drop.append(tr[ct == c])
ring = np.array(ring); print('고리', len(ring), '반지름', np.percentile(ring[:, 6], [0, 50, 100]).round(4), '굵기', np.percentile(ring[:, 7], [0, 50, 100]).round(4), '축', ring[:3, 3:6].round(2).tolist(), '전차선', wires, '뺄 면', sum(map(len, drop)))
if 'go' in sys.argv:
    k = np.zeros(len(T), bool); k[np.concatenate(drop)] = True; T[k] = T[k][:, :1]; o, n, *_ = a['ix']; b[o:o + n * 4] = T.reshape(-1).astype('<u4').tobytes(); j.setdefault('parts', {})['ring'] = [[round(float(v), 4) for v in r] for r in ring]; j['wires'] = wires; j['gz'] = base64.b64encode(gzip.compress(bytes(b), 9)).decode(); json.dump(j, open(F, 'w'), separators=(',', ':')); print('씀')
