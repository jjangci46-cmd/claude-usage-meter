"""볼트 저격총 (게임용 겉모습만). 공개 사진에서 잰 비율. m 은 기본 총열 끝(어깨)에서 뒤로 잰 mm, 총열 축이 z=0"""
from kit import *
from m870 import fin, moved, sdf, spl, slab, copy, puff, settle, lump, pin, round_x, ribs, stud, RX, RY, TR
NAME = '볼트 저격총'; DEFAULT = dict(front='std', stock='poly', mag='5')
PH, AN, PO, PT, ST, RU, BR, CU, OD = 'phos', 'anod', 'poly', 'polytex', 'steel', 'rubber', 'brass', 'copper', 'od'
RF, RB, RR, RAIL = 588., 764., 17.2, 29.6                                                          # 몸통 앞면, 뒤 다리 끝, 반지름, 레일 윗면
PLATE = -50.0; TG = 757.; MAG = (624., 700.)

# 끼우는 자리: 이름 = (m, y, z)
SOCKETS = {'optic': (680, 0, RAIL), 'optic0': (625, 0, RAIL), 'optic1': (728, 0, RAIL), 'irons': (RB, 0, RAIL + 4), 'eject': (RF + 77, -17, 5), 'trigger': (757.8, 0, PLATE - 13), 'maggrab': (662, 0, -78), 'butt': (1097, 0, -80),
           'front/std:muzzle': (0, 0, 0), 'front/short:muzzle': (101.6, 0, 0), 'front/heavy:muzzle': (0, 0, 0), 'front/heavy:top': (RF + 4 - 12 * 10.007 + 2.4, 0, RAIL),
           'stock/poly:grip': (822, 0, -52), 'stock/poly:gripend': (827, 0, -124), 'stock/poly:hold': (470, 0, -47.6), 'stock/poly:under': (355.4, 0, -53.4), 'stock/poly:left': (363.4, 34.4, -22), 'stock/poly:right': (363.4, -34.4, -22), 'stock/poly:butt': (1097, 0, -80),
           'stock/chassis:grip': (796, 0, -60), 'stock/chassis:gripend': (823, 0, -140), 'stock/chassis:hold': (470, 0, -45.6), 'stock/chassis:under': (349.4, 0, -49.2), 'stock/chassis:left': (348.4, 30.4, -19.4), 'stock/chassis:right': (348.4, -30.4, -19.4), 'stock/chassis:butt': (1077, 0, -78)}


def receiver():
    o = lathe('recv', [(RF, 11.4), (RF, RR - .8), (RF + .8, RR), (RB - 1.2, RR), (RB, RR - 1.2), (RB, 9.2)], PH, seg=80); cut(o, lathe('c', [(RF - 5, 11.4), (RB + 5, 9.3)], PH, seg=48)); cut(o, prism('c', [(RF + 38, -6.0, 5), (RF + 117, -6.0, 5), (RF + 117, 40), (RF + 38, 40)], PH, -40, 4.5, 8)); cut(o, box('c', RB - 13, RB + 5, -40, -5, -9.4, 2.4, PH)); fin(o, .6, 3, 30); L = [o]
    t = prism('tang', [(RB - 8, -22), (RB - 8, -13.8), (RB + 20, -13.8), *spl((RB + 28, -14.6), (RB + 34, -16.8), (RB + 40, -20.0)), (RB + 41, -26, 1), (RB + 20, -26)], PH, -8.6, 8.6, 8)
    for e in (-1, 1): c = box('c', -30, 60, 0, 30, -40, 10, PH); c.data.transform(TR(RB + 30, e * 8.6, 0) @ Matrix.Rotation(radians(-e * 9) if e > 0 else radians(9), 4, 'Z') @ (Matrix() if e > 0 else Matrix.Translation((0, -30, 0)))); cut(t, c)
    L.append(fin(t, .7, 2, 34)); lug = lathe('lug', [(RF - 4.6, 12), (RF - 4.6, RR + .4), (RF - 4.1, RR + .9), (RF - .5, RR + .9), (RF, RR + .4), (RF, 12)], ST, seg=72); L.append(weighted(lug))
    L.append(weighted(lathe('chamber', [(RF + 3, 11.3), (RF + 24, 11.3), (RF + 24.6, 10.6), (RF + 24.6, 8)], ST, seg=40))); bx = box('box', RB - 24, RB + 14, -9, 9, -44, -16, PH); L.append(fin(bx, .6, 2)); sf = prism('safe', [(RB + 5, -16, 2), (RB + 2, -9, 2), (RB + 10, 4.0, 3), (RB + 19, 8.0, 2), (RB + 21, 4.0, 2), (RB + 13, -2, 3), (RB + 13, -16, 2)], PH, -16.6, -14.4); L.append(fin(sf, .7, 2)); return L


