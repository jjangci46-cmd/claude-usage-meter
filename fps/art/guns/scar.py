"""SCAR-H 형 7.62mm 전투소총 (게임용 겉모습만). 모래색 알루미늄 윗몸통과 플라스틱 아랫몸통. m 은 기본(16인치) 총열의 맨 끝에서 뒤로 잰 mm.
윤곽은 같은 윗몸통을 쓰는 5.56mm 형의 옆면 사진(윗레일 홈 간격 10.007mm 로 환산)에서 쟀고, 탄창집과 탄창만 7.62mm 크기로 넓혔다"""
from kit import *
from scipy.interpolate import PchipInterpolator as PC
NAME = 'SCAR-H 소총'; DEFAULT = dict(front='std', stock='ugg', mag='20', iron='std')
TN, TX, PH, BL, ST, PO, PT, AN, RU, BR = 'tan', 'tantex', 'phos', 'blued', 'steel', 'poly', 'polytex', 'anod', 'rubber', 'brass'
ZT, MF, MR, HW, HT = 54.0, 214.0, 614.5, 20.5, 15.3                                                # 윗레일 높이, 윗몸통 앞끝과 뒤끝, 아래쪽 반폭, 위쪽 반폭
EYE, MI, MS, ZP = ZT + 33.4, 600.0, 198.0, 46.0                                                    # 가늠선 높이, 가늠자 자리, 가늠쇠 축의 자리와 높이
ZR, ZS, ZB = -2.5, 27.5, 27.0                                                                      # 옆 레일 가운데 높이와 겉면, 아래 레일 겉면
SOCKETS = {'optic': (476, 0, ZT), 'optic0': (400, 0, ZT), 'optic1': (552, 0, ZT), 'irons': (MI, 0, EYE), 'eject': (456, -22, 2), 'grip': (565, 0, -70), 'gripend': (593, 0, -134), 'trigger': (522, 0, -60), 'maggrab': (446, 0, -126), 'butt': (846, 0, -46)}
for _k, _m, _u, _s, _h in (('std', 14, 300, 270, 300), ('short', 90, 300, 270, 300), ('long', -87, 250, 160, 290)): SOCKETS.update({f'front/{_k}:muzzle': (_m, 0, 0), f'front/{_k}:under': (_u, 0, -ZB), f'front/{_k}:right': (_s, -ZS, ZR), f'front/{_k}:left': (_s, ZS, ZR), f'front/{_k}:top': (236, 0, ZT), f'front/{_k}:hold': (_h, 0, -ZB)})


# ── 도구 ──
def fin(o, w=.4, seg=2, ang=32): return weighted(bevel(o, w, 1 if w <= .5 else seg, ang))
def fine(o, w=.35, ang=30): return weighted(bevel(o, w, 2, ang))                                     # 눈앞에 오는 큰 부품은 두 단
def side(n, P, m, e, a, b, seg=5): return prism(n, P, m, *sorted((e * a, e * b)), seg)                # 한쪽 옆면에 붙는 판 (e=-1 오른쪽)
def move(o, x=0, y=0, z=0): o.data.transform(Matrix.Translation((x, y, z))); return o
def mirror(P): return P + [(-q[0], *q[1:]) for q in reversed(P)]                                     # 앞에서 본 단면의 반쪽을 양쪽으로


def pin(m0, z0, y0, y1, r, m=PH, seg=18, c=.35):
    """양 끝을 모따기한 짧은 원기둥 (y 방향)"""
    s = 1 if y1 > y0 else -1; return weighted(lathe('pin', [(y0, 0), (y0, r - c), (y0 + s * c, r), (y1 - s * c, r), (y1, r - c), (y1, 0)], m, at=(-m0, 0, z0), axis='y', seg=seg))


def screw(m0, z0, e, y, r=2.9, h=1.0, m=PH, s=1.5):
    """육각 홈이 파인 나사"""
    o = lathe('screw', [(e * (y - .6), r), (e * (y + h - .4), r), (e * (y + h), r - .4), (e * (y + h), 0)], m, at=(-m0, 0, z0), axis='y', seg=20); cut(o, lathe('c', [(e * (y + h - 1.0), s), (e * (y + h + 1), s)], m, at=(-m0, 0, z0), axis='y', seg=6)); return weighted(o)


def torus(R0, r, m, seg=28, k=8): return lathe('ring', [(r * cos(t), R0 + r * sin(t)) for t in [i * 2 * pi / k for i in range(k + 1)]], m, axis='z', seg=seg)


def cap(m0, m1, z, h, y0, y1, h1=None, m=TN, k=6):
    """옆면을 뚫거나 파는 길쭉한 구멍: y0 에서 반높이 h, y1 에서 h1"""
    h1 = h if h1 is None else h1; R_ = []
    for y, r in ((y0, h), (y1, h1)): a, b = m0 + h, m1 - h; R_.append([(-(b + r * sin(t)), y, z + r * cos(t)) for t in np.linspace(0, pi, k + 1)] + [(-(a - r * sin(t)), y, z - r * cos(t)) for t in np.linspace(0, pi, k + 1)])
    return loft('slot', R_, m)


def oval(m0, w, zt, zb, n, k=40, sh=0):
    """초타원 단면. sh 는 아래로 갈수록 뒤로 물러나는 정도"""
    c, h = (zt + zb) / 2, (zt - zb) / 2; R_ = []
    for i in range(k): t = 2 * pi * i / k; y, z = w * np.sign(cos(t)) * abs(cos(t)) ** (2 / n), c + h * np.sign(sin(t)) * abs(sin(t)) ** (2 / n); R_.append((-(m0 + (zt - z) * sh), y, z))
    return R_


