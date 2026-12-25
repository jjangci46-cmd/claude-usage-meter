"""산업단지. 88 x 96m: 정문과 길, 큰 창고, 방이 있는 사무동, 컨테이너 야적장, 차고, 연료 탱크. stage.py 의 도구를 쓴다
python stage.py yard props.blend 출력.blend"""
import numpy as np; from math import sin, cos, pi, radians, hypot; import stage as S, yardkit as K; from stage import quad, box, beam, hbeam, tube, wall, contain, pallet, put; from yardsigns import uv
SEED = (1.8, 3.0)                                                                                   # 걸을 수 있는 땅을 여기서부터 번져 찾는다
X0, X1, Y0, Y1 = -44., 44., 0., 96.
# 반사 구역 [이름, x0, x1, y0, y1, 높이]: 안에 있으면 그 방의 반사를 쓴다. 첫 번째는 바깥
ZONES = [['out', X0, X1, Y0, Y1, 40], ['hall', -40, -16, 18, 58, 8.2], ['office', 16, 40, 14, 34, 3.2], ['garage', -14, 14, 74, 92, 5.5]]


def move(i0, l0, x, y, r=0):
    """지금까지 만든 것 중 i0 번째 뒤의 면과 l0 번째 뒤의 빛을 옮긴다"""
    c, s = cos(radians(r)), sin(radians(r)); T = lambda p: np.array([p[0] * c - p[1] * s + x, p[0] * s + p[1] * c + y, p[2]])
    for i in range(i0, len(S.Q)): m, P, d, uv = S.Q[i]; S.Q[i] = (m, [T(p) for p in P], d, uv)
    for i in range(l0, len(S.LIGHTS)): k, v = S.LIGHTS[i]; S.LIGHTS[i] = (k, [T(p).tolist() for p in v] if k == 'sky' else T(v).tolist())


def wall2(ml, mr, p0, p1, z0, z1, th, holes=(), jamb='steel', den=1., dr=None, top=None, out=(0, 0), both=(0, 0)):
    """두께가 있는 벽. p0→p1 의 왼쪽 면은 ml, 오른쪽 면은 mr. holes: (시작, 끝, 아래, 위)
    out: 오른쪽(바깥) 면만 양 끝으로 더 늘인다. 건물 모서리에서 바깥 면끼리 만나게. both: 두 면을 함께 늘이고 끝을 막는다. 칸막이의 꺾이는 끝에"""
    p0, p1 = np.array(p0, float), np.array(p1, float); n = np.linalg.norm(p1 - p0); d = (p1 - p0) / n; o = np.array([-d[1], d[0]]) * th / 2; q0, q1 = both; a, b = p0 + o - d * q0, p1 + o + d * q1; wall(ml, *a, *b, z0, z1, [(h[0] + q0, h[1] + q0, h[2], h[3]) for h in holes], den); e0, e1 = max(q0, out[0]), max(q1, out[1]); a, b = p1 - o + d * e1, p0 - o - d * e0; wall(mr, *a, *b, z0, z1, [(n + e1 - h[1], n + e1 - h[0], h[2], h[3]) for h in holes], dr or den); P = lambda s, e, z: (*(p0 + d * s + o * e), z)
    if q0: quad(ml, P(-q0, 1, z0), P(-q0, -1, z0), P(-q0, -1, z1), P(-q0, 1, z1), den=den)
    if q1: quad(ml, P(n + q1, -1, z0), P(n + q1, 1, z0), P(n + q1, 1, z1), P(n + q1, -1, z1), den=den)
    for s0, s1, h0, h1 in holes:
        quad(jamb, P(s0, -1, h0), P(s0, 1, h0), P(s0, 1, h1), P(s0, -1, h1), den=.5); quad(jamb, P(s1, 1, h0), P(s1, -1, h0), P(s1, -1, h1), P(s1, 1, h1), den=.5)
        if h1 < z1 - .01: quad(jamb, P(s0, -1, h1), P(s0, 1, h1), P(s1, 1, h1), P(s1, -1, h1), den=.5)
        if h0 > z0 + .01: quad(jamb, P(s0, 1, h0), P(s0, -1, h0), P(s1, -1, h0), P(s1, 1, h0), den=.5)
    if top: quad(top, P(-e0, 1, z1), P(-e0, -1, z1), P(n + e1, -1, z1), P(n + e1, 1, z1), den=.4)


def window(p0, p1, z0, z1, nx=3, nz=2, broken=0, frame='steel', light=True, inward=None):
    """창틀과 유리. inward: 빛이 들어오는 쪽 (x, y)"""
    a, b = np.array([*p0, 0.]), np.array([*p1, 0.]); d = b - a; L = np.linalg.norm(d); d /= L; P = lambda s, z: a + d * s + [0, 0, z]
    for z in (z0, z1): beam(frame, P(0, z), P(L, z), .06, .06, .5)
    for s in (0, L): beam(frame, P(s, z0), P(s, z1), .06, .06, .5, up=(d[1], -d[0], 0))
    for i in range(1, nx): beam(frame, P(L * i / nx, z0), P(L * i / nx, z1), .035, .045, .5, up=(d[1], -d[0], 0))
    for j in range(1, nz): z = z0 + (z1 - z0) * j / nz; beam(frame, P(0, z), P(L, z), .045, .035, .5)
    for i in range(nx):
        for j in range(nz):
            if broken and (i * 5 + j * 7 + int(a[1] * 3 + a[0])) % 7 < broken: continue
            quad('glass', P(L * i / nx, z0 + (z1 - z0) * j / nz), P(L * (i + 1) / nx, z0 + (z1 - z0) * j / nz), P(L * (i + 1) / nx, z0 + (z1 - z0) * (j + 1) / nz), P(L * i / nx, z0 + (z1 - z0) * (j + 1) / nz), den=.3)
    if light: q = [P(0, z0), P(L, z0), P(L, z1), P(0, z1)]; S.LIGHTS.append(('sky', [list(v) for v in q], inward and list(inward)) if False else ('sky', [list(v) for v in q]))


def tiles(m, x0, x1, y0, y1, holes=(), cell=11., z=0., den=1.):
    """바닥. holes 는 (x0, x1, y0, y1) 로 비워 둘 자리"""
    xs = sorted({x0, x1, *[v for h in holes for v in h[:2] if x0 < v < x1]}); ys = sorted({y0, y1, *[v for h in holes for v in h[2:] if y0 < v < y1]}); sp = lambda L: [v for a, b in zip(L[:-1], L[1:]) for v in np.linspace(a, b, max(1, int(np.ceil((b - a) / cell))) + 1)[:-1]] + [L[-1]]; xs, ys = sp(xs), sp(ys)
    for a, b in zip(xs[:-1], xs[1:]):
        for c, d in zip(ys[:-1], ys[1:]):
            mx, my = (a + b) / 2, (c + d) / 2
            if any(h[0] < mx < h[1] and h[2] < my < h[3] for h in holes): continue
            quad(m, (a, c, z), (b, c, z), (b, d, z), (a, d, z), den=den)


