"""던지는 것 넷과 전투칼, 지향성 지뢰(clay), 원격 폭탄(c4). 던지는 것과 칼의 원점은 몸통 가운데(칼은 손잡이 가운데), 위가 z, 안전 손잡이는 +x 쪽(y 축으로 -90~-130도 돌며 젖혀진다), 고리는 +y 쪽(+y 로 뽑는다). 칼날은 +x, 날은 아래(-z)
지뢰와 폭탄은 놓이는 바닥이 z=0. 지뢰의 볼록한 앞면은 +x, 폭탄은 긴 쪽이 x"""
import attach as T, bake; from kit import *
NAME = '투척물'; ATTACH = True; DEFAULT = {}; SOCKETS = {}
AN, ST, OL, OD, RU, YE, WH, MA, SS, BL, BR, PH, PO_ = 'anod', 'steel', 'olive', 'od', 'rubber', 'yellow', 'white', 'magal', 'stainless', 'blued', 'brass', 'phos', 'poly'
fin, ring, gear, move, spin = T.fin, T.ring, T.gear, T.move, T.spin
RED, PUR, TAPE = [n if n in bake.P else alt for n, alt in (('firered', 'redshell'), ('purple', 'blued'), ('tape', 'magal'))]        # 새 재질이 bake.py 에 아직 없으면 비슷한 것으로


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


def fire():
    """소이 수류탄: 연막탄과 같은 깡통에 붉은 회색 칠과 보라 띠"""
    R, H = 31.0, 59.0; bead = lambda z: [(z - 1.6, R), (z - .9, R + .55), (z + .9, R + .55), (z + 1.6, R)]; P = [(-H + 1.8, 0), (-H + 1.8, 28.4), (-H + .3, 29.6), (-H, 31.0), (-H + .6, 32.3), (-H + 2.8, 32.3), (-H + 3.8, R)] + bead(-H + 13) + bead(H - 13) + [(H - 3.8, R), (H - 2.8, 32.3), (H - .6, 32.3), (H, 31.0), (H - .3, 29.6), (H - 1.8, 28.4), (H - 1.8, 17.0), (H - .4, 15.6), (H + 1.4, 15.0), (H + 2, 14.2), (H + 2, 0)]; L = [weighted(lathe('body', P, RED, axis='z', seg=60))]
    L.append(weighted(ring('stripe', [(-14, R - .2), (-14, R + .10), (0, R + .10), (0, R - .2)], PUR, axis='z', seg=60)))
    for i in range(4): a = pi / 4 + pi / 2 * i; L.append(weighted(lathe('seal', [(H - 1.8, 4.6), (H - 1.45, 4.6), (H - 1.3, 4.3), (H - 1.3, 0)], PUR, at=(22.8 * cos(a), 22.8 * sin(a), 0), axis='z', seg=18)))
    L += fuze(H + 2)
    for az in (pi, -pi / 3 + .1): L.append(wrap('INCENDIARY', 7.8, 25.0, az, R, RU)); L.append(wrap('HAND GRENADE', 4.2, 14.0, az, R, RU)); L.append(wrap('LOT 1124-06', 3.4, -23.0, az, R, RU))
    z = H + 2; lv = lever([(-10.4, z + 18.6), (-9.4, z + 23.0), (-4.5, z + 24.6), (6, z + 24.8), (12.5, z + 23.4), (19.0, z + 17.5), (26, z + 9.5), (32.4, z + 2.0), (35.4, z - 8), (35.8, z - 24), (35.4, z - 46), (33.4, z - 58), (34.0, z - 63), (36.6, z - 67)], 30); return dict(main=L, lever=([lv], (-6.6, 0, z + 19.0)), pin=pull(z + 15.6))


