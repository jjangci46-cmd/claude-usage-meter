"""모래주머니를 한 번 더 잘게 나눠 둥글린다(가까운 것만). 새 점의 빛은 이웃 두 점에서 이어 받는다. 원래 모양은 먼 것으로 쓴다. 맵을 다시 구우면 다시 돌린다. bags.py 맵 [go]"""
import sys, json, gzip, base64, numpy as np
D = '/home/user/claude-usage-meter/fps/data/map/'; m = sys.argv[1]; go = 'go' in sys.argv; j = json.load(open(D + m + '.json')); B = bytearray(gzip.decompress(base64.b64decode(j['gz']))); r = j['props']['sandbag_01']; assert not r.get('lod'), '이미 했다'
g = lambda k, t, w: np.frombuffer(bytes(B[r[k][0]:r[k][0] + r[k][1] * np.dtype(t).itemsize]), t).reshape(-1, w); P = g('p', '<u2', 3) / 65535 * r['k'] + np.array(r['lo']); N = g('n', '<i2', 3) / 32767; U = g('uv', '<u2', 2) / 65535 * r['uk'] + np.array(r['ul']); T = g('ix', '<u2' if r['w'] == 2 else '<u4', 3).astype(int); N /= np.linalg.norm(N, axis=1)[:, None]; nv = len(P); M = len(r['at']) // 16
key = [tuple(np.round(p * 2000).astype(int)) for p in P]; av = {}
for k, n in zip(key, N): av[k] = av.get(k, 0) + n
A = np.array([av[k] / np.linalg.norm(av[k]) for k in key]); mid = {}; par = []; P2, N2, U2 = list(P), list(N), list(U)
def half(a, b):
    k = (min(a, b), max(a, b))
    if k not in mid:
        p = (P[a] + P[b]) / 2; q = ((p - ((p - P[a]) @ A[a]) * A[a]) + (p - ((p - P[b]) @ A[b]) * A[b])) / 2; n = N[a] + N[b]; mid[k] = len(P2); P2.append(p * .22 + q * .78); N2.append(n / np.linalg.norm(n)); U2.append((U[a] + U[b]) / 2); par.append(k)
    return mid[k]
T2 = []
for a, b, c in T: d, e, f = half(a, b), half(b, c), half(c, a); T2 += [(a, d, f), (d, b, e), (f, e, c), (d, e, f)]
P2, N2, U2, T2, par = np.array(P2), np.array(N2), np.array(U2), np.array(T2), np.array(par); print(m, '점', nv, '→', len(P2), '면', len(T), '→', len(T2), '개수', M, '크기', np.ptp(P, 0).round(3), np.ptp(P2, 0).round(3))
def put(a): 
    while len(B) % 4: B.append(0)
    o = len(B); B.extend(a.tobytes()); return [o, a.size]
if go:
    old = {k: r[k] for k in ('v', 'lo', 'k', 'ul', 'uk', 'w', 'p', 'n', 'uv', 'ix', 'row')}; old['g'] = [[0, len(T) * 3]]; lo, hi = P2.min(0), P2.max(0); k = float((hi - lo).max()); ul = U2.min(0); uk = float((U2.max(0) - ul).max())
    r.update(v=len(P2), lo=lo.tolist(), k=k, ul=ul.tolist(), uk=uk, w=2, p=put(np.round((P2 - lo) / k * 65535).astype('<u2')), n=put(np.round(N2 * 32767).astype('<i2')), uv=put(np.round((U2 - ul) / uk * 65535).astype('<u2')), ix=put(T2.astype('<u2').reshape(-1)), lo_=np.round(lo, 4).tolist(), hi_=np.round(hi, 4).tolist(), lod=old); r['mats'][0][1:3] = [0, len(T2) * 3]; row = None
    for t in ('day', 'night'):
        l = json.load(open(f'{D}{m}_{t}.json')); b = bytearray(gzip.decompress(base64.b64decode(l['gz']))); o, sz = l['light']['d']; S = np.frombuffer(bytes(b[o:o + sz]), np.uint8).reshape(-1, 4); L = S[old['row']:old['row'] + M * nv].reshape(M, nv, 4).astype(float); X = np.concatenate([L, (L[:, par[:, 0]] + L[:, par[:, 1]]) / 2], 1).round().astype(np.uint8).reshape(-1, 4); used = max(q['row'] + len(q['at']) // 16 * q['v'] for q in j['props'].values() if q is not r); used = max([used, old['row'] + M * nv] + [q['lod']['row'] + len(q['at']) // 16 * q['lod']['v'] for q in j['props'].values() if q.get('lod')]); w = l['light']['w']; n = used + len(X); h = -(-n // w); Y = np.zeros((h * w, 4), np.uint8); Y[:used] = S[:used]; Y[used:n] = X; assert row in (None, used); row = used
        while len(b) % 4: b.append(0)
        l['light']['d'] = [len(b), Y.size]; l['light']['h'] = h; b.extend(Y.tobytes()); b[o:o + sz] = bytes(sz); l['gz'] = base64.b64encode(gzip.compress(bytes(b), 9)).decode(); json.dump(l, open(f'{D}{m}_{t}.json', 'w'), separators=(',', ':')); print(t, 'h', h, '줄', used)
    r['row'] = row; j['gz'] = base64.b64encode(gzip.compress(bytes(B), 9)).decode(); json.dump(j, open(D + m + '.json', 'w'), separators=(',', ':')); print('씀')