def rail():
    r = picatinny('rail', RF + 4, 17, RAIL, AN, 0, base=1.0); L = [fin(r, .28, 2, 30)]; T = RAIL - 6.8
    for a, b in ((RF + 5, RF + 37), (RF + 118, RB + .4)): q = bar('pad', [(-8.4, T + .4), (8.4, T + .4), (9.6, T - 3.4, 2), (9.6, 9), (-9.6, 9), (-9.6, T - 3.4, 2)], AN, a, b); cut(q, lathe('c', [(RF - 9, RR - .05), (RB + 9, RR - .05)], AN, seg=80)); L.append(fin(q, .5, 2, 28))
    return L


def bottom():
    """밑판과 방아쇠울"""
    P = [(608, PLATE + 3), (608, PLATE - 2.4, 1.6), (MAG[0] - 6, PLATE - 3.4, 2), (MAG[1] + 9, PLATE - 3.4, 2), *spl((MAG[1] + 15, PLATE - 4.6), (MAG[1] + 23, PLATE - 14), (MAG[1] + 32, PLATE - 24.6), (MAG[1] + 48, PLATE - 29.4), (MAG[1] + 64, PLATE - 28.0), (MAG[1] + 77, PLATE - 21.0), (MAG[1] + 85, PLATE - 9.6)), (MAG[1] + 90, PLATE - 3.4, 2), (MAG[1] + 104, PLATE - 2.4, 1.6), (MAG[1] + 104, PLATE + 3)]; a = MAG[1]
    o = prism('bottom', P, PH, -13.4, 13.4, 8); cut(o, prism('c', [(a + 24, PLATE - .2, 3), *spl((a + 26, PLATE - 9), (a + 34, PLATE - 20.6), (a + 48, PLATE - 25.4), (a + 63, PLATE - 24.2), (a + 74, PLATE - 17.6), (a + 80.6, PLATE - 8)), (a + 82, PLATE - .2, 3)], PH, -40, 40))
    for e in (-1, 1): cut(o, prism('c', [(a + 14, PLATE - 3.6), (a + 12, PLATE - 60), (a + 100, PLATE - 60), (a + 100, PLATE - 3.6)], PH, e * 6.4, e * 40))
    cut(o, box('c', MAG[0] - .5, MAG[1] + .5, -12.0, 12.0, PLATE - 9, PLATE + 9, PH)); fin(o, .9, 3, 30); L = [o]
    well = prism('well', [(MAG[0] - 5, -22), (MAG[0] - 5, PLATE - 9.0, 1.5), (MAG[1] + 5, PLATE - 9.0, 1.5), (MAG[1] + 5, -22)], PH, -14.4, 14.4); cut(well, box('c', MAG[0] - .5, MAG[1] + .5, -11.8, 11.8, -90, 0, PH)); L.append(fin(well, .7, 3, 30)); mc = prism('mc', [(a + 5.4, PLATE - 5, 1), (a + 5.4, PLATE - 17, 2), (a + 8.6, PLATE - 19.4, 1.2), (a + 10.4, PLATE - 17, 1), (a + 9.4, PLATE - 5, 1)], PH, -7.0, 7.0); L.append(fin(mc, .6, 2))
    for m0 in (614.5, a + 97): s = lathe('bs', [(PLATE - 4.0, 0), (PLATE - 4.0, 3.4), (PLATE - 3.4, 4.2), (PLATE - 1, 4.2)], ST, at=(-m0, 0, 0), axis='z', seg=32); cut(s, box('c', m0 - 6, m0 + 6, -.6, .6, PLATE - 6, PLATE - 3.0, ST)); L.append(fin(s, .2, 2))
    return L


