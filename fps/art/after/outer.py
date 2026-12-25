"""사막 마을 담 밖: 모래에 반쯤 묻힌 먼 집을 땅 위로 올리고, 문에도 틀을 붙이고, 둘레에 무너진 담과 야자수, 돌을 놓는다. 맵을 다시 만들면 한 번 돌린다"""
import sys; sys.path.insert(0, '/home/user/claude-usage-meter/fps/art/after'); from mvsign import *; from scipy.interpolate import LinearNDInterpolator
H = ((-58, 12, 11, 9, 3.4, 8), (-54, 30, 9, 10, 4.8, -5), (-60, 52, 12, 10, 3.2, 12), (-56, 72, 9, 9, 3.6, -8), (58, 10, 10, 9, 3.4, 6), (56, 28, 9, 11, 5.4, -6), (60, 50, 11, 9, 3.3, 4), (55, 70, 9, 10, 3.6, -10), (-24, -14, 12, 9, 3.4, 5), (-6, -24, 10, 9, 3.2, -8), (22, -15, 11, 9, 4.9, 7), (40, -20, 9, 9, 3.3, 0), (-30, 95, 11, 9, 3.4, -4), (-8, 100, 9, 9, 5.2, 6), (20, 94, 11, 9, 3.3, 3), (40, 99, 10, 9, 3.6, -7), (-78, 40, 12, 10, 4., 3), (80, 38, 12, 10, 4., 0), (0, 124, 13, 10, 4.2, 2), (-40, -38, 12, 10, 4., 0))
m = M('village'); assert not m.j.get('outer'); P = m.P; mat = np.full(len(P), '', dtype='U8')
for n, o, c in [g[:3] for g in m.a['groups']]: mat[m.I[o:o + c]] = n
s = np.where(mat == 'sand')[0]; gy = LinearNDInterpolator(P[s][:, [0, 2]], P[s][:, 1]); G = lambda x, z: float(gy(x, z)); R = np.random.RandomState(5); W = m.j['parts']['win']; W2 = []; walls = []; ext = {}
def loc(x, y, r, Q): a = np.radians(r); d = Q - np.array([x, -y]); return np.stack([d[..., 0] * np.cos(a) - d[..., 1] * np.sin(a), -(d[..., 0] * np.sin(a) + d[..., 1] * np.cos(a))], -1) # 집 안 좌표 (블렌더 축)
def wld(x, y, r, u, v): a = np.radians(r); X = x + u * np.cos(a) - v * np.sin(a); Y = y + u * np.sin(a) + v * np.cos(a); return X, -Y
def put(n, x, z, s, ref, dy=0.): ext.setdefault(n, []).append([round(x, 2), round(G(x, z) + dy, 3), round(z, 2), round(float(R.uniform(0, 6.28)), 3), round(float(s), 3), ref])
for k, (x, y, w, l, h, r) in enumerate(H):
    q = loc(x, y, r, P[:, [0, 2]]); ins = (abs(q[:, 0]) < w / 2 + .6) & (abs(q[:, 1]) < l / 2 + .6) & (mat != 'sand') & (P[:, 1] > -.6) & (P[:, 1] < h + 1.2); cor = [G(*wld(x, y, r, a * w / 2, b * l / 2)) for a in (-1, 0, 1) for b in (-1, 0, 1)]; dy = max(0., min(cor) - .02); P[ins, 1] += dy; print(k, '점', ins.sum(), '올림', round(dy, 2), '모서리', round(min(cor), 2), round(max(cor), 2))
    for t in W:
        a = loc(x, y, r, np.array([[t[0], t[2]]]))[0]
        if abs(a[0]) < w / 2 + .6 and abs(a[1]) < l / 2 + .6: W2.append([t[0], round(t[1] + dy, 3), t[2], *t[3:]])
    for d in m.quads('dark'): # 문 구멍
        if len(d) != 4: continue
        p = P[d]; c = p.mean(0); e = p.max(0) - p.min(0)
        if e[1] < 1.9: continue
        a = loc(x, y, r, np.array([[c[0], c[2]]]))[0]
        if abs(a[0]) < w / 2 + .6 and abs(a[1]) < l / 2 + .6: o = np.array([c[0] - x, c[2] + y]); sx = a / np.array([w / 2, l / 2]); ax = np.argmax(abs(sx)); n = np.zeros(2); n[ax] = np.sign(sx[ax]); X, Z = wld(0, 0, r, *n); W2.append([round(float(c[0]), 3), round(float(c[1]), 3), round(float(c[2]), 3), 1.0, 2.1, round(X, 3), round(Z, 3)])
    # 마당 담: 집 모서리에서 뻗다가 무너진다
    for side in (1, -1):
        sg = side; L1, L2 = R.uniform(4, 8), R.uniform(3, 7); a, b, c = (sg * w / 2, -l / 2), (sg * (w / 2 + L1), -l / 2), (sg * (w / 2 + L1), -l / 2 + L2)
        for (u0, v0), (u1, v1), hh in ((a, b, R.uniform(1.3, 1.8)), (b, c, R.uniform(.8, 1.5))): X0, Z0 = wld(x, y, r, u0, v0); X1, Z1 = wld(x, y, r, u1, v1); n = max(2, int(np.hypot(X1 - X0, Z1 - Z0) / .45)); walls.append([[round(X0 + (X1 - X0) * i / n, 2), round(G(X0 + (X1 - X0) * i / n, Z0 + (Z1 - Z0) * i / n) - .1, 3), round(Z0 + (Z1 - Z0) * i / n, 2)] for i in range(n + 1)] + [[round(float(hh), 2)]])
        for _ in range(5): X, Z = wld(x, y, r, sg * (w / 2 + L1) + R.normal() * .9, -l / 2 + L2 + R.normal() * .9); put('stone_01' if R.rand() < .5 else 'rock_07', X, Z, R.uniform(.8, 1.9), int(R.randint(0, 6)))
    if k % 3 != 1: X, Z = wld(x, y, r, (1 if R.rand() < .5 else -1) * (w / 2 + R.uniform(1.6, 3.5)), R.uniform(-.2, 1) * l / 2); put(*(('palm_01', X, Z, R.uniform(.8, 1.15), 8 + int(R.randint(0, 4)), -.1) if k % 2 else ('palm_02', X, Z, R.uniform(.8, 1.15), 8, -.1)))
    if k % 5 == 2: X, Z = wld(x, y, r, R.uniform(-1, 1) * w / 2, -l / 2 - R.uniform(2, 4)); put('quiver_tree_02', X, Z, R.uniform(.7, 1.), 0)
