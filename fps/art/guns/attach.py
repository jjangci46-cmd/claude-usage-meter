"""어느 총에나 끼우는 부착물. 원점이 끼우는 자리다(SPEC.md 의 부착물 절). 점은 (m, z), m 은 뒤로 갈수록 크다(x = -m)"""
import os, importlib.util
_s = importlib.util.spec_from_file_location('m4base', os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'm4.py')); b = importlib.util.module_from_spec(_s); _s.loader.exec_module(b); from kit import *
NAME = '부착물'; ATTACH = True; DEFAULT = {}
AN, PH, PO, PT, RU, ST, PA, OP = 'anod', 'phos', 'poly', 'polytex', 'rubber', 'steel', 'paint', 'optic'
RX, RY, RZ = b.RX, b.RY, b.RZ
# 총에 끼웠을 때의 자리: (m, y, z), 부착물 좌표
SOCKETS = {'left/laser:beam': (-51.8, -15.2, 20.6), 'right/light:beam': (-48.4, 7.0, 12.6),
           # 왼손이 감싸는 축: 위(앞) 끝과 아래(뒤) 끝. 양각대는 왼손이 받치는 바닥면
           'under/vert:grip': (0, 0, -12), 'under/vert:gripend': (0, 0, -82), 'under/stub:grip': (0, 0, -8), 'under/stub:gripend': (0, 0, -50), 'under/angle:grip': (-40, 0, -11), 'under/angle:gripend': (38, 0, -28), 'under/bipod:hold': (0, 0, -21),
           'left/green:beam': (-32.0, 0, 17.6), 'under/grip2:grip': (0, 0, -4), 'under/grip2:gripend': (0, 0, -25)}


# ───────── 모양 도구 ─────────
def move(L, x=0, y=0, z=0): [o.data.transform(Matrix.Translation((x, y, z))) for o in L]; return L
def spin(o, d, ax='X', at=(0, 0, 0)): t = Matrix.Translation(at); o.data.transform(t @ Matrix.Rotation(radians(d), 4, ax) @ t.inverted()); return o
def drop(*L): [bpy.data.objects.remove(o, do_unlink=True) for o in L]


def text(n, s, size, at, R, m, depth=.05):
    """칠한 글자: 앞면만 남긴다"""
    import kit; o = kit.text(n, s, size, at, R, m, depth); q = R @ Vector((0, 0, 1)); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(q) < .5], context='FACES'); bm.to_mesh(o.data); bm.free(); return o


def outward(o):
    """안팎이 뒤집혔으면 바로 세운다"""
    m = o.data; m.calc_loop_triangles(); V = m.vertices
    if sum(V[a].co.dot(V[b_].co.cross(V[c].co)) for a, b_, c in (t.vertices for t in m.loop_triangles)) < 0: m.flip_normals()
    return o


def fin(o, w=.4, seg=2, ang=32):
    """모서리 깎기. 폭이 좁으면 면 하나로 깎고 법선으로 둥글어 보이게 한다"""
    if w > .75: return weighted(bevel(o, w, seg, ang))
    bevel(o, w, 1, ang); smooth(o, 47); q = o.modifiers.new('n', 'WEIGHTED_NORMAL'); q.keep_sharp = True; q.weight = 60; return apply(o)


def _dirs():
    g = pi * (3 - 5 ** .5); D = [Vector((cos(g * i) * (1 - z * z) ** .5, sin(g * i) * (1 - z * z) ** .5, z)) for i in range(84) for z in (1 - (i + .5) / 42,)]
    return D + [Vector((e * cos(radians(t)), sin(radians(t)) * cos(a), sin(radians(t)) * sin(a))) for e in (1, -1) for t in (2, 6, 13, 24) for a in [k * pi / 4 + t for k in range(8)]]          # 통 속은 축과 나란한 시선으로만 보인다


def strip(L):
    """다른 덩이 속에 묻혀 어디서도 보이지 않는 면을 지운다. 그림(텍스처) 자리를 아낀다"""
    from mathutils.bvhtree import BVHTree
    if os.environ.get('STRIP') == '0': return L
    V, F, D = [], [], _dirs(); n0 = n1 = 0
    for o in L: k = len(V); V += [v.co[:] for v in o.data.vertices]; F += [[k + i for i in p.vertices] for p in o.data.polygons]
    T = BVHTree.FromPolygons(V, F); P = np.array(V); c0 = (P.max(0) + P.min(0)) / 2; rad = float(np.linalg.norm(P - c0, axis=1).max()); hit = set(); rng = np.random.RandomState(7); b0 = 0
    for d in D:                                                                                     # 먼저 밖에서 쏜 광선이 닿는 면은 모두 남긴다
        u = d.orthogonal().normalized(); w = d.cross(u); Q = (P - c0) @ np.array([u[:], w[:]]).T; lo, hi = Q.min(0), Q.max(0)
        for a, e in rng.uniform(lo, hi, (900, 2)):
            h = T.ray_cast(Vector(c0) + u * a + w * e + d * rad * 3, -d)
            if h[0]: hit.add(h[2])
    for o in L:
        m = o.data; m.calc_loop_triangles(); W = [v.co for v in m.vertices]; see = [b0 + i in hit for i in range(len(m.polygons))]; b0 += len(see); vs = {v for p in m.polygons if see[p.index] for v in p.vertices}; near = [see[p.index] or any(v in vs for v in p.vertices) for p in m.polygons]; see = near          # 보이는 면과 맞닿은 면도 남긴다
        for t in m.loop_triangles:                                                                  # 남은 면은 그 자리에서 밖으로 나가는 시선이 있는지 본다
            if see[t.polygon_index] or t.area < 1e-7: continue
            a, c, e = (W[i] for i in t.vertices); n = (c - a).cross(e - a).normalized(); H = [d for d in D if d.dot(n) > .03]
            for u, v in ((1 / 3, 1 / 3), (.06, .06), (.88, .06), (.06, .88)):
                p = a + (c - a) * u + (e - a) * v + n * .012
                if any(T.ray_cast(p, d, 900)[0] is None for d in H): see[t.polygon_index] = True; break
        n0 += len(see); n1 += sum(see)
        if all(see): continue
        N = [c.vector[:] for c in m.corner_normals]; A = m.attributes.new('li', 'INT', 'CORNER'); A.data.foreach_set('value', list(range(len(m.loops)))); sh = m.attributes.get('sharp_edge'); bm = bmesh.new(); bm.from_mesh(m); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i, s_ in enumerate(see) if not s_], context='FACES'); bm.to_mesh(m); bm.free(); A = m.attributes['li']; ix = [x.value for x in A.data]; m.attributes.remove(A)
        if len(m.polygons): m.normals_split_custom_set([N[i] for i in ix])
    print('  숨은 면', n0 - n1, '/', n0, flush=True); G = [o for o in L if len(o.data.polygons)]; drop(*[o for o in L if not len(o.data.polygons)]); return G


def ring(n, P, m, at=(0, 0, 0), axis='x', seg=80):
    """가운데가 뚫린 회전체. P 는 바깥을 돌아 안쪽으로 되돌아오는 닫힌 선"""
    return lathe(n, list(P) + [P[0]], m, at, axis, seg)


SQ = [(0, 0), (.36, 0), (.5, 1), (.86, 1)]                                                          # 네모 톱니
VE = [(0, 0), (.5, 1)]                                                                              # 뾰족한 톱니
SC = [(0, 0), (.42, 0), (.56, .80), (.71, 1), (.86, .80)]                   # 둥글게 판 홈


def gear(n, P, m, teeth, at=(0, 0, 0), axis='x', T=SQ, closed=False, turn=0):
    """둘레에 톱니나 홈이 있는 회전체. P = [(축, 반지름, 홈 깊이)]"""
    A = [2 * pi * (i + t + turn) / teeth for i in range(teeth) for t, _ in T]; F = [f for _ in range(teeth) for _, f in T]; R_ = []
    for a, r, d in P: R_.append([{'x': (-a, (r - d * f) * cos(q), (r - d * f) * sin(q)), 'y': ((r - d * f) * cos(q), a, (r - d * f) * sin(q)), 'z': ((r - d * f) * cos(q), (r - d * f) * sin(q), a)}[axis] for q, f in zip(A, F)])
    o = loft(n, R_ + ([R_[0]] if closed else []), m, caps=not closed); return move([o], *at)[0]


def puff(n, P, m, hw, r, seg=6, k=5, y=0):
    """옆모습 (m, z, r) 을 두께 2hw 로 만들되 양 옆 모서리를 반지름 r 로 둥글린다. 모서리마다 r > 0 이어야 한다"""
    N = len(P); A = sum(P[i][0] * P[(i + 1) % N][1] - P[(i + 1) % N][0] * P[i][1] for i in range(N)); sg = 1 if A > 0 else -1; V = [Vector(p[:2]) for p in P]; E_ = [(V[(i + 1) % N] - V[i]).normalized() for i in range(N)]
    def inset(d):
        O = []
        for i in range(N):
            a, c = E_[i - 1], E_[i]; na, nc = Vector((-a.y, a.x)) * sg, Vector((-c.y, c.x)) * sg; b_ = (na + nc); q = V[i] + b_ * (d / max(.15, 1 + na.dot(nc))); cx = (a.x * c.y - a.y * c.x) * sg; O.append((q.x, q.y, max(.12, P[i][2] - d) if cx > 0 else P[i][2] + d))
        return fillet(O, seg)
    R_ = [(r * (1 - sin(j * pi / 2 / k)), -(hw - r * (1 - cos(j * pi / 2 / k)))) for j in range(k + 1)]; L = [[(-p, y + y0, z) for p, z in inset(d)] for d, y0 in R_]; L += [[(p, 2 * y - q, z) for p, q, z in Q] for Q in reversed(L)]; o = loft(n, L, m); bm = bmesh.new(); bm.from_mesh(o.data)
    E = [e for e in bm.edges if e.is_boundary]                                                      # 점을 합치다 빠진 옆면을 메운다
    if E: bmesh.ops.holes_fill(bm, edges=E, sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data)
    bm.free(); return o


