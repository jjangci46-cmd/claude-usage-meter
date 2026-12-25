"""사막 마을의 무너진 담: 칼로 자른 듯한 비탈 끝마다 흙벽돌이 드러나게 한다. 여기서는 비탈의 줄만 재어 적고(parts.brick),
벽돌은 js/parts.js 의 bricks 가 쌓는다. 여러 번 돌려도 된다"""
import re, os, json, numpy as np
from mvsign import M, F
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../village.py')).read(); ss = lambda a, b, x: (lambda k: k * k * (3 - 2 * k))(float(np.clip((x - a) / (b - a), 0, 1)))
pr = lambda *L: (lambda u: 0); g = lambda *a: (lambda u: 0); W = []
for m0 in re.finditer(r'freewall\((?!x0)', src):
    i = m0.end(); d = 1
    while d: d += {'(': 1, ')': -1}.get(src[i], 0); i += 1
    for w, t in ((dict(t=.44), dict(t=.5)),):
        def rec(x0, y0, x1, y1, h=2.4, t=.42, mat='adobe', *a, **k): W.append((x0, y0, x1, y1, t, mat))
        eval('rec(' + src[m0.end():i], dict(rec=rec, pr=pr, g=g, w=w, t=t, ss=ss, abs=abs, float=float))
m = M('village'); T = []; S = []
for n, o, c in [q[:3] for q in m.a['groups']]:
    if n in ('adobe', 'stucco', 'limew', 'ochre', 'clay'): T.append(m.I[o:o + c].reshape(-1, 3))
    if n in ('sand',): S.append(m.I[o:o + c].reshape(-1, 3))
def up(L):
    P = m.P[np.concatenate(L)]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); P = P[N[:, 1] > 1e-4 * 0 + 1e-6]; return P
def top(P, x, z, cap=9.):
    q = P[(P[:, :, 0].min(1) <= x) & (P[:, :, 0].max(1) >= x) & (P[:, :, 2].min(1) <= z) & (P[:, :, 2].max(1) >= z)]; best = -1.
    for a, b, c in q:
        d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
        if abs(d) < 1e-9: continue
        u = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d; v = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d
        if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6: y = u * a[1] + v * b[1] + (1 - u - v) * c[1]; best = max(best, y) if y < cap else best
    return best
P, G = up(T), up(S); out = []; rub = []; RS = np.random.RandomState(5)
for x0, y0, x1, y1, t, mat in W:
    n = np.hypot(x1 - x0, y1 - y0); dx, dz = (x1 - x0) / n, -(y1 - y0) / n; bx = sorted((x0, x1)); bz = sorted((-y0, -y1)); q = P[(P[:, :, 0].max(1) > bx[0] - .6) & (P[:, :, 0].min(1) < bx[1] + .6) & (P[:, :, 2].max(1) > bz[0] - .6) & (P[:, :, 2].min(1) < bz[1] + .6)]
    U = np.arange(0, n + 1e-6, .05); H = np.array([top(q, x0 + dx * u, -y0 + dz * u, 6.) for u in U]); s = np.gradient(H, .05); bad = (np.abs(s) > .42) & (H > .1); i = 0
    while i < len(U):
        if not bad[i]: i += 1; continue
        j = i
        while j + 1 < len(U) and (bad[j + 1] or (j + 3 < len(U) and bad[j + 2:j + 4].any())) and np.sign(s[j + 1] or 1) * np.sign(s[i]) >= 0: j += 1
        if abs(H[j] - H[i]) > .30 and j - i >= 2 and H[i:j + 1].min() > 0:
            k = list(range(i, j + 1, 2)); k += [j] if k[-1] != j else []; e = np.sign(H[j] - H[i]); out.append([round(x0, 3), round(-y0, 3), round(dx, 4), round(dz, 4), t, int(e), [[round(float(U[a]), 2), round(float(H[a]), 2)] for a in k]])
            ul = U[i] if e > 0 else U[j]
            for _ in range(7):
                a = ul - e * RS.uniform(-.5, 1.5); b = RS.choice([-1, 1]) * RS.uniform(t * .5 + .1, t * .5 + .9) if 0 < a < n else RS.uniform(-.8, .8); x, z = x0 + dx * a - dz * b, -y0 + dz * a + dx * b; y = top(G, x, z, 1.4); rub += [[round(x, 2), round(max(0., y), 2), round(z, 2)]] if y > -.5 else []
        i = j + 1
j = json.load(open(F % 'village')); j['parts']['brick'] = {'e': out, 'r': rub}; json.dump(j, open(F % 'village', 'w'), separators=(',', ':')); print(len(W), '담', len(out), '비탈', len(rub), '조각'); print(out[:3])
