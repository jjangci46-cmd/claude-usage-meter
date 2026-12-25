"""폐창고. python stage.py props.blend 출력.blend → 건물(네모 조각들)과 소품 배치, 빛
좌표: x 오른쪽, y 안쪽(걸어 들어가는 쪽), z 위. 단위 m. 건물 조각은 전부 네모라서 빛 지도를 빈틈없이 깐다"""
import bpy, sys, os, json, numpy as np; from math import sin, cos, pi, radians, atan2, hypot; from mathutils import Matrix, Vector
W, L, H, RH = 13., 46., 6.2, 8.4; Q = []                                                           # 네모: (재질, 네 점, uv 크기, 빛 지도 밀도)
MATS = ['floor', 'block', 'iron', 'steel', 'plaster', 'shutter', 'contain', 'glass', 'wood', 'dark', 'pipe', 'trim', 'ground', 'lampglow', 'skyglass', 'road', 'yard', 'brick', 'plain', 'lino', 'ceil', 'roof', 'door', 'paintw', 'white', 'fence', 'tankw', 'containr', 'containg', 'containw', 'floodglow', 'ysign', 'yfol', 'ydec', 'redlamp']
def quad(m, a, b, c, d, den=1., uv=None): Q.append((m, [np.array(p, float) for p in (a, b, c, d)], den, uv))
def box(m, x0, x1, y0, y1, z0, z1, den=1., skip=''):
    P = lambda x, y, z: (x, y, z)
    for k, a in dict(e=(P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)), w=(P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)), n=(P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)), s=(P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)), t=(P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)), b=(P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0))).items():
        if k not in skip: quad(m, *a, den=den)
def beam(m, a, b, w, h, den=.35, up=(0, 0, 1)):
    """a 에서 b 로 뻗는 각재"""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, up); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array([1., 0, 0]); u = np.cross(s, d); c = [s * w / 2 + u * h / 2, -s * w / 2 + u * h / 2, -s * w / 2 - u * h / 2, s * w / 2 - u * h / 2]
    for i in range(4): p, q = c[i], c[(i + 1) % 4]; quad(m, a + p, b + p, b + q, a + q, den=den)
def hbeam(m, a, b, w, h, t=.012, den=.35, up=(0, 0, 1)):
    """H 형강"""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, up); s /= np.linalg.norm(s); u = np.cross(s, d)
    for e in (1, -1): beam(m, a + u * e * (h / 2 - t / 2), b + u * e * (h / 2 - t / 2), w, t, den, up)
    beam(m, a, b, t, h - 2 * t, den, up)