# ── 몸통 ──
def section(): return mirror([(-HW, -10.0, 1.2), (-HW, 8.6, 10), (-HT - .6, 26.4, 6), (-HT, 28.0), (-HT, 40.4, .8), (-11.4, 44.8, 1), (-8.0, 46.4)])


def shell(m0, m1, inner):
    """윗몸통: 위는 좁고 아래는 넓은 단면. 앞쪽은 아래가 트였다"""
    o = bar('upper', section(), TN, m0, m1); cut(o, bar('c', mirror([(-17.0, -30), (-17.0, 7, 8), (-11.8, 25, 5), (-11.8, 37.6, 2)]), TN, m0 - 5, inner)); return o


def upper():
    o = shell(MF, MR, 396); cut(o, bar('c', mirror([(-14.6, -30), (-14.6, 14, 6), (-10.8, 25, 4), (-10.8, 37.6, 2)]), TN, 395, 608))
    for m0 in (247.2, 278.2, 309.4): cut(o, cap(m0, m0 + 23.8, 29.0, 3.3, -40, 40))                  # 위쪽 구멍 셋
    cut(o, cap(340, 487, 29.7, 3.1, -40, 40)); cut(o, lathe('c', [(-40, 5.2), (40, 5.2)], TN, at=(-484.4, 0, 30.2), axis='y', seg=24))   # 장전 손잡이 길, 뒤끝은 둥글게 넓다
    cut(o, prism('c', [(411.6, -8.2, 2), (520, -8.2, 2), (520, 11.6, 3), (411.6, 11.6, 3)], TN, -30, -19.7, 4)); cut(o, prism('c', [(414, -5.8, 2.4), (505, -5.8, 2.4), (505, 9.4, 2.4), (414, 9.4, 2.4)], TN, -30, 0, 5))
    L = [box('guide', 503, 607, -8.4, 8.4, 22.6, 36.6, PH), box('shield', MF + 3, 338, -1.2, 1.2, 22, 38.4, AN), fine(o, .5, 27), fine(picatinny('urail', MF + .4, 40, ZT, TN, 0, base=2.2)), weighted(lathe('oprod', [(206, 0), (206, 6.2), (398, 6.2), (398, 0)], PH, at=(0, 0, 23.2), seg=20))]
    df = loft('defl', [[(-m0, y, z) for y, z in Q] for m0, Q in ((494.6, [(-15, 9.6), (-26.0, 8.6), (-27.4, 5.0), (-26.6, -5.6), (-15, -7.4)]), (503.0, [(-15, 10.4), (-26.4, 9.0), (-28.0, 5.2), (-27.0, -6.6), (-15, -8.4)]), (512.0, [(-15, 9.6), (-24.6, 8.4), (-26.0, 4.8), (-25.0, -5.6), (-15, -7.6)]), (518.4, [(-15, 6.6), (-21.4, 5.8), (-22.0, 3.0), (-21.6, -3.0), (-15, -4.6)]))], RU); L.append(fin(df, 1.3, 2, 20))
    for e in (-1, 1):
        for m0, z0, y in ((607.0, 2.8, HW), (596.8, 2.8, HW), (527.0, 2.0, HW), (229.0, 32.0, HT)): L.append(screw(m0, z0, e, y - .5, 4.0, .9, PH, 1.9))
        # 총열을 잡는 옆 판: 앞으로 갈수록 얇다
        q = cap(359.4, 413.4, .4, 8.4, e * 19.6, e * 25.6, 7.4, AN, 7)
        for v in q.data.vertices:
            if abs(v.co.y) > 24 and -v.co.x < 385: v.co.y = e * (25.6 - 4.6 * ((385 + v.co.x) / 25.6) ** 1.4)
        L.append(fin(q, .7, 2, 30)); [L.append(screw(m0, -.4, e, 24.9, 3.4, 1.0, PH if m0 == 395.4 else ST, 1.7)) for m0 in (408.0, 395.4)]; L.append(screw(383.4, -.4, e, 24.7, 3.4, 1.0, ST, 1.7))
        L.append(weighted(move(torus(6.4, 1.35, PH), -607.0, e * 18.6, 34.0)))
    return L


