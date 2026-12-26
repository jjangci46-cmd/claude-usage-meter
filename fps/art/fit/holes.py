"""맵의 문 구멍과 창 구멍을 광선으로 찾는다. python holes.py 맵 → [종류, 가운데 x, z, 폭, 벽 두께, 바닥, 문지방(창턱) 높이, 위 높이, 벽을 따라가는 쪽(도)]"""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mapio import *; from scipy.ndimage import label
def find(m, R, x0, x1, z0, z1, fl, st=.05, wmax=3.2, tmax=.75):
    xs = np.arange(x0, x1, st); zs = np.arange(z0, z1, st); X, Z = np.meshgrid(xs, zs); O = np.stack([X.ravel(), np.full(X.size, fl + 1.45), Z.ravel()], 1); up, tu = R.cast(O, [0, 1, 0]); dn, td = R.cast(O, [0, -1, 0]); nu = np.where(tu >= 0, R.normal(np.maximum(tu, 0))[:, 1] , 0); L = []
    top = np.where((up < 1.7) & (up > .35), 1.45 + up, 0).reshape(X.shape); bot = np.where(dn < 9, 1.45 - dn, -9).reshape(X.shape); q = np.round(top / .06) * .06
    for v in np.unique(q[q > 0]):
        for k in ((np.abs(top - v) < .10) & (top > 0),):
            lb, n = label(k)
            for i in range(1, n + 1):
                a, b = np.where(lb == i); w, h = (b.max() - b.min() + 1) * st, (a.max() - a.min() + 1) * st
                if len(a) < 12 or min(w, h) > tmax or max(w, h) > wmax or max(w, h) < .45 or len(a) * st * st < .55 * w * h or min(w, h) < .06: continue
                s = bot[a, b]; B = float(np.median(s)); T = float(np.median(top[a, b])); cx, cz = xs[b].mean(), zs[a].mean(); ax = 0 if w > h else 90
                if any(abs(l[1] - cx) < .3 and abs(l[2] - cz) < .3 for l in L): continue
                L.append(['창' if B > .35 else '문', round(float(cx), 3), round(float(cz), 3), round(max(w, h), 2), round(min(w, h), 2), fl, round(B, 3), round(T, 3), ax])
    # 구멍의 실제 폭과 두께를 광선으로 다시 잰다
    for l in L:
        u = np.array([1, 0, 0.]) if l[8] == 0 else np.array([0, 0, 1.]); c = np.array([l[1], fl + 1.5, l[2]]); a, _ = R.cast([c, c], np.array([u, -u]))
        if a.sum() < 4: l[1] += float(u[0] * (a[0] - a[1]) / 2); l[2] += float(u[2] * (a[0] - a[1]) / 2); l[3] = round(float(a.sum()), 3); l[1], l[2] = round(l[1], 3), round(l[2], 3)
    return L
AREA = dict(yard=[(15, 41, -35, -13, 0), (-41, -32, -59, -48, 0), (4, 12, -8, 0, 0), (-15, 15, -93, -73, 0), (-41, -15, -59, -17, 0)], village=[(-38, -13, -14, -3, 0.045), (-14, -3, -14, -3, 0.045), (-38, -26, -36, -24, .045), (-24, -12, -38, -27, .045), (3, 15, -14, -3, .045), (4, 15, -28, -16, .045), (31, 40, -32, -16, .045), (-35, -15, -60, -46, .045), (-14, -3, -68, -56, .045), (4, 15, -69, -58, .045), (24, 39, -58, -45, .045)], metro=[(-40, -23, -27, -4, 4.4), (23, 45, -27, -4, 4.4), (-41, 40, -55, -48.5, 0), (-13, 13, -34.5, -26, 1.1), (-11, 4, -7.5, -1, 4.4)], warehouse=[(6, 14, -28.5, -19, 0)])
if __name__ == '__main__':
    n = sys.argv[1]; m = Map(n); V, F = m.solid(False); R = Rays(V, F); O = []
    for a in AREA[n]: O += [l for l in find(m, R, *a) if not any(abs(l[1] - o[1]) < .3 and abs(l[2] - o[2]) < .3 for o in O)]
    for l in O: print(l)
    json.dump(O, open(sys.argv[2] + f'/holes_{n}.json', 'w'))