def tube(m, P, r, seg=10, den=.3):
    for a, b in zip(P[:-1], P[1:]):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); s = np.cross(d, (0, 0, 1)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array([1., 0, 0]); u = np.cross(s, d); R = [r * (cos(t) * s + sin(t) * u) for t in [2 * pi * i / seg for i in range(seg)]]
        for i in range(seg): p, q = R[i], R[(i + 1) % seg]; quad(m, a + p, b + p, b + q, a + q, den=den)


def wall(m, x0, y0, x1, y1, z0, z1, holes=(), den=1., out=False):
    """벽 한 면. holes: (시작 거리, 끝, 아래, 위). 바라보는 쪽은 (x0,y0)→(x1,y1) 의 왼쪽"""
    put_ = (lambda a, b, c, d: quad(m, b, a, d, c, den=den)) if out else (lambda a, b, c, d: quad(m, a, b, c, d, den=den)); n = hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / n, (y1 - y0) / n; X = sorted({0, n, *[v for h in holes for v in h[:2]]}); Z = sorted({z0, z1, *[v for h in holes for v in h[2:]]})
    for a, b in zip(X[:-1], X[1:]):
        r = []
        for c, d in zip(Z[:-1], Z[1:]):
            if any(h[0] <= (a + b) / 2 <= h[1] and h[2] <= (c + d) / 2 <= h[3] for h in holes): continue
            if r and abs(r[-1][1] - c) < 1e-6: r[-1][1] = d
            else: r.append([c, d])
        for c, d in r: put_((x0 + dx * b, y0 + dy * b, c), (x0 + dx * a, y0 + dy * a, c), (x0 + dx * a, y0 + dy * a, d), (x0 + dx * b, y0 + dy * b, d))


BAY = [2 + 6 * i for i in range(8)]                                                                # 기둥 줄의 y
WIN = [(b + .9, b + 5.1) for b in BAY[:-1]]; LIGHTS, PROPS, COVER, SPAWN = [], [], [], []
def building():
    # 바닥은 여러 장으로 나눠 가까운 곳을 촘촘하게
    for i in range(2):
        for j in range(4): quad('floor', (-W + i * W, j * L / 4, 0), (-W + (i + 1) * W, j * L / 4, 0), (-W + (i + 1) * W, (j + 1) * L / 4, 0), (-W + i * W, (j + 1) * L / 4, 0), den=1.25)
    zb, w0, w1 = 2.6, 3.5, 5.3; hw = [(L - b, L - a, w0, w1) for a, b in WIN]; hr = [(a, b, w0, w1) for a, b in WIN]
    # 왼쪽 벽은 +x 를, 오른쪽 벽은 -x 를 바라본다
    wall('block', -W, L, -W, 0, 0, zb); wall('iron', -W + .02, L, -W + .02, 0, zb, H, hw, .8); wall('block', W, 0, W, L, 0, zb); wall('iron', W - .02, 0, W - .02, L, zb, H, hr, .8)
    for e in (-1, 1): box('trim', *sorted((e * W, e * (W - .10))), 0, L, zb - .04, zb + .06, .4)
    # 앞뒤 벽. 뒤는 큰 셔터문, 앞은 막힌 벽
    wall('block', W, L, -W, L, 0, zb, [(W - 2.8 - .0, W + 2.8, 0, zb)]); wall('iron', W, L - .02, -W, L - .02, zb, H, [(W - 2.8, W + 2.8, zb, 4.6)], .8); wall('block', -W, 0, W, 0, 0, zb); wall('iron', -W, .02, W, .02, zb, H, (), .8)
    for y, e in ((L - .02, 1), (.02, -1)): a, b, c = (W, y, H), (-W, y, H), (0, y, RH); quad('iron', *((b, a, c, c) if e > 0 else (a, b, c, c)), den=.6)
    # 셔터: 바닥에서 80cm 열려 있다
    quad('shutter', (-2.8, L + .10, .85), (2.8, L + .10, .85), (2.8, L + .10, 4.6), (-2.8, L + .10, 4.6)); box('steel', -2.8, 2.8, L + .04, L + .16, .76, .88, .6); box('steel', -2.95, -2.75, L - .10, L + .2, 0, 4.7, .6); box('steel', 2.75, 2.95, L - .10, L + .2, 0, 4.7, .6); box('steel', -3.0, 3.0, L - .45, L + .05, 4.55, 5.1, .6)
    quad('ground', (-9, L + .1, -.02), (9, L + .1, -.02), (9, L + 14, -.02), (-9, L + 14, -.02), den=.3)
    # 지붕 골판과 채광창: 칸마다 양쪽에 하나씩
    s = hypot(W, RH - H)
    for e in (-1, 1):
        P = lambda t, y: (e * W * (1 - t), y, H + (RH - H) * t); X = [0, .34, .74, 1]; Y = [0]
        for i, b in enumerate(BAY[:-1]): Y += [b + 2.3, b + 3.7]
        Y += [L]
        for i, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
            for t0, t1 in zip(X[:-1], X[1:]):
                hole = i % 2 == 1 and t0 == .34; q = [P(t0, a), P(t0, b), P(t1, b), P(t1, a)]; q = q[::-1] if e > 0 else q; quad('skyglass' if hole else 'iron', *q, den=.7)
                if hole: LIGHTS.append(('sky', [list(v) for v in q]))
    # 창: 쇠 창살과 뿌연 유리
    for e in (-1, 1):
        x = e * (W + .06)
        for k, (a, b) in enumerate(WIN):
            for f in ((a, a, w0, w1), (b, b, w0, w1)): beam('steel', (x, f[0], w0), (x, f[0], w1), .06, .10, .5, up=(1, 0, 0))
            for z in (w0, w1, (w0 + w1) / 2): beam('steel', (x, a, z), (x, b, z), .05 if w0 < z < w1 else .08, .05, .5)
            for i in range(1, 6): y = a + (b - a) * i / 6; beam('steel', (x, y, w0), (x, y, w1), .035, .05, .5, up=(1, 0, 0))
            box('trim', *sorted((e * (W - .06), e * (W + .12))), a - .05, b + .05, w0 - .07, w0, .5)
            for i in range(6):
                for j in range(2):
                    if (k * 7 + i * 3 + j * 5 + (e > 0) * 2) % 11 < 3: continue                          # 깨져 나간 칸
                    y0, y1, z0, z1 = a + (b - a) * i / 6, a + (b - a) * (i + 1) / 6, w0 + (w1 - w0) * j / 2, w0 + (w1 - w0) * (j + 1) / 2; q = [(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]; quad('glass', *(q if e < 0 else q[::-1]), den=.4)
            q = [(x + e * .05, a, w0), (x + e * .05, b, w0), (x + e * .05, b, w1), (x + e * .05, a, w1)]; LIGHTS.append(('sky', [list(v) for v in (q if e < 0 else q[::-1])]))
    # 기둥과 지붕 틀
    for y in BAY:
        for e in (-1, 1): x = e * (W - .16); hbeam('steel', (x, y, 0), (x, y, H), .22, .28, den=.8, up=(1, 0, 0)); box('steel', x - .22, x + .22, y - .20, y + .20, 0, .025, .6); beam('steel', (x, y, H - 1.1), (e * (W - 1.5), y, H - .05), .09, .09)
        z = H - .08; hbeam('steel', (-W, y, z), (W, y, z), .14, .16, den=.4)
        for e in (-1, 1):
            hbeam('steel', (e * W, y, H + .06), (0, y, RH - .10), .14, .16, den=.4); N = 6
            for i in range(N): x0, x1 = W * i / N, W * (i + 1) / N; h = lambda x: RH - .12 - (RH - H - .16) * x / W; beam('steel', (e * x0, y, z), (e * x0, y, h(x0)), .06, .06, .3, up=(1, 0, 0)); beam('steel', (e * x0, y, h(x0)), (e * x1, y, z), .06, .06, .3) if h(x0) - z > .3 else None
    for e in (-1, 1):
        for t in (.06, .20, .33, .75, .88, .99): beam('steel', (e * W * (1 - t), 0, H + (RH - H) * t - .07), (e * W * (1 - t), L, H + (RH - H) * t - .07), .06, .12, .3)
    # 가운데 줄 기둥 (길이 한가운데의 지지대)
    for y in (BAY[1], BAY[3], BAY[5]):
        for e in (-1, 1): hbeam('steel', (e * 5.2, y, 0), (e * 5.2, y, H - .16), .20, .22, den=1., up=(1, 0, 0)); box('trim', e * 5.2 - .24, e * 5.2 + .24, y - .24, y + .24, 0, .42, .9)
    # 사무실: 오른쪽 가운데. 문과 창이 뚫린 두 겹 벽
    x0, y0, y1, h = 7.0, 20.0, 27.5, 3.0; door = (2.6, 3.7, 0, 2.15); win = (4.6, 6.7, 1.0, 2.1); T_ = .14
    wall('plaster', x0, y1, x0, y0, 0, h, [(7.5 - door[1], 7.5 - door[0], 0, 2.15), (7.5 - win[1], 7.5 - win[0], 1., 2.1)], out=True); wall('plaster', x0 + T_, y0 + T_, x0 + T_, y1 - T_, 0, h - .1, [(door[0] - T_, door[1] - T_, 0, 2.15), (win[0] - T_, win[1] - T_, 1., 2.1)], out=True)
    wall('plaster', x0, y0, W, y0, 0, h, out=True); wall('plaster', W, y0 + T_, x0 + T_, y0 + T_, 0, h - .1, out=True); wall('plaster', W, y1, x0, y1, 0, h, [(1.2, 2.3, 0, 2.15)], out=True); wall('plaster', x0 + T_, y1 - T_, W, y1 - T_, 0, h - .1, [(W - x0 - T_ - 2.3, W - x0 - T_ - 1.2, 0, 2.15)], out=True)
    box('plaster', x0 - .05, W, y0 - .05, y1 + .05, h, h + .16, .8); quad('plaster', (x0, y1, h - .1), (W, y1, h - .1), (W, y0, h - .1), (x0, y0, h - .1))
    def jamb(ax, a, b, z0, z1, c0, c1):
        mid = np.array([(c0 + c1) / 2, (a + b) / 2, (z0 + z1) / 2])
        for q in ([(c0, a, z0), (c1, a, z0), (c1, a, z1), (c0, a, z1)], [(c0, b, z0), (c1, b, z0), (c1, b, z1), (c0, b, z1)], [(c0, a, z1), (c1, a, z1), (c1, b, z1), (c0, b, z1)], [(c0, a, z0), (c1, a, z0), (c1, b, z0), (c0, b, z0)]):
            if max(p[2] for p in q) < .01: continue
            q = [np.array(p, float) for p in q]; m = mid.copy()
            if ax == 'x': q = [p[[1, 0, 2]] for p in q]; m = m[[1, 0, 2]]
            quad('steel', *(q if np.cross(q[1] - q[0], q[3] - q[0]) @ (m - sum(q) / 4) > 0 else q[::-1]), den=.6)
    jamb('y', y0 + door[0], y0 + door[1], 0, 2.15, x0, x0 + T_); jamb('y', y0 + win[0], y0 + win[1], 1., 2.1, x0, x0 + T_); jamb('x', W - 2.3, W - 1.2, 0, 2.15, y1 - T_, y1)
    # 짐칸(컨테이너) 둘
    contain(-9.6, 35.2, 6.0, 0); contain(8.2, 34.0, 6.0, 90)
    # 배관과 전선관
    for i, z in enumerate((4.95, 5.18, 5.42)): tube('pipe', [(-W + .32 + .02 * i, 0, z + .5), (-W + .32 + .02 * i, L, z + .5)], (.075, .05, .04)[i], 12)
    tube('pipe', [(W - .38, 0, 5.75), (W - .38, L, 5.75)], .11, 14); tube('pipe', [(W - .38, 13.2, 5.75), (W - .38, 13.2, 0)], .06, 12); tube('pipe', [(-W + .34, 25.4, 5.6), (-W + .34, 25.4, 0)], .05, 12)
    for x in (-4.4, 4.4): tube('trim', [(x, 0, H - .22), (x, L, H - .22)], .02, 6, .2)
    # 화물 받침(팔레트)
    for x, y, r, n in PAL: pallet(x, y, r, n)


PAL = [(-3.6, 9.0, 8, 1), (4.6, 13.6, -6, 2), (-1.6, 19.6, 92, 1), (3.0, 25.6, 4, 1), (-6.6, 29.0, -12, 3), (1.6, 34.6, 80, 1), (10.6, 5.0, 3, 4), (-11.4, 7.6, 91, 5)]
def pallet(x, y, r, n):
    c, s = cos(radians(r)), sin(radians(r)); i0 = len(Q)
    for k in range(n):
        z = k * .144
        for i in range(7): box('wood', -.6 + i * .1835, -.6 + i * .1835 + .098, -.4, .4, z + .122, z + .144, .5)
        for i in range(3): box('wood', -.6, .6, -.4 + i * .355, -.4 + i * .355 + .09, z + .10, z + .122, .4); box('wood', -.6, .6, -.4 + i * .355, -.4 + i * .355 + .09, z, z + .02, .4); [box('wood', -.6 + j * .5275, -.6 + j * .5275 + .145, -.4 + i * .355, -.4 + i * .355 + .09, z + .02, z + .10, .4) for j in range(3)]
    for i in range(i0, len(Q)): m, P, d, uv = Q[i]; Q[i] = (m, [np.array([p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2]]) for p in P], d, uv)


FLATN, DARKN = [], {}                                                                                          # 컨테이너 안쪽 철판: 골의 비탈이 바깥 해를 받는 것으로 계산되어 빛줄기가 새므로, 안쪽 판은 법선을 평평하게 맞춘다
def contain(x, y, ln, r):
    """골이 진 철판 상자. 한쪽 문이 열려 있다. 길이는 y 방향"""
    w, h = 2.44, 2.59; i0 = len(Q); n = int(ln / .28)
    def corr(a, b, out):
        # 세로 골: 사다리꼴로 들락날락
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); o = np.array(out, float); N = max(2, int(np.linalg.norm(b - a) / .28)); st = np.linalg.norm(b - a) / N; pts = []
        for i in range(N): pts += [a + d * (i * st), a + d * (i * st + .07), a + d * (i * st + .105) - o * .036, a + d * (i * st + .175) - o * .036, a + d * (i * st + .21)]
        pts.append(b); G = []; FLATN.append(G)
        for p, q in zip(pts[:-1], pts[1:]):
            if np.linalg.norm(q - p) < 1e-4: continue
            u, v = (p, q) if np.cross(q - p, (0, 0, 1)) @ o > 0 else (q, p); quad('contain', (*u[:2], .16), (*v[:2], .16), (*v[:2], h - .1), (*u[:2], h - .1), den=.55); I = o * .012; quad('contain', (*(v - I)[:2], .16), (*(u - I)[:2], .16), (*(u - I)[:2], h - .1), (*(v - I)[:2], h - .1), den=.4); G.append(len(Q) - 1)
    corr((-w / 2, -ln / 2, 0), (-w / 2, ln / 2, 0), (-1, 0, 0)); corr((w / 2, -ln / 2, 0), (w / 2, ln / 2, 0), (1, 0, 0)); corr((-w / 2, ln / 2, 0), (w / 2, ln / 2, 0), (0, 1, 0))
    box('contain', -w / 2, w / 2, -ln / 2, ln / 2, h - .06, h - .02, .7); box('wood', -w / 2 + .04, w / 2 - .04, -ln / 2, ln / 2 - .04, .10, .15, .7)
    for e in (-1, 1): box('contain', *sorted((e * w / 2, e * (w / 2 - .10))), -ln / 2, ln / 2, 0, .16, .6); box('contain', *sorted((e * w / 2, e * (w / 2 - .06))), -ln / 2, ln / 2, h - .12, h, .6); [box('contain', *sorted((e * (w / 2 + .004), e * (w / 2 - .12))), yy, yy + .12, 0, h, .7) for yy in (-ln / 2 - .004, ln / 2 - .116)]
    for z0, z1 in ((0, .16), (h - .12, h)): box('contain', -w / 2 + .12, w / 2 - .12, ln / 2 - .10, ln / 2 - .002, z0, z1, .6)          # 막힌 끝의 아래위 틀
    box('contain', -w / 2, w / 2, -ln / 2, -ln / 2 + .08, h - .14, h, .6); box('contain', -w / 2, w / 2, -ln / 2, -ln / 2 + .08, 0, .12, .6)
    in_ = {i for G in FLATN[-3:] for i in G}; C = {}
    for i in range(i0, len(Q)):                                                                     # 안쪽을 보는 아래위 틀: 얇은 벽과 지붕 바로 뒤라 해가 새어 든다. 해를 받지 않게 법선을 눕힌다
        P = Q[i][1]; n = np.cross(P[1] - P[0], P[3] - P[0]); n = n / np.linalg.norm(n); q = sum(P) / 4 + n * .03
        if Q[i][0] == 'contain' and i not in in_ and abs(q[0]) < w / 2 - .02 and -ln / 2 + .10 < q[1] < ln / 2 - .02 and .05 < q[2] < h - .02 and np.ptp([p[2] for p in P]) < .5: C[i] = (n, q[2])
    for i, (n, z) in C.items():
        if abs(n[2]) < .5: DARKN[i] = (i, .35, -.94) if z > 1 else (i, 1., 0.)
        elif n[2] > .5 and z < 1: j = [k for k in C if abs(k - i) < 6 and abs(C[k][0][2]) < .5 and C[k][1] < 1 and C[k][0] @ (0 - sum(Q[k][1]) / 4 * [1, 1, 0]) > 0]; j and DARKN.__setitem__(i, (min(j, key=lambda k: abs(k - i)), 1., 0.))
    # 문 두 짝: 하나는 활짝, 하나는 반쯤
    for e, a in ((-1, 250), (1, 118)):
        c, s = cos(radians(a)) , sin(radians(a)); hx, hy = e * w / 2, -ln / 2; dx, dy = (-e * c, -s) ; j0 = len(Q)
        box('contain', 0, 1.18, -.025, .025, .13, h - .15, .8)
        for zz in (.16, h - .25): box('contain', 0, 1.18, -.045, .045, zz, zz + .07, .5)
        for xx in (.32, .84): tube('steel', [(xx, -.055, .2), (xx, -.055, h - .2)], .016, 6)
        for i in range(j0, len(Q)): m, P, d, uv = Q[i]; Q[i] = (m, [np.array([hx + p[0] * dx - p[1] * dy, hy + p[0] * dy + p[1] * dx, p[2]]) for p in P], d, uv)
    c, s = cos(radians(r)), sin(radians(r))
    for i in range(i0, len(Q)): m, P, d, uv = Q[i]; Q[i] = (m, [np.array([p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2]]) for p in P], d, uv)