def trigger():
    a = TG; P = [(a - 3, PLATE + 6), (a - 2.4, PLATE - 4, 4), (a + 1.6, PLATE - 11.4, 6), (a + 1.0, PLATE - 17.6, 6), (a - 3.6, PLATE - 22.6, 1.4), (a - 1.4, PLATE - 23.8, 1.4), (a + 5.0, PLATE - 17.6, 7), (a + 5.8, PLATE - 10, 7), (a + 4.8, PLATE - 3, 5), (a + 6, PLATE + 6)]; return [settle(puff('trig', P, ST, 3.9, 2.4, step=2., grid=3., k=4))]


def bolt():
    b = lathe('blt', [(RF + 25.5, 0), (RF + 25.5, 7.6), (RF + 26.3, 8.8), (RB + 1, 8.8), (RB + 1, 0)], ST, seg=48); cut(b, prism('c', [(RF + 24, -2.6), (RF + 46, -2.6, 1), (RF + 46, 2.8, 1), (RF + 24, 2.8)], ST, -20, -7.6)); L = [fin(b, .3, 2)]; e = prism('ex', [(RF + 26, -2.0), (RF + 45, -2.0, 1), (RF + 45, 2.2, 1), (RF + 26, 2.2)], PH, -8.9, -7); L.append(fin(e, .3, 2))
    L.append(weighted(lathe('shr', [(RB + .6, 9.2), (RB + 1.2, 12.0), (RB + 2.4, 12.8), (RB + 14, 12.6), (RB + 28, 11.2), (RB + 38, 9.0), (RB + 41, 7.4), (RB + 42, 5.8), (RB + 42, 4.4), (RB + 39, 4.2), (RB + 39, 0)], PH, seg=56))); L.append(weighted(lathe('cock', [(RB + 36, 3.4), (RB + 41.6, 3.4), (RB + 42.4, 2.6), (RB + 42.4, 0)], ST, seg=24)))
    # 손잡이: 뿌리에서 옆으로 나와 뒤로 휜다
    K = [(RB - 6.0, -7.0, -2.6, 5.4, 5.0), (RB - 6.0, -15.0, -5.2, 5.0, 4.8), (RB - 4.4, -22.0, -8.2, 4.4, 4.4), (RB - .6, -29.0, -12.0, 4.0, 4.0), (RB + 5.0, -36.0, -16.4, 4.0, 4.0), (RB + 10.6, -42.4, -20.6, 4.6, 4.6)]; R_ = []
    for i, (m, y, z, a, c) in enumerate(K): p = Vector((-m, y, z)); q0 = K[max(0, i - 1)]; q1 = K[min(len(K) - 1, i + 1)]; d = Vector((-(q1[0] - q0[0]), q1[1] - q0[1], q1[2] - q0[2])).normalized(); u = Vector((1, 0, 0)); u = (u - d * u.dot(d)).normalized(); w = d.cross(u); R_.append([tuple(p + u * a * cos(t) + w * c * sin(t)) for t in [k * pi / 12 for k in range(24)]])
    L.append(weighted(loft('hnd', R_, ST))); k0 = Vector((-(RB + 9.4), -41.0, -19.6)); d = Vector((-5.6, -6.4, -4.2)).normalized(); kn = lathe('knob', [(0, 4.2), (1.0, 5.6), (3.4, 8.0), (4.0, 8.4), (4.6, 9.4), (6, 9.9), (14, 9.9), (15.4, 9.4), (16.0, 8.4), (16.8, 7.8), (18.6, 5.4), (19.4, 0)], ST, seg=48, R=Vector((-1, 0, 0)).rotation_difference(d).to_matrix(), at=tuple(k0)); L.append(weighted(kn)); return L


def rounds():
    """7.62x51 한 발. 밑동이 x=0, 앞이 +x"""
    f = Matrix.Scale(-1, 4, (1, 0, 0)); c = weighted(moved(lathe('case', [(.3, 0), (.3, 2.3), (0, 2.6), (0, 5.6), (.5, 6.0), (1.3, 6.0), (1.7, 5.2), (3.0, 5.2), (3.8, 5.95), (39.6, 5.72), (40.4, 5.5), (43.2, 4.5), (44.2, 4.35), (51.2, 4.32), (51.2, 3.8)], BR, seg=36), f)); b = weighted(moved(lathe('bul', [(50, 3.92), (54, 3.92), (58, 3.75), (62, 3.25), (66, 2.35), (69.4, 1.2), (70.8, .8), (70.9, 0)], CU, seg=32), f)); return [c, b]