def lower():
    o = prism('lower', [(470, -9.6), (470, -53), (594.6, -53, 7), (604.6, -43, 7), (606.4, -34, 3), (606.4, -9.6)], TX, -16.2, 16.2); mw = prism('mw', [(394.6, -9.6), (398, -22, 8), (404.0, -38, 10), (402.4, -58, 14), (397.4, -71.4, 2), (497.6, -83.6, 2), (498.4, -56, 7), (506, -48, 6), (506, -9.6)], TX, -18.0, 18.0); join(o, mw)
    join(o, prism('lip', [(400.0, -64.0, 1), (396.6, -68.0, 2), (397.0, -72.4, 2), (497.8, -84.8, 2.5), (498.8, -76.4, 1)], TX, -19.6, 19.6)); cut(o, prism('c', [(409.4, 0), (409.4, -100), (494.4, -100), (494.4, 0)], TX, -13.6, 13.6)); cut(o, box('c', 508, 540, -5.2, 5.2, -70, -20, TX)); cut(o, box('c', 470, 598, -12.8, 12.8, -38, 0, TX)); L = [fin(o, .8, 2, 27)]
    for e in (-1, 1):
        L.append(pin(403.0, -22.4, e * 15, e * 19.0, 4.9, PH, 26)); L.append(pin(558.4, -18.7, e * 15, e * 16.6, 2.4, PH, 18)); L.append(pin(524.6, -46.0, e * 15, e * 16.6, 2.3, PH, 18))
        # 탄창 멈치 둘레의 도드라진 테
        q = side('fence', [(483.4, -19.6, 5), (493.6, -19.6, 2), (495.0, -14.4, 3), (501.6, -14.4, 3), (503.0, -19.6, 2), (516.4, -19.6, 5), (516.4, -51.4, 5), (483.4, -51.4, 5)], TX, e, 16.6, 21.0, 4); cut(q, side('c', [(486.6, -29.6, 4), (504.6, -29.6, 4), (504.6, -48.2, 4), (486.6, -48.2, 4)], TX, e, 18.2, 40, 4)); cut(q, lathe('c', [(e * 18.0, 4.3), (e * 30, 4.3)], TX, at=(-510.0, 0, -33.7), axis='y', seg=20)); cut(q, side('c', [(498, -60), (500, -60), (500, -14), (498, -14)], TX, e, 19.4, 40)); L.append(fin(q, .6, 2, 30))
        L.append(pin(495.6, -39.0, e * 17, e * 21.4, 6.3, PH, 30, .7)); L.append(pin(510.0, -33.7, e * 17, e * 19.4, 3.3, PH, 20)); L.append(pin(498.4, -18.6, e * 20, e * 21.5, 1.8, PH, 14))
    L.append(fin(box('spacer', 606.0, 619.8, -13.0, 13.0, -33.0, -9.0, AN), .8, 2)); bp = bar('bplate', mirror([(-17.0, -14, 3), (-17.0, 18, 8), (-13.8, 30, 4), (-13.8, 47.6, 3)]), AN, 614.2, 620.0); L.append(fin(bp, .6, 2))
    G_ = [(492, -80), (494, -86.0, 3), (532, -88.0, 12), (546, -74.0, 9), (549, -58)]; I_ = [(545, -57), (542, -72.6, 7), (530.4, -84.0, 10), (497.4, -82.4, 1), (497.4, -80)]; L.append(fin(prism('guard', G_ + I_, TX, -7.4, 7.4, 6), 1.2, 2, 40)); return L


GF = [(537.0, -50.0), (538.4, -61.4), (542.0, -68.4), (546.6, -77.4), (551.6, -88.4), (555.0, -95.9), (557.4, -99.4), (561.8, -108.4), (567.2, -120.4), (572.4, -131.4), (576.4, -140.4), (578.2, -145.4)]
GB = [(593.0, -50.0), (587.4, -60.4), (585.6, -67.4), (588.6, -78.4), (594.0, -90.4), (598.0, -98.4), (600.2, -102.4), (605.0, -112.4), (610.6, -124.4), (616.0, -135.4), (620.6, -144.4), (622.4, -149.0)]


def grip():
    """권총손잡이. 앞뒤에는 가로 골, 옆면에는 마름모 새김"""
    K = np.linspace(0, 1, len(GF)); f = [PC(K, [p[j] for p in G]) for G in (GF, GB) for j in (0, 1)]; W_ = PC([0, .15, .3, .6, .9, 1], [15.4, 14.4, 13.8, 13.9, 15.0, 15.2]); R_ = []; N_ = 40; ex = lambda u: 4.0 if u < .06 else 2.7
    def at(u): a, b = Vector((float(f[0](u)), float(f[1](u)))), Vector((float(f[2](u)), float(f[3](u)))); return (a + b) / 2, (b - a) / 2, float(W_(u))
    def ring(u, d=0, dn=0, q=0):
        c, h, w = at(u); w -= d; n = 2 / ex(u); O = []
        for i in range(N_): t = 2 * pi * i / N_; k = 1 - (d + q * max(0, (abs(cos(t)) - .55) / .45) ** .5) / h.length; g = np.sign(cos(t)) * abs(cos(t)) ** n; O.append((-(c.x + h.x * k * g + dn * .45), w * np.sign(sin(t)) * abs(sin(t)) ** n, c.y + h.y * k * g - dn))
        return O
    for u in (0, .05, .1, .15, .2, .26, .32, .37): R_.append(ring(u))
    for i in range(18):
        u = .395 + i * .031; R_ += [ring(u), ring(u + .004, q=.6), ring(u + .013, q=.6), ring(u + .017)]
    R_ += [ring(u) for u in (.955, 1)] + [ring(1, .1, 2.2), ring(1, .9, 3.6), ring(1, 2.4, 4.4), ring(1, 5.0, 4.8)]; L = [smooth(loft('grip', R_, TX), 40)]; uu = np.linspace(.30, .93, 200); c_ = np.array([at(u)[0] for u in uu]); l_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c_, axis=0).T))]); nu, ns = 24, 7; ds = 1.0 / ns; pos = lambda i: float(np.interp(i / nu * l_[-1], l_, uu))
    for e in (-1, 1):
        v, F = [], []
        def surf(u, s, up): c, h, w = at(u); n = ex(u); p = c + h * s; return (-p.x, e * (w * (1 - abs(s) ** n) ** (1 / n) + up), p.y)
        for i in range(2 * nu - 1):
            for j in range(ns + (0 if i % 2 else -1)):
                q, s0 = (i + 1) / 2, -.5 + ds * (j + (.5 if i % 2 else 1)); k = len(v); v += [surf(pos(q - .47), s0, -.12), surf(pos(q), s0 + ds * .47, -.12), surf(pos(q + .47), s0, -.12), surf(pos(q), s0 - ds * .47, -.12), surf(pos(q), s0, .45)]; F += [(k, k + 1, k + 4), (k + 1, k + 2, k + 4), (k + 2, k + 3, k + 4), (k + 3, k, k + 4)]
        me = bpy.data.meshes.new('GEO-dia'); me.from_pydata(v, [], F); d = bpy.data.objects.new('GEO-dia', me); bpy.context.scene.collection.objects.link(d); me.materials.append(mat(TX)); me.update()
        if sum(p.normal.y * e for p in me.polygons) < 0: me.flip_normals()
        L.append(d)
    return L