def hall():
    """큰 창고 24 x 40. 앞뒤와 오른쪽에 큰 문, 지붕 채광창"""
    i0, l0 = len(S.Q), len(S.LIGHTS); w, l, h, rh = 12., 40., 6.2, 8.2; bay = [2 + 6 * i for i in range(7)]; th = .16
    dE = [(9.0, 13.4, 0, 4.2), (27.0, 31.4, 0, 4.2)]; dS = [(3.0, 7.4, 0, 4.2), (17.6, 18.8, 0, 2.2)]; dN = [(12 - 2.2, 12 + 2.2, 0, 4.2)]; win = [(b + 1., b + 5., 3.6, 5.2) for b in bay[:-1]]
    split = lambda H, z0, z1: [(a, b, max(c, z0), min(d, z1)) for a, b, c, d in H if c < z1 and d > z0]; rv = lambda H, n: [(n - b, n - a, c, d) for a, b, c, d in H]
    def side(p0, p1, H):
        n = hypot(p1[0] - p0[0], p1[1] - p0[1]); t2 = (th / 2, th / 2); zt = h + (.07 if p0[0] == p1[0] else 0); wall2('block', 'block', p0, p1, 0, 2.6, th, split(H, 0, 2.6), out=t2); wall2('iron', 'iron', p0, p1, 2.6, zt, th, split(H, 2.6, h), den=.8, out=t2)
    side((-w, l), (-w, 0), [(l - b, l - a, c, d) for a, b, c, d in win]); side((w, 0), (w, l), dE + win[:1] + win[3:4] + win[5:]); side((-w, 0), (w, 0), dS); side((w, l), (-w, l), rv(dN, 24.))
    for y0, e in ((0, -1), (l, 1)):                                                                 # 박공
        g = lambda y, x: ((-x, y, h), (x, y, h), (0, y, rh)); a, b, c = g(y0 + e * th / 2, w + th / 2); quad('iron', *((a, b, c, c) if e < 0 else (b, a, c, c)), den=.5); a, b, c = g(y0 - e * th / 2, w); quad('iron', *((b, a, c, c) if e < 0 else (a, b, c, c)), den=.5)
    for a, b, c, d in win: window((-w, a), (-w, b), c, d, 5, 2, 2)
    for a, b, c, d in win[:1] + win[3:4] + win[5:]: window((w, a), (w, b), c, d, 5, 2, 2)
    tiles('floor', -w, w, 0, l, cell=10., den=1.)
    for e in (-1, 1):
        P = lambda t, y, up=0.: (e * (w + .35 * (1 - t)) * (1 - t), y, h + (rh - h) * t + up); X = [0, .34, .74, 1]; Y = [-.22]                    # 지붕은 박공벽보다 조금 튀어나온다
        for b in bay[:-1]: Y += [b + 2.2, b + 3.8]
        Y += [l + .22]
        for i, (a, b) in enumerate(zip(Y[:-1], Y[1:])):
            for t0, t1 in zip(X[:-1], X[1:]):
                sky = i % 2 == 1 and t0 == .34; q = [P(t0, a), P(t0, b), P(t1, b), P(t1, a)]; q = q[::-1] if e > 0 else q; quad('skyglass' if sky else 'iron', *q, den=.7)
                if sky: S.LIGHTS.append(('sky', [list(v) for v in q]))
                else: q = [P(t0, a, .07), P(t0, b, .07), P(t1, b, .07), P(t1, a, .07)]; quad('iron', *(q if e > 0 else q[::-1]), den=.3)
        for t, s in ((0, 1), (1, -1)):                                                              # 지붕 두 겹 사이의 처마와 옆구리를 막는다
            q = [P(t, -.22), P(t, l + .22), P(t, l + .22, .07), P(t, -.22, .07)]; t < 1 and quad('iron', *(q if e * s > 0 else q[::-1]), den=.3)
        for yy, s in ((-.22, 1), (l + .22, -1)): q = [P(1, yy), P(0, yy), P(0, yy, .07), P(1, yy, .07)]; quad('iron', *(q if e * s > 0 else q[::-1]), den=.3)
    for y in bay:
        for e in (-1, 1): x = e * (w - .22); hbeam('steel', (x, y, 0), (x, y, h), .20, .26, den=.7, up=(1, 0, 0)); beam('steel', (x, y, h - 1.), (e * (w - 1.4), y, h - .05), .09, .09)
        z = h - .08; hbeam('steel', (-w, y, z), (w, y, z), .14, .16, den=.35)
        for e in (-1, 1):
            hbeam('steel', (e * w, y, h + .04), (0, y, rh - .12), .14, .16, den=.35); N = 5
            for i in range(N): x0, x1 = w * i / N, w * (i + 1) / N; g = lambda x: rh - .14 - (rh - h - .16) * x / w; beam('steel', (e * x0, y, z), (e * x0, y, g(x0)), .06, .06, .3, up=(1, 0, 0)); beam('steel', (e * x0, y, g(x0)), (e * x1, y, z), .06, .06, .3) if g(x0) - z > .3 else None
    for e in (-1, 1):
        for t in (.06, .33, .75, .98): beam('steel', (e * w * (1 - t), 0, h + (rh - h) * t - .07), (e * w * (1 - t), l, h + (rh - h) * t - .07), .06, .12, .3)
    for x, y in ((-3.5, 14), (3.5, 14), (-3.5, 26), (3.5, 26)): hbeam('steel', (x, y, 0), (x, y, h - .16), .20, .22, den=.9, up=(1, 0, 0)); box('trim', x - .24, x + .24, y - .24, y + .24, 0, .42, .8)
    tube('pipe', [(-w + .4, 0, 5.4), (-w + .4, l, 5.4)], .10, 12); tube('pipe', [(w - .4, 0, 5.7), (w - .4, l, 5.7)], .07, 10)
    # 큰 미닫이문은 옆으로 밀어 둔 채
    for a, b, c, d in dE: box('contain', w + .12, w + .20, b + .1, b + 4.4, .06, d + .1, .5); box('steel', w + .12, w + .20, a - .3, b + 4.6, d + .15, d + .25, .4)
    box('contain', -2.1, 2.2, -.22, -.14, .06, 4.3, .5); box('steel', -9.3, 2.4, -.22, -.14, 4.35, 4.45, .4)
    # 안쪽 칸막이 사무실
    wall2('plaster', 'plaster', (-w, 31), (-5.5, 31), 0, 2.9, .14, [(3.6, 4.7, 0, 2.15), (1.0, 3.0, 1.0, 2.1)], both=(0, .07)); wall2('plaster', 'plaster', (-5.5, 31.07), (-5.5, 40), 0, 2.9, .14, [(3.93, 5.03, 0, 2.15)]); box('plaster', -w, -5.4, 30.9, 40, 2.9, 3.02, .6)
    for x, y in ((-5, 6), (5, 6), (-5, 18), (5, 18), (5, 30), (-1, 34)): S.LIGHTS.append(('lamp', [x, y, 5.0])); PUT.append(('caged_hanging_light', x, y, 4.98, 90, 1))
    S.LIGHTS.append(('bulb', [-8.6, 35.5, 2.6])); move(i0, l0, -28, 18)


PUT = []
def office():
    """벽돌 사무동 24 x 20. 가운데 복도와 방 여섯"""
    i0, l0 = len(S.Q), len(S.LIGHTS); w, l, h = 24., 20., 3.1; T = .24; t = .14; win = (.95, 2.25)
    fy = [(2.0, 4.4, *win), (6.4, 8.8, *win), (12.6, 15.0, *win), (17.0, 19.4, *win)]; W = lambda L: [(a, b, *win) for a, b in L]
    # 바깥벽: 왼쪽 면이 안, 오른쪽 면이 밖이 되게 시계 반대 방향으로 돈다
    sw = [(2., 4.6, *win), (6.4, 9., *win), (15., 17.6, *win), (19.4, 22., *win), (11.2, 12.8, 0, 2.3)]; nw = [(2., 4.6, *win), (6.4, 9., *win), (15., 17.6, *win), (19.4, 22., *win), (11.2, 12.8, 0, 2.3)]; ew = [(2., 4.4, *win), (5.6, 7.4, *win), (12.6, 15., *win), (16.4, 18.2, *win)]; ww = [(2., 4.4, *win), (5.6, 7.4, *win), (9.3, 10.7, 0, 2.3), (12.6, 15., *win), (16.4, 18.2, *win)]
    wall2('plain', 'brick', (0, 0), (w, 0), 0, h, T, sw, 'trim', dr=.8, out=(T / 2, T / 2)); wall2('plain', 'brick', (w, 0), (w, l), 0, h, T, ew, 'trim', dr=.8, out=(T / 2, T / 2)); wall2('plain', 'brick', (w, l), (0, l), 0, h, T, nw, 'trim', dr=.8, out=(T / 2, T / 2)); wall2('plain', 'brick', (0, l), (0, 0), 0, h, T, [(l - b, l - a, c, d) for a, b, c, d in ww], 'trim', dr=.8, out=(T / 2, T / 2))
    for a, b, c, d in sw[:4]: window((a, 0), (b, 0), c, d, 2, 1, 2 if a > 15 else 0)
    for a, b, c, d in nw[:4]: window((w - a, l), (w - b, l), c, d, 2, 1, 2 if a < 5 else 0)
    for a, b, c, d in ew: window((w, a), (w, b), c, d, 2, 1, 1)
    for a, b, c, d in ww:
        if c > 0: window((0, a), (0, b), c, d, 2, 1, 1)
    for a, b in ((11.2, 12.8),): S.LIGHTS.append(('sky', [[a, 0, 0.02], [b, 0, .02], [b, 0, 2.3], [a, 0, 2.3]])); S.LIGHTS.append(('sky', [[a, l, 0.02], [b, l, .02], [b, l, 2.3], [a, l, 2.3]]))
    S.LIGHTS.append(('sky', [[0, 9.3, .02], [0, 10.7, .02], [0, 10.7, 2.3], [0, 9.3, 2.3]]))
    # 복도: 서쪽 문에서 동쪽으로, 남북 문 사이의 가로 복도
    D = lambda *L: [(a, a + 1.05, 0, 2.12) for a in L]; y1, y2 = 8.8, 11.2; wall2('plain', 'plain', (0, y1), (10.9, y1), 0, h, t, D(3.2, 7.8), 'door', both=(0, t / 2)); wall2('plain', 'plain', (13.1, y1), (w, y1), 0, h, t, D(2.0, 7.4), 'door', both=(t / 2, 0)); wall2('plain', 'plain', (0, y2), (10.9, y2), 0, h, t, D(1.6, 7.6), 'door', both=(0, t / 2)); wall2('plain', 'plain', (13.1, y2), (w, y2), 0, h, t, D(1.2) + [(6.4, 9.4, 1., 2.1)], 'door', both=(t / 2, 0))
    for x in (10.9, 13.1): wall2('plain', 'plain', (x, 0), (x, y1 - t / 2), 0, h, t, D(3.6) if x < 12 else [], 'door'); wall2('plain', 'plain', (x, y2 + t / 2), (x, l), 0, h, t, D(4.4) if x > 12 else [], 'door')
    wall2('plain', 'plain', (5.6, 0), (5.6, y1), 0, h, t, D(4.0), 'door'); wall2('plain', 'plain', (18.4, 0), (18.4, y1), 0, h, t, D(1.0), 'door'); wall2('plain', 'plain', (5.4, y2), (5.4, l), 0, h, t, [], 'door'); wall2('plain', 'plain', (18.8, y2), (18.8, l), 0, h, t, D(5.6), 'door')
    tiles('lino', 0, w, 0, l, cell=8., den=.95); quad('ceil', (0, l, h), (w, l, h), (w, 0, h), (0, 0, h), den=.8)
    # 지붕: 난간과 실외기
    quad('roof', (0, 0, h + .3), (w, 0, h + .3), (w, l, h + .3), (0, l, h + .3), den=.35); [box('trim', *q, h, h + .75, .4) for q in ((-.14, w + .14, -.14, .10), (-.14, w + .14, l - .10, l + .14), (-.14, .10, .1, l - .1), (w - .10, w + .14, .1, l - .1))]
    for x, y in ((5, 5), (8, 5), (18, 14)): box('shutter', x, x + 1.5, y, y + .9, h + .4, h + 1.7, .5)
    for x, y in ((2.8, 4.4), (8.2, 4.4), (15.7, 4.4), (21.2, 4.4), (2.7, 15.6), (8.1, 15.6), (16, 15.6), (21.4, 15.6), (5, 10), (12, 10), (19, 10), (12, 3.5), (12, 16.5)):
        box('white', x - .6, x + .6, y - .15, y + .15, h - .05, h, .5, 't'); on = (int(x * 3) + int(y)) % 4 != 0
        if on: quad('lampglow', (x - .56, y + .11, h - .055), (x + .56, y + .11, h - .055), (x + .56, y - .11, h - .055), (x - .56, y - .11, h - .055), den=.3); S.LIGHTS.append(('tube', [x, y, h - .12]))
    for (x, y, r) in ((0.0, 9.3, 118), (11.2, 0.0, 70), (12.8, 20.0, 250), (13.1, 15.6, 20)):          # 열려 있는 문짝
        c, s = cos(radians(r)), sin(radians(r)); j0 = len(S.Q); box('door', 0, 1.35 if x == 0 or y in (0, 20) else 1.0, -.022, .022, .01, 2.1, .7); move(j0, len(S.LIGHTS), x, y, r)
    move(i0, l0, 16, 14)


