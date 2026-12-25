"""전깃줄, 빨랫줄처럼 가는 줄을 맵 자료에서 빼서 가운데 선(j.wires: [x0,y0,z0,x1,y1,z1,굵기])으로 바꾼다. 화면에서 한 픽셀보다 가늘어지면 점선으로 깨지므로 js/parts.js 가 늘 한 픽셀 폭으로 그리고 대신 옅게 한다.
yard 에는 높이 그림(j.ht)도 넣는다: 웅덩이가 하늘만 비추지 않고 건물에 가리게. 맵을 다시 구우면 다시 돌린다. wires.py 맵 [go]"""
import sys, json, gzip, base64, numpy as np
F = '/home/user/claude-usage-meter/fps/data/map/%s.json'; n = sys.argv[1]; LOW = 1.2; j = json.load(open(F % n)); a = j['arch']; b = bytearray(gzip.decompress(base64.b64decode(j['gz'])))
g = lambda k, t: np.frombuffer(b, t, a[k][1], a[k][0]).copy(); P = g('pf', '<f4').reshape(-1, 3); T = g('ix', '<u4' if a['w'] == 4 else '<u2').astype(np.int64).reshape(-1, 3); G = np.concatenate([np.full(q[2] // 3, k) for k, q in enumerate(a['groups'])]); nm = np.array([q[0] for q in a['groups']]); assert len(G) == len(T) and not j.get('wires')
sel = {}; par = {}
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
KT = cKDTree(P); pr = KT.query_pairs(.0012, output_type='ndarray'); from scipy.sparse import coo_matrix
CID = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(P), len(P))), directed=False)[1]
def key(i): return int(CID[i])
def find(x):
    while par.setdefault(x, x) != x: par[x] = par[par[x]]; x = par[x]
    return x
quads = []; k = 0
while k < len(T) - 1:
    if G[k] != G[k + 1]: k += 1; continue
    s = set(T[k]) | set(T[k + 1])
    if len(s) == 4 and nm[G[k]] in {'yard': ('pipe', 'steel'), 'village': ('dark',)}[n]:
        q = [T[k][0], T[k][1], T[k][2], (set(T[k + 1]) - set(T[k])).pop()]; A = P[T[k]]; e = [np.linalg.norm(A[i] - A[(i + 1) % 3]) for i in range(3)]; d = int(np.argmax(e)); lo, hi = sorted(np.delete(e, d))
        if lo < .068 and hi > .08 and hi > 3 * lo and hi / max(lo, 1e-6) > 3: quads.append((k, d, lo, hi)); k += 2; continue
    k += 1
print(n, '가늘고 긴 판', len(quads)); short = []; long = []
for k, d, lo, hi in quads:
    A = P[T[k]]; c = [int(i) for i in T[k]]; opp = (d + 2) % 3; x, y = c[d], c[(d + 1) % 3]; o = c[opp]; f = int((set(T[k + 1]) - set(T[k])).pop())  # 빗변 양끝 x,y 와 두 직각점 o,f
    if np.linalg.norm(P[x] - P[o]) < np.linalg.norm(P[y] - P[o]): S = ((x, o), (y, f)); L = ((x, f), (o, y))
    else: S = ((y, o), (x, f)); L = ((y, f), (o, x))
    for u, v in S: par[find(key(u))] = find(key(v))
    short.append((k, S)); long.append((k, L))
ring = {}
for k, S in short:
    for u, v in S:
        for p in (u, v): ring.setdefault(find(key(p)), {})[key(p)] = P[p]
cen = {r: (np.mean(list(p.values()), 0), len(p)) for r, p in ring.items()}; seg = {}
for k, L in long:
    for u, v in L: seg.setdefault(tuple(sorted((find(key(u)), find(key(v))))), set()).add(k)