def selector():
    """양쪽 조정간: 둥근 머리에 앞을 가리키는 뾰족한 쪽과 뒤로 뻗은 손끝 걸이. 가운데(단발) 자리로 45도 돌려 둔다"""
    L = []; c = (544.4, -31.2)
    for e in (-1, 1): L.append(pin(*c, e * 15.8, e * 20.0, 7.8, PH, 32, 1.4)); L.append(fin(side('point', [(c[0] - 11.4, c[1], .8), (c[0] - 4, c[1] + 6.4), (c[0] + 4, c[1] + 6.4), (c[0] + 4, c[1] - 6.4), (c[0] - 4, c[1] - 6.4)], PH, e, 16.6, 18.8), .5)); L.append(fin(side('tab', [(c[0] - 2, c[1] + 2.4, 2), (c[0] + 14.4, c[1] + 2.2, 2), (c[0] + 14.4, c[1] - 2.0, 2), (c[0] - 2, c[1] - 2.4, 2)], PH, e, 18.8, 24.0), .7, 2))
    M = Matrix.Translation((-c[0], 0, c[1])) @ Matrix.Rotation(radians(-45), 4, 'Y') @ Matrix.Translation((c[0], 0, -c[1])); [o.data.transform(M) for o in L]; return L


def trigger():
    P = [(531.6, -44), (530.8, -56, 8), (528.8, -65.6, 12), (528.2, -71, 5), (525.4, -78.4, 1), (522.0, -80.4, .9), (520.8, -79.0, .9), (523.8, -72.0, 6), (524.0, -65, 10), (522.6, -57, 8), (519, -50, 4), (518, -44)]; return [fin(prism('trig', P, PH, -4.0, 4.0, 5), .9, 2, 40)]


def bolt():
    """노리쇠뭉치와 왼쪽 장전 손잡이"""
    o = bar('carrier', mirror([(-13.6, -7.6), (-13.6, 13.6, 5), (-9.6, 24.0, 3), (-9.6, 35.6, 3)]), PH, 411.4, 502); cut(o, prism('c', [(424, 4.8, 2.4), (486, 4.8, 2.4), (486, -1.4, 2.4), (424, -1.4, 2.4)], PH, -30, -12.4)); L = [fin(o, .5)]
    L.append(weighted(lathe('head', [(400, 0), (400, 8.4), (401, 9.2), (413, 9.2)], ST, seg=32))); L.append(fin(box('arm', 339.6, 414, -9.0, 9.0, 24.6, 35.0, PH), .5)); at = (-346.0, 0, 29.7)
    P = [(8, 3.0), (17.0, 3.0), (17.4, 4.6), (18.6, 5.4), (24, 5.6), (25, 6.2), (27.4, 6.3), (28.0, 5.7), (29.0, 5.7), (29.6, 6.3), (32.0, 6.3), (32.6, 5.7), (33.6, 5.7), (34.2, 6.3), (43.4, 6.5), (44.6, 5.8), (44.6, 3.4), (38, 3.2), (38, 0)]; L.append(smooth(lathe('handle', P, PH, at=at, axis='y', seg=32), 40)); return L


def rounds():
    """튀어나가는 탄피 (7.62x51). 바닥이 x=0"""
    c = lathe('case', [(0, 0), (0, 5.7), (.5, 5.98), (1.3, 5.98), (1.8, 5.1), (3.0, 5.2), (3.6, 5.95), (39.6, 5.72), (43.4, 4.36), (51.2, 4.3), (51.2, 3.9), (43, 3.9)], BR, seg=28, R=Matrix.Rotation(pi, 3, 'Z')); return [weighted(c)]


# ── 앞쪽 ──
def barrel(s, r, flute=False):
    """소염기 없는 총열. s 는 어깨 자리, r 은 총구 쪽 굵기"""
    a = s - 14; b = lathe('barrel', [(a, 0), (a, 6.6), (a + .8, 7.4)] + [(a + 1.6 + i * 1.15, 7.5 - .42 * (i % 2)) for i in range(10)] + [(s - 1.2, 6.9), (s, 6.9), (s, r - .4), (s + .5, r), (166, r), (166.6, min(r, 7.8)), (206, min(r, 7.8)), (207, 9.6), (398, 9.6), (398, 0)], PH, seg=48)
    if flute:
        for i in range(6): c = cap(s + 26, 98, 0, 2.3, r + 1.2, r - 1.5, 1.2, PH); c.data.transform(Matrix.Rotation(i * pi / 3, 4, 'X')); cut(b, c)
    cut(b, lathe('c', [(a - 5, 5.4), (a + 1.4, 3.9), (a + 60, 3.9), (a + 60, 0)], PH, seg=24)); return weighted(b)