def oval(w, zt, zb, n=2.4, seg=64):
    """둥근 네모 단면 (y, z) 점들. w 반폭, zt 위, zb 아래, n 이 클수록 네모지다"""
    O = []
    for i in range(seg): a = 2 * pi * (i + .5) / seg; c, s = cos(a), sin(a); O.append((w * math.copysign(abs(c) ** (2 / n), c), (zt + zb) / 2 + (zt - zb) / 2 * math.copysign(abs(s) ** (2 / n), s)))
    return O


def screw(at, axis, r, h, s=1, m=ST, kind='hex', seg=28):
    """머리가 둥근 나사. s 는 머리가 향하는 쪽"""
    i = 'xyz'.index(axis); a0 = at[i]; k = [0 if j == i else at[j] for j in range(3)]; sg = -s if axis == 'x' else s; A = lambda q: (-a0 if axis == 'x' else a0) + sg * q
    o = lathe('scr', [(A(-1.2), 0), (A(-1.2), r), (A(h * .6), r), (A(h), r * .80), (A(h), 0)], m, at=k, axis=axis, seg=seg)
    if kind == 'hex': c = lathe('c', [(A(h * .3), r * .50), (A(h + 2), r * .50)], m, at=k, axis=axis, seg=6)
    elif kind == 'torx': c = gear('c', [(A(h * .3), r * .58, r * .16), (A(h + 2), r * .58, r * .16)], m, 6, at=k, axis=axis, T=[(0, 0), (.25, .25), (.5, 1), (.75, .25)])
    else:
        c = box('c', -.22 * r, .22 * r, -2 * r, 2 * r, -9, 9, m); c.data.transform(Matrix.Rotation(radians(24), 4, 'Z'))
        if axis == 'x': c.data.transform(Matrix.Rotation(radians(90), 4, 'Y'))
        if axis == 'y': c.data.transform(Matrix.Rotation(radians(90), 4, 'X'))
        d = [k[0], k[1], k[2]]; d[i] = at[i] + s * (h * .45 + 9); move([c], *d)
    cut(o, c); return weighted(o)


def clamp(m0, m1, w=13.6, top=6, m=AN, s=1, jaw=-1, lug=True):
    """레일을 무는 받침: 한쪽 턱은 몸과 한 덩이, 다른 쪽 턱은 나사로 조이는 따로 된 조각. s=-1 이면 아래 레일용(뒤집음)"""
    f = lambda Q: [(y * -jaw, z * s, *r) for y, z, *r in Q]
    B = f([(8.0, 0), (10.9, -2.7), (10.9, -3.5), (8.5, -5.9), (9.3, -6.8, .6), (w - 1.6, -6.8, 1.2), (w, -4.8, 1.4), (w, top, 1.2), (-w, top, 1.2), (-w, 1.0, .5), (-8.0, 1.0), (-8.0, 0)])
    J = f([(-8.6, .45), (-8.6, -.6), (-10.9, -2.8), (-10.9, -3.5), (-8.5, -5.9), (-9.3, -6.8, .6), (-w + .4, -6.8, 1.6), (-w - 1.5, -4.2, 1.6), (-w - 1.5, .45, .8)])
    L = [fin(bar('base', B, m, m0, m1), .35, 2, 28), fin(bar('jaw', J, m, m0 + 1.2, m1 - 1.2), .35, 2, 28)]
    if lug: L.append(box('lug', (m0 + m1) / 2 - 2.4, (m0 + m1) / 2 + 2.4, -7.4, 7.4, -2.6 * s, .6 * s, ST))
    return L


def thumb(m0, y, z, s=-1, r=6.6, h=8, m=AN, teeth=12):
    """손으로 돌리는 조임 너트"""
    o = gear('nut', [(y, r * .72, 0), (y + s * 1.6, r * .72, 0), (y + s * 1.6, r - .5, .8), (y + s * 2.2, r, 1.1), (y + s * (h - .7), r, 1.1), (y + s * h, r - .6, .9)], m, teeth, at=(-m0, 0, z), axis='y', T=SC); cut(o, box('c', m0 - .7, m0 + .7, y + s * (h - 1.7), y + s * (h + 3), z - 20, z + 20, m, RY(18))); return weighted(o)


def tick(n, pts, m=PA): return [box(n, *p, m) for p in pts]


# ───────── 총구 ─────────
def a2():
    L = b.barrel(); drop(*L[1:]); return move(L[:1], 46.6) + [weighted(ring('crush', [(0, 6.2), (0, 9.2), (.4, 9.6), (1.4, 9.6), (1.8, 9.2), (1.8, 6.2)], PH, seg=48))]


def brake():
    o = ring('brk', [(0, 6.2), (0, 9.9), (-.5, 10.5), (-10.6, 10.5), (-11.2, 9.9), (-12.6, 9.9), (-13.4, 11.4), (-58.6, 11.4), (-60, 10.2), (-60, 5.6), (-59, 4.6), (-55.5, 4.1), (-15.2, 4.1), (-15.2, 6.2)], PH, seg=60)
    for e in (-1, 1): cut(o, box('c', -70, -12.8, e * 10.1, e * 20, -20, 20, PH)); cut(o, box('c', -9.4, -2.6, e * 9.3, e * 20, -20, 20, PH))
    for i in range(3):                                                                              # 옆으로 비스듬히 터진 큰 구멍 셋
        q = -17.4 - 13.6 * i; cut(o, prism('c', [(q - .4, 6.6, 1.6), (q - 8.8, 6.6, 1.6), (q - 10.6, -6.6, 1.6), (q - 2.2, -6.6, 1.6)], PH, -20, 20, 5))
        for a in (-24, 24): cut(o, spin(lathe('c', [(3, 1.15), (20, 1.15)], PH, at=(-(q - 4.8), 0, 0), axis='z', seg=16), a))
    fin(o, .32, 2, 28); w = weighted(gear('crush', [(1.9, 6.4, 0), (1.9, 9.6, 0), (1.5, 10.0, 0), (.4, 10.0, 0), (0, 9.6, 0), (0, 6.4, 0)], ST, 48, T=[(0, 0)], closed=True)); return [o, w]


def supp():
    R = 19.0; tb = [(-24.5, 14), (-24.5, R - .9), (-25.4, R), (-31, R)]
    for q in (-33, -37): tb += [(q, R), (q - .45, R - .55), (q - 1.75, R - .55), (q - 2.2, R)]
    for q in (-147.4, -151.4): tb += [(q, R), (q - .45, R - .55), (q - 1.75, R - .55), (q - 2.2, R)]
    tb += [(-159.4, R), (-160.2, R - .8), (-160.2, 14)]; L = [weighted(ring('body', tb, OP, seg=72))]
    rc = ring('rear', [(0, 6.2), (0, 10.4), (-.6, 11.0), (-2.6, 11.0), (-3.2, 11.6), (-3.8, 13.2), (-16.4, 13.2), (-17.2, 13.8), (-23.4, 17.6), (-24.7, 17.9), (-24.7, 10), (-15.4, 6.2)], PH, seg=72); L.append(weighted(rc))
    L.append(weighted(gear('kn', [(-4.6, 13.0, 0), (-5.0, 13.9, .3), (-5.4, 14.3, .8), (-15.0, 14.3, .8), (-15.4, 13.9, .3), (-15.8, 13.0, 0)], PH, 40, T=VE, closed=True)))                   # 돌려 끼우는 고리
    fc = ring('front', [(-160.0, 14), (-160.0, 17.9), (-160.9, 18.7), (-167.2, 18.7), (-168.6, 18.2), (-170, 16.6), (-170, 10.2), (-168.6, 9.0), (-168.2, 6.0), (-167.2, 4.6), (-158, 4.6), (-158, 9)], PH, seg=60)
    for i in range(6): a = i * 60 + 30; cut(fc, spin(box('c', -172, -167.0, -1.9, 1.9, 12.4, 22, PH), a))
    L.append(fin(fc, .3, 1, 28)); L.append(weighted(ring('bore', [(-15.7, 6.2), (-15.7, 10), (-157.9, 10), (-157.9, 4.6), (-24, 4.6), (-22, 6.2)], PH, seg=48))); return L


# ───────── 아래 손잡이 ─────────
def vert():
    L = b.covers(); drop(*L[:2]); return move(L[2:], 279, 0, 29.0)


def stub():
    L = clamp(-19, 19, 14.0, 5, PO, -1, lug=False); C = (0, 0, 0); P = [(-3, 13.2), (-7, 13.8), (-11, 13.4)]
    for i in range(5): z = -13.4 - 5.4 * i; P += [(z, 13.6), (z - .9, 12.7), (z - 2.3, 12.7), (z - 3.2, 13.6)]
    P += [(-40.8, 13.9), (-43.5, 14.9), (-50, 15.3), (-52.6, 14.8), (-54.2, 13.2), (-54.6, 11.0), (-53.6, 10.4), (-53.6, 0)]; g = lathe('stub', P, PT, axis='z', seg=64)
    for q in g.data.vertices: q.co.x *= 1.16; q.co.x += .0
    L.append(weighted(g)); L.append(screw((0, -13.8, -1.2), 'y', 4.2, 2.6, -1, ST, 'slot')); L.append(screw((0, 0, -53.6), 'z', 5.0, 1.6, -1, ST, 'hex')); return L