def garage():
    """차고 28 x 18. 앞이 트인 셋, 뒤는 작업대"""
    i0, l0 = len(S.Q), len(S.LIGHTS); w, l, h = 28., 18., 5.2; T = .2; fr = [(1.4, 8.6, 0, 4.3), (10.4, 17.6, 0, 4.3), (19.4, 26.6, 0, 4.3)]
    wall2('paintw', 'block', (0, 0), (w, 0), 0, h, T, fr, 'trim', out=(T / 2, T / 2)); wall2('paintw', 'block', (w, 0), (w, l), 0, h, T, [(12., 13.2, 0, 2.2)], 'steel', out=(T / 2, T / 2)); wall2('paintw', 'block', (w, l), (0, l), 0, h, T, [(3., 6., 2.6, 3.9), (9., 12., 2.6, 3.9), (16., 19., 2.6, 3.9), (22., 25., 2.6, 3.9)], 'trim', out=(T / 2, T / 2)); wall2('paintw', 'block', (0, l), (0, 0), 0, h, T, [(4.8, 6., 0, 2.2)], 'steel', out=(T / 2, T / 2))
    for a in (3., 9., 16., 22.): window((w - a, l), (w - a - 3, l), 2.6, 3.9, 4, 2, 2)
    for a, b, c, d in fr: S.LIGHTS.append(('sky', [[a, 0, .02], [b, 0, .02], [b, 0, d], [a, 0, d]]))
    tiles('floor', 0, w, 0, l, cell=10., den=1.); quad('iron', (0, l, h), (w, l, h), (w, 0, h), (0, 0, h), den=.6); quad('roof', (-.3, -.3, h + .3), (w + .3, -.3, h + .3), (w + .3, l + .3, h + .3), (-.3, l + .3, h + .3), den=.3); [box('trim', *q, h, h + .55, .4) for q in ((-.3, w + .3, -.35, -.10), (-.3, w + .3, l + .10, l + .35), (-.35, -.10, -.1, l + .1), (w + .10, w + .35, -.1, l + .1))]
    # 말아 올린 셔터: 하나는 반쯤 내려와 있다
    for k, (a, b, c, d) in enumerate(fr): box('steel', a - .1, b + .1, .12, .55, d - .05, d + .42, .5); dz = (.35, 2.1, .2)[k]; quad('shutter', (b, .16, d - dz), (a, .16, d - dz), (a, .16, d), (b, .16, d), den=.6); quad('shutter', (a, .14, d - dz), (b, .14, d - dz), (b, .14, d), (a, .14, d), den=.6); box('steel', a + .02, b - .02, .125, .175, d - dz - .05, d - dz + .03, .5)
    for x in (9.5, 18.5): hbeam('steel', (x, 9, 0), (x, 9, h), .2, .24, den=.7, up=(1, 0, 0)); hbeam('steel', (x, 0, h - .14), (x, l, h - .14), .16, .24, den=.35)
    for y in (3, 9, 15): hbeam('steel', (0, y, h - .3), (w, y, h - .3), .12, .16, den=.3)
    for a in (3.2, 12.2): box('dark', a, a + .9, 4, 9.4, -.0, .012, .5, 'b')                          # 정비 구덩이 덮개
    for x, y in ((5, 5), (14, 5), (23, 5), (5, 13), (14, 13), (23, 13)): S.LIGHTS.append(('lamp', [x, y, 4.3])); PUT.append(('caged_hanging_light', x, y, 4.28, 0, 2))
    move(i0, l0, -14, 74)


def tank(x, y, L, r):
    """옆으로 누운 연료 탱크"""
    i0 = len(S.Q); n = 32; A = [2 * pi * i / n for i in range(n)]; z = r + .7
    for i in range(n):
        a, b = A[i], A[(i + 1) % n]; p = lambda t, s: (s, r * cos(t), z + r * sin(t)); quad('tankw', p(a, L / 2), p(a, -L / 2), p(b, -L / 2), p(b, L / 2), den=.45)
        for e in (-1, 1): c = (e * (L / 2 + r * .28), 0, z); q = [p(a, e * L / 2), p(b, e * L / 2), c, c]; quad('tankw', *(q if e > 0 else [q[1], q[0], c, c]), den=.45)
    for s in (-L * .32, L * .32): box('trim', s - .18, s + .18, -r * .8, r * .8, 0, .75 + r * .25, .6)
    tube('pipe', [(L * .2, 0, z + r), (L * .2, 0, z + r + .4), (L * .2, r + .5, z + r + .4), (L * .2, r + .5, .5)], .05, 8); beam('steel', (-L * .4, r * .7, 0), (-L * .4, r * .25, z + r), .05, .05, .4); move(i0, len(S.LIGHTS), x, y, 0)


def lamp_post(x, y, r):
    """공장 마당의 조명 기둥 6m"""
    i0, l0 = len(S.Q), len(S.LIGHTS); box('trim', -.25, .25, -.25, .25, 0, .35, .6); tube('pipe', [(0, 0, .35), (0, 0, 6.0)], .075, 10, .35); beam('steel', (0, 0, 5.92), (1.35, 0, 6.12), .07, .07, .4); box('steel', 1.05, 1.75, -.17, .17, 6.06, 6.20, .6); quad('floodglow', (1.12, .13, 6.055), (1.68, .13, 6.055), (1.68, -.13, 6.055), (1.12, -.13, 6.055), den=.3); box('steel', -.14, .14, -.20, -.07, 1.2, 1.65, .5); S.LIGHTS.append(('flood', [1.4, 0, 5.98])); move(i0, l0, x, y, r)


