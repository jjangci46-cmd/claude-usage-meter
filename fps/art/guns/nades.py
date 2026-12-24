"""던지는 것 셋과 전투칼. 원점은 몸통 가운데(칼은 손잡이 가운데), 위가 z, 안전 손잡이는 +x 쪽(y 축으로 -90~-130도 돌며 젖혀진다), 고리는 +y 쪽(+y 로 뽑는다). 칼날은 +x, 날은 아래(-z)"""
import attach as T; from kit import *
NAME = '투척물'; ATTACH = True; DEFAULT = {}; SOCKETS = {}
AN, ST, OL, OD, RU, YE, WH, MA, SS, BL, BR = 'anod', 'steel', 'olive', 'od', 'rubber', 'yellow', 'white', 'magal', 'stainless', 'blued', 'brass'
fin, ring, gear, move, spin = T.fin, T.ring, T.gear, T.move, T.spin


def curve(P, n):
    """점들을 지나는 부드러운 선 (길이로 고르게 n 개)"""
    from scipy.interpolate import PchipInterpolator as PC
    P = np.array(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; Q = np.array([[float(f(t)) for f in [PC(s, P[:, k]) for k in range(P.shape[1])]] for t in np.linspace(0, s[-1], 200)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.array([np.interp(t, d, Q[:, k]) for k in range(P.shape[1])]).T


def wire(n, P, r, m, close=False, k=8):
    """철사: 3차원 점들을 따라 가는 둥근 막대"""
    P = [Vector(p) for p in P]; N = len(P); R_ = []; u = None
    for i in range(N):
        t = (P[(i + 1) % N] - P[i - 1]) if close or 0 < i < N - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); t.normalize(); a = u or (Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))); a = (a - t * a.dot(t)).normalized(); u = a; c = t.cross(a); R_.append([P[i] + (a * cos(2 * pi * j / k) + c * sin(2 * pi * j / k)) * r for j in range(k)])
    if close: R_.append(R_[0])
    o = loft(n, R_, m, caps=not close); o.data.shade_smooth(); return o


def torus(n, c, R, r, m, rot=None, seg=48, k=10): P = [Vector((R * cos(a), 0, R * sin(a))) for a in [2 * pi * i / seg for i in range(seg)]]; return wire(n, [Vector(c) + (rot @ p if rot else p) for p in P], r, m, True, k)


def wrap(s, size, z0, az, rad, m, sphere=0, up=.10):
    """둥근 몸통에 감기는 글자. rad 반지름, sphere 면 공"""
    o = T.text('t', s, size, (0, 0, 0), Matrix.Identity(3), m, .04)
    for v in o.data.vertices:
        x, y, h = v.co; q = rad + up + h
        if sphere: la = (z0 + y) / rad; a = az + x / (rad * cos(z0 / rad)); v.co = (q * cos(la) * cos(a), q * cos(la) * sin(a), q * sin(la))
        else: a = az + x / rad; v.co = (q * cos(a), q * sin(a), z0 + y)
    return o


def lever(P, n=30, w=((0, 7.2), (.3, 7.2), (.55, 5.8), (.9, 5.8), (1, 6.6)), f=((0, 5.6), (.22, 5.6), (.34, 2.0), (1, 1.5)), m=OL, t=1.05):
    """접은 철판 손잡이: 위쪽은 옆이 깊게 접히고 아래는 납작하다. P = [(x, z)] 바깥 면"""
    Q = curve(P, n); R_ = []
    for i, (x, z) in enumerate(Q):
        u = i / (n - 1); d = Q[min(n - 1, i + 1)] - Q[max(0, i - 1)]; d /= np.linalg.norm(d); nx, nz = -d[1], d[0]; W = np.interp(u, *zip(*w)); F = np.interp(u, *zip(*f)); c = min(.9, F * .4)
        S = [(-W, -F), (-W, -c), (-W + c * .3, -c * .3), (-W + c, 0), (W - c, 0), (W - c * .3, -c * .3), (W, -c), (W, -F), (W - t, -F), (W - t, -t - .3), (W - t - .6, -t), (-W + t + .6, -t), (-W + t, -t - .3), (-W + t, -F)]; R_.append([(x + nx * h, y, z + nz * h) for y, h in S])
    return weighted(loft('lev', R_, m))