def gasblock():
    o = lathe('gb', [(166.8, 10.4), (167.6, 11.0), (201.6, 11.0), (202.4, 10.4)], ST, seg=40); join(o, bar('web', mirror([(-7.4, 0), (-7.4, 16, 3), (-8.4, 24, 5), (-7.0, 34.0, 3)]), ST, 178, 206, 5)); join(o, lathe('gc', [(176.8, 7.4), (177.4, 8.0), (211, 8.0)], ST, at=(0, 0, 23.2), seg=36)); join(o, box('pad', 188, 208, -7.6, 7.6, 30, 39.4, ST)); cut(o, lathe('c', [(160, 7.6), (220, 7.6)], ST, seg=36)); L = [fin(o, .5, 1, 27)]
    rg = lathe('reg', [(160.8, 0), (160.8, 6.0), (161.6, 6.8), (164.6, 6.8), (165.0, 9.0), (165.8, 9.7), (174.4, 9.7), (175.2, 9.0), (175.4, 6.0), (178, 6.0)], AN, at=(0, 0, 24.6), seg=32); [cut(rg, lathe('c', [(163, 2.0), (176, 2.0)], AN, at=(0, 10.6 * cos(i * pi / 4), 24.6 + 10.6 * sin(i * pi / 4)), seg=10)) for i in range(8)]; cut(rg, box('c', 150, 163.4, -1.1, 1.1, 14, 36, AN)); L.append(weighted(rg)); L.append(fin(box('spring', 170, 184, -3.0, 3.0, 11.0, 15.4, ST), .8, 2))
    for e in (-1, 1): L.append(pin(202.0, 34.6, e * 6.8, e * 10.6, 3.9, ST, 22, 1.2)); L.append(pin(186.0, 9.0, e * 5.6, e * 8.8, 1.8, PH, 14))
    return L


def tray(m0, m1):
    """아래 레일이 달린 검은 받침"""
    o = bar('tray', mirror([(-16.6, -8.0), (-16.6, -14.6, 2), (-10.2, -20.6, 1)]), AN, m0, m1); cut(o, lathe('c', [(m0 - 5, 11.4), (m1 + 5, 11.4)], AN, seg=32)); return o


def siderails(m0, n):
    """옆 레일 둘. 총열 축보다 조금 낮다"""
    L = []
    for t, e in ((90, -1), (-90, 1)):
        r = move(picatinny('sr', m0, n, ZS, AN, t, base=1.2), z=ZR); [cut(r, lathe('c', [(e * (ZS - 4.2), 3.7), (e * 40, 3.7)], AN, at=(-(m0 + 17.4 + 10.007 * i), 0, ZR), axis='y', seg=18)) for i in (0, n - 5)]; L.append(fin(r, .3, 1, 30)); L += [screw(m0 + 17.4 + 10.007 * i, ZR, e, ZS - 5.4, 3.0, .8, PH, 1.5) for i in (0, n - 5)]
    return L


def under(m0, n): return [fin(picatinny('br', m0, n, ZB, AN, 180, base=1.0), .3, 1, 30)]
def front(s, r, n, nb): return [barrel(s, r)] + gasblock() + [fin(tray(213, 392), .5)] + siderails(217, n) + under(214.6, nb)


def frontlong():
    """정밀형: 굵은 총열, 가스 뭉치 양옆과 아래를 감싸며 앞으로 나온 덮개"""
    o = bar('ext', mirror([(-HW, 9.0, 1.2), (-HW, -10.0, 4), (-13.0, -20.6, 3)]), TN, 104, 212.6); cut(o, bar('c', mirror([(-17.0, 30), (-17.0, -8.6, 4), (-10.4, -17.0, 3)]), TN, 90, 230)); [cut(o, cap(110 + 24.6 * i, 128 + 24.6 * i, -15.0, 2.6, -40, 40)) for i in range(4)]; b = bar('brace', mirror([(-17.6, 6.0, 2), (-17.6, -9, 4), (-10.6, -17.6, 3)]), AN, 106, 113.6); cut(b, lathe('c', [(90, 11.4), (130, 11.4)], AN, seg=36))
    return [barrel(-87, 9.4, True)] + gasblock() + [fine(o, .5, 27), fin(b, .4), fin(tray(213, 392), .5)] + siderails(107, 22) + under(105, 28)


# ── 가늠자 ──
def rearbase():
    c = MI; d = ZT; o = prism('clamp', [(c - 30, d - 5.8, 1), (c + 7, d - 5.8, 1), (c + 7, d + 6.6, 3), (c - 12, d + 6.6, 2), (c - 30, d + 1.8, 1.4)], PH, -12.6, 12.6); cut(o, bar('c', [(-10.75, 20), (10.75, 20), (10.75, d - 3.1), (8, d + .05), (-8, d + .05), (-10.75, d - 3.1)], PH, c - 60, c + 60)); cut(o, box('c', c - 60, c + 2.4, -8.6, 8.6, d + 1.2, 100, PH)); L = [fin(o, .5), pin(c - 23, d - 2.2, 11.6, 14.4, 3.0, PH, 20)]
    L.append(pin(c, d + 3.6, -13.4, 13.4, 2.4, ST, 18)); k = lathe('wk', [(-12.4, 8.2), (-13.2, 9.0), (-17.4, 9.0), (-18.2, 8.2), (-18.2, 0)], PH, at=(-c, 0, d + 3.6), axis='y', seg=36)
    for i in range(8): cut(k, lathe('c', [(-20, 2.0), (-10, 2.0)], PH, at=(-c + 10.2 * cos(i * pi / 4), 0, d + 3.6 + 10.2 * sin(i * pi / 4)), axis='y', seg=10))
    L.append(weighted(k)); e = lathe('drum', [(c + 5, 3.0), (c + 9, 3.0), (c + 9.6, 4.4), (c + 21, 4.4), (c + 21.8, 3.6), (c + 21.8, 0)], PH, at=(0, 0, d + 5.6), seg=24); L.append(weighted(e)); return L