def put(n, x, y, z=0., r=0., s=1., rx=0., ry=0.): PROPS.append((n, x, y, z, r, s, rx, ry))
def dress():
    R = np.random.RandomState(8); P = put
    # 들머리: 책상과 공구, 드럼통
    P('metal_office_desk', -10.6, 4.4, r=92); P('metal_toolbox', -10.7, 3.9, .79, 70); P('metal_jerrycan', -9.4, 3.2, 0, 30); P('metal_jerrycan', -9.1, 3.6, 0, 80); P('korean_fire_extinguisher_01', -12.4, 9.2, 0, 90); P('hand_truck', -12.1, 11.2, 0, 96); P('metal_trash_can', 11.9, 9.4, 0, 20)
    P('Barrel_02', 9.2, 9.6, 0, 40); P('Barrel_01', 9.9, 10.0, 0, 200); P('barrel_03', 9.4, 10.5, 0, 100); P('Barrel_02', 10.5, 10.7, 0, 10)
    # 선반 줄
    for x, y0, n in ((-9.4, 13.4, 4), (-9.4, 22.6, 4), (-6.9, 13.4, 3), (10.4, 13.2, 2)):
        for i in range(n):
            y = y0 + i * 1.16; P('steel_frame_shelves_01', x, y, 0, 90 + R.uniform(-1.5, 1.5))
            for z in (.132, .642, 1.148, 1.652):
                for k in range(2):
                    if R.rand() < .52: q = R.choice(['cardboard_box_01', 'cardboard_box_01', 'plastic_crate_02', 'metal_toolbox']); P(q, x + R.uniform(-.03, .03), y - .27 + k * .54, z, 90 + R.uniform(-9, 9), .92 if q == 'cardboard_box_01' else 1)
    # 엄폐물: 콘크리트 방호벽
    for x, y, r in ((-1.9, 12.6, 4), (2.6, 17.4, -8), (-3.4, 24.4, 6), (4.4, 30.2, 12), (-.6, 38.6, -3), (.95, 38.7, 2)): P('concrete_road_barrier', x, y, 0, r)
    # 나무 상자 더미
    for x, y, z, r, q in ((4.4, 9.0, 0, 6, 'wooden_crate_02'), (5.05, 9.05, 0, 3, 'wooden_crate_02'), (4.7, 9.0, .46, 14, 'wooden_crate_02'), (-5.6, 18.6, 0, 88, 'wooden_crate_02'), (-5.6, 19.25, 0, 93, 'wooden_crate_02'), (-5.5, 18.9, .46, 100, 'wooden_crate_02'), (-5.7, 18.75, .92, 80, 'wooden_crate_01'), (.9, 22.4, 0, 20, 'old_military_crate'), (.9, 22.4, .30, 26, 'old_military_crate'), (.2, 22.9, 0, 100, 'old_military_crate'), (6.0, 31.6, 0, 91, 'wooden_crate_02'), (6.0, 32.3, 0, 86, 'wooden_crate_02'), (5.95, 32.0, .46, 95, 'wooden_crate_02'), (-7.6, 31.9, 0, 5, 'wooden_crate_01'), (-7.6, 31.9, .35, 12, 'wooden_crate_01'), (-2.6, 31.4, 0, 97, 'wooden_crate_02'), (-2.6, 32.0, 0, 85, 'wooden_crate_02')): P(q, x, y, z, r)
    # 받침 위의 짐
    for x, y, r, n in PAL:
        z = n * .144
        if n <= 2:
            for k in range(6): P('cardboard_box_01', x + ((k % 3) - 1) * .40 * cos(radians(r)) - ((k // 3) - .5) * .5 * sin(radians(r)) * .78, y + ((k % 3) - 1) * .40 * sin(radians(r)) + ((k // 3) - .5) * .5 * cos(radians(r)) * .78, z, r + R.uniform(-4, 4), .96)
            for k in range(3): P('cardboard_box_01', x + (k - 1) * .39 * cos(radians(r)), y + (k - 1) * .39 * sin(radians(r)), z + .327, r + R.uniform(-9, 9), .96)
    # 드럼통 무리
    for x, y, q in ((-10.9, 19.8, 'Barrel_01'), (-10.3, 20.2, 'barrel_03'), (-11.0, 20.6, 'Barrel_02'), (4.2, 26.9, 'Barrel_01'), (4.8, 27.3, 'Barrel_01'), (4.3, 27.6, 'barrel_03'), (-4.6, 34.4, 'Barrel_02'), (-4.1, 34.9, 'Barrel_01'), (11.6, 30.0, 'Barrel_02'), (11.9, 30.7, 'Barrel_01'), (-.4, 28.3, 'barrel_stove'), (12.2, 43.6, 'barrel_03'), (11.5, 43.9, 'Barrel_02')): P(q, x, y, 0, R.uniform(0, 360))
    P('Barrel_02', -2.2, 15.7, .245, 24, 1, 90); P('barrel_03', 7.0, 29.4, .315, 70, 1, 90)
    for x, y, z, r, a in ((-12.3, 28.4, 0, 0, 0), (-12.3, 28.4, .17, 40, 0), (-12.3, 28.4, .34, 80, 0), (-11.5, 28.9, 0, 10, 0), (7.6, 12.4, 0, 0, 0), (7.6, 12.4, .17, 50, 0)): P('old_tyre', x, y, z + .085, r, 1, 90)
    # 사무실 안
    P('metal_office_desk', 11.4, 22.4, 0, 90); P('worn_metal_rack', 12.5, 25.0, 0, 270); P('worn_metal_rack', 9.4, 20.5, 0, 0); P('cardboard_box_01', 11.5, 21.9, .79, 30); P('propane_tank', 7.6, 26.8, 0, 0); P('propane_tank', 8.0, 26.95, 0, 60)
    # 벽에 붙은 것
    P('utility_box_02', -12.62, 17.2, 0, 90); P('utility_box_01', 12.6, 17.4, 0, 270); P('power_box_01', -12.78, 26.4, 1.3, 90); P('power_box_01', 12.78, 7.2, 1.35, 270); P('power_box_01', 6.80, 26.9, 1.35, 270); P('security_camera_01', -12.73, 2.4, 3.0, 90); P('security_camera_01', 12.73, 31.0, 3.0, 270); P('industrial_wall_lamp', 6.9, 23.15, 2.35, 270); P('industrial_wall_lamp', -3.4, 45.9, 3.1, 180); P('industrial_wall_lamp', 3.4, 45.9, 3.1, 180); P('korean_fire_extinguisher_01', 6.6, 19.7, 0, 0)
    # 천장 등: 켜진 것과 꺼진 것
    for i, (x, y) in enumerate([(e * 4.4, 5 + 6 * k) for k in range(7) for e in (-1, 1)]): P('caged_hanging_light', x, y, 4.98, 90 + R.uniform(-6, 6)); i % 3 != 1 and LIGHTS.append(('lamp', [x, y, 5.0]))
    LIGHTS.append(('bulb', [10.0, 23.6, 2.75])); LIGHTS.append(('wall', [6.72, 23.15, 2.5])); LIGHTS.append(('wall', [-3.4, 45.6, 3.25])); LIGHTS.append(('wall', [3.4, 45.6, 3.25]))
    # 상자 조각과 깔린 것
    for x, y, r in ((-4.9, 10.6, 20), (7.8, 17.2, 130), (-8.1, 27.9, 60), (2.2, 36.4, 200), (-11.6, 14.6, 15), (.4, 6.9, 40)): P('plastic_crate_02', x, y, 0, r)
    P('wooden_crate_01', 12.2, 3.0, 0, 90); P('wooden_crate_01', 12.2, 3.0, .35, 84); P('cardboard_box_01', -6.4, 8.4, 0, 33); P('cardboard_box_01', -5.9, 8.8, 0, 120)


def fill():
    """폐창고 채우기: 기계, 엄폐물, 표지, 배선, 바닥의 때와 쓰레기"""
    import yardkit as K; q = np.random.RandomState(31); P = put
    K.conveyor(7.4, 3.6, 90, 6.4, .92); K.beams(-4.6, 4.9, 88, 4, 3, 4.6); K.press(11.7, 39.7, -90); K.lathe_(-12.2, 41.5, 90)
    # 왼쪽 벽(+x 를 본다), 오른쪽 벽(-x), 앞뒤 벽
    K.sign('safe1', -W, 5.0, 3.02, 0, 3.0, .12, 'steel'); K.sign('slogan', -W, 23.0, 3.02, 0, 4.8, .12, 'steel'); K.sign('safe2', -W, 35.0, 3.02, 0, 2.6, .12, 'steel'); K.sign('fork', -W, 11.0, 1.8, 0, .6); K.sign('helmet', -W, 11.9, 1.8, 0, .6); K.sign('p1', -W, 21.6, 1.6, 0, .55); K.sign('p3', -W, 22.4, 1.6, 0, .55); K.sign('p2', -W, 30.0, 1.6, 0, .55); K.sign('slow', -W, 33.4, 1.8, 0, .6); K.cabinet(-W, 7.0, 0); K.cabinet(-W, 40.2, 0, .6, .8, .2, 1.2, 'white', 'volt')
    K.sign('safe2', W, 11.0, 3.02, 180, 3.0, .12, 'steel'); K.sign('board', W, 5.0, 1.55, 180, 2.0, .02, 'steel'); K.sign('p2', W, 16.0, 1.6, 180, .55); K.sign('p1', W, 11.0, 1.6, 180, .55); K.sign('slogan', W, 41.0, 3.02, 180, 4.6, .12, 'steel'); K.sign('noent', W, 36.4, 1.8, 180, .55); K.sign('fire', W, 29.6, 1.8, 180, 1.0); K.cabinet(W, 31.4, 180)
    K.sign('d1', -6.6, L, 3.6, -90, 1.7, .12, 'steel'); K.sign('dock', 6.6, L, 3.4, -90, 2.2, .12, 'steel'); K.sign('auth', -4.6, L, 1.9, -90, .9); K.sign('fork', 4.7, L, 1.8, -90, .6); K.sign('name', 0, 0, 4.5, 90, 7.6, .05, 'steel'); K.sign('exit', 6.4, 0, 2.2, 90, .8); K.sign('safe1', -6.6, 0, 3.02, 90, 3.0, .12, 'steel')
    K.sign('wb', 7.0, 21.4, 1.6, 180, 1.3, .02, 'steel'); K.sign('p3', 7.14, 27.0, 1.6, 0, .5)
    # 배선: 등과 등 사이로 늘어진 전선, 벽을 타는 전선관
    for a, b, s in (((-4.4, 8, 6.0), (4.4, 8, 6.0), .5), ((-4.4, 20, 6.0), (4.4, 20, 6.0), .7), ((4.4, 32, 6.0), (-4.4, 32, 6.0), .45), ((-12.8, 26, 5.7), (-4.4, 26, 6.0), .6), ((4.4, 38, 6.0), (12.6, 38, 5.6), .5), ((4.4, 26, 6.0), (7.2, 25, 3.25), .15)): K.wire(a, b, s, .014, 10, 'trim')
    K.conduit([(-W + .03, 40.2, 2.1), (-W + .03, 40.2, 5.0), (-W + .05, 41.4, 5.0)], .025); K.conduit([(W - .03, 7.4, 1.9), (W - .03, 7.4, 5.4)], .025); K.conduit([(W - .03, 39.7, 5.6), (W - .03, 39.7, 2.7), (12.45, 39.7, 2.7)], .03)
    # 바닥의 때, 바퀴 자국, 쓰레기
    for n, x, y, r, w in (('oil1', 10.2, 38.8, 0, 1.7), ('oil2', -11.0, 41.6, 30, 1.5), ('oil1', 9.6, 11.4, 60, 2.0), ('oil2', -10.4, 21.0, 0, 1.6), ('oil1', 2.6, 12.0, 0, 1.3), ('oil2', -1.0, 34.6, 20, 1.9), ('skid', .8, 41.6, 86, 6.6), ('skid2', -2.0, 27.6, 95, 6.4), ('skid', 1.4, 11.6, 92, 6.0), ('bay', -3.4, 42.6, 0, 1.4), ('park', 3.4, 42.6, 0, 1.3), ('patch', -5.4, 40.2, 4, 3.2), ('lit', -11.4, 16.0, 0, 2.4), ('lit', 5.6, 28.8, 40, 2.2), ('lit', 11.2, 2.6, 100, 2.4), ('lit', -6.0, 32.6, 200, 2.4), ('lit', 10.2, 25.4, 10, 1.9), ('lit', -1.8, 6.4, 70, 2.2), ('grav', -11.6, 32.4, 0, 2.6), ('grav', 11.4, 44.2, 30, 2.6), ('leaf', -11.8, 44.6, 0, 2.4), ('leaf', 3.4, 44.8, 60, 2.8), ('leaf', 12.0, 36.2, 0, 2.0), ('leaf', -12.0, 9.4, 90, 2.0)): K.stain(n, x, y, r, w, z=.007, den=.2)
    for y in (4.6, 17.2, 28.6, 37.4): K.streak('rust%d' % (1 + int(y) % 2), -W, y, 1.72, 0, 2.6, 1.7, .012)
    for y in (3.4, 14.6, 32.6): K.streak('rust%d' % (1 + int(y) % 2), W, y, 1.72, 180, 2.6, 1.7, .012)
    for x, y, f, w in ((-W, 13.4, 0, 3.4), (-W, 26.8, 0, 3.0), (-W, 43.6, 0, 3.4), (W, 34.4, 180, 3.0), (W, 43.4, 180, 3.2), (-8.6, L, -90, 3.6), (8.8, L, -90, 3.4), (7.0, 25.6, 180, 1.6)): K.streak('damp', x, y, .60, f, w, 1.15)
    for x, y in ((-12.7, 43.6), (-12.6, 45.6), (12.7, 45.5), (12.6, 41.8), (3.5, 45.8), (-3.6, 45.7), (-12.7, 31.4), (12.6, 32.4), (-12.6, 19.0), (12.7, 13.0), (-3.2, 45.8), (.4, 45.85)): K.tuft(q, x, y, q.uniform(.7, 1.1))
    K.weeds(q, (-12.9, 45.92), (-3.4, 45.92), -1, (.14, .30), .7); K.weeds(q, (3.4, 45.92), (12.9, 45.92), -1, (.14, .30), .7); K.weeds(q, (-12.93, 38.4), (-12.93, 45.9), -1, (.12, .28), .6); K.card('ivy', -12.95, 44.6, 90, 2.2, 2.3)
    for x, y in ((12.2, 1.2), (11.6, .9), (-6.6, 45.0), (6.4, 28.4)): P('trashbag', x, y, 0, q.uniform(0, 360), q.uniform(.9, 1.1))
    for x, y, z, r in ((8.9, 6.2, 0, 86), (8.9, 6.2, .36, 80), (-7.2, 21.0, 0, 4), (3.6, 36.6, 0, 100)): P('plastic_container', x, y, z, r)
    P('wooden_ladder', -12.1, 35.4, 0, 100); P('garden_hose_wall_mounted_01', W - .13, 13.4, 1.0, 270); P('wall_clock', 9.9, 20.17, 2.1, 180); P('bench_vice_01', -10.6, 5.0, .79, 0); P('spray_paint_bottles', 11.4, 23.0, .79, 20); P('water_manhole_cover', -1.0, 24.6, -.045, 30)


def pack(size, dens, pad=2):
    """네모마다 빛 지도의 자리를 잡는다"""
    R = []
    for i, (m, P, den, uv) in enumerate(Q):
        a, b, c, d = P; w = max(np.linalg.norm(b - a), np.linalg.norm(c - d)); h = max(np.linalg.norm(d - a), np.linalg.norm(c - b)); R.append([max(2, round(w * dens * den)), max(2, round(h * dens * den)), i, False])
        if R[-1][1] > R[-1][0]: R[-1][0], R[-1][1], R[-1][3] = R[-1][1], R[-1][0], True
    R.sort(key=lambda r: (-r[1], -r[0])); x = y = 0; row = 0; at = {}
    for w, h, i, t in R:
        if x + w + pad > size: x = 0; y += row; row = 0
        at[i] = (x + pad / 2, y + pad / 2, w, h, t); x += w + pad; row = max(row, h + pad)
        if y + h + pad > size: return None
    return at


ROUND = dict(tankw=35, pipe=50, dark=35, block=35, white=35, steel=35)                               # 둥근 것(탱크, 관, 바퀴, 흄관)의 모난 면을 부드럽게: 이 각도보다 완만하게 꺾인 이웃 면끼리 법선을 섞는다
def soften(me):
    N, C = [], {}
    for i, (m, P, _, _) in enumerate(Q): n = np.cross(P[2] - P[0], P[3] - P[1]) if np.linalg.norm(P[2] - P[3]) > 1e-6 else np.cross(P[1] - P[0], P[2] - P[0]); N.append(n); m in ROUND and [C.setdefault((m, *np.round(p * 500).astype(int)), []).append(i) for p in P[:3 if np.linalg.norm(P[2] - P[3]) < 1e-6 else 4]]
    U = [n / (np.linalg.norm(n) + 1e-12) for n in N]; out = []
    for i, (m, P, _, _) in enumerate(Q):
        for p in P[:3 if np.linalg.norm(P[2] - P[3]) < 1e-6 else 4]:
            if m not in ROUND: out.append(U[i]); continue
            c = cos(radians(ROUND[m])); s = sum(N[j] for j in set(C[(m, *np.round(p * 500).astype(int))]) if U[j] @ U[i] > c); out.append(s / (np.linalg.norm(s) + 1e-12))
    F, k = {}, 0
    for G in FLATN: s = sum(N[i] for i in G); F.update({i: s / np.linalg.norm(s) for i in G})
    F.update({i: N[j] / np.linalg.norm(N[j]) * a + np.array([0, 0, b]) for i, (j, a, b) in DARKN.items()})
    for i, (_, P, _, _) in enumerate(Q):
        e = 3 if np.linalg.norm(P[2] - P[3]) < 1e-6 else 4
        if i in F: out[k:k + e] = [F[i]] * e
        k += e
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set([tuple(v) for v in out]); print('부드럽게', len(C))


def assemble(name, lib_path, out_path):
    zones = [['hall', -13, 13, 0, 46, 8.4]]; size = 2048; lo, hi = 4., 60.
    if name == 'yard': import yard; PAL.clear(); yard.building(); yard.dress(); zones = yard.ZONES; size = 4096
    else: building(); dress(); fill()
    print(name, '네모', len(Q), '소품', len(PROPS), '빛', len(LIGHTS), '빛 지도', size)
    for _ in range(14): mid = (lo + hi) / 2; lo, hi = (mid, hi) if pack(size, mid) else (lo, mid)
    at = pack(size, lo); print('빛 지도 1m 당 칸', round(lo, 1)); bpy.ops.wm.open_mainfile(filepath=lib_path); lib = {o.name: o for o in bpy.data.objects}
    V, F, MI, U0, U1 = [], [], [], [], []
    for i, (m, P, den, uv) in enumerate(Q):
        k = len(V); V += [tuple(p) for p in P]; tri = np.linalg.norm(P[2] - P[3]) < 1e-6; n = np.cross(P[1] - P[0], P[2] - P[0]); n = n / (np.linalg.norm(n) + 1e-9); a = P[1] - P[0]; e = a / np.linalg.norm(a); F.append((k, k + 1, k + 2) if tri else (k, k + 1, k + 2, k + 3)); MI.append(MATS.index(m)); ax = int(np.argmax(np.abs(n)))
        # 무늬 자리는 세상 좌표로: 이어지는 벽끼리 무늬가 맞는다. 각재는 길이 방향을 따른다
        big = m in ('floor', 'block', 'iron', 'plaster', 'shutter', 'ground', 'skyglass', 'road', 'yard', 'brick', 'plain', 'lino', 'ceil', 'roof', 'paintw', 'fence'); u = [(p[0], p[1]) if ax == 2 else (p[1], p[2]) if ax == 0 else (p[0], p[2]) for p in P] if big else [((p - P[0]) @ e + (i * .37) % 3, (p - P[0]) @ np.cross(n, e) + (i * .73) % 3) for p in P]
        if m == 'tankw' and ax == 0: u = [(p[1], p[2]) for p in P]                                 # 탱크 끝판은 조각마다 돌리지 않고 한 장으로
        if m == 'iron' and ax == 2: u = [(p[1], p[0]) for p in P]
        if uv is not None: x0_, y0_, x1_, y1_ = uv; u = [(a_ * 16, 16 - b_ * 16) for a_, b_ in (((x0_, y0_), (x1_, y0_), (x1_, y1_), (x0_, y1_)) if not tri else ((x0_, y0_), (x1_, y0_), ((x0_ + x1_) / 2, y1_)))]  # 그림 한 장에서 오려 쓰는 재질
        if big and not tri:                                                                        # 4mm 씩 겹쳐 이음매로 빛이 새지 않게
            ex, ey = P[1] - P[0], P[3] - P[0]; ex, ey = ex / np.linalg.norm(ex) * .004, ey / np.linalg.norm(ey) * .004; V[k:] = [tuple(p) for p in (P[0] - ex - ey, P[1] + ex - ey, P[2] + ex + ey, P[3] - ex + ey)]
        x, y, w, h, t = at[i]; c = [(x + .5, y + .5), (x + w - .5, y + .5), (x + w - .5, y + h - .5), (x + .5, y + h - .5)]; c = [c[0], c[3], c[2], c[1]] if t else c; c = [(p / size, q / size) for p, q in c]; r = 3 if tri else 4; U0 += u[:r]; U1 += c[:r]
    me_ = bpy.data.meshes.new('arch'); me_.from_pydata(V, [], F); o = bpy.data.objects.new('arch', me_); bpy.context.scene.collection.objects.link(o); o.data.materials.clear(); [o.data.materials.append(bpy.data.materials.new('ARC-' + m)) for m in MATS]; o.data.polygons.foreach_set('material_index', MI); a = o.data.uv_layers.new(name='UVMap'); a.data.foreach_set('uv', np.array(U0, np.float32).ravel()); a = o.data.uv_layers.new(name='LM'); a.data.foreach_set('uv', np.array(U1, np.float32).ravel())
    if name in ('yard', 'warehouse'): soften(o.data)
    for i, (n, x, y, z, r, s, rx, ry) in enumerate(PROPS):
        b = lib[n]; q = bpy.data.objects.new(f'P{i:03d}-{n}', b.data); bpy.context.scene.collection.objects.link(q); c = Matrix.Identity(4)
        if rx: hz = max(v[2] for v in b.bound_box); c = Matrix.Rotation(radians(rx), 4, 'X') @ Matrix.Translation((0, 0, -hz / 2))
        if n == 'old_tyre': c = Matrix.Rotation(radians(90), 4, 'X') @ Matrix.Translation((0, 0, -max(v[2] for v in b.bound_box) / 2))
        q.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(r), 4, 'Z') @ Matrix.Scale(s, 4) @ c
    for b in lib.values(): b.hide_render = True; b.hide_set(True); b.location = (0, 0, -500)
    bpy.context.scene['lights'] = json.dumps(LIGHTS); bpy.context.scene['props'] = json.dumps(PROPS); bpy.context.scene['zones'] = json.dumps(zones); bpy.context.scene['map'] = name; extra = dict(flood=json.dumps(yard.SEED), navk='[100, 200]') if name == 'yard' else {}; [bpy.context.scene.__setitem__(k, v) for k, v in extra.items()]; bpy.ops.wm.save_as_mainfile(filepath=out_path); print('삼각형', sum(len(p.vertices) - 2 for p in o.data.polygons), '+ 소품', sum(sum(len(p.vertices) - 2 for p in lib[n].data.polygons) for n, *_ in PROPS))


if __name__ == '__main__':
    import stage                                                                                    # 맵 파일이 같은 목록을 쓰도록 모듈로 부른다
    a = sys.argv[1:]; stage.assemble(a[0] if len(a) > 2 else 'warehouse', *a[-2:])