def fuze(z, m=OL, body=MA):
    """뇌관 머리. z 는 몸통 뚜껑 윗면"""
    L = [weighted(lathe('fz', [(z - 3, 11.6), (z + 1.2, 11.6), (z + 2.0, 10.9), (z + 2.0, 9.4), (z + 3.0, 9.2), (z + 3.4, 8.6), (z + 4.6, 8.6), (z + 5.0, 9.2), (z + 15.4, 9.2), (z + 16.2, 8.4), (z + 16.2, 0)], body, axis='z', seg=44))]
    b_ = prism('fb', [(9.6, z + 6.5, 1.5), (9.6, z + 21.4, 3.0), (3.0, z + 22.6, 2), (-5.5, z + 22.6, 3), (-10.6, z + 17.0, 3), (-10.6, z + 7.0, 1.5)], body, -5.8, 5.8, 6); fin(b_, .6, 2); L.append(b_)
    L.append(weighted(gear('hex', [(z + .6, 11.9, 0), (z + 1.0, 12.4, 0), (z + 3.4, 12.4, 0), (z + 3.8, 11.9, 0)], body, 6, axis='z', T=[(0, 0)]))); L.append(weighted(lathe('hp', [(-7.4, 0), (-7.4, 1.5), (7.4, 1.5), (7.4, 0)], ST, at=(-6.6, 0, z + 19.0), axis='y', seg=16))); return L


def pull(z, tilt=36, x=2.0):
    """갈라진 핀과 고리. 끝을 벌려 꺾어 놓는다"""
    L = []; y1 = 10.6
    for e in (-1, 1): L.append(wire('cp', [(x + e * .45, y1 + 3.4, z + 0), (x + e * 1.9, y1 + 2.4, z), (x + e * 1.7, y1 + .8, z), (x + e * .5, y1 - .8, z), (x + e * .5, 4, z), (x + e * .5, -4, z), (x + e * .5, -9.0, z), (x + e * 1.6, -11.0, z + e * .5), (x + e * 5.2, -12.4, z + e * 1.2)], .52, ST, k=8))
    R = Matrix.Rotation(radians(tilt), 3, 'X'); L.append(torus('ring', Vector((x, y1 + 2.0, z)) + R @ Vector((0, 0, -14.0)), 14.0, .95, ST, R)); return L


def clip(z, x1, w=9.2):
    """손잡이를 붙드는 안전 철사"""
    P = [(-11.6, -3, z), (-11.6, 3, z), (-8.5, 8.8, z), (0, 10.6, z), (x1 - 8, w, z + .6), (x1 - 1.5, w - 1.2, z + 1.2), (x1, w - 3.4, z + 1.4), (x1, 0, z + 1.4), (x1, -w + 3.4, z + 1.4), (x1 - 1.5, -w + 1.2, z + 1.2), (x1 - 8, -w, z + .6), (0, -10.6, z), (-8.5, -8.8, z)]; return wire('clip', P, .65, ST, True)