def leaf():
    """세운 가늠자 판. 구멍 안지름 5mm, 둘레는 얇은 고리"""
    c, z = MI, ZT + 3.6; a = bar('leaf', mirror([(-7.2, z - 3.0, 1), (-7.2, z + 13, 3), (-3.0, EYE - 6.4, 4), (-2.7, EYE - 2)]), PH, c - 2.0, c + 2.0, 5); cut(a, bar('c', mirror([(-4.4, z + 4.0, 1.6), (-4.4, z + 12, 2), (-1.2, EYE - 9.4, 1.4)]), PH, c - 20, c + 20, 4)); cut(a, lathe('c', [(c - 9, 3.4), (c + 9, 3.4)], PH, at=(0, 0, EYE), seg=36)); return [fin(a, .3, 1, 28), weighted(lathe('ap', [(c - 1.7, 2.9), (c - 1.7, 3.6), (c - 1.4, 3.9), (c + 1.4, 3.9), (c + 1.7, 3.6), (c + 1.7, 2.9), (c + .5, 2.5), (c - .5, 2.5), (c - 1.7, 2.9)], PH, at=(0, 0, EYE), seg=48))]


def tower():
    """세운 가늠쇠. 가스 뭉치 위의 축에서 올라오고 기둥 끝이 EYE"""
    c, q = MS, EYE; t = bar('ft', mirror([(-6.8, ZP - 4.4, 3), (-6.8, q - 24, 4), (-10.4, q - 14, 5), (-10.4, q, 8), (-6.6, q + 7.6, 1.6), (-4.2, q + 6.4, 1.2), (-7.0, q - .6, 7), (-7.0, q - 8.4, 6), (-2.6, q - 12.4, 3)]), PH, c - 7, c + 7, 5)
    for s_ in (-1, 1): cut(t, prism('c', [(c + s_ * 22, 20), (c + s_ * 4.4, 20), (c + s_ * 4.4, ZP + 5), (c + s_ * 2.6, ZP + 14, 6), (c + s_ * 2.6, q - 16, 6), (c + s_ * 4.6, q - 8, 6), (c + s_ * 3.4, 110), (c + s_ * 22, 110)], PH, -20, 20, 5))
    cut(t, bar('c', mirror([(-3.8, ZP + 10, 1.6), (-3.8, q - 22, 1.6)]), PH, c - 30, c + 30, 4)); return [fin(t, .4, 1, 28), weighted(lathe('fp', [(q - 14, 2.8), (q - 8.6, 2.8), (q - 7.8, 1.8), (q - 7.0, 1.0), (EYE, .95), (EYE, 0)], ST, at=(-c, 0, 0), axis='z', seg=18))]


def frontbase():
    c = MS; o = prism('fbase', [(c - 9, 38.6), (c + 9, 38.6), (c + 9, ZP + 3.4, 3), (c + 4, ZP + 4.4, 3), (c - 4, ZP + 4.4, 3), (c - 9, ZP - 1, 3)], PH, -9.6, 9.6); cut(o, box('c', c - 20, c + 6.0, -7.1, 7.1, 40.4, 80, PH)); return [fin(o, .5), pin(c, ZP, -10.8, 10.8, 2.4, ST, 18)]


def lay(L, c, z, d):
    """세운 것을 (c, z) 둘레로 눕힌다. d>0 이면 앞으로"""
    M = Matrix.Translation((-c, 0, z)) @ Matrix.Rotation(radians(d), 4, 'Y') @ Matrix.Translation((c, 0, -z)); [o.data.transform(M) for o in L]; return L


def irons(up):
    A, B = leaf(), tower()
    if not up: lay(A, MI, ZT + 3.6, 90); lay(B, MS, ZP, 86)
    return rearbase() + A + frontbase() + B


# ── 개머리판 ──
def hinge():
    """몸통 뒤에 붙는 경첩 뭉치. 오른쪽 축으로 접힌다"""
    o = prism('hinge', [(619.8, 43, 3), (627, 43, 3), (629, 30, 4), (638.6, 28, 3), (638.6, -44, 3), (622.6, -44, 4), (619.8, -34, 4)], TX, -15.4, 16.4); bevel(o, 2.4, 3, 40); L = [weighted(o)]; at = (-632.4, -17.4, 0)
    L.append(fin(lathe('hpin', [(-43.6, 0), (-43.6, 5.2), (31.4, 5.2), (31.4, 0)], TX, at=at, axis='z', seg=28), .6, 2))
    for a, b in ((13.4, 31.0), (-6.4, 13.0), (-15.6, -6.8), (-33.4, -16.0), (-43.4, -33.8)): L.append(fin(lathe('knk', [(a, 0), (a, 6.7), (b, 6.7), (b, 0)], TX, at=at, axis='z', seg=30), .5))
    L.append(fin(box('hblk', 620, 634, -19.0, -12, -40, 27, TX), 1.2, 2)); [cut(L[-1], box('c', 623.0, 626.4, -30, -17.0, a, b, TX)) for a, b in ((-6, 12.4), (-33, -16.4))]; return L