def building():
    hall(); office(); garage(); H = [(-40, -16, 18, 58), (16, 40, 14, 34), (-14, 14, 74, 92)]
    # 땅: 가운데 길은 아스팔트, 나머지는 거친 포장
    road = [(-5, 5, Y0, 66), (-44, 44, 62, 72)]; tiles('road', -5, 5, Y0 - 6, 62, cell=11, den=.62); tiles('road', X0, X1, 62, 72, cell=11, den=.62); tiles('yard', X0, X1, Y0, Y1, H + [(-5, 5, Y0, 62), (X0, X1, 62, 72)], cell=11, den=.6); tiles('yard', -14, 14, 92, 92.01, cell=20) if False else None
    for x in (-5, 5): [box('trim', x - .09, x + .09, a, b, 0, .12, .5) for a, b in ((0, 16), (17.5, 24), (33, 44), (51, 61.8))]
    # 담장과 정문
    for a, b in (((X0, Y0), (-5.6, Y0)), ((5.6, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))): wall2('fence', 'fence', a, b, 0, 3., .22, den=.55, top='trim', out=(.11 if abs(a[0]) > 6 else 0, .11 if abs(b[0]) > 6 else 0))
    for x in (-5.6, 5.6): box('block', x - .35, x + .35, -.35, .35, 0, 3.5, .8); box('trim', x - .42, x + .42, -.42, .42, 3.5, 3.66, .6)
    for e in (-1, 1):                                                                                # 닫힌 쇠창살 문
        for i in range(24): x = e * (.15 + i * .215); beam('steel', (x, 0, .12), (x, 0, 2.7), .03, .03, .35, up=(0, 1, 0))
        for z in (.15, 1.4, 2.6): beam('steel', (e * .1, 0, z), (e * 5.25, 0, z), .05, .06, .4)
    # 경비실
    i0, l0 = len(S.Q), len(S.LIGHTS); wall2('plain', 'white', (0, 0), (3, 0), 0, 2.6, .12, [(.5, 2.5, 1., 2.1)], 'steel', out=(.06, .06)); wall2('plain', 'white', (3, 0), (3, 3), 0, 2.6, .12, [(.5, 2.5, 1., 2.1)], 'steel', out=(.06, .06)); wall2('plain', 'white', (3, 3), (0, 3), 0, 2.6, .12, [(.9, 2.1, 0, 2.1)], 'steel', out=(.06, .06)); wall2('plain', 'white', (0, 3), (0, 0), 0, 2.6, .12, [(.5, 2.5, 1., 2.1)], 'steel', out=(.06, .06)); box('trim', -.4, 3.4, -.4, 3.4, 2.6, 2.75, .5); tiles('lino', 0, 3, 0, 3, z=.02); S.LIGHTS.append(('bulb', [1.5, 1.5, 2.45])); move(i0, l0, 6.6, 2.2)
    # 컨테이너 야적장: 골목이 생기게 놓고, 몇은 두 층
    for x, y, r, z in ((14, 44, 0, 0), (17.2, 44.4, 0, 0), (17.2, 44.4, 0, 1), (24.5, 42.4, 90, 0), (31.5, 42.4, 90, 0), (31.4, 42.6, 90, 1), (38.6, 45.5, 0, 0), (14, 53, 0, 0), (22, 49.6, 0, 0), (22, 49.6, 0, 1), (25.2, 50.4, 0, 0), (32.5, 50, 90, 0), (39, 54.4, 0, 0), (39, 54.4, 0, 1), (31, 56.4, 90, 0), (20, 58, 90, 0), (-22, 66.8 + 20, 0, 0)): box_c(x, y, r, z)
    # 연료 탱크와 둑
    for y in (76.6, 81.9, 87.2): tank(-31.8, y, 7.8, 1.45)
    for x0, x1, y0, y1 in ((-38, -33, 73.4, 73.6), (-31.4, -25.5, 73.4, 73.6), (-25.6, -25.4, 73.6, 79.), (-25.6, -25.4, 80.6, 90.4), (-38.1, -37.9, 73.6, 90.4), (-38, -32, 90.4, 90.6), (-30.4, -25.5, 90.4, 90.6)): box('block', x0, x1, y0, y1, 0, .85, .7); box('trim', x0 - .02, x1 + .02, y0 - .02, y1 + .02, .85, .90, .5)
    # 관 받침대: 창고에서 탱크로
    for y in (60.5, 66, 71.5): hbeam('steel', (-33.5, y, 0), (-33.5, y, 4.6), .16, .16, den=.5, up=(1, 0, 0)); hbeam('steel', (-30.5, y, 0), (-30.5, y, 4.6), .16, .16, den=.5, up=(1, 0, 0)); hbeam('steel', (-33.8, y, 4.7), (-30.2, y, 4.7), .14, .16, den=.4)
    for i, x in enumerate((-33.1, -32.5, -31.9, -31.2)): tube('pipe', [(x, 58, 4.9), (x, 76, 4.9), (x, 76, 3.2)], (.12, .08, .08, .05)[i], 10)
    # 모래주머니 대신 콘크리트 블록 초소
    for x, y, r in ((-9, 40, 0), (10, 26, 90), (9, 68, 0), (-20, 68.5, 0)):
        i0 = len(S.Q)
        for i in range(4): box('trim', -1.6 + i * .82, -.84 + i * .82, -.3, .3, 0, .62, .9); i < 3 and box('trim', -1.2 + i * .82, -.44 + i * .82, -.28, .28, .63, 1.24, .9)
        move(i0, len(S.LIGHTS), x, y, r)
    for x, y, r in ((-7.4, 8, 0), (7.4, 22, 180), (-7.4, 36, 0), (7.4, 48, 180), (-10, 64, 0), (12, 71, 180), (28, 37, 90), (-42, 62, 0), (42, 64, 180), (-20, 94, 270), (22, 82, 180)): lamp_post(x, y, r)
    for a, b, c in ((-15.8, 29, 4.6), (-15.8, 47, 4.6), (15.8, 24, 2.8), (-10, 73.7, 4.8), (0, 73.7, 4.8), (10, 73.7, 4.8), (28, 34.3, 2.8)): S.LIGHTS.append(('wall', [a, b, c]))
    for x, y, r, n in ((-20, 30, 5, 1), (-33, 36, 88, 3), (-24, 47, -8, 2), (-8, 58, 10, 1), (9, 38, 4, 2), (27.9, 50.3, 6, 1), (36, 60, 80, 4), (4, 84, 0, 1), (20, 76, 12, 3), (-36, 24, 90, 5)): S.PAL.append((x, y, r, n)); pallet(x, y, r, n)
    fill()