def frag():
    """둥근 파편 수류탄. 참고: 공개 사진 M67b 의 옆모습(공 지름 63.5mm 로 잰 값)"""
    R = 31.75; P = [(-R + .35, 0), (-R + .35, 5.2), (-R + .75, 6.6)]
    for i in range(1, 32):
        a = -pi / 2 + pi * i / 32
        if R * cos(a) < 7 or -10.2 < R * sin(a) < .8: continue
        if P[-1][0] < -10 and R * sin(a) >= .8: P += [(-10.0, R * .949), (-9.6, R * .953 + .45), (-9.0, R * .959 + .5), (-6.0, R * .982 + .32), (-3.0, R * .9955 + .30), (-.9, R + .42), (-.3, R + .36), (.2, R)]   # 두 반구를 붙인 넓은 띠
        P.append((R * sin(a), R * cos(a)))
    P = [p for p in P if p[0] < 29.4] + [(29.9, 10.6), (30.6, 9.5), (31.6, 9.0), (36.2, 8.8), (36.2, 0)]; L = [weighted(lathe('body', P, OL, axis='z', seg=72))]
    # 놋쇠빛 뇌관 집: 손잡이 쪽으로 길고, 반대쪽 끝에 손잡이가 걸린다
    h = prism('fz', [(9.2, 35.4, 1.5), (9.2, 53.2, 3), (4.5, 55.4, 2), (-13.0, 55.0, 3), (-20.4, 51.0, 3), (-20.4, 38.4, 2), (-13.0, 35.4, 3)], BR, -7.4, 7.4, 6)
    for e in (-1, 1): cut(h, prism('c', [(5.6, 38.6, 2), (5.6, 50.8, 2), (-15.6, 48.8, 2), (-15.6, 39.8, 2)], BR, e * 6.7, e * 20, 5))
    fin(h, .8, 3); L.append(h); L.append(weighted(ring('nk', [(33.6, 8.6), (33.6, 10.0), (34.2, 10.6), (35.8, 10.6), (36.4, 10.0), (36.4, 8.6)], BR, axis='z', seg=48))); L += [weighted(lathe('hp', [(-9.0, 0), (-9.0, 1.7), (9.0, 1.7), (9.0, 0)], ST, at=(-6.6, 0, 52.0), axis='y', seg=16))]
    for az in (pi * 1.12, -pi * .36):
        for s, q, z in (('GRENADE, HAND', 4.0, 15.2), ('FRAG, DELAY', 4.0, 8.4), ('LOT 0412-07', 3.0, -15.6)): L.append(wrap(s, q, z, az, R, YE, 1))
    lv = lever([(-10.6, 50.2), (-9.8, 55.2), (-5.0, 57.4), (6, 57.8), (15.0, 56.6), (20.6, 53.2), (24.0, 47.0), (27.0, 37.0), (30.0, 26.0), (32.6, 14.0), (34.8, 2.0), (36.6, -9.0), (38.0, -18.6), (37.4, -21.6), (34.6, -23.0)], 38, f=((0, 5.6), (.30, 5.6), (.40, 2.0), (1, 1.5))); return dict(main=L, lever=([lv], (-6.6, 0, 52.0)), pin=pull(46.0) + [clip(33.2, 32.6)])