# ------------------------------------------------------------------ 앞쪽
def barrel(m0, r0=11.4, flute=False):
    r1 = 15.2; b = lathe('barrel', [(m0 - 14, 0), (m0 - 14, 6.6), (m0 - 13.2, 7.4), (m0, 7.4), (m0, r0 - 1.0), (m0 + 1.0, r0), (RF - 70, r1 - .2 if not flute else r0 + 1.6), (RF - 58, r1), (RF + 1, r1)], PH, seg=96 if flute else 80)
    if flute: cut(b, lump('c', [moved(lathe('c', [(m0 + 44, 0), (m0 + 47, 1.4), (m0 + 53, 2.6), (m0 + 60, 3.0), (RF - 96, 3.2), (RF - 88, 2.8), (RF - 81, 1.4), (RF - 78, 0)], PH, at=(0, 0, r0 + 1.6), seg=20), RX(i * 360 / 8 + 22.5)) for i in range(8)], PH))
    cut(b, lathe('c', [(m0 - 20, 6.0), (m0 - 14, 5.4), (m0 - 12.6, 3.9), (m0 + 60, 3.9), (m0 + 60, 0)], PH, seg=40)); fin(b, .35, 2, 32) if flute else weighted(b); T_ = [(m0 - 12.4, 7.0)]                # 나사산
    for i in range(7): T_ += [(m0 - 12.0 + 1.35 * i, 7.98), (m0 - 11.75 + 1.35 * i, 7.98), (m0 - 11.35 + 1.35 * i, 7.35), (m0 - 11.05 + 1.35 * i, 7.35)]
    return [b, smooth(lathe('thr', T_ + [(m0 - 2.0, 7.0)], PH, seg=36), 25)]


def cover():
    """무거운 총열 위를 덮는 구멍 난 덮개와 레일"""
    a, b = 330., RF - 5.4; R0, R1 = 18.4, 21.0; A = radians(97); K = 34; T_ = [-A + 2 * A * k / K for k in range(K + 1)]; o = bar('cover', [(R1 * sin(t), R1 * cos(t)) for t in T_] + [(R0 * sin(t), R0 * cos(t)) for t in reversed(T_)], AN, a, b); H = []
    for t in (-68, 68):
        for i in range(7): c = prism('c', [(-12.0, -4.6, 4.5), (12.0, -4.6, 4.5), (12.0, 4.6, 4.5), (-12.0, 4.6, 4.5)], AN, 10, 30, 5); c.data.transform(TR(a + 24 + 34.0 * i, 0, 0) @ RX(90 - t)); H.append(c)
    cut(o, lump('c', H, AN)); n = 24; s = RF + 4 - n * 10.007; join(o, bar('w', [(-8.6, RAIL - 6.4), (8.6, RAIL - 6.4), (11.0, 17.2), (-11.0, 17.2)], AN, a, b)) ; cut(o, lathe('c', [(a - 5, R0), (b + 5, R0)], AN, seg=68)) ; L = [round_x(fin(o, .5, 1, 28), 14), fin(picatinny('crail', s, n, RAIL, AN, 0, base=.6), .28, 2, 30)]
    for m in (a + 6.0, b - 10): c = lathe('ring', [(m - 5, 12.0), (m - 5, 18.6), (m + 5, 18.6), (m + 5, 12.0)], AN, seg=64); cut(c, box('c', m - 9, m + 9, -30, 30, -40, -2.6, AN)); L.append(fin(c, .3, 2))
    return L