W = []; drop = []
for (r, s), ks in seg.items():
    (c0, n0), (c1, n1) = cen[r], cen[s]
    if r == s or n0 != n1 or n0 not in (3, 4, 5, 6) or len(ks) != n0: continue
    rad = np.mean([np.linalg.norm(p - c0) for p in ring[r].values()])
    if not (rad < .0128 or (rad < .038 and min(c0[1], c1[1]) > 9)) or np.linalg.norm(c1 - c0) < .08 or max(c0[1], c1[1]) < LOW: continue
    ks = sorted(ks); W.append([*c0, *c1, rad]); drop += ks
W = np.array(W); drop = np.array(sorted(set(drop))); mats = {}
for k in drop: mats[nm[G[k]]] = mats.get(nm[G[k]], 0) + 1
l = np.linalg.norm(W[:, :3] - W[:, 3:6], axis=1); print('줄 토막', len(W), '길이 합', round(l.sum(), 1), 'm', '굵기', np.unique(np.round(W[:, 6], 4), return_counts=True), '재질', mats, '뺄 삼각형', len(drop) * 2)
for r in np.unique(np.round(W[:, 6], 3)): m = np.abs(W[:, 6] - r) < 6e-4; print(' ', r, 'm 굵기', m.sum(), '토막, 가운데 길이', round(float(np.median(l[m])), 2), '높이', np.round(np.percentile(W[m][:, 1], [0, 50, 100]), 1))
def heights():
    c = .5; use = ~np.isin(nm[G], ['lat', 'yfol', 'ydec', 'skyglass', 'glass', 'lampglow', 'floodglow', 'fence']); use[drop] = use[drop + 1] = False; t = P[T[use]]; L = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1); t = t[L > 1e-6]
    x0, z0 = -70., -130.; w, h = 280, 300; H = np.zeros((h, w), np.float32); rng = np.random.default_rng(1); A = np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 2] - t[:, 0, 2]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 2] - t[:, 0, 2])) / 2; per = np.maximum(3, np.minimum(4000, (A / c / c * 9).astype(int) + (np.ptp(t[:, :, [0, 2]], axis=1).max(1) / c * 3).astype(int)))
    i = np.repeat(np.arange(len(t)), per); u = np.sqrt(rng.random(len(i))); v = rng.random(len(i)); q = t[i]; p = q[:, 0] * (1 - u)[:, None] + q[:, 1] * (u * (1 - v))[:, None] + q[:, 2] * (u * v)[:, None]
    ix = ((p[:, 0] - x0) / c).astype(int); iz = ((p[:, 2] - z0) / c).astype(int); ok = (ix >= 0) & (iz >= 0) & (ix < w) & (iz < h); np.maximum.at(H, (iz[ok], ix[ok]), p[ok, 1]); print('높이 그림', H.shape, '표본', len(i), np.percentile(H, [10, 50, 90, 99]).round(1)); from scipy.ndimage import rank_filter; H = np.maximum(H, np.minimum(rank_filter(H, 2, 3), 1e9)); H8 = np.clip(np.round(H / .25), 0, 255).astype(np.uint8)
    from PIL import Image; Image.fromarray(H8 * 4).save('/tmp/claude-0/s/027124233555/scratchpad/ht.png'); return dict(x=x0, z=z0, c=c, w=w, h=h, k=.25, d=base64.b64encode(H8.tobytes()).decode())
if n == 'yard': j['ht'] = heights()
if 'go' in sys.argv:
    keep = np.ones(len(T), bool); keep[drop] = keep[drop + 1] = False; I = []; o = 0; gr = []
    for k, q in enumerate(a['groups']): t = T[(G == k) & keep]; gr.append([q[0], o, len(t) * 3, *q[3:]]); I.append(t); o += len(t) * 3
    I = np.concatenate(I).reshape(-1); d = I.astype('<u4' if a['w'] == 4 else '<u2').tobytes(); at = a['ix'][0]; assert len(d) <= a['ix'][1] * a['w']; b[at:at + len(d)] = d; a['ix'][1] = len(I); a['groups'] = gr; j['wires'] = [[round(float(v), 4) for v in w] for w in W]; j['gz'] = base64.b64encode(gzip.compress(bytes(b), 9)).decode(); json.dump(j, open(F % n, 'w'), separators=(',', ':')); print('씀', n)