for _ in range(150): # 벌판에 흩어진 돌과 마른 가지
    a, d = R.uniform(0, 6.283), R.uniform(3, 26); u, v = np.cos(a), np.sin(a); b = max(abs(u), abs(v)); X, Z = 40 / b * u + d * u, -40 + 40 / b * v + d * v
    if any((abs(loc(x, y, r, np.array([[X, Z]]))[0]) < np.array([w / 2 + .8, l / 2 + .8])).all() for x, y, w, l, h, r in H): continue
    t = R.rand(); put(*(('stone_01', X, Z, R.uniform(.7, 1.8), int(R.randint(0, 6))) if t < .45 else ('rock_07', X, Z, R.uniform(.7, 1.6), int(R.randint(0, 6))) if t < .8 else ('dry_branches_medium_01', X, Z, R.uniform(.7, 1.3), int(R.randint(0, 6))) if t < .94 else ('namaqualand_boulder_02', X, Z, R.uniform(.5, 1.1), int(R.randint(0, 4)))))
m.j['parts']['win'] = W2; m.j['parts']['ext'] = ext; m.j['parts']['owall'] = walls; m.j['outer'] = 1; m.P = P; print('창과 문', len(W), '->', len(W2), {k: len(v) for k, v in ext.items()}, '담', len(walls)); m.save()
