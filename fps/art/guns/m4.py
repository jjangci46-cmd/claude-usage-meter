"""M4 계열 소총. 모양은 art/m4.py 에 있고, 여기서는 부품 단위로 나눈다. SPEC.md 의 본보기"""
import os, sys, importlib.util
_s = importlib.util.spec_from_file_location('m4base', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'm4.py')); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b); from kit import *
fin = b.fin
NAME = 'M4 카빈'; DEFAULT = dict(front='std', stock='m4', mag='30', iron='std')
# 끼우는 자리: 이름 = (m, y, z[, 도]). m 은 총구에서 뒤로 잰 mm
SOCKETS = {'optic': (465, 0, 30.4), 'optic0': (410, 0, 30.4), 'optic1': (560, 0, 30.4), 'eject': (455, -12, 4), 'grip': (571, 0, -58), 'gripend': (600, 0, -134), 'trigger': (515.4, 0, -52), 'maggrab': (455, 0, -110), 'butt': (770, 0, -30), 'irons': (561, 0, 63.8),
           'front/std:muzzle': (46.6, 0, 0), 'front/std:under': (279, 0, -29.0), 'front/std:right': (273, -29.0, 0), 'front/std:left': (273, 29.0, 0), 'front/std:top': (290, 0, 30.4), 'front/std:hold': (300, 0, -29),
           'front/short:muzzle': (153.6, 0, 0), 'front/short:under': (232, 0, -29.8), 'front/short:right': (222, -29.4, 0), 'front/short:left': (222, 29.4, 0), 'front/short:top': (240, 0, 30.4), 'front/short:hold': (304, 0, -21.2),
           'front/long:muzzle': (-42.4, 0, 0), 'front/long:under': (190, 0, -29.8), 'front/long:right': (142, -29.4, 0), 'front/long:left': (142, 29.4, 0), 'front/long:top': (160, 0, 30.4), 'front/long:hold': (268, 0, -21.2)}