def angle():
    """앞이 얕고 뒤가 깊은 쐐기. 앞 빗면을 손바닥으로 민다"""
    o = puff('ang', [(-66, -.6, 1.2), (-66, -11.4, 6), (-56, -15.0, 12), (24, -42.4, 40), (43.5, -52.0, 7), (55, -46.5, 7), (52, -34, 26), (57.5, -15.0, 12), (60, -11.5, 6), (60, -.6, 1.2)], PT, 14.8, 4.7, 5, 4)
    for q in o.data.vertices:                                                                       # 깊어질수록 조금 좁고, 앞끝은 더 좁다
        m, z = -q.co.x, q.co.z; q.co.y *= 1 - .15 * max(0, min(1, (-z - 8) / 40)); q.co.y *= .84 + .16 * max(0, min(1, (m + 66) / 50))
    cut(o, prism('c', [(2, -13.5, 3.5), (39.5, -13.5, 3.5), (39.5, -31.5, 5), (31, -33.5, 5)], PT, -30, 30, 5)); fin(o, .7, 2, 40)
    u = Vector((24 + 56, -42.4 + 15.0)).normalized(); L = [o]
    for i in range(9):                                                                              # 빗면의 미끄럼 돌기
        t = 12 + 7.6 * i; mm, zz = -56 + u.x * t, -15.0 + u.y * t; h = 14.8 * (1 - .15 * max(0, min(1, (-zz - 8) / 40))) * (.84 + .16 * min(1, (mm + 66) / 50)) - 4.2; q = lathe('rib', [(-h - 1.6, 0), (-h - 1.4, 1.0), (-h - .5, 1.75), (h + .5, 1.75), (h + 1.4, 1.0), (h + 1.6, 0)], PT, at=(-mm, 0, zz + .75), axis='y', seg=14); L.append(weighted(q))
    L += [q for m0 in (-46, 38) for q in clamp(m0 - 9, m0 + 9, 14.0, 4.6, PO, -1, lug=False)]; L += [screw((-m0, -14.6, 2.6), 'y', 3.4, 2.2, -1, ST, 'hex') for m0 in (-46, 38)]
    r = prism('spine', [(-65.3, -.2), (59.3, -.2), (59.3, -4.0), (-65.3, -4.0)], PO, -8.6, 8.6); L.append(fin(r, .5, 2)); return L


PIV = (24.0, 0, -15.5)                                                                              # 양각대 다리가 도는 축 (x, y, z)
def bipod():
    L = clamp(-22, 22, 14.4, 5.5, AN, -1); hd = prism('head', [(-20, -5, 1), (20, -5, 1), (20, -10, 2), (9, -20.5, 3), (-29, -22.5, 4), (-31, -12, 4), (-25, -5, 2)], AN, -11.5, 11.5, 6); cut(hd, prism('c', [(-34, -9.2, 1), (-15.8, -9.2, 3), (-15.8, -30), (-34, -30)], AN, -6.4, 6.4)); cut(hd, lathe('c', [(-20, 3.2), (20, 3.2)], AN, at=(PIV[0], 0, PIV[2]), axis='y', seg=20)); L.append(fin(hd, .6, 2, 28))
    L += [thumb(0, -14.4, 3.0, -1, 7.2, 8.5), weighted(lathe('ax', [(-13.6, 0), (-13.6, 3.6), (-12.8, 4.2), (12.8, 4.2), (13.6, 3.6), (13.6, 0)], ST, at=PIV, axis='y', seg=28))]
    L.append(weighted(gear('pan', [(-20.0, 7.6, 0), (-22.0, 8.4, .5), (-26.6, 8.4, .5), (-27.4, 7.6, .3)], AN, 18, at=(-11, 0, 0), axis='z', T=SC))); L.append(screw((-11, 0, -27.2), 'z', 4.2, 1.2, -1, ST, 'slot')); return L


def legs():
    """접은 다리 둘. 앞으로 눕혀 두고, 펼 때는 PIV 를 축으로 아래로 90도 돌린다"""
    L = []
    for e in (-1, 1):
        K = []; y = e * 15.4; yk = prism('yoke', [(-15, -10.0, 3), (-36, -10.4, 4), (-36, -20.4, 4), (-15, -21.0, 5)], AN, y - 4.2, y + 4.2, 6); cut(yk, prism('c', [(-27.4, -12.8, 1), (-33, -12.8, 1), (-33, -18, 1), (-27.4, -18, 1)], AN, y + e * 3.0, y + e * 9)); K.append(fin(yk, .7, 2, 28)); c = (0, y, -15.5)
        K.append(weighted(ring('up', [(-33, 5.0), (-33, 7.0), (-33.8, 7.6), (-40, 7.6), (-41, 6.9), (-118, 6.9), (-119, 7.6), (-128.6, 7.6), (-129.6, 7.0), (-129.6, 5.0)], AN, at=c, seg=40)))
        K.append(weighted(lathe('in', [(-60, 4.9), (-186, 4.9), (-187, 4.2), (-187, 0)], ST, at=c, seg=32)))
        for i in range(6): cut(K[-1], lathe('c', [(-9, 1.7), (9, 1.7)], ST, at=(137 + 7.4 * i, y, -15.5), axis='z', seg=14))
        weighted(K[-1]); K.append(weighted(gear('col', [(-120.4, 7.4, 0), (-121.0, 8.8, .7), (-127.0, 8.8, .7), (-127.6, 7.4, 0)], AN, 20, at=c, T=SC))); K.append(weighted(lathe('but', [(e * 7.0, 0), (e * 7.0, 2.4), (e * 9.4, 2.4), (e * 9.8, 2.0), (e * 9.8, 0)], ST, at=(124, y, -15.5), axis='y', seg=20)))
        K.append(weighted(lathe('foot', [(-181, 5.2), (-183, 7.2), (-185, 7.6), (-187, 7.2), (-189, 7.6), (-191, 7.2), (-193, 7.6), (-197, 7.4), (-200, 5.6), (-201.4, 2.6), (-201.4, 0)], RU, at=c, seg=32)))
        n, T = 15, []; r0 = .75; Q = [(-(42 + 72 * i / (n * 6)), 2 * pi * i / 6) for i in range(n * 6 + 1)]                                                                             # 옆에 걸린 용수철
        for m, a in Q: T.append([(-m + r0 * sin(k * pi / 2), y + e * 9.4 + (2.3 + r0 * cos(k * pi / 2)) * cos(a), -12.0 + (2.3 + r0 * cos(k * pi / 2)) * sin(a)) for k in range(4)])
        s = loft('spr', T, ST); s.data.shade_smooth(); K.append(s); K += [weighted(lathe('hk', [(e * 4, 0), (e * 4, 1.3), (e * 13, 1.3), (e * 13, 0)], ST, at=(x, y, -12.0), axis='y', seg=14)) for x in (40.5, 115.5)]
        for o in K: spin(o, e * 6.5, 'Z', (PIV[0], y, 0))
        L += K
    return L


# ───────── 옆 ─────────
def light():
    L = b.light(); drop(*L[:3]); L = L[3:]; [o.data.transform(Matrix.Translation((273, 0, 0))) for o in L]; [o.data.transform(Matrix.Rotation(radians(-90), 4, 'X')) for o in L]; move(L, 0, 0, -29.0); A = (0, 7.0, 12.6); Q = lambda P: [(m - 273, r) for m, r in P]
    # 머리: 앞이 열린 통 안에 거울 그릇과 알
    L.append(weighted(ring('head', Q([(240, 12.0), (238.6, 13.2), (227.0, 13.2), (226.0, 12.5), (224.6, 12.0), (224.6, 11.2), (226.4, 10.8), (239.5, 10.8)]), AN, at=A, seg=60))); L.append(weighted(lathe('ref', Q([(239.8, 0), (239.8, 10.9), (227.4, 10.9), (227.4, 10.6), (231.4, 9.3), (235.0, 6.9), (237.6, 4.0), (238.8, 2.0), (238.8, 0)]), 'mirror', at=A, seg=44))); L.append(weighted(lathe('led', Q([(239.2, 0), (239.2, 1.6), (237.4, 1.6), (236.8, 1.1), (236.6, 0)]), 'yellow', at=A, seg=16)))
    L.append(weighted(lathe('tube', Q([(239.4, 12.0), (240, 12.0), (246, 11.6), (247, 11.0), (300, 11.0), (301, 11.8), (314, 11.8), (315, 11.0), (320, 10.6), (321.4, 9), (321.4, 0)]), AN, at=A, seg=56)))
    L.append(weighted(gear('kn', [(24.2, 10.6, 0), (24.8, 11.7, .55), (20.0, 11.7, .55), (19.4, 10.6, 0)], AN, 36, at=A, T=VE))); L.append(weighted(gear('tail', [(30.2, 11.6, 0), (30.8, 12.6, .7), (40.0, 12.6, .7), (40.6, 11.6, 0)], AN, 24, at=A, T=SC))); L.append(weighted(lathe('btn', [(47.4, 7.4), (49.4, 7.2), (50.4, 6.2), (50.8, 4.0), (50.8, 0)], RU, at=A, seg=40)))
    L.append(thumb(0, 13.2, 0.6, 1, 6.0, 7)); return L