def flash():
    L = []; H = 40.0                                                                                # 위아래 육각 마개, 구멍 뚫린 통, 안쪽 통
    tb = ring('tube', [(-H, 17.4), (-H, 19.2), (H, 19.2), (H, 17.4)], AN, axis='z', seg=60)
    for i in range(3):
        for z in (-26.5, 0, 26.5): cut(tb, spin(lathe('c', [(-30, 5.6), (30, 5.6)], AN, at=(0, 0, z), axis='x', seg=24), 60 * i + 30, 'Z'))
    L.append(fin(tb, .35, 2, 30)); L.append(weighted(lathe('can', [(-H, 14.6), (H, 14.6)], MA, axis='z', seg=44))); L.append(weighted(ring('band', [(-8.6, 14.5), (-8.6, 14.85), (8.6, 14.85), (8.6, 14.5)], WH, axis='z', seg=44)))
    hx = [(23.4 * cos(pi / 3 * i), 23.4 * sin(pi / 3 * i), 2.2) for i in range(6)]
    for a, c in ((-H - 11.5, -H + 1.0), (H - 1.0, H + 10.0)):
        o = bar('cap', hx, AN, -c, -a, 5); o.data.transform(Matrix(((0, 1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))); fin(o, .9, 3, 28); L.append(o)
    L.append(weighted(lathe('bot', [(-H - 12.6, 0), (-H - 12.6, 8.8), (-H - 12.0, 9.6), (-H - 11.0, 9.6)], ST, axis='z', seg=36))); [L.append(weighted(lathe('ph', [(-H - 11.9, 0), (-H - 11.9, 1.6), (-H - 11, 1.6)], RU, at=(14.6 * cos(a), 14.6 * sin(a), 0), axis='z', seg=16))) for a in [pi / 3 * i + pi / 6 for i in range(6)]]
    L.append(weighted(lathe('nk', [(H + 9, 15.4), (H + 11.6, 15.4), (H + 12.4, 14.6), (H + 12.4, 0)], AN, axis='z', seg=44))); z = H + 12.4; L += fuze(z)
    for az in (pi, -pi / 3 + 0): L.append(wrap('FLASH', 5.2, 13.2, az, 19.2, WH)); L.append(wrap('STUN  DELAY', 2.6, -13.2, az, 19.2, WH))
    lv = lever([(-10.4, z + 18.6), (-9.4, z + 23.0), (-4.5, z + 24.6), (6, z + 24.8), (12.0, z + 23.4), (17.0, z + 18), (20.6, z + 9), (23.6, z - 2), (25.2, z - 14), (25.4, z - 32), (25.0, z - 54), (23.6, z - 62), (24.4, z - 67), (26.8, z - 70)], 34); return dict(main=L, lever=([lv], (-6.6, 0, z + 19.0)), pin=pull(z + 15.6))


def smoke():
    R, H = 31.0, 57.0; P = [(-H + 1.6, 0), (-H + 1.6, 28.6), (-H + .4, 29.4), (-H, 30.6), (-H, 31.6), (-H + .6, 32.3), (-H + 2.6, 32.3), (-H + 3.4, 31.4), (-H + 3.8, R), (-20, R), (-19.4, R + .45), (-17.8, R + .45), (-17.2, R), (H - 12.2, R), (H - 11.6, R + .45), (H - 10.0, R + .45), (H - 9.4, R), (H - 3.8, R), (H - 3.4, 31.4), (H - 2.6, 32.3), (H - .6, 32.3), (H, 31.6), (H, 30.6), (H - .4, 29.4), (H - 1.6, 28.6), (H - 1.6, 16.4), (H - .4, 15.4), (H + 1.4, 15.0), (H + 2, 14.2), (H + 2, 0)]; L = [weighted(lathe('body', P, OD, axis='z', seg=72))]
    L.append(weighted(ring('top', [(H - 1.7, 17.4), (H - 1.45, 17.4), (H - 1.45, 28.0), (H - 1.7, 28.0)], WH, axis='z', seg=60))); L.append(weighted(ring('stripe', [(H - 9.2, R - .2), (H - 9.2, R + .10), (H - 4.0, R + .10), (H - 4.0, R - .2)], WH, axis='z', seg=72)))
    for i in range(4): a = pi / 4 + pi / 2 * i; L.append(weighted(lathe('hole', [(H - 1.6, 4.0), (H - .95, 4.0), (H - .85, 3.7), (H - .85, 0)], AN, at=(22.6 * cos(a), 22.6 * sin(a), 0), axis='z', seg=24)))
    L.append(weighted(lathe('bh', [(-H + 1.7, 7.4), (-H + .9, 7.4), (-H + .7, 7.0), (-H + .7, 0)], AN, axis='z', seg=32))); L += fuze(H + 2)
    for az in (pi, -pi / 3 + .1): L.append(wrap('SMOKE', 11.0, 24.0, az, R, WH)); L.append(wrap('WHITE', 7.0, 10.5, az, R, WH)); L.append(wrap('HAND GRENADE', 3.6, .5, az, R, YE)); L.append(wrap('LOT 0819-03', 3.2, -6.5, az, R, YE)); L.append(wrap('DO NOT INHALE', 3.2, -30, az, R, YE))
    z = H + 2; lv = lever([(-10.4, z + 18.6), (-9.4, z + 23.0), (-4.5, z + 24.6), (6, z + 24.8), (12.5, z + 23.4), (19.0, z + 17.5), (26, z + 9.5), (32.4, z + 2.0), (35.4, z - 8), (35.8, z - 24), (35.4, z - 46), (33.4, z - 58), (34.0, z - 63), (36.6, z - 67)], 34); return dict(main=L, lever=([lv], (-6.6, 0, z + 19.0)), pin=pull(z + 15.6))


def knife():
    from scipy.interpolate import PchipInterpolator as PC
    L = []; X0, X1 = 66.0, 246.0; T0 = 2.35; top = PC([60, 176, 190, 206, 224, 246], [13.6, 13.6, 11.4, 7.6, 3.2, -1.4]); bot = PC([60, 196, 212, 226, 238, 246], [-15.0, -15.0, -13.8, -10.8, -5.8, -1.7]); up = Matrix.Identity(3); R_ = []; X = sorted(set(np.r_[np.linspace(X0, 78, 7), np.linspace(78, 176, 12), np.linspace(176, X1, 26)].round(3))); lo = {}
    for x in X:
        zt, zb = float(top(x)), float(bot(x)); h = zt - zb; k = float(np.clip((x - 72) / 7, 0, 1)); q = float(np.clip((X1 - x) / 40, 0, 1)) ** .5; tt = T0 * (.35 + .65 * q); zg = zb + min(11.5, h * .52) * k + .6 * (1 - k); eb = .10 + (tt - .5) * (1 - k); s = float(np.clip((x - 174) / 10, 0, 1)); ts = (tt - .45) * (1 - s) + .14 * s; hs = min(.5, h * .2) + s * min(5.2, h * .30); fd = .85 * float(np.clip(min(x - 80, 170 - x) / 7, 0, 1)) ** .6 if 80 < x < 170 else 0; lo[x] = zg
        f1, f0 = (9.6, 3.2) if x < 172 else (zg + (zt - hs - zg) * .72, zg + (zt - hs - zg) * .25); S = [(ts, zt), (tt, zt - hs), (tt, f1 + .9 if x < 172 else f1 + .03 * h), (tt - fd, f1), (tt - fd, f0), (tt, f0 - .9 if x < 172 else f0 - .03 * h), (tt, zg), (eb, zb)]; R_.append([(x, y, z) for y, z in S] + [(x, -y, z) for y, z in reversed(S)])
    b = T.outward(loft('blade', R_, BL)); b.data.materials.append(mat(SS)); xs = np.array(X); zs = np.array([lo[x] for x in X])
    for p in b.data.polygons:                                                                       # 갈아 세운 날만 밝은 쇠
        c = p.center
        if c.x > 73 and c.z < np.interp(c.x, xs, zs) - .02 and abs(p.normal.x) < .9: p.material_index = 1
    weighted(b); L.append(b)
    # 손막이
    g = T.puff('guard', [(-67.2, 19.5, 3), (-62.0, 19.5, 2), (-62.0, -24.0, 2), (-68.6, -25.6, 3), (-69.4, -22.0, 3), (-66.4, -14, 8)], ST, 8.6, 1.5, 5, 3); L.append(g); weighted(g)
    # 손잡이: 가운데가 살짝 굵은 타원 기둥에 둥근 홈
    P = [(62.4, 10.6, 14.6), (60.6, 11.4, 15.4)]; wd = PC([-60, -40, -6, 24, 48, 60], [11.8, 11.2, 12.0, 11.4, 11.0, 11.6]); ht = PC([-60, -40, -6, 24, 48, 60], [15.6, 14.4, 15.6, 14.6, 14.2, 15.4]); x = 57.0
    for i in range(9):
        for d, c in ((0, 0), (-.5, 1.1), (-1.2, 1.55), (-2.0, 1.55), (-2.7, 1.1), (-3.2, 0)): P.append((x + d, float(wd(x + d)) - c, float(ht(x + d)) - c))
        x -= 3.2; [P.append((x - e, float(wd(x - e)) + .12, float(ht(x - e)) + .12)) for e in (3.2, 6.6)]; x -= 9.8
    P = [p for p in P if p[0] > -58] + [(-59.6, 11.9, 15.8), (-61.4, 11.0, 14.8)]; hd = loft('handle', [[(x, y, z) for y, z in T.oval(w, h, -h, 2.35, 40)] for x, w, h in P], RU); L.append(weighted(hd))
    pm = loft('pommel', [[(x, y, z) for y, z in T.oval(w, h, -h, 2.5, 40)] for x, w, h in ((-60.8, 11.2, 15.2), (-61.4, 12.0, 16.0), (-68.4, 12.4, 16.6), (-70.0, 11.8, 16.0), (-70.9, 10.4, 14.4))], ST); L.append(fin(pm, .25, 1, 40)); L.append(weighted(lathe('pin', [(-12.9, 0), (-12.9, 1.9), (12.9, 1.9), (12.9, 0)], SS, at=(-65.0, 0, 0), axis='y', seg=20))); return dict(main=L)


def build(): return {k: {q: v if q == 'lever' or k == 'knife' else T.strip(v) for q, v in d.items()} for k, d in {'frag': frag(), 'flash': flash(), 'smoke': smoke(), 'knife': knife()}.items()}