# ------------------------------------------------------------------ 총몸
def inlet(o, OD=PT):
    """총열과 몸통이 앉는 자리를 판다"""
    cut(o, lathe('c', [(200, 14.6), (RF - 70, 16.9), (RF - 6, 17.4), (RF - 6, 18.4), (RB + 1, 18.4), (RB + 1, 0)], OD, seg=64)); cut(o, prism('c', [(RF - 6, -19), (RF - 6, 30), (RB + 2, 30), (RB + 2, -19)], OD, -15.4, 15.4)); cut(o, lathe('c', [(RB, 13.6), (RB + 80, 13.6)], OD, seg=56)); cut(o, box('c', MAG[0] - 5.2, MAG[1] + 5.2, -14.6, 14.6, -90, 0, OD)); cut(o, box('c', MAG[1] + 24, MAG[1] + 82, -7, 7, -90, -10, OD)); cut(o, prism('c', [(607.8, PLATE - 30), (607.8, PLATE - .0), (804.2, PLATE - .0), (804.2, PLATE - 3.0), (MAG[1] + 88, PLATE - 3.4), (MAG[1] + 86, PLATE - 30)], OD, -13.6, 13.6)); cut(o, prism('c', [(RB - 14, -13, 5), (RB + 16, -13, 5), (RB + 16, 30), (RB - 14, 30)], OD, -60, -10)); return o


def st_poly():
    """앞덮개, 손잡이, 개머리판이 한 덩어리인 유리섬유 총몸"""
    P = [(300, -5.4, 2), (560, -4.4), (RB + 14, -4.4), *spl((RB + 22, -6.0), (RB + 36, -13.4), (RB + 52, -21.0), (RB + 70, -23.6), (RB + 88, -20.6), (RB + 104, -14.8), (RB + 124, -13.4), (RB + 200, -13.2), (RB + 300, -14.6)), (RB + 325, -14.8), (RB + 325, -155), *spl((RB + 316, -153.4), (RB + 220, -127.0), (RB + 150, -106.6), (RB + 118, -98.0), (RB + 100, -97.6), (RB + 88, -106.0), (RB + 82, -118.0)), (RB + 79.4, -125.6, 6), (RB + 47, -129.6, 7), *spl((RB + 42.8, -121.0), (RB + 39.0, -106.0), (RB + 37.0, -88.0), (RB + 36.6, -72.0), (RB + 35, -60.0)), (RB + 32, PLATE - .5, 6), (560, PLATE, 40), (420, -46.4, 60), (312, -43.0, 12), (298, -30, 14)]; u0 = RB
    def W(m, z): w = np.interp(m, [298, 320, 520, 600, 700, 760, 800, 830, 880, 960, 1060], [26, 27.4, 27.8, 25.4, 23.4, 22.6, 19.6, 18.6, 19.4, 21.4, 21.4]); g = np.clip((-z - 50) / 24, 0, 1) * np.clip((RB + 104 - m) / 20, 0, 1) * np.clip((m - RB - 20) / 14, 0, 1); return w + g * (np.interp(-z, [70, 90, 130], [17.6, 18.6, 20.0]) - w)
    def R(m, z): r = np.interp(m, [298, 310, 640, 760, 800, 900, 1060], [9, 14.5, 14.5, 14, 17, 18, 17]); t = np.clip((z + 26) / 14, 0, 1) * np.clip((RB + 34 - m) / 22, 0, 1); r = r + t * (3.6 - r); return np.where((z < -114) & (m < RB + 100), np.minimum(r, np.interp(-z, [114, 126], [16, 7])), r)
    o = slab(inlet(puff('fstock', P, OD, W, R, step=8., grid=13., k=7), OD), None, RB + 292); settle(o); b = RB + 292; L = [o, stud(b - 34, -138.4, 17)]
    for z0 in (-46., -108.): L.append(weighted(lathe('post', [(b - 4, 5.6), (b + 15, 5.6)], ST, at=(0, 0, z0), seg=36)))
    wl = lathe('wheel', [(b + 3.6, 4), (b + 3.6, 14.6), (b + 4.4, 15.4), (b + 9.4, 15.4), (b + 10.2, 14.6), (b + 10.2, 4)], AN, at=(0, 0, -77), seg=72); cut(wl, lump('c', [lathe('c', [(b, 1.1), (b + 13, 1.1)], AN, at=(0, 15.7 * cos(i * pi / 12), -77 + 15.7 * sin(i * pi / 12)), seg=8) for i in range(24)], AN)); L += [fin(wl, .25, 2), weighted(lathe('wp', [(b - 4, 4.6), (b + 15, 4.6)], ST, at=(0, 0, -77), seg=28))]
    B = lambda x0: [(x0, -14.0, 5), (x0 + 24, -14.4, 8), (x0 + 28.6, -80, 160), (x0 + 24, -148, 8), (x0, -146, 5)]; p = puff('pad', B(b + 13.6), RU, 21.4, lambda m, z: np.interp(m, [b + 13.6, b + 30, b + 42], [17, 17, 8]), step=7, grid=12, k=6); q = settle(slab(copy(p, PO), b + 14, b + 19.4)); L += [q, settle(ribs(slab(p, b + 19.8, None), -32, -130, 12))]
    ur = picatinny('ur', 318, 8, 53.4, AN, 180, base=3.0); L.append(fin(ur, .28, 1, 30))
    for t in (90, 270): r = picatinny('sr', 336, 6, 34.4, AN, 0, base=1.2); r.data.transform(TR(0, 0, -22) @ RX(t)); L.append(fin(r, .28, 1, 30))
    return L