def stockugg():
    """장화처럼 앞굽이 내려온 접이식. 뒤쪽이 앞뒤로 밀리는 형태를 가운데쯤 뺀 길이로 둔다"""
    D = 31.0; K = [638.4, 684, 724, 742, 752, 762]; T_ = PC(K, [44.8, 41.0, 36.8, 31.0, 28.6, 27.0]); W_ = PC(K, [17.0, 17.8, 18.4, 18.6, 18.6, 18.4]); L = hinge()
    hs = lambda m0, zb, z_t, w, d: [(-m0, y, z) for y, z in fillet([(-w + d, zb + d, 1.5), (-w + d, z_t - 14, 12), (-7.0, z_t - d, 10), (7.0, z_t - d, 10), (w - d, z_t - 14, 12), (w - d, zb + d, 1.5)], 5)]
    M_ = [638.6, 639.6] + list(np.linspace(650, 716, 6)) + [724, 732, 740, 748, 755, 760.6, 762.0]; o = loft('house', [hs(m0, -6.4, float(T_(m0)), float(W_(m0)), .9 if i in (0, len(M_) - 1) else 0) for i, m0 in enumerate(M_)], TX); cut(o, prism('c', [(744.6, 26.4, 3), (757.4, 23.6, 3), (757.4, 9.4, 6), (748.4, 9.4, 4)], TX, -40, 40, 5)); L.append(fin(o, .6, 2, 34))
    lo = bar('house2', mirror([(-16.6, -4.0), (-16.6, -33.0, 6), (-11, -39.8, 4)]), TX, 638.6, 770); cut(lo, prism('c', [(749.4, 0), (749.8, -6.4), (737.2, -40.0, 2), (737.2, -60), (800, -60), (800, 0)], TX, -40, 40)); L.append(fin(lo, .7, 2, 28))
    for e in (-1, 1): L.append(pin(646.6, 19.2, e * 16.0, e * 18.6, 3.0, PH, 20)); L.append(pin(747.0, .4, e * 17.6, e * 19.2, 3.8, TX, 24, .6))
    # 밀리는 뒤쪽
    E_ = []
    for i in range(9):                                                                             # 앞굽의 가로 골
        for t, k in ((i / 9 + .012, 0), ((i + .62) / 9, 0), ((i + .72) / 9, 1), ((i + .92) / 9, 1)): p = Vector((742.2 + D, -47)).lerp(Vector((783.6 + D, -114.4)), t); q = 2.6 * sin(pi * t) + 1.7 * k; E_.append((p.x + q * .85, p.y + q * .52))
    b = prism('butt', [(722, 21.8), (801 + D, 21.8, 2), (799 + D, -20), (791.0 + D, -117.0, 3), (787 + D, -118.4, 3)] + E_[::-1] + [(738.6 + D, -40, 3), (722, -36)], TX, -14.8, 14.8, 5)
    for e in (-1, 1): cut(b, cap(766.6, 799 + D, 12.3, 2.5, e * 13.2, e * 40, m=TX))
    bevel(b, 1.5, 2, 30)
    L.append(weighted(b)); [L.append(pin(792.8 + D, -46.6, e * 13.6, e * 15.6, 2.9, PH, 20)) for e in (-1, 1)]
    zs = np.linspace(28.8, -124.0, 30); R_ = []; f0, r0 = PC([-124, -116, -40, 20, 28.8], [786, 791.2, 797.0, 801.2, 803]), PC([-124, -118, -60, 0, 22, 28.8], [806.0, 809.4, 812.6, 817.6, 819.6, 814.0])
    for i, z in enumerate(zs):
        q = max(0, 1 - min(28.8 - z, z + 124.0) / 9.0); w = 18.0 - 8.0 * (1 - (1 - min(1, q) ** 2) ** .5); a, c = float(f0(z)) + D - 1.5, float(r0(z)) + D; R_.append([(-m0, y, z) for y, m0 in fillet([(-w, a), (-w, c, 4), (w, c, 4), (w, a)], 4)])
    pd = loft('pad', R_, RU); L.append(fin(pd, .5, 1, 38))
    for i in range(16): z = -108 + 8 * i; c = float(r0(z)) + D; L.append(fin(box('grv', c - 1.5, c + .9, -13, 13, z - 1.8, z + 1.8, RU), .5))
    return L


def stockfixed():
    """정밀 사격용 고정형: 볼받침과 어깨판을 손잡이로 돌려 맞춘다"""
    o = prism('fix', [(638.6, 42.0, 2), (664, 36.6, 14), (706, 36.6, 3), (706, 29.0, 2), (806, 29.0, 2), (806, 36.6, 3), (826, 36.6, 4), (826, -100.0, 5), (790, -100.0, 8), (782, -82, 10), (776, -60.0, 16), (742, -46.0, 20), (668, -40.6, 20), (638.6, -40.0, 3)], TX, -16.6, 16.6, 5)
    for e in (-1, 1): cut(o, side('c', [(656, 24, 6), (786, 24, 6), (786, -34, 8), (742, -34, 12), (656, -29, 6)], TX, e, 15.0, 40)); cut(o, side('c', [(796, 20, 5), (818, 20, 5), (818, -91, 5), (799, -91, 5)], TX, e, 15.4, 40))
    cut(o, prism('c', [(716, -6, 7), (774, -6, 7), (774, -28, 7), (716, -24.6, 7)], TX, -40, 40)); L = hinge() + [fin(o, 1.0, 2, 30)]
    ck = loft('cheek', [[(-m0, y, z) for y, z in fillet([(-17.8 + d, 31.0), (-17.8 + d, zt - 11, 9), (-8, zt, 7), (8, zt, 7), (17.8 - d, zt - 11, 9), (17.8 - d, 31.0)], 5)] for m0, zt, d in ((709, 49.0, 1.4), (710.6, 51.0, 0), (802, 51.0, 0), (803.6, 49.0, 1.4))], TX); L.append(fin(ck, .6, 2, 40)); [L.append(weighted(lathe('post', [(16, 3.6), (33, 3.6)], ST, at=(-m0, 0, 0), axis='z', seg=18))) for m0 in (732, 782)]
    def knob(m0, z0, r, h):
        k = lathe('knob', [(-15, 0), (-15, r), (-15 - h + .8, r), (-15 - h, r - .8), (-15 - h, 0)], PH, at=(-m0, 0, z0), axis='y', seg=32)
        for i in range(12): cut(k, lathe('c', [(-15 - h - 2, .9), (-16.6, .9)], PH, at=(-m0 + (r + .3) * cos(i * pi / 6), 0, z0 + (r + .3) * sin(i * pi / 6)), axis='y', seg=6))
        return weighted(k)
    L += [knob(757, 13.0, 7.4, 6), knob(807, -8, 6.6, 6)]
    for z0 in (18, -74): L.append(fin(lathe('rod', [(824, 0), (824, 4.2), (836, 4.2), (836, 0)], ST, at=(0, 0, z0), seg=20), .3))
    L.append(fin(prism('bplate', [(832.6, 31, 3), (837.4, 31, 3), (837.4, -98, 3), (832.6, -98, 3)], PH, -15.4, 15.4), .7, 2)); pd = loft('pad', [oval(m0, w, 33.4 - d, -100.0 + d, 4.4, 36) for m0, w, d in ((836.8, 16.6, .8), (837.4, 17.4, 0), (845.0, 17.4, 0), (847.6, 16.2, 1), (848.6, 14.4, 2.8))], RU); [cut(pd, box('c', 847.2, 856, -11.4, 11.4, -90 + 9.4 * i, -87.6 + 9.4 * i, RU)) for i in range(13)]; L.append(fin(pd, .4, 1, 40)); L.append(fin(prism('hook', [(784, -96), (820, -96), (820, -104.4, 2), (790, -104.4, 3)], TX, -8, 8), .8, 2)); return L