def fill():
    """빈 데 채우기: 엄폐물, 표지, 얼룩, 풀, 담 너머. 길이 셋 이상으로 갈리고, 낮은 것은 뛰어넘을 수 있다(1.34m 까지)"""
    q = np.random.RandomState(29); hx, hy = -28, 18
    # ── 큰 엄폐물 ──
    for a in ((-1.9, 16.4, 94), (22.4, 64.7, 2)): d = K.trailer(*a); i0 = len(S.Q); box_c(0, 0, 90, 0); K.place(i0, a[0] + .55 * cos(radians(a[2])), a[1] + .55 * sin(radians(a[2])), a[2], d)
    K.trailer(2.3, 52.2, 92, 'coil'); K.culverts(-13.0, 45.2, 90, 2); K.culverts(-22.6, 63.8, 4, 2); K.culverts(-38.6, 11.6, 88, 3); K.culverts(33.6, 86.6, 24, 2, top=False)
    K.beams(-8.7, 23.6, 91, 5, 3); K.beams(-30.6, 9.6, 3, 5, 3, 5.6); K.beams(41.2, 78.6, 90, 4, 3, 5.6); K.beams(9.6, 57.2, 88, 4, 3, 4.8); K.skip(q, 18.2, 88.4, 8); K.skip(q, 28.6, 90.4, 92, 'containr'); K.skip(q, -17.6, 78.6, 91, 'contain')
    K.shelter(-20.2, 3.4, 180); K.gantry(10.4, 42.3, 51.2); [K.bump(-4.9, 4.9, y) for y in (9.2, 34.6)]; K.bump(-15, -5.1, 14.6)
    # 변전 상자와 울타리
    i0 = len(S.Q); box('white', -1.1, 1.1, -.6, .6, .15, 2.0, .6); box('trim', -1.4, 1.4, -.9, .9, 0, .15, .5); [K.louver(-.55 + k * 1.1, -.6, 1.45, -90, .7, .5) for k in (0, 1)]; K.sign('volt', 0, -.6, 1.35, -90, .5, .01); K.place(i0, 38.6, 92.6, 0); i0 = len(S.Q); box('containg', -.7, .7, -.45, .45, .12, 1.7, .6); box('trim', -.9, .9, -.65, .65, 0, .12, .5); K.sign('auth', 0, -.45, 1.25, -90, .9, .01); K.place(i0, 14.9, 37.2, 90)
    # ── 화단 ──
    for b in ((17.2, 26.4, 12.2, 13.5), (29.6, 39.4, 12.2, 13.5), (14.2, 15.5, 15.6, 22.4), (14.2, 15.5, 25.8, 33.2)): K.planter(q, *b)
    for x in (21.0, 22.5, 24.0): tube('pipe', [(x, 10.4, 0), (x, 10.4, 7.4)], .045, 8, .15); box('trim', x - .22, x + .22, 10.18, 10.62, 0, .30, .4)
    for x, n in ((21.0, 'safe1'), (22.5, 'slow'), (24.0, 'safe2')):                                 # 깃발은 바람에 조금 물결친다
        A = uv('ysign', 'safe1' if n == 'slow' else n); N = 5
        for i in range(N): f = lambda t: (x + .05 + 1.35 * t, 10.4 + .10 * sin(t * 6. + x)); p, r = f(i / N), f((i + 1) / N); g = (A[0] + (A[2] - A[0]) * i / N, A[1], A[0] + (A[2] - A[0]) * (i + 1) / N, A[3]); z0, z1 = 6.85 - .10 * i / N, 7.32 - .10 * i / N; quad('ysign', (*p, z0), (*r, z0), (*r, z1), (*p, z1), den=.15, uv=g); quad('ysign', (*r, z0), (*p, z0), (*p, z1), (*r, z1), den=.15, uv=(g[2], g[1], g[0], g[3]))
    # ── 창고 안: 하역 단, 컨베이어, 기계 ──
    K.dock(-31.6, -25.4, 18.09, 22.4, .60, [('x0', 20.2, 1.8), ('x1', 20.2, 1.8)]); K.conveyor(-30.4, 22.5, 90, 8.0, .92); K.press(-38.1, 41.4, 90); K.press(-38.1, 45.0, 90); K.lathe_(-17.6, 25.2, 90); K.lathe_(-17.6, 55.2, 90)
    for x, y, r, w in ((-28.5, 22.42, 0, 5.6),): quad('ysign', (x + w / 2, y, .42), (x - w / 2, y, .42), (x - w / 2, y, .56), (x + w / 2, y, .56), den=.3, uv=uv('ysign', 'haz'))
    # ── 건물 겉 ──
    for a, b in (((-40.32, 17.8), (-40.32, 58.2)), ((-15.68, 17.8), (-15.68, 58.2))): K.gutter(a, b, 6.16)
    [K.downpipe(-15.92, y, 0, 6.1) for y in (18.5, 36.1, 44.3, 57.5)]; [K.downpipe(-40.08, y, 180, 6.1) for y in (18.5, 31, 44, 57.5)]; [K.ventilator(-28, y, 8.27, 1.25) for y in (22.2, 34.2, 41.8, 53.8)]
    K.sign('name', -15.92, 38.6, 5.71, 0, 6.9, .05, 'steel'); K.sign('d1', -15.92, 19.8, 4.4, 0, 1.5, .03, 'steel'); K.sign('d1', -36.6, 17.92, 5.05, -90, 1.4, .03, 'steel'); K.sign('safe1', -23.3, 17.92, 4.75, -90, 4.0, .04, 'steel'); K.streak('h1', -15.80, 51.6, 2.2, 0, 2.6); K.streak('h1', -15.80, 33.6, 2.2, 0, 2.6); K.sign('fork', -15.92, 26.2, 2.1, 0, .6); K.sign('slow', -15.92, 44.4, 2.1, 0, .6); K.sign('noent', -20.6, 17.92, 1.8, -90, .5); K.sign('dock', -31.6, 58.08, 2.4, 90, 1.5, .03, 'steel'); K.sign('d1', -31.6, 58.08, 4.9, 90, 1.4, .03, 'steel'); K.cabinet(-15.92, 38.2, 0); K.cabinet(-32.0, 17.92, -90)
    [K.louver(-40.08, y, 2.0, 180, 1.1, .8) for y in (24, 48)]; [K.louver(x, 17.92, 6.6, -90, 1.2, .8) for x in (-28,)]; [K.louver(x, 58.08, 6.6, 90, 1.2, .8) for x in (-28,)]
    K.conduit([(-15.89, 26.5, 1.1), (-15.89, 26.5, 4.62), (-15.89, 37.0, 4.62), (-15.89, 37.0, 1.9)]); K.conduit([(-15.89, 43.6, .4), (-15.89, 43.6, 5.7)]); K.cabinet(-15.92, 37.0, 0, .55, .7, .2, 1.2, 'white', 'volt')
    # 사무동
    K.sign('d2', 15.88, 21.6, 2.6, 180, .85, .03, 'steel'); K.sign('gate', 21.9, 13.88, 3.5, -90, 4.2, .04, 'steel'); K.sign('exit', 28.0, 34.12, 2.62, 90, .7); K.sign('auth', 25.9, 34.12, 1.7, 90, .8); K.sign('d2', 29.7, 13.88, 2.6, -90, .8, .03, 'steel'); [K.downpipe(x, y, f, 3.1) for x, y, f in ((16.6, 13.88, -90), (39.4, 13.88, -90), (16.6, 34.12, 90), (39.4, 34.12, 90))]; K.sign('board', 13.1 + 16 - .07, 18.4, 1.55, 180, 1.9, .02, 'steel'); K.sign('p3', 16 + 10.83, 29.6, 1.6, 180, .5); K.sign('p2', 16 + 13.17, 27.6, 1.6, 0, .5); K.sign('wb', 16 + 5.66, 15.2, 1.6, 0, 1.3, .02, 'steel'); K.sign('p1', 16 + 5.4 - .07, 31.6, 1.6, 180, .5)
    for x, y in ((21, 19), (24, 19), (34, 28)): K.ventilator(x - 2.2, y - 2, 3.8, .8)
    # 차고
    K.sign('safe2', -4.5, 73.9, 4.78, -90, 2.4, .05, 'steel'); K.sign('d3', 4.6, 73.9, 4.78, -90, .72, .04, 'steel'); K.sign('d3', 14.1, 79.0, 3.6, 0, 1.3, .03, 'steel'); K.sign('slogan', 0, 91.9, 4.62, -90, 4.4, .03, 'steel'); K.sign('helmet', -13.9, 84.5, 2.1, 0, .6); K.sign('fire', -13.9, 88.2, 2.3, 0, 1.1); K.sign('p1', 13.9, 82.4, 1.8, 180, .5); [K.downpipe(x, y, f, 5.1) for x, y, f in ((14.1, 91.4, 0), (-14.1, 91.4, 180), (-14.1, 75.0, 180), (14.1, 75.0, 0))]; K.louver(14.1, 88.6, 3.6, 0, 1.4, .9); K.louver(-14.1, 82.6, 3.6, 180, 1.4, .9); [K.ventilator(x, 86, 5.5, 1.1) for x in (-8, 0, 8)]
    # 창고 안쪽 벽
    K.sign('safe1', -39.92, 28.4, 3.05, 0, 3.0, .03); K.sign('slogan', -28, 57.92, 5.0, -90, 6.0, .04, 'steel'); K.sign('p3', -39.92, 35.6, 1.7, 0, .6); K.sign('p1', -39.92, 36.5, 1.7, 0, .6); K.sign('board', -16.08, 38.0, 1.6, 180, 2.0, .02, 'steel'); K.sign('exit', -21.8, 18.08, 2.45, 90, .7); K.sign('dock', -28.5, 18.08, 2.4, 90, 1.6, .03, 'steel'); K.sign('auth', -34.5, 48.93, 2.35, -90, .9); K.cabinet(-39.92, 31.2, 0); K.cabinet(-16.08, 51.8, 180, .6, .8, .2, 1.2, 'white', 'volt'); K.conduit([(-39.9, 41.4, .3), (-39.9, 41.4, 3.0), (-39.9, 45.0, 3.0), (-39.9, 45.0, .3)], .03); K.conduit([(-16.1, 25.45, .4), (-16.1, 25.45, 5.9)], .025); K.conduit([(-16.1, 51.8, 1.9), (-16.1, 51.8, 3.0), (-16.1, 50.6, 3.0), (-16.1, 50.6, 5.9)], .025)
    # 컨테이너 번호
    for x, y, f, n in ((12.76, 46.0, 180, 'code1'), (18.44, 45.4, 0, 'code2'), (23.24, 48.2, 0, 'code1'), (12.76, 52.2, 180, 'code2'), (31.5, 41.16, -90, 'code2'), (24.5, 41.16, -90, 'code1'), (20.0, 59.24, 90, 'code1'), (32.5, 51.24, 90, 'code2'), (31, 57.64, 90, 'code1')): K.streak(n, x, y, 2.08, f, 2.2, off=.05)
    # 탱크 둘레, 경비실, 정문, 담
    K.sign('hazmat', -25.39, 77.6, .46, 0, 1.7, .012); K.sign('fire', -25.39, 86.0, .46, 0, 1.6, .012); K.sign('fire', -35.4, 73.39, .46, -90, 1.6, .012); K.sign('gate', 7.9, .12, 1.9, 90, 2.6, .03, 'steel'); K.sign('slow', -7.4, .12, 1.9, 90, .8); K.sign('safe1', -19.0, .12, 2.0, 90, 3.6, .03, 'steel'); K.sign('safe2', 27.0, .12, 2.0, 90, 3.6, .03, 'steel'); K.sign('slogan', -43.88, 40.0, 2.35, 0, 5.2, .03, 'steel'); K.sign('safe1', 43.88, 70.0, 2.0, 180, 4.0, .03, 'steel'); K.sign('safe2', -2.0, 95.88, 2.0, -90, 4.0, .03, 'steel'); K.sign('noent', 36.6, 95.88, 1.8, -90, .7); K.sign('volt', 40.4, 95.88, 1.8, -90, .7)
    for a, b in (((X0, Y0), (-6.2, Y0)), ((6.2, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))): K.razor(a, b, 3.0, q)
    # 전봇대와 전선
    L = [K.pole(-42.8, y, 8.6, 0, t) for y, t in ((12.4, 0), (36.0, 1), (57.2, 0), (93.4, 0))]; M = [K.pole(42.8, y, 8.6, 0, t) for y, t in ((18.6, 0), (43.4, 1), (69.2, 0), (90.2, 0))]; C = K.pole(6.7, 61.0, 8.6, 90, True); O = [K.pole(-42.8, -11, 8.6), K.pole(42.8, -11, 8.6)]
    for P in ([O[0], *L], [O[1], *M]): [K.wire(a[k], b[k], .55) for a, b in zip(P[:-1], P[1:]) for k in range(3)]
    [K.wire(L[2][2], (-40.1, 56.4, 5.6), .3), K.wire(L[1][2], (-40.1, 34.6, 5.6), .25), K.wire(M[0][0], (40.1, 20.4, 3.6), .3), K.wire(C[2], (-15.9, 55.6, 5.7), .8), K.wire(C[1], (8.0, 73.7, 5.4), .4), K.wire(C[0], M[2][0], 1.1), K.wire(C[2], (27.6, 34.2, 3.7), 1.0)]
    # ── 바닥 ──
    for n, x, y, r, w in (('arrow', -2.3, 6.6, 180, .9), ('arrow', 2.4, 40.2, 0, .9), ('slow', 2.4, 12.6, 0, 2.6), ('arrow', -14.6, 69.6, 90, .9), ('patch', 2.6, 27.4, 90, 6.4), ('patch', -2.8, 45.2, 84, 4.6), ('patch', 9.4, 66.2, 0, 5.4), ('patch', -30.2, 69.4, 3, 4.8), ('skid', -1.2, 57.6, 78, 6.4), ('skid2', 3.2, 60.6, 28, 7.2), ('skid', -9.0, 70.2, 0, 7.4), ('skid2', 11.6, 69.6, 176, 7.0), ('skid', -12.6, 50.2, 90, 5.4), ('skid2', -20.4, 16.0, 14, 6.0), ('oil1', -10.8, 36.8, 0, 2.2), ('oil2', 8.6, 14.0, 40, 1.8), ('oil1', -25.4, 6.4, 90, 2.0), ('oil2', 30.6, 78.8, 20, 2.4), ('oil1', 23.6, 78.4, 0, 1.6), ('oil2', 2.0, 49.6, 0, 1.9), ('oil1', -3.0, 13.2, 70, 1.7), ('oil2', 21.0, 66.0, 10, 1.8), ('oil1', -24.6, 81.4, 0, 1.8), ('oil2', -26.0, 88.8, 50, 2.2)): K.stain(n, x, y, r, w)
    for i in range(6): x = 15.4 + i * 2.6; quad('ydec', (x - .055, 2.2, .007), (x + .055, 2.2, .007), (x + .055, 7.0, .007), (x - .055, 7.0, .007), den=.12, uv=uv('ydec', 'arrow', .44, .56, .04, .55)); i < 5 and K.stain('park', x + 1.3, 6.2, 180, .8) if i % 2 == 0 else None
    for i in range(6): x = -42.2 + i * 2.6; quad('ydec', (x - .055, 1.4, .007), (x + .055, 1.4, .007), (x + .055, 6.2, .007), (x - .055, 6.2, .007), den=.12, uv=uv('ydec', 'arrow', .44, .56, .04, .55))
    for n, x, y, r, w in (('oil1', -5.0, 78.6, 0, 2.4), ('oil2', 8.0, 81.0, 60, 2.2), ('oil1', 1.6, 87.6, 10, 1.8), ('oil2', -8.8, 81.2, 0, 2.2), ('oil2', -37.0, 43.2, 0, 1.6), ('oil1', -36.8, 46.8, 30, 1.7), ('oil1', -18.9, 25.4, 0, 1.4), ('skid2', -27.0, 50.4, 88, 6.0), ('skid', -23.4, 38.6, 84, 5.4), ('bay', -33.4, 45.2, 0, 1.5), ('lit', -37.6, 27.8, 0, 2.6), ('lit', -20.2, 48.4, 120, 2.4), ('lit', 10.6, 88.2, 60, 2.6), ('grav', -20.6, 57.0, 0, 2.2)): K.stain(n, x, y, r, w)
    for i in range(16): x = q.uniform(-42, 42); y = [q.uniform(.8, 3.4), q.uniform(92.6, 95.2)][i % 2]; K.stain('leaf', x, y, q.uniform(0, 360), q.uniform(1.8, 3.2))
    for x, y, w in ((-42.4, 9, 3), (-42.2, 22, 2.6), (42.4, 16.6, 3), (42.2, 57.4, 2.6), (12.8, 14.4, 2.6), (20.4, 9.6, 2.4), (13.4, 27.4, 2.0), (-14.8, 21.2, 2.2), (4.2, 3.0, 2.2), (28.2, 11.4, 2.6), (-39.4, 71.2, 2.6), (15.6, 74.8, 2.4), (15.0, 92.6, 2.8)): K.stain('leaf', x, y, q.uniform(0, 360), w)
    for x, y, w in ((-21.6, 5.0, 2.4), (-18.0, 8.6, 2.0), (12.2, 4.6, 2.2), (19.0, 85.6, 3.0), (29.6, 88.0, 2.8), (-16.2, 76.8, 2.4), (15.6, 41.6, 2.4), (20.2, 47.6, 2.6), (35.0, 52.2, 2.4), (29.0, 36.4, 2.2), (-13.6, 40.8, 2.4), (6.8, 30.2, 2.2), (-7.4, 60.4, 2.4), (24.0, 72.8, 2.4)): K.stain('lit', x, y, q.uniform(0, 360), w)
    for x, y, w in ((-38.8, 14.6, 3.4), (-30.4, 7.8, 3.2), (-23.0, 66.0, 2.8), (9.4, 59.8, 2.4), (41.0, 75.0, 2.8), (33.8, 84.4, 3.0), (-13.2, 47.4, 2.8), (41.4, 8.6, 3.0), (-41.6, 65.4, 3.0), (11.6, 40.8, 2.6)): K.stain('grav', x, y, q.uniform(0, 360), w)
    [K.drain((x, a), (x, b)) for x in (-5.36, 5.36) for a, b in ((2, 13), (18, 31), (36, 50))]; [K.drain((a, 61.62), (b, 61.62)) for a, b in ((-24, -8), (12.6, 15.2))]
    # 벽에 흐른 녹물과 밑동의 때
    for x, y, f, L_ in ((-15.92, 0, 0, (22.4, 38.6, 52.6)), (-40.08, 0, 180, (22, 36, 50))): [K.streak('rust%d' % (1 + i % 2), x, y_, 2.05, f, 2.2, 1.6) for i, y_ in enumerate(L_)]
    for x in (-9.6, 0.2, 9.4): K.streak('rust1', x, 92.1, 4.0, 90, 2.6, 1.8)
    for x, y, f, w in ((-14.1, 77.0, 180, 3.0), (14.1, 84.0, 0, 3.4), (22, 13.88, -90, 3.2), (34.6, 13.88, -90, 3.6), (40.12, 19, 0, 3.4), (40.12, 29, 0, 3.2), (15.88, 17.6, 180, 3.0)): K.streak('damp', x, y, .62, f, w, 1.2)
    # ── 풀 ──
    W = K.weeds; y0, y1 = Y0 + .11, Y1 - .11; W(q, (-43.8, y0), (-6.2, y0), 1, fill=.8); W(q, (6.2, y0), (43.8, y0), 1, fill=.8); W(q, (43.89, 1), (43.89, 95), 1, fill=.85); W(q, (-43.89, 1), (-43.89, 95), -1, fill=.85); W(q, (-43.8, y1), (43.8, y1), -1, fill=.85)
    for a, b, s in (((-40.08, 18), (-40.08, 58), 1), ((-15.92, 18.2), (-15.92, 26.8), -1), ((-15.92, 31.8), (-15.92, 44.6), -1), ((-15.92, 50), (-15.92, 58), -1), ((-31.8, 17.92), (-23, 17.92), -1), ((-21, 17.92), (-16, 17.92), -1), ((-40, 58.08), (-30.8, 58.08), 1), ((-25.4, 58.08), (-16, 58.08), 1), ((40.12, 14), (40.12, 34), -1), ((16.2, 34.12), (26.8, 34.12), 1), ((29.2, 34.12), (40, 34.12), 1), ((-14.1, 74.4), (-14.1, 78.4), 1), ((-14.1, 80.4), (-14.1, 92), 1), ((14.1, 74.4), (14.1, 85.6), -1), ((14.1, 87.6), (14.1, 92), -1), ((-14, 92.1), (14, 92.1), 1), ((-38.12, 73.6), (-38.12, 90.4), 1), ((-25.38, 80.8), (-25.38, 90.4), -1), ((6.54, 2.3), (6.54, 5.2), 1), ((12.6, 41.2), (12.6, 46.8), 1), ((40.4, 51.6), (40.4, 57.2), -1), ((28.2, 58.0), (33.8, 58.0), 1)): W(q, a, b, s, fill=.62)
    for i in range(150):                                                                             # 마당 포장의 갈라진 틈에서 난 것
        gx, gy = round(q.uniform(-8, 8)) * 5.2, q.uniform(1, 95); x, y = (gx - 2.6 + q.uniform(-.06, .06), gy) if i % 2 else (q.uniform(-42, 42), round(q.uniform(1, 18)) * 5.2 - 2.6 + q.uniform(-.06, .06))
        if any(a - .3 < x < b + .3 and c - .3 < y < d + .3 for a, b, c, d in ((-40, -16, 18, 58), (14, 40, 12, 34), (-14, 14, 74, 92), (-5.6, 5.6, 0, 62), (-44, 44, 61.5, 72.5), (-38, -25.4, 73.4, 90.6))) or not (.5 < y < 95.5 and abs(x) < 43.4): continue
        K.tuft(q, x, y, q.uniform(.5, 1.0))
    for x, y in ((-41.6, 3.0), (-43.0, 27.6), (-42.8, 47.6), (-43.0, 78.8), (-38.8, 93.8), (-8.6, 94.4), (20.4, 94.8), (43.0, 30.6), (42.9, 52.4), (43.0, 84.0), (33.4, 1.2), (12.6, 1.4)): [K.card(f's{q.randint(1, 4)}', x + q.uniform(-.3, .3), y + q.uniform(-.3, .3), a, .95, 1.1 * q.uniform(.8, 1.2)) for a in (20, 95)]
    for y, h in ((52.6, 2.2), (6.8, 2.0)): K.card('ivy', -43.87, y, 90, 2.6, h, lean=-.01)
    K.card('ivy', 43.87, 24.4, 90, 2.8, 2.2, lean=.01); K.card('ivy', 40.15, 31.0, 90, 2.2, 1.9, lean=-.01)
    beyond(q)