def laser():
    """상자 모양 레이저 조준기. 레일에서 위(+z)로 쌓는다. 총 왼쪽에 달면 -y 쪽 옆면이 하늘을 본다"""
    L = clamp(-24, 22, 13.8, 8.6); Z1 = 33.5; o = prism('box', [(-50, 7.6, 2.5), (47, 7.6, 2.5), (52, 12, 3), (52, 27, 5), (45, Z1, 4), (-44, Z1, 4), (-50, 29.5, 3)], AN, -27, 27, 6); bevel(o, 2.6, 3, 40)
    for y, z, r in ((-15.2, 20.6, 7.9), (2.4, 24.6, 5.0), (16.2, 19.4, 7.9)): cut(o, lathe('c', [(-60, r + 1.0), (-49.3, r + .2), (-44, r)], AN, at=(0, y, z), seg=48))
    cut(o, prism('c', [(-18, Z1 - .8, .2), (30, Z1 - .8, .2), (30, 50), (-18, 50)], AN, -17, 17)); cut(o, box('c', 10, 40, -30, -26.0, 12, 26, AN)); fin(o, .45, 2, 28); L.append(o)
    for y, z, r, g in ((-15.2, 20.6, 7.9, 1), (2.4, 24.6, 5.0, 0), (16.2, 19.4, 7.9, 1)):                 # 앞면의 구멍 셋: 옅은 테와 안쪽 유리
        L.append(weighted(ring('bez', [(-46, r - 1.3), (-51.0, r - 1.1), (-51.8, r - .7), (-51.8, r + .35), (-51.2, r + .75), (-46, r + .75)] if g else [(-46, r - 2.0), (-49.6, r - 1.6), (-50.4, r - .9), (-50.4, r + .1), (-49.8, r + .5), (-46, r + .5)], OP, at=(0, y, z), seg=48))); L.append(weighted(lathe('win', [(-46.4, 0), (-46.4, r), (-44.5, r), (-44.5, 0)], 'glassy', at=(0, y, z), seg=40)))
    pd = prism('pad', [(-14, 32.4), (26, 32.4), (26, 34.4, 1.2), (-14, 34.4, 1.2)], PO, -13.6, 13.6); L.append(fin(pd, .8, 3)); bt = lathe('btn', [(33, 8.2), (35.2, 8.2), (36.2, 7.4), (36.5, 6.2), (36.2, 0)], RU, at=(-4.6, 0, 0), axis='z', seg=48); L.append(weighted(bt)); L.append(weighted(ring('bgd', [(33.6, 8.8), (35.6, 9.0), (36.2, 9.6), (36.2, 10.6), (35.6, 11.2), (33.6, 11.4)], PO, at=(-4.6, 0, 0), axis='z', seg=48)))
    kn = gear('mode', [(33.0, 5.6, 0), (34.2, 6.6, .7), (39.4, 6.6, .7), (40.2, 5.9, .5)], AN, 14, at=(-37.5, 14.5, 0), axis='z', T=SC); join(kn, box('c', 31.2, 43.8, 13.2, 15.8, 36, 42.4, AN)); L.append(weighted(kn)); L.append(weighted(gear('bat', [(30.0, 8.6, 0), (30.6, 9.4, .6), (36.4, 9.4, .6), (37.4, 8.4, .4)], AN, 24, at=(-38.5, -13, 0), axis='z', T=VE))); L.append(box('slot', 32.5, 44.5, -13.7, -12.3, 37.2, 37.75, ST))
    for m0, z in ((-34, 20.6), (-13, 20.6)):                                                         # 옆 조절 나사 둘
        a = gear('adj', [(-26.4, 6.2, 0), (-27.8, 6.2, 0), (-28.2, 5.6, .5), (-31.8, 5.6, .5), (-32.4, 5.0, .4)], AN, 18, at=(-m0, 0, z), axis='y', T=SC); cut(a, box('c', m0 - .55, m0 + .55, -36, -31.2, z - 9, z + 9, AN, RY(25))); L.append(weighted(a))
    for s, m0, z0, h in (('DOWN', -34, 11.6, 2.3), ('RIGHT', -13, 11.6, 2.3), ('LASER', 25, 21.4, 3.4), ('AVOID EXPOSURE', 25, 17.0, 2.2)): L.append(text('t', s, h, (-m0, -26.02 if m0 > 0 else -27.02, z0), RX(90), PA, .03))
    for s, m0 in (('O', 32.2), ('I', 37.5), ('II', 42.4)): L.append(text('t', s, 2.6, (-m0, 23.0, Z1 + .02), RZ(180), PA, .03))
    L += [screw((x, y, Z1 - .2), 'z', 2.0, .9, 1, ST, 'torx', 20) for x, y in ((40, 22), (40, -22), (-22, 22))]; L += [thumb(-1, -15.3, -2.4, -1, 6.6, 8)]; return L


# ───────── 조준기 ─────────
def tube():
    """짧고 앞알이 넓은 도트 조준기(길이 66, 앞알 25mm 급). 통이 앞으로 갈수록 벌어져, 눈에서 보면 안벽이 거의 안 보인다"""
    H = 38.9; A = (0, 0, H); L = clamp(-19, 17, 13.4, 5)
    rs = bar('riser', [(-12.4, 3, 1), (12.4, 3, 1), (12.4, 8.0, 2), (8.8, 12.4, 5), (8.8, 16.2, 4), (12.0, 21.0, 2), (12.0, 23.4, 1), (-12.0, 23.4, 1), (-12.0, 21.0, 2), (-8.8, 16.2, 4), (-8.8, 12.6, 5), (-12.4, 8.0, 2)], AN, -17.0, 15.0, 5); cut(rs, prism('c', [(-10.6, 8.6, 3), (-2.8, 8.6, 3), (-2.8, 18.4, 3), (-10.6, 18.4, 3)], AN, -30, 30)); cut(rs, prism('c', [(1.4, 8.6, 3), (9.2, 8.6, 3), (9.2, 18.4, 3), (1.4, 18.4, 3)], AN, -30, 30)); fin(rs, .5, 2, 28); L.append(rs)
    # 몸통: 아래는 받침에 앉는 안장, 위로 갈수록 통에 붙는다
    bd = prism('body', [(-25.5, H - 16.2, 2), (21.0, H - 16.2, 2), (23.4, H - 6, 6), (23.0, H + 6.5, 6), (16.4, H + 15.2, 4), (-14.8, H + 16.6, 4), (-25.6, H + 8.5, 6), (-26.6, H - 6, 6)], OP, -18.2, 18.2, 8); cut(bd, bar('c', [(-14.8, H - 17.6, 3), (14.8, H - 17.6, 3), (18.2, H - 6, 8), (18.2, H + 4, 8), (12.0, H + 18.2, 6), (-12.0, H + 18.2, 6), (-18.2, H + 4, 8), (-18.2, H - 6, 8)], OP, -40, 40, 8), op='INTERSECT'); cut(bd, lathe('c', [(-60, 15.4), (-20, 14.8), (30, 13.7), (60, 13.7)], OP, at=A, seg=72)); fin(bd, .9, 3, 28); L.append(bd)
    P = [(30.0, 12.9), (30.0, 13.7), (29.2, 14.4), (26.4, 14.6), (25.8, 14.2), (24.4, 14.2), (23.8, 14.8), (12, 15.4), (-18, 17.2), (-23.6, 17.6), (-24.4, 17.1), (-26.0, 17.2), (-26.8, 17.9), (-33.6, 18.3), (-35.6, 17.8), (-36.4, 16.8), (-36.4, 15.6), (-33.6, 15.1), (-29.4, 14.8), (-20, 14.6), (10, 13.5), (24.2, 13.0)]; L.append(weighted(ring('shell', P, OP, at=A, seg=80)))
    P = [(26.0, 13.2), (26.0, 12.4), (24.6, 12.1), (22.6, 12.1), (22.0, 12.7)]                      # 뒷알 테와 빛을 먹는 얕은 계단
    for q in (15, 8, 1, -6, -13): r = 12.8 + (22 - q) * .040; P += [(q + 1.0, r), (q + .5, r - .28), (q - .3, r - .28), (q - .8, r)]
    P += [(-27.0, 14.7), (-27.6, 14.2), (-29.6, 14.2), (-30.4, 14.9), (-30.4, 15.4)]; L.append(weighted(ring('in', P, OP, at=A, seg=56)))
    # 위의 밝기 손잡이(전지를 겸한다)
    q = (4.0, 0, 0); L.append(weighted(lathe('dcol', [(H + 15.2, 12.0), (H + 16.8, 12.0), (H + 17.4, 11.4), (H + 17.4, 0)], OP, at=q, axis='z', seg=64))); k = gear('dial', [(H + 17.2, 10.6, 0), (H + 18.0, 11.5, .8), (H + 22.6, 11.5, .8), (H + 23.6, 10.7, .7)], OP, 28, at=q, axis='z', T=SC); cut(k, lathe('c', [(H + 23.2, 8.4), (H + 30, 8.4)], OP, at=q, axis='z', seg=56)); cut(k, box('c', -5.0, -3.0, -5.6, 5.6, H + 22.2, H + 30, OP)); L.append(weighted(k))
    for i in range(8): L.append(spin(box('dt', -4.45, -3.55, 9.2, 10.4, H + 23.45, H + 23.68, PA), 45 * i, 'Z', (4.0, 0, 0)))
    # 옆의 좌우 조절 나사, 받침 나사
    L.append(weighted(lathe('wcol', [(-15.6, 7.6), (-18.8, 7.6), (-19.4, 7.0), (-19.4, 5.4), (-18.6, 5.0), (-18.6, 0)], OP, at=(-2.0, 0, H + 1.5), axis='y', seg=48))); wd = lathe('wind', [(-18.3, 4.7), (-19.7, 4.7), (-20.1, 4.3), (-20.1, 0)], OP, at=(-2.0, 0, H + 1.5), axis='y', seg=40); cut(wd, box('c', 1.3, 2.7, -30, -19.4, H - 8, H + 11, OP, RY(28))); L.append(weighted(wd))
    for m0 in (-12, 10): L.append(screw((-m0, 13.2, 1.2), 'y', 2.3, .9, 1, ST, 'torx', 20))
    for y in (-7.8, 7.8): L.append(screw((-15.2, y, 20.0), 'x', 1.8, .9, -1, ST, 'torx', 20))
    L.append(thumb(-1, -14.9, -2.6, -1, 6.8, 8.4)); return L