# ── 탄창 ──
def cartridge(at, tilt=0):
    R = Matrix.Rotation(pi, 3, 'Z'); c = lathe('rc', [(0, 0), (0, 5.7), (.5, 5.98), (1.3, 5.98), (1.8, 5.1), (3.0, 5.2), (3.6, 5.95), (39.6, 5.72), (43.4, 4.36), (51.2, 4.3), (51.2, 3.8)], BR, seg=18, R=R); b = lathe('rb', [(50, 3.9), (55, 3.9), (61, 3.2), (66, 1.9), (70, .6), (70.6, 0)], 'copper', seg=18, R=R)
    for o in (c, b): o.data.transform(Matrix.Translation((-at[0], at[1], at[2])) @ Matrix.Rotation(radians(-tilt), 4, 'Y')); weighted(o)
    return [c, b]


def magazine(h):
    """곧은 강판 탄창. h 는 바닥 높이. 아래로 갈수록 앞으로 조금 기운다"""
    b = 12.7; T = lambda z: .10 * max(0, -20 - z); U = [(0, 9.6, 0), (.014, 11.6, 0), (.04, b, 0), (.10, b, 0), (.115, b - .9, 0), (.135, b - .9, 0), (.15, b, 0), (.33, b, 0), (.348, b, 1), (.385, b, 1), (.403, b, 0), (.60, b, 0), (.618, b, 1), (.655, b, 1), (.673, b, 0), (.955, b, 0), (.985, b - 1.4, 0), (1, b - 3.6, 0)]; R_ = []; zs = [-6, -40, -84, -86.5, -89] + list(np.linspace(-94, h + 20, 3 if h > -140 else 5)) + [h + 17.5, h + 15, h]
    for z in zs:
        k = 1. if -88 > z > h + 16 else 0.; a, f_ = 493.0 - T(z), 411.4 - T(z); sl = lambda u: z + (a - f_) * u * .10 * max(0, min(1, (-50 - z) / 40)); R_.append([(-(a + (f_ - a) * u), -(y + 1.0 * q * k), sl(u)) for u, y, q in U] + [(-(a + (f_ - a) * u), y + 1.0 * q * k, sl(u)) for u, y, q in reversed(U)])
    o = loft('mag', R_, TN); L = [smooth(bevel(o, .35, 1, 42), 32)]; d = T(h); e_ = lambda m0: (493.0 - d - m0) * .10
    L.append(fin(prism('floor', [(494.6 - d, h + 1.2 + e_(494.6 - d), 1), (494.6 - d, h - 3.6 + e_(494.6 - d), 1.2), (409.4 - d, h - 3.6 + e_(409.4 - d), 1.2), (409.4 - d, h + 1.2 + e_(409.4 - d), 1)], TN, -13.8, 13.8), .8, 2)); [L.append(pin(424.0 - d, h + 13.0, e * 12, e * 13.6, 1.5, TN, 14)) for e in (-1, 1)]
    for e in (-1, 1): L.append(fin(bar('lipm', [(e * 11.9, -9), (e * 12.2, -4, 2), (e * 8.4, -.4, 2), (e * 7.4, -1.6), (e * 10.6, -5.2, 2), (e * 10.4, -9)], TN, 420, 491), .3))
    return L + cartridge((490.6, -2.4, -5.0), 1.5)


def build():
    G = {}; G['body'] = dict(main=upper() + lower() + grip(), bolt=bolt(), trigger=(trigger(), (-524.6, 0, -46)), selector=(selector(), (-544.4, 0, -31.2)), rounds=rounds())
    G['front/std'] = dict(main=front(14, 7.6, 11, 18)); G['front/short'] = dict(main=front(90, 7.6, 11, 18)); G['front/long'] = dict(main=frontlong())
    G['stock/ugg'] = dict(main=stockugg()); G['stock/fixed'] = dict(main=stockfixed()); G['mag/20'] = dict(main=magazine(-168)); G['mag/10'] = dict(main=magazine(-124)); G['iron/std'] = dict(main=irons(False)); G['iron/up'] = dict(main=irons(True)); return G