def st_chassis():
    """알루미늄 차대: 권총손잡이, 높낮이를 맞추는 볼받침, 앞 레일"""
    S_ = [(-20.4, -5.0, 1.5), (-23.0, -8.4, 2), (-23.0, -30.0, 3), (-14.6, -45.6, 3), (14.6, -45.6, 3), (23.0, -30.0, 3), (23.0, -8.4, 2), (20.4, -5.0, 1.5)]; o = bar('fore', S_, AN, 300, 592, 5); H = []
    for e in (-1, 1):                                                                              # 옆과 빗면의 긴 구멍
        for i in range(5): c = prism('c', [(-15.0, -3.8, 3.7), (15.0, -3.8, 3.7), (15.0, 3.8, 3.7), (-15.0, 3.8, 3.7)], AN, 14.6, 40, 5); c.data.transform(TR(396 + 40.0 * i, 0, -19.4) @ RX(0 if e > 0 else 180)); H.append(c)
        for i in range(6): c = prism('c', [(-12.0, -3.2, 3.1), (12.0, -3.2, 3.1), (12.0, 3.2, 3.1), (-12.0, 3.2, 3.1)], AN, 17.4, 40, 5); c.data.transform(TR(396 + 34.0 * i, 0, -24.0) @ RX(-61.8 if e > 0 else -118.2)); H.append(c)
    cut(o, lump('c', H, AN)); cut(o, prism('c', [(290, -5), (290, -46), (296, -46), (309, -4)], AN, -40, 40)); a = MAG[1]
    M_ = [(588, -5.0), (806, -5.0, 3), (812, -14.0, 3), (814, -47.0, 4), (804.4, PLATE, 1), (a + 22, PLATE, 4), (a + 8, -57.0, 3), (616, -57.0, 5), (606, -45.6, 5), (588, -45.6)]; k = prism('mid', M_, AN, -20.6, 20.6, 6); cut(k, prism('c', [(640, -13, 3), (740, -13, 3), (740, -17.4, 2), (640, -17.4, 2)], AN, 18.6, 40)); cut(k, prism('c', [(640, -13, 3), (740, -13, 3), (740, -17.4, 2), (640, -17.4, 2)], AN, -40, -18.6))
    for e in (-1, 1): cut(k, prism('c', [(a + 20, -40.0, 5), (a + 20, -70), (830, -70), (830, -40.0)], AN, e * 14.6, e * 40))
    for q in (o, k): cut(q, lathe('c', [(200, 14.6), (RF - 70, 16.9), (RF - 6, 17.4), (RF - 6, 18.4), (RB + 1, 18.4), (RB + 1, 0)], AN, seg=64)); cut(q, prism('c', [(RF - 6, -19), (RF - 6, 30), (RB + 2, 30), (RB + 2, -19)], AN, -15.4, 15.4)); cut(q, lathe('c', [(RB, 13.6), (RB + 80, 13.6)], AN, seg=56))
    cut(k, box('c', MAG[0] - 5.2, MAG[1] + 5.2, -14.6, 14.6, -90, 0, AN)); cut(k, box('c', MAG[1] + 24, MAG[1] + 82, -7, 7, -90, -10, AN)); cut(k, prism('c', [(607.8, PLATE - 30), (607.8, PLATE), (804.2, PLATE), (804.2, PLATE - 30)], AN, -13.6, 13.6)); cut(k, prism('c', [(RB - 14, -13, 5), (RB + 16, -13, 5), (RB + 16, 30), (RB - 14, 30)], AN, -60, -10)); L = [fin(o, .6, 1, 28), fin(k, 1.0, 2, 30)]
    for m0, z0 in ((598, -36), (598, -14), (a + 26, -26), (a + 26, -14)):
        for e in (-1, 1): h = lathe('bh', [(e * 18, 0), (e * 18, 3.6), (e * 20.9, 3.6), (e * 21.3, 3.2), (e * 21.3, 1.9), (e * 20.2, 1.7), (e * 20.2, 0)], ST, at=(-m0, 0, z0), axis='y', seg=28); L.append(weighted(h))
    # 손잡이
    P = [(772, -44), (812, -44), *spl((813.4, -52), (814.6, -60), (819, -72), (829, -98), (838, -122), (843, -138)), (845.6, -146, 6), (809, -154.6, 6), *spl((806.6, -145), (801.4, -131), (797.6, -121), (796.4, -109), (790.4, -98), (789.6, -86), (783.4, -74), (778.6, -62.6)), (774, PLATE - 3.8, 3)]; W = lambda m, z: np.interp(-z, [44, 60, 80, 130, 155], [13.6, 13.4, 14.6, 15.4, 16.0]); R = lambda m, z: np.interp(-z, [44, 60, 140, 153], [12, 12.4, 13.0, 5.0]); Z = [([(792, -76, 5), (810, -70, 5), (834, -132, 5), (812, -139, 5), (803, -114, 5)], 'checker', .35)]; L.append(settle(puff('cgrip', P, PT, W, R, step=5., grid=8., k=6, zones=Z)))
    # 접히는 경첩과 뒤쪽 뼈대
    hg = prism('hinge', [(811, -15.0, 3), (836, -17.0, 3), (836, -47, 3), (811, -47, 3)], AN, -15.4, 15.4); cut(hg, box('c', 823.4, 824.6, -16, 11.6, -60, 0, AN)); L.append(fin(hg, .9, 2)); L.append(fin(lathe('hp', [(-50.4, 0), (-50.4, 5.2), (-15.6, 5.2), (-15.6, 0)], ST, at=(-824, 12.0, 0), axis='z', seg=32), .6, 2)); hb = lathe('hb', [(-17.6, 0), (-17.6, 4.6), (-15, 5.2), (-14, 5.2)], ST, at=(-830, 0, -31), axis='y', seg=28); L.append(weighted(hb))
    F = [(835, -17.0), (1036, -17.0, 3), (1042, -22, 4), (1042, -146, 6), (1021, -146, 8), (1010, -122, 20), (985, -88, 40), (900, -51, 60), (835, -46.6)]; fr = prism('frame', F, AN, -10.4, 10.4, 8); cut(fr, prism('c', [(930, -47, 8), (1018, -47, 8), (1024, -53, 7), (1024, -106, 10), (1006, -88, 24), (978, -66, 40)], AN, -40, 40, 8))
    for e in (-1, 1): cut(fr, prism('c', [(850, -25, 5), (906, -25, 5), (906, -38, 5), (850, -38, 5)], AN, e * 8.2, e * 30, 8))
    fin(fr, 1.2, 3, 30); L.append(fr)
    for m0 in (945., 1000.): L.append(weighted(lathe('cp', [(-30, 4.6), (4, 4.6)], ST, at=(-m0, 0, 0), axis='z', seg=28))); L.append(fin(lathe('cc', [(-18, 8.4), (-14.6, 8.4), (-14.0, 7.6), (-14.0, 4)], AN, at=(-m0, 0, 0), axis='z', seg=40), .4, 2))
    ch = puff('cheek', [(916, -9.6, 2.5), (918, 7, 9), (930, 12.4, 14), (1027, 12.4, 9), (1031, 5, 7), (1032, -9.6, 2.5)], PT, 19.0, lambda m, z: np.clip(3.0 + (z + 7.0) * 1.1, 3.0, 12.6), step=5, grid=9, k=6); cut(ch, prism('c', [(900, -20), (900, -2.0), (1050, -2.0), (1050, -20)], PT, -11.4, 11.4)); L.append(settle(ch)); kn = lathe('ck', [(-10, 0), (-10, 5), (-13.6, 5), (-13.6, 10.0), (-14.4, 10.8), (-21.4, 10.8), (-22.2, 10.0), (-22.2, 0)], AN, at=(-945, 0, -31), axis='y', seg=56); cut(kn, lump('c', [lathe('c', [(-25, 1.2), (-13, 1.2)], AN, at=(-945 + 11.2 * cos(i * pi / 9), 0, -31 + 11.2 * sin(i * pi / 9)), axis='y', seg=8) for i in range(18)], AN)); L.append(fin(kn, .3, 2))
    # 길이를 맞추는 판과 고무 받침
    B = lambda x0, x1: [(x0, -6, 5), (x1 - 3, -6.4, 7), (x1, -75, 160), (x1 - 4, -150, 8), (x0, -148, 5)]
    for i in range(2): L.append(fin(prism('sp', [(1042.2 + 5.6 * i, -7, 2), (1047.0 + 5.6 * i, -7, 2), (1047.0 + 5.6 * i, -149, 2), (1042.2 + 5.6 * i, -149, 2)], PO, -16.0, 16.0, 4), .8, 2))
    p = puff('cpad', B(1040, 1077), RU, 20.0, lambda m, z: np.interp(m, [1040, 1062, 1077], [15, 15, 7]), step=7, grid=12, k=6); L.append(settle(ribs(slab(p, 1053.8, None), -24, -132, 13)))
    r = picatinny('cur', 312, 8, 49.2, AN, 180, base=1.2); L.append(fin(r, .28, 1, 30))
    for t in (90, 270): r = picatinny('csr', 316, 7, 30.4, AN, 0, base=2.0); r.data.transform(TR(0, 0, -19.4) @ RX(t)); L.append(fin(r, .28, 1, 30))
    return L