def micro():
    H = 38.5; A = (0, 0, H); L = clamp(-21, 19, 13.4, 5)
    rs = bar('riser', [(-12.6, 3, 1), (12.6, 3, 1), (12.6, 7.4, 2), (9.2, 12.4, 5), (9.2, 17.6, 4), (12.6, 23.6, 2), (12.6, 27.5, 1), (-12.6, 27.5, 1), (-12.6, 23.6, 2), (-9.2, 17.6, 4), (-9.2, 12.4, 5), (-12.6, 7.4, 2)], AN, -18.5, 16.5, 4); cut(rs, prism('c', [(-11.5, 9.0, 3), (-3.2, 9.0, 3), (-3.2, 19.0, 3), (-11.5, 19.0, 3)], AN, -30, 30)); cut(rs, prism('c', [(1.4, 9.0, 3), (9.8, 9.0, 3), (9.8, 19.0, 3), (1.4, 19.0, 3)], AN, -30, 30)); cut(rs, prism('c', [(13.6, 8), (13.6, 19.6), (20, 19.6), (20, 8)], AN, -5.6, 5.6)); fin(rs, .5, 2, 28); L.append(rs)
    bd = bar('body', [(-15.0, H - 9, 6), (-15.6, H + 2, 14), (-10.4, H + 14.8, 8), (10.4, H + 14.8, 8), (15.6, H + 2, 14), (15.0, H - 9, 6), (12.6, H - 14.6, 2), (-12.6, H - 14.6, 2)], OP, -17.0, 13.0, 7); cut(bd, lathe('c', [(-40, 12.6), (40, 12.6)], OP, at=A, seg=64)); fin(bd, .7, 3, 28); L.append(bd)
    # 통: 뒤 테에는 덮개를 끼우는 홈, 안쪽은 빛을 먹는 계단
    P = [(21.0, 12.5), (21.0, 13.3), (20.4, 13.9), (18.9, 13.9), (18.4, 13.3), (17.2, 13.3), (16.7, 13.9), (14.6, 13.9), (14.0, 14.4), (-19.6, 14.4), (-20.4, 13.9), (-22.4, 13.9), (-23.0, 13.3), (-24.2, 13.3), (-24.8, 13.9), (-28.2, 13.9), (-29.0, 13.3), (-29.0, 12.6), (-24, 12.3), (-19.4, 12.1), (19.4, 12.3)]; L.append(weighted(ring('tube', P, OP, at=A, seg=64))); P = [(-19.2, 12.4), (-19.2, 11.2), (-17.0, 11.2), (-16.6, 11.7)]
    for q in (-11.5, -4.5, 2.5): P += [(q, 11.7), (q + .5, 11.35), (q + 1.5, 11.35), (q + 2.0, 11.7)]
    P += [(12.4, 11.6), (12.8, 11.0), (15.0, 11.0), (15.2, 11.6), (18.2, 11.8), (18.2, 12.4)]; L.append(weighted(ring('in', P, OP, at=A, seg=48)))
    # 위: 높낮이 조절 뚜껑, 왼쪽: 좌우 조절 뚜껑, 오른쪽: 밝기 손잡이
    L.append(weighted(lathe('ecol', [(H + 13, 8.4), (H + 15.6, 8.4), (H + 16.1, 7.9), (H + 16.1, 0)], OP, at=(4, 0, 0), axis='z', seg=48)))
    for ax, at, c in (('z', (4, 0, 0), H + 15.6), ('y', (4, 0, H), 15.8)): k = gear('cap', [(c - .4, 6.8, 0), (c + .5, 7.4, .7), (c + 4.2, 7.4, .7), (c + 5.0, 6.7, .5)], OP, 20, at=at, axis=ax, T=SC); cut(k, box('c', -4.7, -3.3, -20, 20, c + 4.1, c + 9, OP) if ax == 'z' else box('c', -20, 12, c + 4.1, c + 9, H - .7, H + .7, OP)); L.append(weighted(k))
    L.append(weighted(lathe('wcol', [(14, 8.4), (15.8, 8.4), (16.3, 7.9), (16.3, 0)], OP, at=(4, 0, H), axis='y', seg=48))); L.append(weighted(lathe('kcol', [(-13.0, 11.6), (-17.4, 11.6), (-18.2, 10.9), (-18.2, 0)], OP, at=(-1.5, 0, H), axis='y', seg=72)))
    k = gear('knob', [(-17.8, 9.8, 0), (-18.6, 10.7, .9), (-24.6, 10.7, .9), (-25.6, 9.9, .8)], OP, 26, at=(-1.5, 0, H), axis='y', T=SC); cut(k, lathe('c', [(-25.0, 7.3), (-30, 7.3)], OP, at=(-1.5, 0, H), axis='y', seg=48)); L.append(weighted(k)); fc = lathe('kf', [(-24.8, 7.1), (-25.5, 6.9), (-25.5, 0)], OP, at=(-1.5, 0, H), axis='y', seg=40); cut(fc, box('c', .7, 2.3, -30, -24.9, H - 5.4, H + 5.4, OP)); L.append(fin(fc, .15, 1))
    for i in range(9): L.append(spin(box('dt', 1.1, 1.9, -18.05, -15.0, H + 11.45, H + 11.65, PA), 40 * i, 'Y', (-1.5, 0, H)))
    for y in (-8.4, 8.4): L.append(screw((-16.3, y, 20.6), 'x', 1.9, .9, -1, ST, 'torx', 20))
    for m0 in (-13, 8): L.append(screw((-m0, 13.4, 1.4), 'y', 2.3, .9, 1, ST, 'torx', 20))
    L.append(thumb(-1, -14.9, -2.6, -1, 6.8, 8.4)); return L


def holo():
    H = 40.0; L = clamp(-33, 38, 14.2, 5)
    P = [(-31, 3.5, 1), (-31, 25, 2), (-26, 27.8, 2), (27.5, 27.8, 1.5), (44, 15.0, 3), (45.5, 11, 3), (45.5, 5.5, 1.5), (43, 3.5, 1)]; o = prism('hb', P, OP, -17.4, 17.4, 6); bevel(o, 1.4, 3, 40)
    for e in (-1, 1): cut(o, prism('c', [(-24, 6.5, 2), (20, 6.5, 2), (20, 11.5, 2), (-24, 11.5, 2)], OP, e * 16.2, e * 30))
    fin(o, .35, 2, 28); L.append(o)
    # 유리창 틀
    f = bar('win', [(-19.2, 24, 2), (19.2, 24, 2), (19.2, 47.5, 3), (14.8, 55.4, 3), (-14.8, 55.4, 3), (-19.2, 47.5, 3)], OP, -23, 23.5, 4); cut(f, bar('c', [(-14.8, 28.8, 2.2), (14.8, 28.8, 2.2), (14.8, 51.2, 2.2), (-14.8, 51.2, 2.2)], OP, -40, 40, 6)); cut(f, bar('c', [(-15.9, 27.7, 3), (15.9, 27.7, 3), (15.9, 52.3, 3), (-15.9, 52.3, 3)], OP, 21.4, 30, 6)); cut(f, bar('c', [(-15.9, 27.7, 3), (15.9, 27.7, 3), (15.9, 52.3, 3), (-15.9, 52.3, 3)], OP, -30, -21.4, 6)); fin(f, .4, 2, 30); L.append(f)
    # 덮는 후드
    h = prism('hood', [(-30, 57.6, 3), (28.5, 57.6, 3), (28.5, 41, 6), (34.5, 26, 5), (34.5, 13.6, 3), (-20, 13.6, 3), (-25, 24, 5), (-30, 41, 6)], AN, -22.4, 22.4, 7); cut(h, bar('c', [(-22.4, 0), (22.4, 0), (22.4, 48.6, 5), (16.4, 57.6, 5), (-16.4, 57.6, 5), (-22.4, 48.6, 5)], AN, -60, 60, 6), op='INTERSECT'); cut(h, bar('c', [(-18.8, -5), (18.8, -5), (18.8, 47.4, 3), (14.6, 54.9, 3), (-14.6, 54.9, 3), (-18.8, 47.4, 3)], AN, -60, 60, 6))
    for e in (-1, 1): cut(h, prism('c', [(-17, 30, 2.5), (17.5, 30, 2.5), (17.5, 42, 2.5), (-17, 42, 2.5)], AN, e * 21.6, e * 30))
    for y in (-7.5, 0, 7.5): cut(h, prism('c', [(-24, 56.9, .2), (22, 56.9, .2), (22, 60), (-24, 60)], AN, y - 2.4, y + 2.4))
    fin(h, .5, 2, 28); L.append(h); L += [screw((-m0, e * 22.4, z0), 'y', 2.7, 1.3, e, ST, 'torx', 24) for m0, z0 in ((-13, 20.0), (25.5, 20.0)) for e in (-1, 1)]
    # 앞 건전지통(총열을 가로질러 눕는다)
    q = (43.0, 0, 13.4); bt = lathe('bat', [(-17.4, 9.2), (-17.4, 10.6), (-16.6, 11.2), (19.6, 11.2), (20.4, 10.6), (20.4, 0), ], OP, at=q, axis='y', seg=64); L.append(weighted(bt)); L += [weighted(ring('bn', [(y, 10.8), (y, 11.8), (y + .5, 12.1), (y + 2.2, 12.1), (y + 2.7, 11.8), (y + 2.7, 10.8)], OP, at=q, axis='y', seg=44)) for y in (16.9, -16.6)]; L.append(fin(prism('bw', [(-46, 4.4, 2), (-28, 3.6), (-28, 21.6), (-44, 23.6, 4)], OP, -15.4, 17.0), .8, 3))
    cp = gear('bcap', [(-17.2, 10.6, 0), (-17.8, 11.6, .7), (-25.2, 11.6, .7), (-26.2, 10.8, .6)], AN, 30, at=q, axis='y', T=VE); cut(cp, box('c', -51.6, -34.4, -30, -25.0, 12.6, 14.2, AN)); L.append(weighted(cp))
    # 뒤 빗면의 단추
    t = math.atan2(27.8 - 15.0, 44 - 27.5); n = Vector((-sin(t), 0, cos(t))); u = Vector((-cos(t), 0, -sin(t))); c0 = Vector((-35.4, 0, 21.55)); R = Matrix((u, (0, -1, 0), n)).transposed().to_4x4()
    pl = prism('bp', [(-7.2, -1, 1.4), (7.2, -1, 1.4), (7.2, .5, .4), (-7.2, .5, .4)], PO, -15.4, 15.4); pl.data.transform(Matrix.Translation(c0) @ R); L.append(fin(pl, .3, 2))
    for y, w_ in ((-10.2, 4.2), (10.2, 4.2), (0, 3.6)):
        k = bar('btn', [(y - w_, -.6), (y + w_, -.6), (y + w_, 2.2, .6), (y - w_, 2.2, .6)], RU, -4.4, 4.4); bevel(k, 1.0, 3, 40); weighted(k); k.data.transform(Matrix.Translation(c0) @ R); L.append(k)
    Rb = Matrix(((0, -1, 0), -u, n)).transposed()
    for s, y, z in (('▲', -10.2, 4.6), ('▼', 10.2, 4.6), ('NV', 0, 3.4)):
        if s == 'NV': L.append(text('t', s, z, c0 + n * 2.22, Rb, PA, .03))
        else: d = 1 if y > 0 else -1; g = obj('ar', [Vector((-1.7 * d, y - 2.0, 2.24)), Vector((-1.7 * d, y + 2.0, 2.24)), Vector((1.7 * d, y, 2.24)), Vector((-1.7 * d, y - 2.0, 2.0)), Vector((-1.7 * d, y + 2.0, 2.0)), Vector((1.7 * d, y, 2.0))], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], PA); g.data.transform(Matrix.Translation(c0) @ R); L.append(g)
    # 오른쪽 조절 나사, 왼쪽 빠른 잠금 손잡이
    for m0 in (38.0,): L += [screw((-m0, -17.4, 9.0), 'y', 3.6, 1.0, -1, AN, 'slot')]
    L += [screw((-38.0, 17.4, 9.0), 'y', 3.6, 1.0, 1, AN, 'slot')]; lv = prism('lev', [(-18, -1.6, 4), (-7, -3.6, 5), (22, -3.6, 3), (27, -1.2, 3), (24, 2.2, 3), (-6, 3.4, 5), (-16, 3.4, 5)], AN, 15.0, 18.4, 6); L.append(fin(lv, .8, 3)); L.append(weighted(lathe('lp', [(14, 6.4), (18.8, 6.4), (19.6, 5.6), (19.6, 0)], ST, at=(10.0, 0, .2), axis='y', seg=36))); L += [thumb(m0, -15.7, -2.6, -1, 5.4, 5) for m0 in (-20, 24)]; return L