def beyond(q):
    """담 너머 풍경. 걷는 땅과 총알과 적의 눈에는 없는 셈이다"""
    quad('road', (-82, -14, 0), (82, -14, 0), (82, -6, 0), (-82, -6, 0), den=.04); quad('yard', (-82, -6, 0), (-5, -6, 0), (-5, -.12, 0), (-82, -.12, 0), den=.04); quad('yard', (5, -6, 0), (82, -6, 0), (82, -.12, 0), (5, -.12, 0), den=.04); quad('yard', (-82, -42, 0), (82, -42, 0), (82, -14, 0), (-82, -14, 0), den=.03)
    F = K.factory; F(-74, -34, -40, -21, 9.5, 'fd', 1.5, k=1); F(-20, 16, -40, -22, 12, 'fa', 1.4, k=1); F(27, 66, -41, -23, 8.5, 'fb', .9); F(-74, -36, 105, 122, 10.5, 'fc', .7); F(-24, 14, 104, 119, 13.5, 'fd', 1.6); F(26, 64, 107, 124, 9.5, 'fa', 1.4); F(-74, -54, 6, 46, 10, 'fb', .9); F(-78, -56, 58, 94, 13, 'fa', 1.6); F(55, 74, 2, 36, 8.5, 'fd', 1.2); F(58, 78, 54, 92, 11.5, 'fc', .7)
    K.drum(-31, 126, 1.7, 1.15, 34, 'chim'); K.drum(-25.5, 128, 1.7, 1.15, 34, 'chim'); [K.drum(40 + i * 7.4, 130, 3.4, 3.4, 17, 'silo') for i in range(3)]; K.drum(-52, 50.6, 1.0, .8, 22, 'chim'); K.block(-79, -20, 7, 16, 36, 'apt'); K.block(-78, 128, 8, 14, 38, 'apt', 20); K.block(-64, 134, 14, 6, 34, 'apt'); K.block(79, 112, 8, 13, 33, 'apt', -15); K.block(78, -26, 10, 10, 30, 'tower', 10); K.block(16, 134, 13, 8, 28, 'tower')
    # 물탱크 탑, 송전탑과 고압선, 크레인
    K.lattice(51.5, 45, 14.5, 4.2, 3.0, 10); K.drum(51.5, 45, 2.5, 2.5, 3.6, 'silo', z=14.4, den=.05); T = [(-50, -34, 38, 25), (52, -36, 38, -15), (81, 44, 36, -80), (74, 134, 36, -60)]
    for x, y, h, r in T: K.lattice(x, y, h, 5.6, 1.2, r, arms=[(h - 9.5, 4.6, 1.5), (h - 5.5, 3.7, 1.4), (h - 1.8, 2.8, 1.3)])
    for (x, y, h, r), (u, v, g, s) in zip(T[:-1], T[1:]):
        for dz, l in ((9.2, 4.5), (5.2, 3.6), (1.5, 2.7)): [K.wire((x + cos(radians(r)) * l * e, y + sin(radians(r)) * l * e, h - dz), (u + cos(radians(s)) * l * e, v + sin(radians(s)) * l * e, g - dz), 4.5, .035, 10, 'pipe') for e in (-1, 1)]
    K.crane(-58, 100, 33, 23, -32); K.crane(66, 100, 27, 20, 200)
    [K.beacon(*p) for p in ((-31, 126, 34.3), (-25.5, 128, 34.3), (-52, 50.6, 22.2), (-50, -34, 38), (52, -36, 38), (81, 44, 36), (74, 134, 36), (-58, 100, 37.2), (66, 100, 31.2), (51.5, 45, 18.9))]
    # 나무 줄
    for i in range(46):
        k = i % 4; t = q.uniform(-1, 1); x, y = ((t * 78, -18.6 + q.uniform(-1.5, 1.5)), (t * 78, 100 + q.uniform(-1.5, 1.8)), (-49.4 + q.uniform(-1.6, 1.2), 48 + t * 52), (49.6 + q.uniform(-1.2, 1.4), 48 + t * 52))[k]
        if abs(x) < 9 and y < 0: continue
        K.tree(('t1', 't1', 't2', 't3')[q.randint(4)], x, y, q.uniform(5.2, 9.4), q.uniform(0, 180))