def soft(o, w=.5, seg=2, ang=35):
    """휘어진 면을 합치지 않고 모서리만 깎는다"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=4e-3); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=4e-3); bm.to_mesh(o.data); bm.free(); q = o.modifiers.new('v', 'BEVEL'); q.width = w; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = radians(ang); q.use_clamp_overlap = False; q.profile = .62; apply(o); return weighted(o)


def bare():
    """소염기를 뺀 총열"""
    br = lathe('barrel', [(32, 0), (32, 4.6), (32.6, 5.9), (46.8, 5.9), (47.0, 8.55), (47.6, 8.75), (104.2, 8.8), (104.9, 8.3), (105.2, 7.35), (124.8, 7.35), (131.4, 8.9), (226, 8.9), (230, 9.6), (394, 9.6)], b.PH, seg=72); cut(br, lathe('c', [(20, 2.8), (60, 2.8), (60, 0)], b.PH, seg=24)); weighted(br); gt = weighted(lathe('gastube', [(178, 2.4), (400, 2.4)], b.ST, at=(0, 0, 16.2), seg=16)); return [br, gt]


def tube(d, rest):
    """총열. d 만큼 앞뒤로 옮긴 나사산 끝과 그 뒤의 굵기 변화"""
    o = lathe('barrel', [(32 + d, 0), (32 + d, 4.6), (32.6 + d, 5.9), (46.8 + d, 5.9), (47.0 + d, 8.55), (47.6 + d, 8.75)] + rest + [(396, 9.6), (396, 0)], b.PH, seg=72)
    for i in range(8): cut(o, lathe('c', [(33.6 + d + i * 1.5, 7), (33.6 + d + i * 1.5, 5.75), (34.1 + d + i * 1.5, 5.3), (34.6 + d + i * 1.5, 5.75), (34.6 + d + i * 1.5, 7), (33.6 + d + i * 1.5, 7)], b.PH, seg=48))
    cut(o, lathe('c', [(20 + d, 2.8), (70 + d, 2.8), (70 + d, 0)], b.PH, seg=24)); return weighted(o)


SECT = [(-10.5, 24.4, 3), (10.5, 24.4, 3), (20.8, 10.6, 6), (20.8, -10, 6), (9.5, -21.2, 6), (-9.5, -21.2, 6), (-20.8, -10, 6), (-20.8, 10.6, 6)]


def slim(k, slots, segs):
    """매끈한 레일 덮개. 뒤끝 398.9 에서 레일 홈 k 칸 앞까지. slots 는 긴 구멍의 시작 자리, segs 는 (방향, 가운데 m) 짧은 레일 조각"""
    AN, PH, ST = b.AN, b.PH, b.ST; m0 = 399.4 - 10.007 * k; f = m0 - .8; o = bar('slim', SECT, AN, f, 399.25, 5); cut(o, prism('c', [(f - 5, 9), (f, 9), (f + 6.4, -24), (f - 5, -24)], AN, -40, 40)); cut(o, lathe('c', [(f - 9, 17.7), (410, 17.7)], AN, seg=48)); cut(o, box('c', f - 9, 410, -6, 6, 5, 21.6, AN))
    def slot(a, m, w, h, dz=0, r=None): c = prism('c', [(m, dz - h, r or h * .98), (m + w, dz - h, r or h * .98), (m + w, dz + h, r or h * .98), (m, dz + h, r or h * .98)], AN, 13.5, 34, 4); c.data.transform(Matrix.Rotation(radians(a), 4, 'X')); cut(o, c)
    for m in slots:
        for a, dz in ((0, 0), (180, 0), (-90, 0), (-44.8, -.4), (-135.2, .4)): slot(a, m, 32, 3.6, dz)
        for a, dz in ((36.7, 4.6), (143.3, -4.6)): slot(a, m + 1.5, 12.4, 3.1, dz); slot(a, m + 18.1, 12.4, 3.1, dz)
    for e in (-1, 1): cut(o, lathe('c', [(e * 15, 4.7), (e * 30, 4.7)], AN, at=(-384.4, 0, 0), axis='y', seg=32))
    fin(o, .5, 1, 28); L = [o]; r = picatinny('rail', m0, k, 30.4, AN); r = join(r, box('rb', m0 + (k - 1) * 10.007 + 4.0, 399.25, -7.9, 7.9, 22.4, 27.4, AN)); fin(r, .28, 1, 30); L.append(r)
    for e in (-1, 1):                                                                              # 멜빵 구멍, 돌아가지 않게 받침부를 무는 귀, 죔쇠 나사
        L.append(weighted(lathe('qd', [(e * 19.6, 4.9), (e * 21.0, 4.9), (e * 21.2, 4.6), (e * 21.2, 3.9), (e * 18.6, 3.7), (e * 18.6, 0)], ST, at=(-384.4, 0, 0), axis='y', seg=32))); L.append(fin(prism('ear', [(392, 15.6), (405.6, 16.6, 2.4), (405.6, 23.6, 2.4), (392, 23.6)], AN, e * 11.15, e * 14.6), .4, 2))
    c = bar('lug', [(-11.0, -19.4), (11.0, -19.4), (9.4, -26.0, 2.6), (-9.4, -26.0, 2.6)], AN, 373.4, 396.4); cut(c, box('c', 383.9, 385.5, -30, 30, -40, -20.4, AN)); L.append(fin(c, .5, 2))
    for m in (378.6, 391): s_ = lathe('scr', [(-10.9, 0), (-10.9, 2.5), (-10.4, 2.8), (10.4, 2.8), (10.9, 2.5), (10.9, 0)], ST, at=(-m, 0, -23.0), axis='y', seg=24); [cut(s_, lathe('c', [(e * 9.7, 1.4), (e * 12, 1.4)], ST, at=(-m, 0, -23.0), axis='y', seg=6)) for e in (-1, 1)]; L.append(weighted(s_))
    for t, z, mc in segs:                                                                          # 부착물 자리의 짧은 레일 조각
        q = picatinny('seg', mc - 22.4, 5, z, AN, t, base=z - 6 - (20.4 if t in (90, 270) else 20.8))
        for i in (1, 3): c = lathe('c', [(z - 5.4, 2.4), (z + 4, 2.4)], AN, at=(-(mc - 22.4 + 2.39 + 10.007 * i + 5.0), 0, 0), axis='z', seg=24); c.data.transform(Matrix.Rotation(radians(t), 4, 'X')); cut(q, c)
        L.append(fin(q, .3, 2, 30))
        for i in (1, 3): c = lathe('sc', [(z - 6.4, 2.35), (z - 3.6, 2.35), (z - 3.6, 1.1), (z - 5.0, 1.1), (z - 5.0, 0)], ST, at=(-(mc - 22.4 + 2.39 + 10.007 * i + 5.0), 0, 0), axis='z', seg=20); c.data.transform(Matrix.Rotation(radians(t), 4, 'X')); L.append(weighted(c))
    L.append(weighted(lathe('nut', [(374, 9.4), (374, 14.6), (375, 15.4), (386, 15.4), (386.4, 17.4), (399.0, 17.4), (399.0, 9.4)], PH, seg=56))); return L


def gasblock(m0, m1, z=0):
    """덮개 속의 낮은 가스 블록과 가스관"""
    g = bar('gb', [(-5, 20.4, 2.4), (5, 20.4, 2.4), (5.4, 11), (-5.4, 11)], b.PH, m0, m1); join(g, lathe('c', [(m0, 12.4), (m1, 12.4)], b.PH, seg=48)); cut(g, lathe('c', [(m0 - 5, 8.7), (m1 + 5, 8.7)], b.PH, seg=48)); L = [fin(g, .5, 2)]; L.append(weighted(lathe('gastube', [(m1 - 2, 2.4), (400, 2.4)], b.ST, at=(0, 0, 16.2), seg=16)))
    for m in (m0 + 5, m1 - 5): L.append(weighted(lathe('gs', [(-13.2, 0), (-13.2, 1.2), (-12.2, 1.2), (-12.2, 2.1), (-10, 2.1)], b.ST, at=(-m, 0, 0), axis='z', seg=16)))
    return L


def flip(c):
    """앞쪽 레일에 세운 접이식 가늠쇠. 기둥 끝이 z 63.8"""
    PH, ST = b.PH, b.ST; o = prism('fb', [(c - 10.6, 24.8, 1), (c + 10.6, 24.8, 1), (c + 10.6, 33.6, 1.2), (c + 7, 35.4, 1), (c - 10.6, 35.4, 1.4)], PH, -12.6, 12.6); cut(o, bar('c', [(-10.75, 20), (10.75, 20), (10.75, 27.3), (8, 30.45), (-8, 30.45), (-10.75, 27.3)], PH, c - 30, c + 30)); cut(o, box('c', c - 20, c + 20, -8.6, 8.6, 31.6, 40, PH)); L = [fin(o, .4, 2)]
    t = bar('ft', [(-8.3, 31.8, 2), (8.3, 31.8, 2), (8.3, 45, 3), (11.4, 52.5, 5), (11.4, 64, 9), (7.4, 72.6, 1.6), (4.4, 71.2, 1.4), (7.3, 63.6, 8), (7.3, 56.5, 6.6), (0, 51.6, 5), (-7.3, 56.5, 6.6), (-7.3, 63.6, 8), (-4.4, 71.2, 1.4), (-7.4, 72.6, 1.6), (-11.4, 64, 9), (-11.4, 52.5, 5), (-8.3, 45, 3)], PH, c - 7, c + 7, 7)
    cut(t, prism('c', [(c - 20, 28), (c - 6.6, 28), (c - 6.6, 38), (c - 4.6, 50, 8), (c - 4.0, 80), (c - 20, 80)], PH, -20, 20, 7)); cut(t, prism('c', [(c + 20, 28), (c + 6.6, 28), (c + 6.6, 38), (c + 4.6, 50, 8), (c + 4.0, 80), (c + 20, 80)], PH, -20, 20, 7)); cut(t, bar('c', [(-4.4, 36.6, 1.6), (4.4, 36.6, 1.6), (4.4, 44.4, 1.6), (-4.4, 44.4, 1.6)], PH, c - 30, c - 3)); L.append(fin(t, .4, 2, 28)); L.append(weighted(lathe('fp', [(50, 3.0), (55.4, 3.0), (56.2, 1.9), (57.0, 1.0), (63.8, .95), (63.8, 0)], ST, at=(-c, 0, 0), axis='z', seg=24)))
    L.append(weighted(lathe('fax', [(-13.4, 0), (-13.4, 2.2), (-12.8, 2.7), (12.8, 2.7), (13.4, 2.2), (13.4, 0)], ST, at=(-c - 3.4, 0, 33.0 - 2.0), axis='y', seg=24))); k = lathe('fk', [(12.0, 4.4), (16.6, 4.4), (17.2, 3.8), (17.2, 0)], PH, at=(-c + 4.6, 0, 29.4), axis='y', seg=32); [cut(k, box('c', c - 12, c + 4, 16.4, 20, 28.9, 29.9, PH)) for _ in (0,)]; L.append(fin(k, .25, 2)); return L


def buis_up():
    """세운 접이식 가늠자. 가늠구멍 가운데가 (561, 63.8), 안지름 5.2"""
    PH, ST = b.PH, b.ST; q = b.buis(); [bpy.data.objects.remove(q[i], do_unlink=True) for i in (1, 3)]; L = [q[0], q[2], q[4]]; IZ = SOCKETS['irons'][2]
    u = prism('bu', [(520.6, 32.0), (520.6, 38, 2), (523.6, 40.4, 1.5), (549, 40.4, 2), (555, 36.6, 2), (555, 31.0)], PH, -8.2, 8.2); cut(u, prism('c', [(523.8, 36), (560, 34.6), (560, 60), (523.8, 60)], PH, -5.7, 5.7)); L.append(fin(u, .45, 2)); L.append(weighted(lathe('bh', [(-8.0, 0), (-8.0, 5.0), (-7.6, 5.4), (7.8, 5.4), (8.3, 4.9), (8.3, 3.0), (7.7, 2.6), (7.7, 0)], PH, at=(-561.0, 0, 34.4), axis='y', seg=40)))
    a = bar('bl', [(-5.4, 34), (5.4, 34), (5.4, 44, 3), (3.1, 52.5, 6), (2.7, 60.4), (-2.7, 60.4), (-3.1, 52.5, 6), (-5.4, 44, 3)], PH, 558.8, 563.0, 6); cut(a, prism('c', [(550, 47), (557.6, 47), (560.0, 52, 4), (560.0, 80), (550, 80)], PH, -20, 20)); cut(a, prism('c', [(570, 47), (564.2, 47), (562.2, 52, 4), (562.2, 80), (570, 80)], PH, -20, 20)); cut(a, bar('c', [(-2.1, 41, 1), (2.1, 41, 1), (2.1, 47, 1), (-2.1, 47, 1)], PH, 550, 570)); cut(a, lathe('c', [(550, 3.5), (570, 3.5)], PH, at=(0, 0, IZ), seg=40)); L.append(fin(a, .3, 2, 28))
    L.append(weighted(lathe('ap', [(559.4, 3.05), (559.4, 4.0), (559.8, 4.4), (562.2, 4.4), (562.6, 4.0), (562.6, 3.05), (561.3, 2.6), (560.7, 2.6), (559.4, 3.05)], PH, at=(0, 0, IZ), seg=64))); return L


def sop():
    """양옆에 통이 붙어 볼록한 볼받침형 개머리판"""
    L = b.stock(); [bpy.data.objects.remove(o, do_unlink=True) for o in (L[3], L[7])]; PO, RU = b.PO, b.RU; S_ = [(-10.4, 17.2, 9), (10.4, 17.2, 9), (23.5, 3.4, 9), (32.6, -10.0, 9), (32.6, -22.5, 9), (21, -33.0, 7), (-21, -33.0, 7), (-32.6, -22.5, 9), (-32.6, -10.0, 9), (-23.5, 3.4, 9)]
    o = bar('sbody', S_, PO, 612, 766, 8); cut(o, prism('c', [(605, 24), (611, 24), (613.4, 3), (622, -40), (605, -40)], PO, -50, 50)); cut(o, lathe('c', [(600, 15.0), (700, 15.0)], PO, seg=48)); [cut(o, prism('c', [(646, e_, .8), (742, e_, .8), (742, e_ + 1.7, .8), (646, e_ + 1.7, .8)], PO, s * 21, s * 40)) for s in (-1, 1) for e_ in (-1.6, -28.6)]; L.append(fin(o, 1.1, 3, 35)); N_ = [L[0], L[1], L[2]]
    for s in (-1, 1):                                                                              # 통 앞마개
        N_.append(weighted(lathe('cap', [(608.4, 0), (608.4, 6.6), (609.2, 7.8), (611.4, 8.4), (613.0, 8.4), (613.4, 7.8), (614.4, 7.8), (614.8, 8.8), (626, 8.8), (626, 0)], RU, at=(0, s * 22.2, -17.2), seg=40)))
    pd = prism('pad', [(762.6, -12), (776.2, -12), (776.0, -40, 20), (774.0, -64), (772.0, -88, 9), (766.0, -99.6, 9), (752.6, -101.4, 4), (748.4, -97, 3), (758.8, -93, 3), (762.6, -44)], RU, -19.4, 19.4, 8); w = bar('pw', [(y * .985, z - .1 if z > 0 else z + .5, r) for y, z, r in S_], RU, 764.6, 777.0, 8); cut(w, prism('c', [(770, 30), (772.6, 15, 6), (777.4, -8, 30), (776.2, -50), (790, -50), (790, 30)], RU, -60, 60)); join(pd, w); [cut(pd, box('c', 774.6, 780, -40, 40, -86 + 7 * i, -84.4 + 7 * i, RU)) for i in range(13)]; fin(pd, 1.7, 4, 40)
    return N_ + [o, pd] + L[4:7]


def fixed():
    """고정형 삼각 개머리판"""
    from scipy.interpolate import PchipInterpolator as PC
    L = b.stock(); [bpy.data.objects.remove(o, do_unlink=True) for o in L[2:]]; L = L[:2]; PO, RU = b.PO, b.RU
    top = lambda m: float(np.interp(m, [596.6, 606, 620, 766], [16.8, 18.4, 19.4, 19.6])); bot = PC([596.6, 616, 640, 664, 690, 752, 760, 766], [-24.6, -26.0, -31.4, -41.6, -57.4, -99.6, -103.4, -104]); R_ = []
    for m in (596.6, 598, 606, 614, 622, 630, 638, 646, 654, 662, 670, 680, 690, 712, 735, 752, 757, 762, 765.8): w = 15.6 + 4.8 * float(np.clip((m - 606) / 140, 0, 1)) ** 1.2 - (1.2 if m < 597 else 0); t, z = top(m), float(bot(m)); R_.append([(-m, y, z_) for y, z_ in fillet([(-w, t, 11), (w, t, 11), (w, z, 7), (-w, z, 7)], 7.01)])
    o = loft('fix', R_, PO); cut(o, lathe('c', [(560, 15.0), (690, 15.0)], PO, seg=48))
    for s in (-1, 1): q = prism('c', [(690, -2, 7), (752, -2, 7), (752, -84, 7), (694, -45.4, 16)], PO, min(s * 15.6, s * 40), max(s * 15.6, s * 40), 8); cut(o, q)
    cut(o, prism('c', [(716, -28, 5), (744, -28, 5), (744, -72.5, 5), (716, -53.6, 7)], PO, -50, 50, 7)); L.append(soft(o, .6, 2, 42))
    r = lathe('ring', [(596.4, 14.8), (596.4, 17.0), (597.2, 17.9), (603.4, 17.9), (604.2, 17.0), (604.2, 14.8)], b.PH, seg=56); L.append(fin(r, .3, 2)); sw = prism('sw', [(698, -58.0), (712, -67.4), (712, -76, 3), (706, -78.4, 3), (698, -70, 3)], b.PH, -3, 3); cut(sw, lathe('c', [(-9, 2.6), (9, 2.6)], b.PH, at=(-706.4, 0, -71.4), axis='y', seg=24)); L.append(fin(sw, .6, 2))
    pd = bar('pad', [(-20.6, 19.8, 11), (20.6, 19.8, 11), (20.6, -104, 7), (-20.6, -104, 7)], RU, 766.2, 778.0, 7); cut(pd, prism('c', [(772, 30), (773.0, 16, 9), (777.6, 0, 40), (776.4, -50), (773.4, -96), (770, -120), (800, -120), (800, 30)], RU, -60, 60)); fin(pd, 1.6, 4, 40); [cut(pd, box('c', 774.2, 790, -40, 40, -88 + 6.4 * i, -86.6 + 6.4 * i, RU)) for i in range(15)]; L.append(weighted(pd)); return L


def mag20():
    """짧은 20발 알루미늄"""
    AL = b.AL; T = lambda z: (-20 - z) / 112.; R_ = []; U = [(0, 9.4), (.012, 10.6), (.04, 11.2), (.10, 11.2), (.20, 11.2), (.216, 10.35), (.30, 10.35), (.316, 11.2), (.46, 11.2), (.476, 10.35), (.56, 10.35), (.576, 11.2), (.955, 11.2), (.985, 10.6), (1, 9.4)]
    for z in np.linspace(-20, -132, 22):
        a, c = 474.3 - 3.4 * T(z), 413.6 - 3.4 * T(z); k = max(0, min(1, (-z - 40) / 8)) * max(0, min(1, (124 + z) / 5)); G = lambda y, u: 11.2 + (y - 11.2) * (k if .1 < u < .9 else 1); sl = lambda u: z + (a - c) * u * .12 * max(0, T(z)); R_.append([(-(a + (c - a) * u), -G(y, u), sl(u)) for u, y in U] + [(-(a + (c - a) * u), G(y, u), sl(u)) for u, y in reversed(U)])
    o = loft('mag', R_, AL); weighted(bevel(o, .3, 2, 40)); L = [o, fin(prism('floor', [(472.6, -131.2, 1), (472.2, -135.2, 1), (408.6, -127.6, 1.4), (408.8, -123.6, 1)], AL, -11.9, 11.9), .5, 2)]; fl = prism('lock', [(452, -133.6), (451.8, -134.9, .6), (428, -132.0, .6), (428, -130.6)], b.ST, -6.4, 6.4); L.append(fin(fl, .2)); L.append(fin(prism('follow', [(470, -13.4, 2), (418, -13.4, 2), (418, -24), (470, -24)], b.PO, -9.6, 9.6), .8, 3)); return L


def magp30():
    """가로 골이 진 플라스틱 30발"""
    from scipy.interpolate import PchipInterpolator as PC
    PO = 'poly'; rear = PC([16, 60, 78, 90, 110, 127, 150, 175, 200], [474.4, 474.3, 474.6, 474.4, 472.2, 468.6, 462.0, 453.0, 442.6]); front = PC([16, 60, 70, 85, 105, 125, 148, 164, 200], [413.6, 413.6, 412.0, 410.4, 407.0, 402.2, 395.6, 390.6, 378.6]); R_ = []; U = [(0, 7.0), (.02, 9.6), (.05, 10.9), (.09, 11.2), (.15, 11.2), (.175, 10.4), (.60, 10.4), (.625, 11.2), (.70, 11.2), (.725, 10.4), (.90, 10.4), (.925, 11.2), (.95, 10.9), (.98, 9.4), (1, 6.6)]; Z = [-20, -50, -62, -70, -78, -84]; W = [0, 0, 0, 0, 0, 0]; z = -88.
    for i in range(9): Z += [z, z - 1.0, z - 4.6, z - 5.6, z - 8.4]; W += [0, 1, 1, 0, 0]; z -= 9.6
    Z += [-176, -178]; W += [0, 0]
    for z, w in zip(Z, W):
        a, c = float(rear(-z)), float(front(-z)); t = (z + 20) / -158; k = max(0, min(1, (-z - 72) / 8)); sl = lambda u: z + (a - c) * u * .232 * max(0, t); g = lambda u, y: 11.2 + (y - 11.2) * (k if .1 < u < .92 else 1) + (.95 * w if .16 < u < .72 else .5 * w if .72 < u < .91 else 0) + .55 * k * (.05 <= u <= .95); f = lambda u: (a + (c - a) * u) + (-1.1 * w * (u > .97)) + (.8 * w * (u < .03)); R_.append([(-f(u), -g(u, y), sl(u)) for u, y in U] + [(-f(u), g(u, y), sl(u)) for u, y in reversed(U)])
    o = loft('mag', R_, PO); weighted(bevel(o, .28, 2, 30)); fl = prism('floor', [(455.8, -172.0, 2), (453.4, -183.4, 3), (387.0, -167.0, 3), (386.0, -161.0, 2), (389.0, -156.4, 2)], PO, -14.0, 14.0, 7); cut(fl, prism('c', [(430, -182), (429.2, -174.8, .6), (425.4, -173.8, .6), (426, -181)], PO, -40, 40)) if False else None; L = [o, fin(fl, 1.5, 4, 35)]; bt = prism('btn', [(424.8, -174.2, .6), (424, -177.4, .6), (416, -175.4, .6), (416.8, -172.2, .6)], PO, -3.6, 3.6); L.append(fin(bt, .3)); L.append(fin(prism('follow', [(470, -13.4, 2), (418, -13.4, 2), (418, -24), (470, -24)], 'tan', -9.6, 9.6), .8, 3)); return L


def mag60():
    """넓적한 60발 드럼"""
    PO = 'poly'; R_ = []
    for z, d, y, e in ((-20, 0, 11.2, 0), (-60, 0, 11.2, 0), (-78, 0, 11.4, 1), (-84, -.6, 13.0, 1.6), (-96, -1.8, 13.6, 1.8), (-112, -3.4, 17, 2)):
        a, c = 474.3 + d + e, 413.6 + d - e; R_.append([(-(a + (c - a) * u), -y * q, z + (a - c) * u * .16 * max(0, min(1, (-60 - z) / 40))) for u, q in ((0, .70), (.03, .93), (.07, 1), (.93, 1), (.97, .93), (1, .70))] + [(-(a + (c - a) * u), y * q, z + (a - c) * u * .16 * max(0, min(1, (-60 - z) / 40))) for u, q in ((1, .70), (.97, .93), (.93, 1), (.07, 1), (.03, .93), (0, .70))])
    t = loft('tower', R_, PO); L = [weighted(bevel(t, .5, 3, 30))]; [L.append(fin(prism('rib', [(466 + 2, -88 - 7 * i, 1), (424, -80.6 - 7 * i, 1), (424, -84.2 - 7 * i, 1), (466 + 2, -91.6 - 7 * i, 1)], PO, -14.6, 14.6), .6, 2)) for i in range(2)]
    T = Matrix.Translation((-438, 0, -147)) @ Matrix.Rotation(radians(-9), 4, 'Y'); D = lambda n, P, m, s=80: lathe(n, P, m, seg=s); d = D('drum', [(-33.6, 0), (-33.6, 44), (-32.6, 46), (-29.6, 47.2), (-28.6, 52.6), (-26.0, 55.2), (-9.0, 56.4), (-8.2, 55.4), (-4.4, 55.4), (-3.6, 56.4), (3.6, 56.4), (4.4, 55.4), (8.2, 55.4), (9.0, 56.4), (26.0, 55.2), (28.6, 52.6), (29.6, 47.2), (32.6, 46), (33.6, 44), (33.6, 0)], PO)
    for s in (-1, 1):                                                                              # 앞뒤 뚜껑의 방사 골과 가운데 접시
        cut(d, D('c', [(min(s * 31.8, s * 40), 16.0), (max(s * 31.8, s * 40), 16.0)], PO, 64))
        for i in range(24): a = 2 * pi * (i + .5) / 24; c = prism('c', [(min(s * 32.4, s * 40), 21, .1), (max(s * 32.4, s * 40), 21, .1), (max(s * 32.4, s * 40), 41, .1), (min(s * 32.4, s * 40), 41, .1)], PO, -2.1, 2.1); c.data.transform(Matrix.Rotation(a, 4, 'X')); cut(d, c)
    fin(d, .55, 2, 30); d.data.transform(T); L.append(d)
    for s in (-1, 1): q = D('hub', [(s * 30, 0), (s * 30, 9.0), (s * 33.4, 9.0), (s * 34.2, 8.2), (s * 34.2, 4.0), (s * 33.2, 3.4), (s * 33.2, 0)], PO, 48); weighted(q); q.data.transform(T); L.append(q)
    for i in range(20):                                                                            # 테두리의 손끝 홈
        a = 2 * pi * (i + .5) / 20
        if abs((a + pi / 2 * 3) % (2 * pi) - 0) < .1: continue
        q = bar('kn', [(-2.6, 55.0, .6), (2.6, 55.0, .6), (2.0, 57.7, .8), (-2.0, 57.7, .8)], PO, -25, -10, 2); q2 = bar('kn', [(-2.6, 55.0, .6), (2.6, 55.0, .6), (2.0, 57.7, .8), (-2.0, 57.7, .8)], PO, 10, 25, 2)
        for w in (q, q2): fin(w, .4, 1); w.data.transform(T @ Matrix.Rotation(a, 4, 'X')); L.append(w)
    L.append(fin(prism('follow', [(470, -13.4, 2), (418, -13.4, 2), (418, -24), (470, -24)], 'tan', -9.6, 9.6), .8, 3)); return L


def build():
    G = {}; G['body'] = dict(main=b.upper() + b.lower() + b.grip(), bolt=b.bolt(), dust=(b.dustcover(), (0, -16.4, -8.4)), trigger=(b.trigger(), (-515.4, 0, -38.6)), selector=(b.selector(), (-542.8, 0, -34.2)), charge=b.charging(), catch=(b.boltcatch(), (-481.6, 13, -31)), rounds=b.rounds())
    hg = b.handguard(); cv = b.covers(); G['front/std'] = dict(main=bare() + b.fsb() + hg + cv[:2]); [bpy.data.objects.remove(o) for o in cv[2:]]
    G['stock/m4'] = dict(main=b.stock()); G['mag/30'] = dict(main=b.magazine()); G['iron/std'] = dict(main=b.buis()); G['iron/up'] = dict(main=buis_up())
    G['front/short'] = dict(main=[tube(107, [(226, 8.75), (230, 9.6)])] + gasblock(205, 227) + slim(23, [178 + 40 * i for i in range(5)], ((180, 29.8, 232), (90, 29.4, 222), (270, 29.4, 222))) + flip(181.8))
    G['front/long'] = dict(main=[tube(-89, [(60, 8.75), (64, 9.3), (380, 9.6)])] + gasblock(88, 110) + slim(33, [78 + 40 * i for i in range(7)], ((180, 29.8, 190), (90, 29.4, 142), (270, 29.4, 142))) + flip(81.8))
    G['stock/sop'] = dict(main=sop()); G['stock/fixed'] = dict(main=fixed()); G['mag/20'] = dict(main=mag20()); G['mag/p30'] = dict(main=magp30()); G['mag/60'] = dict(main=mag60()); return G