def x3():
    """3.5배 프리즘 조준기. 참고: 미 육군 공개 사진(PEO Soldier)의 옆모습. 앞으로 갈수록 솟는 쐐기 등에 빛 받는 막대가 얹히고, 비스듬히 잘린 앞면에서 앞통이 나온다"""
    H = 40.0; A = (0, 0, H); L = clamp(-48, 24, 13.6, 7.5, jaw=1); I = lambda m, a, b_: float(np.interp(-m, a, b_))
    X = [-46, -38, -30, -22, -12, 4, 20, 36, 60]; W, T_, B_, N_ = [13.8, 14.0, 14.4, 15.2, 15.8, 16.4, 17.2, 17.9, 18.4], [13.8, 14.0, 14.4, 14.9, 15.1, 15.5, 16.6, 17.8, 18.4], [13.8, 14.2, 14.8, 15.4, 15.8, 16.0, 16.4, 16.8, 17.2], [2, 2.1, 2.5, 2.9, 3.2, 3.3, 3.0, 2.7, 2.5]
    ridge = lambda m: I(m, [-15, -13, 0, 40, 45, 49, 53, 57, 60], [15.0, 15.7, 18.2, 26.2, 27.1, 27.5, 27.2, 26.0, 24.6]); R_ = []
    for m in (46, 42, 38, 34, 30, 26, 22, 18, 15, 13.4, 12.6, 8, 2, -5, -12, -20, -28, -35.4, -36.2, -40, -44, -47, -50, -53, -56, -60):
        w, t, d, n = (I(m, X, q) for q in (W, T_, B_, N_)); se = lambda y: t * max(0, 1 - (min(abs(y), w) / w) ** n) ** (1 / n); rz = ridge(m) if m < 15 else 0; g = 1.7 if -36 < m < 13 else 0; z0 = max(rz, se(0)); roof = lambda y: rz - max(0, y - 5.4) * 1.3; mx = lambda a, b_: (a + b_ + math.hypot(a - b_, 1.9)) / 2 if rz else b_
        U = [(0, z0 - g), (2.0, z0 - g), (2.35, z0), (4.6, max(rz, se(4.6))), (5.4, max(rz - .5, se(5.4)))] + [(y, mx(roof(y), se(y)) * k + se(y) * (1 - k)) for k, y in [(min(1, 6 * cos(a)), 5.4 + (w - 5.4) * sin(a)) for a in np.linspace(0, pi / 2, 13)[1:-1]]] + [(w, 0)]; D_ = [(w * abs(cos(a)) ** (2 / n), -d * abs(sin(a)) ** (2 / n)) for a in np.linspace(0, pi / 2, 12)[1:]]; F = U + D_; R_.append([(-m, y, H + z) for y, z in F] + [(-m, -y, H + z) for y, z in F[-2:0:-1]])
    o = outward(loft('xb', R_, OP)); cut(o, prism('c', [(-54.6, H + 34), (-39.5, H - 22), (-90, H - 22), (-90, H + 34)], OP, -40, 40)); cut(o, lathe('c', [(60, 11.6), (30, 11.6), (-10, 13.0), (-70, 17.0)], OP, at=A, seg=48)); fin(o, .55, 2, 38); L.append(o)
    L.append(weighted(lathe('fib', [(-24.6, 0), (-24.6, 1.6), (-24.0, 1.9), (24.0, 1.9), (24.6, 1.6), (24.6, 0)], 'redplug', seg=16))); spin(L[-1], -math.degrees(math.atan2(8.0, 40)), 'Y'); move(L[-1:], 11.6, 0, H + 20.1)
    # 접안통과 그 앞의 띠
    P = [(69.0, 13.2), (69.0, 14.2), (68.4, 15.0), (67.0, 15.5), (56.6, 15.5), (56.0, 15.0), (50, 14.7), (43, 14.4), (43, 13.2), (64.2, 13.2), (66.6, 13.1)]; L.append(weighted(ring('eye', P, OP, at=A, seg=64))); L.append(weighted(ring('ein', [(42.3, 13.0), (42.3, 11.6), (55, 11.4), (55.2, 12.35), (61, 12.35), (61.2, 12.9), (64.4, 13.0), (64.4, 13.4)], OP, at=A, seg=48)))
    L.append(weighted(ring('band', [(43.6, 13.4), (43.6, 15.4), (43.0, 16.0), (36.0, 16.0), (35.4, 15.4), (35.4, 13.4)], AN, at=A, seg=56))); L.append(fin(prism('lug', [(43.3, H + 14.6), (43.3, H + 17.6, 1.6), (36.6, H + 18.6, 1.8), (35.7, H + 14.6)], AN, -4.6, 4.6), .5)); L.append(weighted(lathe('lp', [(-5.2, 0), (-5.2, 1.3), (5.2, 1.3), (5.2, 0)], ST, at=(-39.6, 0, H + 16.6), axis='y', seg=14)))
    # 앞통
    P = [(-38, 17.6), (-57.6, 18.0), (-58.4, 18.4), (-58.4, 19.2), (-59.0, 19.8), (-64.6, 19.8), (-65.2, 19.2), (-65.2, 18.5), (-66, 18.3), (-77.0, 18.5), (-78.2, 17.8), (-78.2, 16.9), (-76, 16.5), (-73.4, 16.4), (-73.2, 15.85), (-69, 15.85), (-68.8, 16.6), (-38, 15.6)]; L.append(weighted(ring('bell', P, OP, at=A, seg=64))); L.append(fin(box('tab', -64.8, -58.8, -3.4, 3.4, H + 18.6, H + 21.0, OP), .5))
    # 위와 오른쪽 조절 손잡이: 매끈한 뚜껑
    for ax, sg, c, m0 in (('z', 1, H + 13.6, 20.4), ('y', -1, -14.4, 19.0)):
        q = (-m0, 0, 0) if ax == 'z' else (-m0, 0, H); L.append(weighted(lathe('col', [(c, 9.2), (c + sg * 2.4, 9.2), (c + sg * 3.0, 8.6), (c + sg * 3.0, 0)], OP, at=q, axis=ax, seg=44))); k = gear('cap', [(c + sg * 2.8, 7.8, 0), (c + sg * 3.5, 8.5, .25), (c + sg * 8.6, 8.5, .25), (c + sg * 9.8, 7.5, 0)], OP, 36, at=q, axis=ax, T=VE); g = c + sg * 8.9
        cut(k, box('c', m0 - .8, m0 + .8, -30, 30, g, g + 6, OP) if ax == 'z' else box('c', 0, 40, g, g - 6, H - .8, H + .8, OP)); L.append(weighted(k))
    # 받침
    ft = prism('foot', [(22, 5, 1), (21, 10.5, 3), (16, 13.4, 3), (15, 27), (-39, 27), (-41, 13.4, 3), (-45, 10.5, 3), (-46, 5, 1)], OP, -10.6, 10.6, 5)
    for e in (-1, 1): cut(ft, prism('c', [(10, 14.6, 2.5), (10, 20.6, 2.5), (-34, 20.6, 2.5), (-34, 14.6, 2.5)], OP, e * 8.8, e * 30, 5))
    fin(ft, .6, 2, 28); L.append(ft); L += [thumb(m0, 14.8, -2.6, 1, 7.6, 9.5) for m0 in (-34, 10)]; L += [fin(lathe('nt', [(-13.0, 4.8), (-14.8, 4.8), (-14.8, 0)], ST, at=(-m0, 0, .6), axis='y', seg=28), .35) for m0 in (-34, 10)]; return L


