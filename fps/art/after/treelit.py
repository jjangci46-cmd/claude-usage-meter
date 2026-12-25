"""담 너머 나무: 줄기에서 갈라진 판마다 빛 지도가 달라 세로로 뚝 잘려 보이던 것을, 한 그루의 판이 모두 같은 자리(가장 밝은 판)를 쓰게 한다"""
import sys, os; from mvsign import *; from PIL import Image
D = os.path.dirname(F); m = M('yard'); U = m.g('u2', '<u2').reshape(-1, 2).astype(int); im = np.asarray(Image.open(D + '/yard_day.webp').convert('L')).astype(float); H, W = im.shape
Q = []
for q in m.quads('yfol'):
    p = m.P[q]; e = np.ptp(p, axis=0)
    if len(q) == 4 and e[1] > 3: Q.append(np.array(q))
col = lambda q: {tuple(np.round(m.P[i][[0, 2]] * 50).astype(int)) for i in q}; G = []
for q in Q:
    c = col(q); hit = [g for g in G if g[0] & c]; n = [set(c), [q]]
    for g in hit: n[0] |= g[0]; n[1] += g[1]; G.remove(g)
    G.append(n)
print('그루', len(G), '판', len(Q), [len(g[1]) for g in G]); k = 0
def lum(q): u = U[q].mean(0) / 65535; return im[min(H - 1, int(u[1] * H)), min(W - 1, int(u[0] * W))]
for g in G:
    cnt = {}
    for q in g[1]:
        for c in col(q): cnt[c] = cnt.get(c, 0) + 1
    tr = np.array(max(cnt, key=cnt.get)) / 50; L = [lum(q) for q in g[1]]; b = g[1][int(np.argmax(L))]; r = lambda q: np.stack([np.linalg.norm(m.P[q][:, [0, 2]] - tr, axis=1), m.P[q][:, 1]], 1); rb = r(b); A = np.concatenate([(rb - rb.min(0)) / np.maximum(np.ptp(rb, axis=0), 1e-3), np.ones((4, 1))], 1); X = np.linalg.lstsq(A, U[b].astype(float), rcond=None)[0]
    if k < 6: print(tr.round(1), np.round(L), len(g[1]))
    for q in g[1]:
        rq = r(q); a = (rq - rq.min(0)) / np.maximum(np.ptp(rq, axis=0), 1e-3); U[q] = np.clip(np.concatenate([a, np.ones((4, 1))], 1) @ X, U[b].min(0), U[b].max(0)).round(); k += 1
o, l = m.a['u2']; bb = U.astype('<u2').tobytes(); m.b[o:o + len(bb)] = bb; m.save()