def slab(n, P, m, z0, z1, f=lambda x, y, z: (x, y, z), seg=6):
    """위에서 본 모양 (x, y[, r]) 을 z0..z1 로 두껍게. f 로 자리를 옮긴다"""
    Q = fillet(P, seg); k = len(Q); return obj(n, [f(a, b, z) for z in (z0, z1) for a, b in Q], [tuple(range(k)), tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)


def arc4(cx, cz, r, a0, n=3): return [(cx + r * cos(a0 + pi / 2 * i / n), cz + r * sin(a0 + pi / 2 * i / n)) for i in range(n + 1)]


def clay():
    """지향성 지뢰: 앞으로 볼록하게 휜 판, 접이식 철다리 두 쌍. 먼저 펴서 만들고(앞면이 x=0, 너비가 y) 둥글게 휜다"""
    R, TH, H = 280.0, 32.0, 41.5; W = R * math.asin(108 / R); PV, LEG, SP = 56.0, 70.0, 23.0; X0 = 21.0; Z0 = H + 5.0; L = []; D = 1.5
    def to(x, y, z): a = y / R; return ((R + x) * cos(a) - R + X0, (R + x) * sin(a), z + Z0)            # z=0 을 다리 축에 둔다
    def bend(o): [setattr(v, 'co', to(*v.co)) for v in o.data.vertices]; return o
    # 몸통: 옆 단면을 너비 방향으로 이어 간다. 앞뒤 가장자리에 턱, 둘레에 앞뒤 껍데기가 만나는 줄
    def ring_(t, d):
        q = min(t, 9.0); h = H - 9 + (81 - (9 - q) ** 2) ** .5; b = min(t, 3.2); i = 3.2 - (3.2 ** 2 - (3.2 - b) ** 2) ** .5; r = 3.2; f, e = -i, -TH + i; g = .9 if t > .4 else 0
        return arc4(f - r, h - r, r, 0) + [(-18.6, h), (-19.0, h - g), (-20.2, h - g), (-20.6, h - g * .3)] + arc4(e + r, h - r, r, pi / 2) + [(e, h - 6), (e + d, h - 7.2), (e + d, -h + 7.2), (e, -h + 6)] + arc4(e + r, -h + r, r, pi) + [(-20.6, -h + g * .3), (-20.2, -h + g), (-19.0, -h + g), (-18.6, -h)] + arc4(f - r, -h + r, r, pi * 1.5) + [(f, -h + 6), (f - d, -h + 7.2), (f - d, h - 7.2), (f, h - 6)]
    E = [(0, 0), (.45, 0), (1.5, 0), (3.2, 0), (6.0, 0), (7.2, D), (9.0, D)]; ST_ = [(-W + t, t, d) for t, d in E] + [(y, 20, D) for y in np.linspace(-W + 9, W - 9, 15)[1:-1]] + [(W - t, t, d) for t, d in reversed(E)]; L.append(weighted(loft('body', [[to(x, y, z) for x, z in ring_(t, d)] for y, t, d in ST_], OD)))
    # 돋을새김: 앞은 바깥을 가리키는 겹화살과 과녁, 아래에 지어낸 점과 줄. 뒤는 가위표
    up = lambda P, x0, x1, m=OD, s=6: L.append(fin(slab('mk', P, m, x0, x1, lambda y, z, x: to(x, y, z), s), .35, 1, 40)); disc = lambda r, y, z, x0, x1, n=28: L.append(fin(slab('dot', [(y + r * cos(2 * pi * i / n), z + r * sin(2 * pi * i / n)) for i in range(n)], OD, x0, x1, lambda y, z, x: to(x, y, z)), .35, 1, 40))
    def hoop(ro, ri, y, z, x0, x1, n=28): L.append(weighted(loft('hoop', [[to(x, y + r * cos(a), z + r * sin(a)) for r, x in ((ri, x0), (ri, x1), (ro, x1), (ro, x0))] for a in [2 * pi * i / n for i in range(n + 1)]], OD, caps=False)))
    F0, F1 = -D - .6, -.15
    for e in (-1, 1):
        for i in range(3): y = 25 + 21 * i; up([(e * (y + a), 9 + b) for a, b in ((0, 12.5), (6.2, 12.5), (15.5, 0), (6.2, -12.5), (0, -12.5), (9.3, 0))], F0, F1)
        for y, w in ((13.5, 8), (31, 4), (44.5, 6), (59.5, 4), (76, 8)): up([(e * y - w, -23, 1), (e * y + w, -23, 1), (e * y + w, -17, 1), (e * y - w, -17, 1)], F0, F1, s=2)
    hoop(13.0, 9.2, 0, 9, F0, F1); disc(4.2, 0, 9, F0, F1, 20); disc(3.0, 0, -20, F0, F1, 16); B0, B1 = -TH + D + .6, -TH + .15; hoop(13.0, 9.6, 0, 6, B0, B1); [up([(a * cos(t) - b * sin(t), 6 + a * sin(t) + b * cos(t)) for a, b in ((-9.9, -1.6), (9.9, -1.6), (9.9, 1.6), (-9.9, 1.6))], B1 - k * .05, B0) for k, t in enumerate((pi / 4, -pi / 4))]
    for e in (-1, 1): up([(e * 58 - 28, -17, 4), (e * 58 + 28, -17, 4), (e * 58 + 28, 25, 4), (e * 58 - 28, 25, 4)], -TH + .7, B0, s=3)
    # 위: 조준 홈과 양쪽 구멍의 마개
    s_ = slab('sight', [(-13, H - 2), (13, H - 2), (10.5, H + 8.5, 1.6), (-10.5, H + 8.5, 1.6)], OD, -27, -5, lambda y, z, x: (x, y, z), 3); cut(s_, slab('c', [(-1.5, H + 3.4), (1.5, H + 3.4), (3.4, H + 12), (-3.4, H + 12)], OD, -40, 9, lambda y, z, x: (x, y, z))); cut(s_, slab('c', [(-20, H + 5.6), (20, H + 5.6), (20, H + 12), (-20, H + 12)], OD, -20, -12, lambda y, z, x: (x, y, z))); L.append(fin(bend(s_), .6, 2))
    for e in (-1, 1):
        G = [weighted(lathe('well', [(-9, 10.4), (6.0, 10.0), (7.2, 9.0), (7.2, 0)], OD, axis='z', seg=28)), weighted(gear('plug', [(7.0, 7.4, .7), (7.8, 8.0, .8), (12.4, 8.0, .8), (13.2, 7.4, .7)], PO_, 14, axis='z', T=[(0, 0), (.45, 0), (.6, 1), (.85, 1)])), weighted(lathe('stem', [(13.0, 5.4), (15.6, 5.2), (16.2, 4.6), (16.2, 0)], PO_, axis='z', seg=20)), fin(box('tab', -1.5, 1.5, -5.0, 5.0, 15.0, 21.0, PO_), .7, 2)]
        x, y, z = to(-16, e * 66, H - 1.5); M_ = Matrix.Translation((x, y, z)) @ Matrix.Rotation(e * 66 / R, 4, 'Z') @ Matrix.Rotation(radians(-e * 33), 4, 'X'); [(o.data.transform(M_), L.append(o)) for o in G]
    # 다리: 축 하나에 두 짝이 가위처럼 엇갈려 앞뒤로 벌어진다
    for e in (-1, 1):
        G = [weighted(lathe('rivet', [(-6.6, 0), (-6.6, 2.4), (-5.8, 3.2), (-5.0, 3.2), (-5.0, 1.9), (5.0, 1.9), (5.0, 3.2), (5.8, 3.2), (6.6, 2.4), (6.6, 0)], ST, axis='y', seg=16))]
        for k in (-1, 1):
            G.append(fin(prism('ear', [(-8.5, 7.5), (-6.0, 1.0, 2), (-4.2, -5.0, 4.2), (4.2, -5.0, 4.2), (6.0, 1.0, 2), (8.5, 7.5)], OD, k * 2.7, k * 5.0, 4), .4, 1)); g = [prism('leg', [(-4.4, 7.5, 4.2), (4.4, 7.5, 4.2), (4.4, -LEG + 15, 3), (.7, -LEG, .6), (-.7, -LEG, .6), (-4.4, -LEG + 15, 3)], PH, k * .25, k * 1.85, 4), prism('rib', [(-1.5, -9, 1.4), (1.5, -9, 1.4), (1.5, -LEG + 16, 1.4), (-1.5, -LEG + 16, 1.4)], PH, k * 1.6, k * 2.4, 3)]; [G.append(fin(spin(o, k * SP, 'Y'), .3, 1)) for o in g]
        x, y, _ = to(-16, e * PV, 0); M_ = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(e * PV / R, 4, 'Z'); [(o.data.transform(M_), L.append(o)) for o in G]
    lo = min(v.co.z for o in L for v in o.data.vertices); return dict(main=move(L, z=-lo))


def c4():
    """원격 폭탄: 비닐로 싼 덩어리에 검은 띠와 청테이프, 위에 수신기 상자"""
    HX, HY, ZB, ZT = 75.0, 27.5, 2.6, 38.6; L = []; rng = np.random.RandomState(4); K = [(rng.uniform(.05, .32), rng.uniform(.05, .32), rng.uniform(0, 6.28), rng.uniform(.5, 1)) for _ in range(9)]
    def dent(p):
        """비닐의 구김: 언제나 안쪽으로만 들어간다. 띠와 테이프 밑은 눌려 판판하다"""
        a, b = p[0], p[1] + p[2] * 1.1; h = sum(w * abs(sin(a * u + b * v * (1 if i % 2 else -1) + f)) ** 3 for i, (u, v, f, w) in enumerate(K)) / 3.2; return min(1.3, h) * (.25 if abs(abs(p[0]) - 50) < 11 else 1)
    def sect(hy, zb, zt, r, off=0, n=(9, 6, 5), c=3):
        """둥근 네모 단면 (y, z), 위 가운데에서 시작해 한 바퀴. 바깥으로 off"""
        P = []; hy, zb, zt, r = hy + off, zb - off, zt + off, r + off; A = [(hy, zt), (hy, zb), (-hy, zb), (-hy, zt)]; N_ = (n[1], n[2], n[1], n[0])
        for i, (y, z) in enumerate(A):
            cy, cz = y - math.copysign(r, y), z - (r if z == zt else -r); a0 = (pi / 2, 0, -pi / 2, pi)[i]; Q = [(cy + r * cos(a0 - pi / 2 * j / c), cz + r * sin(a0 - pi / 2 * j / c)) for j in range(c + 1)]; P += Q; y2, z2 = A[(i + 1) % 4]; cy2, cz2 = y2 - math.copysign(r, y2), z2 - (r if z2 == zt else -r); a1 = a0 - pi / 2; q = (cy2 + r * cos(a1), cz2 + r * sin(a1)); P += [(Q[-1][0] + (q[0] - Q[-1][0]) * j / N_[i], Q[-1][1] + (q[1] - Q[-1][1]) * j / N_[i]) for j in range(1, N_[i])]
        return P
    R_ = []
    for x, i in [(-HX, 3.4), (-HX + .5, 1.8), (-HX + 1.7, .5), (-HX + 3.6, 0)] + [(x, 0) for x in np.linspace(-HX + 7.5, HX - 7.5, 30)] + [(HX - 3.6, 0), (HX - 1.7, .5), (HX - .5, 1.8), (HX, 3.4)]:
        S = []; c_ = (ZB + ZT) / 2
        for y, z in sect(HY - i, ZB + i, ZT - i, 4.6 - i * .6):
            d = dent((x, y, z)) * (1 if i == 0 else .3); ny, nz = (np.sign(y) if abs(y) > HY - 4.7 else 0), (np.sign(z - c_) if abs(z - c_) > 13.3 else 0); q = max(1, hypot(ny, nz)); seam = .55 if y > HY - 1.5 and z < 17.5 else 0; S.append((x, y - ny / q * d - seam, z - nz / q * d))
        R_.append(S)
    L.append(weighted(loft('brick', R_, OD)))
    for e in (-1, 1):                                                                               # 양 끝의 접은 자리
        for j, P in enumerate(([(-HY + 3.6, ZB + 2.4), (HY - 3.6, ZB + 2.4), (13, ZB + 23, 2), (-13, ZB + 23, 2)], [(-HY + 3.0, ZT - 2.6), (-14, ZT - 25, 2), (14, ZT - 25, 2), (HY - 3.0, ZT - 2.6)])): L.append(fin(slab('fold', P, OD, HX - 1, HX + .5 + .5 * j, lambda y, z, x: (e * x, y, z), 2), .3, 1))
    # 길이 방향으로 두른 검은 천 띠
    pt = fillet([(-HX - 1.1, ZB, 4.5), (HX + 1.1, ZB, 4.5), (HX + 1.1, ZT, 4.5), (-HX - 1.1, ZT, 4.5)], 4); n = len(pt); sw, st = 11.0, 1.2; R_ = []
    for i, (x, z) in enumerate(pt):
        a, b = Vector(pt[i - 1]), Vector(pt[(i + 1) % n]); t = (b - a).normalized(); nx, nz = t.y, -t.x; R_.append([(x + nx * h, y, z + nz * h) for y, h in ((-sw, 0), (-sw, st * .7), (-sw + 1.0, st), (-sw + 1.6, st * .8), (sw - 1.6, st * .8), (sw - 1.0, st), (sw, st * .7), (sw, 0))])
    L.append(weighted(loft('strap', R_ + [R_[0]], RU, caps=False)))
    # 청테이프 두 줄: 비스듬히 한 바퀴 반쯤 감기고 끝이 겹친다
    for e, x0, s0 in ((-1, -50, 6), (1, 50, 20)):
        P = sect(HY, ZB, ZT, 4.6, .12, (15, 3, 11), 4); P = P[s0:] + P[:s0] + P[s0:s0 + 9]; m_ = len(P); R_ = []
        for i, (y, z) in enumerate(P):
            u = i / (m_ - 1); a, b = Vector(P[max(0, i - 1)]), Vector(P[min(m_ - 1, i + 1)]); t = (b - a).normalized(); ny, nz = -t.y, t.x; h = .05 + .75 * u + (float(np.clip((14.5 - abs(y)) / 3.2, 0, 1)) * st if abs(z - 20) > 14 else 0); xc = x0 + e * (u - .5) * 3.0; w = 10.5; j = rng.uniform(-.22, .22, 2) + (np.array([.9, -.9]) * (i % 2 * 2 - 1) if i in (0, m_ - 1) else 0); R_.append([(xc + q, y + ny * g, z + nz * g) for q, g in ((-w + j[0], h), (-w + j[0], h + .38), (-3.4, h + .40), (3.4, h + .40), (w + j[1], h + .38), (w + j[1], h))])
        L.append(weighted(loft('tape', R_, TAPE)))
    # 수신기: 아래 껍데기와 뚜껑, 나사 넷, 불빛, 짧은 안테나
    z = ZT + st; bx = lambda d, r: [(-29 + d, -17 + d, r), (29 - d, -17 + d, r), (29 - d, 17 - d, r), (-29 + d, 17 - d, r)]; L.append(slab('pad', bx(2.5, 2), RU, z - .4, z + 1.4, seg=2)); z += 1.2
    L.append(fin(slab('case', bx(0, 3.5), PO_, z, z + 9.4, seg=4), .7, 2)); L.append(slab('gap', bx(.8, 3), PO_, z + 9, z + 10.6, seg=3)); L.append(fin(slab('lid', bx(0, 3.5), PO_, z + 10.1, z + 15.6, seg=4), 1.0, 3)); zl = z + 15.6
    L.append(fin(slab('plate', [(-20, -8, 1.5), (4, -8, 1.5), (4, 8, 1.5), (-20, 8, 1.5)], AN, zl - .4, zl + .5, seg=2), .3, 1)); L.append(T.text('t', 'CH 07', 6.0, (-8, .2, zl + .52), Matrix.Identity(3), WH))
    for a in (-24.6, 24.6):
        for b in (-12.8, 12.8): L.append(weighted(lathe('sc', [(zl - .4, 2.0), (zl + .35, 2.0), (zl + .6, 1.5), (zl + .6, 0)], ST, at=(a, b, 0), axis='z', seg=12)))
    q = (15.0, -5.0); L.append(weighted(ring('bezel', [(zl - .4, 2.7), (zl - .4, 4.2), (zl + .7, 4.2), (zl + 1.1, 3.8), (zl + 1.1, 2.7)], AN, at=(*q, 0), axis='z', seg=20))); led = weighted(lathe('led', [(zl - .3, 2.72)] + [(zl + .8 + 2.6 * sin(a), 2.72 * cos(a)) for a in np.linspace(0, pi / 2, 5)], 'redplug', at=(*q, 0), axis='z', seg=18))
    A = [weighted(lathe('ant', [(-3, 4.0), (3.6, 4.0), (4.4, 3.2), (9.5, 2.7), (10.2, 2.0), (36, 1.75), (36.4, 2.5), (39.6, 2.5), (40.6, 1.7), (40.6, 0)], RU, axis='z', seg=16))]; M_ = Matrix.Translation((28.4, 9.0, z + 5.6)) @ Matrix.Rotation(radians(52), 4, 'Y'); [(o.data.transform(M_), L.append(o)) for o in A]
    # 전선 두 가닥: 상자에서 나와 헐겁게 꼬이며 덩어리로 들어간다
    C = curve([(-27.5, 2, z + 5), (-35, 2.4, z + 6.4), (-46, 5, z + 9), (-58, 11, z + 7), (-65.5, 16, z + 1), (-67.6, 17.4, ZT - 1.5)], 26); L.append(weighted(lathe('grm', [(ZT - .8, 6.0), (ZT + .7, 6.0), (ZT + 1.5, 5.2), (ZT + 1.7, 0)], RU, at=(-67.6, 17.2, 0), axis='z', seg=18))); L.append(weighted(lathe('grb', [(28.6, 4.4), (30.6, 4.4), (31.2, 3.8), (31.2, 0)], RU, at=(0, 2, z + 5), axis='x', seg=16)))
    for e, m in ((0, 'redplug'), (pi, YE)): L.append(wire('w', [(x, y + 1.25 * cos(i * .62 + e), h + 1.25 * sin(i * .62 + e)) for i, (x, y, h) in enumerate(C)], 1.0, m, k=6))
    return dict(main=L, led=([led], (*q, zl + 1.0)))


def pack_(K): return {k: {q: v if isinstance(v, tuple) or k == 'knife' else T.strip(v) for q, v in d.items()} for k, d in K.items()}
def build(): return pack_({'frag': frag(), 'flash': flash(), 'smoke': smoke(), 'knife': knife(), 'fire': fire(), 'clay': clay(), 'c4': c4()})