def box_c(x, y, r, z):
    """컨테이너. z 층"""
    i0 = len(S.Q); contain(0, 0, 6., 0); move(i0, len(S.LIGHTS), x, y, r); c = ('contain', 'containr', 'containg', 'containw')[int(x * 7 + y * 3 + z * 5) % 4]
    for i in range(i0, len(S.Q)): S.Q[i] = (c, *S.Q[i][1:]) if S.Q[i][0] == 'contain' else S.Q[i]
    if z:
        for i in range(i0, len(S.Q)): m, P, d, uv = S.Q[i]; S.Q[i] = (m, [p + [0, 0, 2.6 * z] for p in P], d * .7, uv)


def dress():
    R = np.random.RandomState(17); P = put; hx, hy = -28, 18
    for n, x, y, z, r, k in PUT: P(n, x + (hx, 0, -14)[1 if k == 0 else 0 if k == 1 else 2], y + (hy, 0, 74)[1 if k == 0 else 0 if k == 1 else 2], z, r)
    # 큰 창고
    for x, y0, n in ((-9.6, 3.2, 5), (-9.6, 15.4, 5), (-6.4, 3.2, 4), (8.8, 15.6, 5), (5.6, 33, 4)):
        for i in range(n):
            y = y0 + i * 1.16; P('steel_frame_shelves_01', hx + x, hy + y, 0, 90 + R.uniform(-1.5, 1.5))
            for z in (.132, .642, 1.148, 1.652):
                for k in range(2):
                    if R.rand() < .42: q = R.choice(['cardboard_box_01', 'cardboard_box_01', 'plastic_crate_02', 'metal_toolbox']); P(q, hx + x + R.uniform(-.03, .03), hy + y - .27 + k * .54, z, 90 + R.uniform(-9, 9), .92 if q == 'cardboard_box_01' else 1)
    for x, y, r, q in ((-1, 9, 4, 'concrete_road_barrier'), (2.4, 21, -8, 'concrete_road_barrier'), (-2.8, 27, 6, 'concrete_road_barrier'), (8.2, 9.4, 90, 'metal_office_desk'), (-10.6, 36, 90, 'metal_office_desk'), (-7.2, 38.4, 0, 'worn_metal_rack'), (-11.2, 32.6, 90, 'metal_tool_chest')): P(q, hx + x, hy + y, 0, r)
    for x, y, z, r, q in ((3.4, 11, 0, 6, 'wooden_crate_02'), (4.05, 11, 0, 3, 'wooden_crate_02'), (3.7, 11, .46, 14, 'wooden_crate_02'), (-3.4, 19.5, 0, 88, 'wooden_crate_02'), (-3.4, 20.15, 0, 93, 'wooden_crate_02'), (-3.3, 19.8, .46, 100, 'wooden_crate_02'), (.8, 30, 0, 20, 'old_military_crate'), (.8, 30, .30, 26, 'old_military_crate'), (.1, 30.5, 0, 100, 'old_military_crate'), (10.2, 3, 0, 91, 'wooden_crate_01'), (10.2, 3, .35, 84, 'wooden_crate_01')): P(q, hx + x, hy + y, z, r)
    for x, y, q in ((-1.8, 14, 'Barrel_01'), (-1.2, 14.4, 'barrel_03'), (10.6, 22.6, 'Barrel_02'), (10.8, 23.3, 'Barrel_01'), (-11, 28.8, 'Barrel_02'), (6.6, 38.6, 'Barrel_01')): P(q, hx + x, hy + y, 0, R.uniform(0, 360))
    P('hand_truck', hx + 11, hy + 14.6, 0, 270); P('korean_fire_extinguisher_01', hx - 11.4, hy + 13.2, 0, 90); P('utility_box_02', hx - 11.5, hy + 26.6, 0, 90); P('power_box_01', hx + 11.71, hy + 25, 1.35, 270)
    # 사무동 (왼쪽 아래 모서리가 16, 14)
    O = lambda q, x, y, z=0, r=0, s=1: P(q, 16 + x, 14 + y, z, r, s)
    for q, x, y, z, r in (('metal_office_desk', 2.6, 6.8, 0, 0), ('GreenChair_01', 2.6, 5.7, 0, 180), ('Television_01', 2.3, 7.0, .79, 170), ('worn_metal_rack', 5.1, 1.6, 0, 270), ('metal_office_desk', 8.2, 1.6, 0, 180), ('SchoolChair_01', 8.2, 2.7, 0, 0), ('cardboard_box_01', 10.2, 7.9, 0, 20), ('cardboard_box_01', 10.2, 7.9, .34, 40), ('potted_plant_01', 6.2, 8.2, 0, 0), ('metal_office_desk', 15.6, 6.6, 0, 0), ('metal_office_desk', 15.6, 2.0, 0, 180), ('GreenChair_01', 15.6, 5.4, 0, 170), ('worn_metal_rack', 17.9, 7.6, 0, 270), ('metal_office_desk', 21.4, 5.6, 0, 90), ('GreenChair_01', 22.6, 5.6, 0, 270), ('worn_metal_rack', 23.4, 1.4, 0, 270), ('metal_tool_chest', 19., 8.2, 0, 0), ('worn_metal_rack', 1.0, 19.4, 0, 180), ('worn_metal_rack', 2.1, 19.4, 0, 180), ('wooden_crate_02', 4.4, 13.2, 0, 90), ('wooden_crate_02', 4.4, 13.2, .46, 84), ('metal_office_desk', 8.2, 18.0, 0, 0), ('SchoolChair_01', 7.2, 16.6, 0, 160), ('SchoolChair_01', 9.0, 16.4, 0, 200), ('metal_office_desk', 16.2, 17.9, 0, 0), ('metal_office_desk', 16.2, 13.4, 0, 180), ('Television_01', 16.5, 18.1, .79, 200), ('SchoolChair_01', 15., 16.4, 0, 90), ('worn_metal_rack', 23.4, 13, 0, 270), ('propane_tank', 22.8, 19, 0, 0), ('cardboard_box_01', 20.4, 19.2, 0, 10), ('cardboard_box_01', 19.6, 19.2, 0, 80), ('metal_trash_can', 11.5, 12.2, 0, 30), ('korean_fire_extinguisher_01', 10.6, 9.2, 0, 180), ('potted_plant_01', 13.5, 10.8, 0, 0), ('cardboard_box_01', 6.4, 9.3, 0, 30)): O(q, x, y, z, r)
    # 차고
    A = lambda q, x, y, z=0, r=0, s=1: P(q, -14 + x, 74 + y, z, r, s)
    for q, x, y, z, r in (('covered_car', 5.2, 6.4, 0, 90), ('covered_car', 23.2, 6.8, 0, 92), ('metal_tool_chest', 9.0, 17.2, 0, 180), ('metal_tool_chest', 10.0, 17.2, 0, 180), ('metal_office_desk', 13.4, 17.0, 0, 0), ('metal_toolbox', 13.0, 17.1, .79, 10), ('worn_metal_rack', 20.4, 17.4, 0, 180), ('worn_metal_rack', 21.5, 17.4, 0, 180), ('barrel_stove', 17.4, 14.6, 0, 0), ('hand_truck', 27.3, 9.4, 0, 270), ('Barrel_01', 1.0, 16.8, 0, 10), ('Barrel_02', 1.7, 17.1, 0, 80), ('barrel_03', 1.0, 16.1, 0, 200), ('propane_tank', 18.8, 16.9, 0, 0), ('wooden_crate_02', 12.4, 9.4, 0, 90), ('wooden_crate_02', 13.1, 9.4, 0, 84), ('wooden_crate_02', 12.7, 9.4, .46, 95), ('metal_jerrycan', 9.8, 9.6, 0, 20), ('metal_jerrycan', 10.1, 10.0, 0, 70), ('korean_fire_extinguisher_01', 18.1, 8.7, 0, 0)): A(q, x, y, z, r)
    for x, y in ((25.6, 16.4), (25.6, 16.4), (25.6, 16.4), (24.9, 16.9), (24.9, 16.9), (8.0, 1.2)): z = .085 + .17 * sum(1 for p in S.PROPS if p[0] == 'old_tyre' and abs(p[1] - (x - 14)) < .1 and abs(p[2] - (y + 74)) < .1); A('old_tyre', x, y, z, R.uniform(0, 90)); S.PROPS[-1] = (*S.PROPS[-1][:6], 90, 0) if len(S.PROPS[-1]) == 8 else S.PROPS[-1]
    # 바깥: 엄폐물, 차, 짐
    for x, y, r in ((3.0, 23.0, -6), (-2.6, 31, 8), (1.6, 41, -3), (3.1, 41.2, 2), (-3.2, 52, 90), (0, 60, 5), (-12, 66.5, 0), (12, 65, 12), (24, 67.5, -4), (34, 66, 6), (-30, 64.5, 80), (22, 38.6, 0), (34, 38.6, 3), (-12.5, 53, 88), (28, 71, 90)): P('concrete_road_barrier' if (int(x) + int(y)) % 3 else 'concrete_road_barrier_02', x, y, 0, r)
    for x, y, r in ((9.4, 12.6, 84), (-9.6, 13.4, 92), (30, 77, 20), (36, 84, 95), (-11, 33.5, 90)): P('covered_car', x, y, 0, r)
    for x, y, z, r, q in ((-13, 20, 0, 0, 'Barrel_01'), (-13.6, 20.6, 0, 40, 'Barrel_02'), (12, 36.4, 0, 0, 'Barrel_01'), (12.6, 36.6, 0, 70, 'Barrel_01'), (12.2, 37.2, 0, 10, 'barrel_03'), (27.6, 53.4, 0, 0, 'Barrel_02'), (28.2, 53.8, 0, 100, 'Barrel_01'), (35.5, 47.6, 0, 0, 'Barrel_01'), (-24.4, 80, 0, 0, 'Barrel_01'), (-24.4, 80.7, 0, 60, 'Barrel_01'), (-24.3, 85, 0, 0, 'barrel_03'), (18, 84, 0, 30, 'wooden_crate_02'), (18.7, 84.2, 0, 26, 'wooden_crate_02'), (18.3, 84.1, .46, 40, 'wooden_crate_02'), (-41.5, 40, 0, 90, 'wooden_crate_02'), (-41.5, 41, 0, 84, 'wooden_crate_02'), (6.8, 57, 0, 5, 'wooden_crate_02'), (7.4, 57.2, 0, 8, 'wooden_crate_02'), (6.9, 57.1, .46, 0, 'wooden_crate_02'), (-7, 46, 0, 40, 'old_military_crate'), (-7, 46, .3, 46, 'old_military_crate'), (15.2, 39.4, 0, 0, 'metal_trash_can'), (14.4, 13, 0, 0, 'metal_trash_can'), (11.2, 3.4, 0, 0, 'painted_wooden_bench'), (42.6, 24, 0, 270, 'utility_box_02'), (-15.2, 38, 0, 90, 'utility_box_02'), (-42.8, 70, 0, 90, 'utility_box_01'), (40.8, 74, 0, 0, 'old_military_crate'), (33, 90, 0, 10, 'wooden_crate_01'), (33, 90, .35, 0, 'wooden_crate_01'), (9.1, 4.6, .02, 90, 'SchoolChair_01'), (9.15, 2.75, .02, 0, 'metal_tool_chest')): P(q, x, y, z, r)
    for i in range(9): P('cement_bag', -37 + (i % 3) * .55, 61 + (i // 3) * .1, (i // 3) * .13, R.uniform(-8, 8))
    for x, y, z, r in ((-15.64, 23, 3.2, 90), (15.60, 31, 2.7, 270), (-13.5, 73.62, 4.4, 0), (5.6, .62, 2.6, 180)): P('security_camera_01', x, y, z, r)
    for x, y, z, r in ((-15.86, 29, 4.35, 90), (-15.86, 47, 4.35, 90), (15.82, 24, 2.55, 270), (28, 34.2, 2.55, 0)): P('industrial_wall_lamp', x, y, z, r)
    for x, y, z, r, q in ((-24, 8, 0, 20, 'concrete_road_barrier'), (-34, 6, 0, -30, 'concrete_road_barrier_02'), (-18, 12.6, 0, 80, 'concrete_road_barrier'), (-30, 12, 0, 0, 'wooden_crate_02'), (-29.4, 12.1, 0, 6, 'wooden_crate_02'), (-29.7, 12, .46, 0, 'wooden_crate_02'), (26, 6.5, 0, 0, 'concrete_road_barrier'), (35, 9, 0, 40, 'concrete_road_barrier'), (31, 4, 0, 12, 'Barrel_01'), (31.7, 4.2, 0, 90, 'Barrel_02'), (31.2, 4.9, 0, 0, 'barrel_03'), (42, 14, 0, 0, 'wooden_crate_02'), (42, 15, 0, 4, 'wooden_crate_02'), (-10, 88, 0, 90, 'concrete_road_barrier'), (17, 91, 0, 0, 'concrete_road_barrier'), (26, 88, 0, 70, 'concrete_road_barrier'), (31, 86, 0, 0, 'old_military_crate'), (31, 86, .3, 8, 'old_military_crate'), (37, 77, 0, 100, 'concrete_road_barrier_02'), (-12, 80, 0, 0, 'concrete_road_barrier') if False else (-20, 78, 0, 0, 'concrete_road_barrier'), (-18.5, 90, 0, 90, 'Barrel_01'), (-8.6, 20, 0, 0, 'cement_bag'), (13, 9, 0, 0, 'wooden_crate_02'), (13, 10, 0, 5, 'wooden_crate_02')): P(q, x, y, z, r)
    for x, y, r in ((-26, 5, 15), (36, 5.5, 70), (24, 80, 100)): P('covered_car', x, y, 0, r)
    # 새로 채운 것: 실외기, 맨홀, 쓰레기봉투, 호스, 통, 사다리, 시계
    for x, y, z, r in ((17.3, 34.31, .9, 180), (21.5, 34.31, .9, 180), (34.5, 34.31, .9, 180), (-15.73, 57.0, 2.2, 90), (14.29, 90.0, 2.3, 90)): P('exterior_aircon_unit', x, y, z, r)
    for x, y in ((-1.4, 36.4), (.7, 9.9), (-9.2, 13.4), (10.6, 68.6), (-32.0, 65.0), (13.2, 41.0)): P('water_manhole_cover', x, y, -.045, R.uniform(0, 360))
    for x, y in ((16.0, 87.0), (15.6, 87.6), (16.1, 86.4), (27.0, 87.8), (-18.2, 3.6), (30.6, 34.6), (31.1, 34.5), (-19.2, 76.2), (-24.8, 59.0)): P('trashbag', x, y, 0, R.uniform(0, 360), R.uniform(.9, 1.15))
    P('garden_hose_wall_mounted_01', -15.79, 39.4, 1.0, 90); P('garden_hose_wall_mounted_01', 14.23, 80.6, 1.0, 90); P('wall_clock', 24.0, 22.897, 2.35, 180); P('wall_clock', -33.597, 53.4, 2.2, 270); P('bench_vice_01', -1.2, 91.0, .79, 0); P('spray_paint_bottles', -.1, 91.2, .79, 40)
    for x, y, z, r in ((-20.4, 40.6, 0, 4), (-20.4, 40.6, .425, 12), (-33.0, 21.6, 0, 88), (12.6, 76.6, 0, 3), (12.6, 76.6, .425, 8), (-27.4, 20.4, .60, 40), (-29.6, 19.4, .60, 92)): P('plastic_container', x, y, z, r)
    for x, y, r, q in ((-26.4, 21.4, 12, 'wooden_crate_02'), (-29.0, 21.6, 88, 'wooden_crate_02')): P(q, x, y, .60, r)
    P('wooden_ladder', -36.2, 35.6, 0, 20); P('wooden_ladder', 9.6, 89.6, 0, 200); [P('security_light', x, y, z, r) for x, y, z, r in ((-15.71, 24.0, 4.2, 90), (-34.8, 17.71, 4.75, 0), (-28.0, 58.29, 4.7, 180), (14.31, 86.6, 2.7, 90))]
    # 받침 위의 짐
    for x, y, r, n in S.PAL:
        z = n * .144
        if n <= 2:
            for k in range(6): P('cardboard_box_01', x + ((k % 3) - 1) * .40 * cos(radians(r)) - ((k // 3) - .5) * .5 * sin(radians(r)) * .78, y + ((k % 3) - 1) * .40 * sin(radians(r)) + ((k // 3) - .5) * .5 * cos(radians(r)) * .78, z, r + R.uniform(-4, 4), .96)
            for k in range(3): P('cardboard_box_01', x + (k - 1) * .39 * cos(radians(r)), y + (k - 1) * .39 * sin(radians(r)), z + .327, r + R.uniform(-9, 9), .96)