def x6():
    """긴 저격 조준경"""
    H = 42.0; A = (0, 0, H); L = []
    # 접안통: 고무 테, 초점 고리
    P = [(142, 18.4), (142, 20.6), (141.2, 21.8), (139.6, 22.4), (136.4, 22.4), (135.8, 21.8), (134.8, 21.8), (134.8, 17.0), (138.4, 17.8)]; L.append(weighted(ring('rub', P, RU, at=A, seg=60)))
    L.append(weighted(gear('foc', [(135.0, 20.6, 0), (134.4, 21.8, .7), (121.8, 21.8, .7), (121.0, 20.6, 0), (121, 18, 0), (135.0, 18, 0)], OP, 34, at=A, T=SC, closed=True))); L.append(weighted(ring('foi', [(135.0, 18.0), (121, 18.0), (121, 16.7), (130.0, 16.65), (130.2, 17.0), (135.0, 17.2)], OP, at=A, seg=56)))
    # 한 통으로 이어진 몸: 접안 원뿔, 30mm 통, 앞통
    P = [(121.4, 20.8), (120.6, 21.4), (104, 21.0), (101, 20.4), (87, 16.4), (86, 15.0), (-54, 15.0), (-58, 15.4), (-84, 25.6), (-88, 26.6), (-92, 27.0), (-124, 27.4), (-124.6, 26.8), (-126.0, 26.8), (-126.6, 27.6), (-141, 27.8), (-142.4, 26.8), (-142.4, 25.4), (-141, 24.9), (-133.4, 24.5), (-133.2, 23.8), (-127.8, 23.8), (-127.6, 24.4), (-97, 21.0), (-60, 12.9), (70, 12.6), (121.4, 16.7)]; L.append(weighted(ring('tub', P, OP, at=A, seg=64)))
    # 배율 고리와 손잡이 돌기
    L.append(weighted(gear('mag', [(86.6, 14.8, 0), (86.2, 17.0, .7), (85.6, 17.6, .8), (76.6, 17.6, .8), (76.0, 17.0, .5), (75.8, 14.8, 0)], OP, 28, at=A, T=SQ, closed=True))); L.append(weighted(ring('mags', [(76.0, 14.8), (76.0, 17.4), (75.6, 17.8), (66.4, 17.0), (65.8, 16.4), (65.8, 14.8)], OP, at=A, seg=56))); ln = box('lev', 77.4, 84.6, -2.6, 2.6, H + 15, H + 22.4, OP); bevel(ln, 1.3, 3, 40); L.append(spin(weighted(ln), 64, 'X', A))
    for i, t in enumerate(('6', '5', '4', '3', '2')): q = text('n', t, 4.2, (-71.0, 0, H + 17.42), Matrix.Rotation(radians(4.9), 3, 'Y') @ RZ(-90), PA, .05); L.append(spin(q, -34 * i, 'X', A))
    L.append(box('dot', 62.6, 64.8, -.5, .5, H + 14.8, H + 15.06, PA))
    # 조절 탑 자리
    sd = bar('sad', [(-16.4, H - 10, 5), (-16.4, H + 10, 5), (-10, H + 17.4, 5), (10, H + 17.4, 5), (16.4, H + 10, 5), (16.4, H - 10, 5), (10, H - 16.8, 5), (-10, H - 16.8, 5)], OP, -15, 29, 8); bevel(sd, 1.4, 3, 28); cut(sd, lathe('c', [(-40, 14.2), (40, 14.2)], OP, at=A, seg=48)); weighted(sd); L.append(sd)
    for ax, sg in (('z', 1), ('y', -1)):
        q = (-7, 0, H); k = lambda a: (sg * a) if ax == 'y' else a; Z = lambda T: [(k(a), *r) for a, *r in T]
        L.append(weighted(lathe('tb', Z([(14, 13.6), (18.6, 13.6), (19.4, 12.8), (19.6, 12.0), (19.6, 0)]), OP, at=q, axis=ax, seg=56))); L.append(weighted(ring('ts', Z([(19.4, 11), (19.4, 12.9), (20.0, 13.4), (24.6, 12.9), (25.0, 12.5), (25.0, 11)]), OP, at=q, axis=ax, seg=56)))
        L.append(weighted(gear('tk', Z([(24.8, 11.4, 0), (25.2, 12.3, .3), (25.8, 12.8, .9), (36.0, 12.8, .9), (36.8, 12.1, .6), (37.0, 11.4, 0)]), OP, 22, at=q, axis=ax, T=SQ))); c = lathe('tc', Z([(36.6, 9.6), (38.0, 9.6), (38.6, 9.0), (38.6, 0)]), OP, at=q, axis=ax, seg=48)
        cut(c, box('c', 6.0, 8.0, -7, 7, H + 37.6, H + 44, OP) if ax == 'z' else box('c', 0, 14, -44, -37.6, H - 1, H + 1, OP)); L.append(fin(c, .2, 1, 40))
        for i in range(20):
            h_ = 2.6 if i % 5 == 0 else 1.5; t = box('tk', 6.8, 7.2, -.03, .05, 0, h_, PA); t.data.transform(Matrix.Translation((7, 13.28, 20.2)) @ Matrix.Rotation(radians(6.2), 4, 'X'))
            t.data.transform(Matrix.Rotation(2 * pi * i / 20, 4, 'Z')); t.data.transform(Matrix.Translation(q) @ (Matrix.Identity(4) if ax == 'z' else Matrix.Rotation(radians(90), 4, 'X'))); L.append(t)
    L.append(weighted(lathe('lb', [(14, 11.4), (17.6, 11.4), (18.4, 10.6), (18.4, 9.2), (17.9, 8.8), (17.9, 0)], OP, at=(-7, 0, H), axis='y', seg=48)))
    # 받침 고리 둘
    for m0 in (47, -36):
        a, e = m0 - 9, m0 + 9; L += clamp(a - 1.5, e + 1.5, 13.8, 6); q = [(18.8 * cos(radians(t)), H + 18.8 * sin(radians(t))) for t in range(18, 163, 9)]; v = [(18.6 * cos(radians(t)), H + 18.6 * sin(radians(t))) for t in range(-18, -52, -8)]
        r = bar('ring', [(22.6, H + 5.6, 1.4)] + q + [(-22.6, H + 5.6, 1.4), (-22.6, H - 5.6, 1.4)] + [(-y, z) for y, z in v] + [(-11.4, H - 18.4, 4), (-11.4, 13, 4), (-12.8, 4), (12.8, 4), (11.4, 13, 4), (11.4, H - 18.4, 4)] + v[::-1] + [(22.6, H - 5.6, 1.4)], AN, a, e, 5)
        cut(r, lathe('c', [(a - 9, 14.7), (e + 9, 14.7)], AN, at=A, seg=56)); [cut(r, box('c', a - 9, e + 9, q * 14, q * 30, H - .45, H + .45, AN)) for q in (-1, 1)]; cut(r, prism('c', [(m0 - 5.4, 9.5, 3), (m0 + 5.4, 9.5, 3), (m0 + 5.4, 19.5, 3), (m0 - 5.4, 19.5, 3)], AN, -30, 30)); fin(r, .55, 2, 28); L.append(r)
        L += [screw((-m0 + dx, q * 19.9, H + 5.0), 'z', 2.4, 2.4, 1, ST, 'hex', 16) for dx in (-5, 5) for q in (-1, 1)]; L.append(thumb(m0, -15.3, -2.4, -1, 6.4, 7))
    return L


def mini():
    """뚜껑 없이 유리창 하나만 선 초소형 반사식 조준기. 밑면이 평평해 슬라이드에도 레일에도 앉는다. 유리는 x=+8"""
    Z = 14.5; L = []; o = prism('rb', [(-20.5, 0, .6), (-20.5, 7.0, 3), (-17.2, 21.0, 5), (-14.6, 28.0, 2.5), (-3.6, 28.0, 3), (.6, 20.5, 9), (8.5, 10.6, 10), (18, 8.4, 5), (24.0, 7.0, 2.5), (24.5, 0, .6)], OP, -14.2, 14.2, 7)
    cut(o, bar('c', [(-14.0, -5), (14.0, -5), (14.0, 17.0, 5), (11.6, 24.4, 3.4), (4.6, 25.8, 8), (0, 27.4, 5), (-4.6, 25.8, 8), (-11.6, 24.4, 3.4), (-14.0, 17.0, 5)], OP, -60, 60, 6), op='INTERSECT')     # 가운데가 살짝 솟은 위 테두리
    cut(o, bar('c', [(-10.45, Z - 8.15, 2.4), (10.45, Z - 8.15, 2.4), (10.45, Z + 8.15, 3.2), (-10.45, Z + 8.15, 3.2)], OP, -60, 60, 6)); cut(o, bar('c', [(-11.2, Z - 8.15), (11.2, Z - 8.15), (11.2, Z + 8.9, 3.6), (-11.2, Z + 8.9, 3.6)], OP, -40, -14.6, 5))
    for i in range(4): cut(o, box('c', 23.7, 30, -11.5, 11.5, 1.5 + 1.35 * i, 2.15 + 1.35 * i, OP))                                       # 손끝이 걸리는 뒤 톱니
    fin(o, .5, 2, 28); L.append(o); z0 = Z - 8.15
    # 뒤 바닥에 묻힌 빛 알과 그 앞의 홈
    em = prism('em', [(13.0, z0 - .5), (14.2, z0 + 1.1, .4), (20.0, z0 + 1.1, .8), (21.0, z0 - .5)], OP, -4.2, 4.2); L.append(fin(em, .35)); L.append(weighted(lathe('led', [(12.9, 0), (12.9, .55), (15.0, .55), (15.0, 0)], 'redplug', at=(0, 0, z0 + .45), seg=14)))
    L += [screw((-8.6, q * 7.6, z0 - .1), 'z', 2.3, .75, 1, ST, 'torx', 20) for q in (-1, 1)]
    # 양옆 단추와 부호, 조절 나사
    for e in (-1, 1):
        k = lathe('btn', [(e * 13.4, 3.5), (e * 14.8, 3.5), (e * 15.3, 2.9), (e * 15.3, 0)], RU, at=(-13.6, 0, 4.3), axis='y', seg=28); L.append(weighted(k)); L.append(weighted(ring('bz', [(e * 13.4, 3.7), (e * 14.3, 3.7), (e * 14.5, 4.0), (e * 14.3, 4.3), (e * 13.4, 4.3)], OP, at=(-13.6, 0, 4.3), axis='y', seg=28)))
        q = 15.3 * e; L.append(box('pm', 12.3, 14.9, q, q + e * .04, 4.05, 4.55, PA)); L += [box('pm', 13.35, 13.85, q, q + e * .04, 3.0, 5.6, PA)] if e < 0 else []
    L.append(screw((9.4, -13.8, 11.4), 'y', 2.5, .7, -1, ST, 'slot', 24)); L.append(screw((9.4, 0, 27.0), 'z', 2.3, .75, 1, ST, 'slot', 24)); L += [box('mk', -7.0, -5.4, -14.24, -13.9, 11.2, 11.6, PA), box('mk', -13.4, -11.8, -14.24, -13.9, 11.2, 11.6, PA)]; return L