def mag(n):
    z1 = {5: -88., 10: -122.}[n]; a, b = MAG; R_ = []; U = [(0, 9.0), (.02, 10.8), (.05, 11.5), (.27, 11.5), (.30, 10.5), (.38, 10.5), (.41, 11.5), (.60, 11.5), (.63, 10.5), (.71, 10.5), (.74, 11.5), (.94, 11.5), (.98, 10.8), (1, 9.0)]
    for z, k in ((-24, 0), (-62, 0), (-63.6, 1), (z1 + 8, 1), (z1 + 6.4, 0), (z1, 0)): Y = [y if u < .1 or u > .9 else 11.5 + (y - 11.5) * k for u, y in U]; R_.append([(-(b + (a - b) * u), -y, z) for (u, _), y in zip(U, Y)] + [(-(b + (a - b) * u), y, z) for (u, _), y in reversed(list(zip(U, Y)))])
    o = loft('mag', R_, PH); fin(o, .35, 2, 28); f = prism('floor', [(b + 1.2, z1 + 3.4, 1), (b + 1.2, z1 - 3.0, 1.6), (a - 3.0, z1 - 3.0, 1.6), (a - 3.0, z1 + 3.4, 1)], PO, -12.6, 12.6); fin(f, .8, 3); fo = prism('fol', [(b - 2, -23, 2), (a + 2, -23, 2), (a + 2, -30), (b - 2, -30)], PO, -9, 9); return [o, f, fin(fo, .8, 2)]


def build():
    G = {}; G['body'] = dict(main=receiver() + rail() + bottom(), bolt=(bolt(), (-(RB - 6), 0, 0)), trigger=(trigger(), (-(TG + 1), 0, PLATE + 6)), rounds=rounds())
    G['front/std'] = dict(main=barrel(0)); G['front/short'] = dict(main=barrel(101.6)); G['front/heavy'] = dict(main=barrel(0, 12.6, True) + cover())
    G['stock/poly'] = dict(main=st_poly()); G['stock/chassis'] = dict(main=st_chassis()); G['mag/5'] = dict(main=mag(5)); G['mag/10'] = dict(main=mag(10)); return G