def green():
    """작은 초록 레이저: 세로 홈이 난 짧은 통에 앞쪽 초록 고리, 뒤에 양옆으로 누르는 단추"""
    c = 17.6; A = (0, 0, c); L = clamp(-15, 13, 13.4, 5.5); L.append(fin(bar('nk', [(-9.4, 4.5, 1), (9.4, 4.5, 1), (6.6, 9.5, 4), (6.6, 14), (-6.6, 14), (-6.6, 9.5, 4)], AN, -13, 11), .6))
    L.append(weighted(ring('hd', [(-22, 6), (-22, 10.2), (-22.6, 10.8), (-24.0, 10.8), (-24.4, 10.3), (-26.6, 10.3), (-27.0, 10.8), (-30.6, 10.8), (-32.0, 9.6), (-32.0, 7.0), (-31.2, 6.2), (-29.0, 5.4), (-22, 5.4)], AN, at=A, seg=56))); L.append(weighted(ring('gr', [(-24.2, 9.6), (-24.2, 10.62), (-26.8, 10.62), (-26.8, 9.6)], 'greenshell', at=A, seg=56)))
    L.append(weighted(lathe('win', [(-28.6, 0), (-28.6, 5.5), (-27, 5.5), (-27, 0)], 'glassy', at=A, seg=32))); T = [(0, 0), (.30, 0), (.58, 0), (.70, 1), (.88, 1)]
    L.append(weighted(gear('bd', [(-22.4, 9.6, 0), (-21.8, 10.2, 0), (-18.6, 10.2, 0), (-17.4, 10.2, 1.1), (12.4, 10.2, 1.1), (13.6, 10.2, 0), (15.0, 10.2, 0), (15.6, 9.6, 0)], AN, 12, at=A, T=T))); L.append(weighted(gear('cp', [(15.4, 9.4, 0), (16.0, 10.5, .6), (24.2, 10.5, .6), (25.4, 9.5, .3), (26.0, 8.0, 0)], AN, 22, at=A, T=SC)))
    L.append(weighted(lathe('tb', [(25.8, 6.2), (27.4, 6.2), (28.2, 5.4), (28.4, 0)], RU, at=A, seg=32))); L.append(fin(prism('sw', [(4.0, c - 3.0, 2.4), (11.6, c - 3.0, 2.4), (11.6, c + 3.0, 2.4), (4.0, c + 3.0, 2.4)], RU, -12.4, 12.4), .9, 2))
    L += [screw((13.0, y, z), ax, 2.3, .9, s, ST, 'slot', 20) for ax, y, z, s in (('z', 0, c + 9.9, 1), ('y', -9.9, c, -1))]
    L.append(thumb(-1, -14.9, -2.6, -1, 6.0, 7)); return L


def comp():
    """짧은 보정기: 위로 셋, 옆으로 둘씩 뚫린 구멍. 뒤에 달아올라 물든 구리빛 고리"""
    o = ring('cmp', [(0, 6.2), (0, 10.4), (-.5, 11.0), (-4.4, 11.0), (-5.0, 10.5), (-8.8, 10.5), (-9.4, 11.0), (-11.0, 11.0), (-13.2, 12.2), (-49.6, 12.2), (-51.0, 11.4), (-52.4, 11.4), (-55.0, 10.0), (-55.0, 6.4), (-53.4, 5.2), (-49, 4.2), (-16.0, 4.2), (-16.0, 6.2)], PH, seg=64)
    for e in (-1, 1):
        cut(o, box('c', -70, -13.0, e * 10.9, e * 20, -20, 20, PH))
        for q in (-19.0, -34.0): cut(o, prism('c', [(q, 4.4, 2.6), (q - 11.0, 4.4, 2.6), (q - 13.0, -4.4, 2.6), (q - 2.0, -4.4, 2.6)], PH, e * 3.0, e * 20, 5))
    for i in range(3):                                                                              # 위쪽 구멍
        q = -20.0 - 10.4 * i; c = bar('c', [(-5.4, 3.0, 1.2), (5.4, 3.0, 1.2), (6.6, 20), (-6.6, 20)], PH, q, q - 5.6); cut(o, c)
    for a in (-128, -90, -52): c = lathe('c', [(-60, 1.5), (-16, 1.5)], PH, at=(0, 12.9 * cos(radians(a)), 12.9 * sin(radians(a))), seg=14); cut(o, c)
    fin(o, .35, 2, 28); w = weighted(ring('hot', [(-5.2, 9.6), (-5.2, 11.0), (-5.6, 11.35), (-8.2, 11.35), (-8.6, 11.0), (-8.6, 9.6)], 'copper', seg=60)); return [o, w]


def can():
    """짧고 굵은 소음기: 세로로 깊게 팬 홈, 밝은 쇠 앞마개"""
    F = [(0, 0), (.14, 0), (.28, 0), (.42, 0), (.56, 0), (.64, .62), (.71, .95), (.78, 1), (.85, .95), (.92, .62)]; R = 17.0
    L = [weighted(gear('cb', [(-15.4, 12, 0), (-15.4, R - 1.0, 0), (-16.4, R, 0), (-20.0, R, 0), (-22.6, R, 1.5), (-25.0, R, 2.0), (-84.0, R, 2.0), (-86.4, R, 1.5), (-89.0, R, 0), (-93.0, R, 0), (-93.8, R - .8, 0), (-93.8, 12, 0)], OP, 12, T=F, closed=True))]
    L.append(weighted(ring('rc', [(0, 6.2), (0, 10.2), (-.6, 10.8), (-2.4, 10.8), (-3.0, 11.6), (-10.6, 11.6), (-11.2, 12.4), (-15.8, 15.2), (-15.8, 11), (-15.6, 6.2)], PH, seg=60))); L.append(weighted(gear('kn', [(-3.2, 11.2, 0), (-3.8, 12.5, .7), (-9.8, 12.5, .7), (-10.4, 11.2, 0), (-10.4, 10.6, 0), (-3.2, 10.6, 0)], PH, 24, T=SC, closed=True)))
    f = ring('fc', [(-93.6, 12), (-93.6, 15.9), (-94.4, 16.7), (-101.4, 16.7), (-103.2, 16.0), (-105.0, 14.2), (-105.0, 9.4), (-103.6, 8.2), (-102.8, 5.8), (-101.6, 4.6), (-92.5, 4.6), (-92.5, 9)], 'stainless', seg=60)
    for i in range(3): cut(f, spin(box('c', -108, -103.4, -2.4, 2.4, -22, 22, ST), 60 * i))
    L.append(fin(f, .35, 1, 30)); L.append(weighted(ring('bo', [(-15.7, 6.2), (-15.7, 10), (-92.4, 10), (-92.4, 4.6), (-22, 4.6), (-20, 6.2)], PH, seg=40))); return L


def grip2():
    """앞뒤로 두툼한 손 받침. 앞은 손가락이 걸리게 파이고 뒤는 둥글다. 붉은 관통 고리"""
    o = puff('hs', [(-31, -.4, 1.0), (-31, -6.0, 3), (-20.5, -9.8, 7), (-16.0, -22.5, 9), (-10.5, -28.0, 6), (9.5, -28.0, 7), (17.0, -20.5, 9), (18.0, -9.8, 8), (29, -6.0, 3), (29, -.4, 1.0)], PT, 14.6, 1.7, 5, 3)
    for q in o.data.vertices: q.co.y *= 1 - .13 * max(0, min(1, (-q.co.z - 6) / 22))
    weighted(o); L = [o]
    for i in range(4):                                                                              # 앞뒤의 미끄럼 돌기
        z = -11.8 - 3.6 * i; w = 11.0 - .25 * i; mf = float(np.interp(-z, [9.6, 22.5, 28], [-20.2, -15.9, -11.5])); mr = float(np.interp(-z, [9.8, 20.5, 28], [17.9, 16.9, 11.0]))
        for m in (mf + .55, mr - .75): L.append(weighted(lathe('rib', [(-w - 1.2, 0), (-w - 1.0, .8), (-w, 1.35), (w, 1.35), (w + 1.0, .8), (w + 1.2, 0)], PT, at=(-m, 0, z), axis='y', seg=12)))
    for e in (-1, 1): L.append(weighted(ring('rg', [(e * 12.4, 3.4), (e * 13.6, 3.4), (e * 14.2, 3.9), (e * 14.2, 5.2), (e * 13.7, 5.7), (e * 12.4, 5.7)], 'redplug', at=(-.6, 0, -16.0), axis='y', seg=36))); L.append(screw((-.6, e * 12.7, -16.0), 'y', 3.4, 1.0, e, ST, 'hex', 24))
    L += clamp(-21, 19, 14.0, 4.6, PO, -1, lug=False); L.append(screw((1.0, -14.6, 2.6), 'y', 3.4, 2.2, -1, ST, 'hex', 20)); L.append(fin(prism('spine', [(-30.3, -.2), (28.3, -.2), (28.3, -3.4), (-30.3, -3.4)], PO, -8.4, 8.4), .5)); return L


def build():
    G = {'optic/micro': micro(), 'optic/holo': holo(), 'optic/tube': tube(), 'optic/x3': x3(), 'optic/x6': x6(), 'muzzle/a2': a2(), 'muzzle/brake': brake(), 'muzzle/supp': supp(), 'under/vert': vert(), 'under/angle': angle(), 'under/stub': stub(), 'left/laser': laser(), 'right/light': light(), 'optic/mini': mini(), 'left/green': green(), 'muzzle/comp': comp(), 'muzzle/mini': can(), 'under/grip2': grip2()}
    G = {k: dict(main=strip(v)) for k, v in G.items()}; G['under/bipod'] = dict(main=strip(bipod()), legs=(strip(legs()), PIV)); return G
