"""게임 속 인물의 관절 부품. 한 인물을 부품판 한 장(4x2칸)으로 그린다.
단위는 게임 단위(키 약 27). 칸 가운데가 관절이고, 팔다리는 아래로 뻗고, 정면은 +x다."""
from kit import *

CELL = 24
YAW = -0.72


def ring(name, pts, r, m, seg=3): return tube(name, pts, r, m, seg, 'POLY')


def loop(rx, ry, z, n=28, tilt=0.0): return [(rx * cos(2 * pi * k / n), ry * sin(2 * pi * k / n), z + tilt * cos(2 * pi * k / n)) for k in range(n + 1)]


class Kit:
    def __init__(s, k):
        s.k = k; g = lambda key, d='#555555': k.get(key) or d
        s.skin = mat('skin', g('skin'), 0.6); s.body = mat('body', g('body'), 0.8, bump=0.05, scale=1.5); s.sleeve = mat('sleeve', g('body2'), 0.75); s.leg = mat('leg', g('leg'), 0.8); s.boot = mat('boot', g('boot'), 0.5); s.trim = mat('trim', g('trim'), 0.35, 0.75); s.hair = mat('hair', g('hair', '#444444'), 0.65, var=0.25, scale=1.2)
        s.metal = mat('metal', g('metal', g('trim')), 0.38, 0.75, var=0.3, scale=0.8); s.coat = mat('coat', g('coat', g('body')), 0.85); s.dark = mat('dark', '#0a070d', 1.0); s.eye = mat('eye', '#1c1620', 0.15); s.white = mat('white', '#f4efe6', 0.4); s.lit = mat('lit', g('eye', '#ff5a2e'), emit=6); s.robe = bool(k.get('robe'))


def face(K, brow=None, beard=None, iris='#4a7fb0', big=1.0, kid=False):
    ir = mat('iris', iris, 0.2); hr = K.k.get('hair') or '#444444'; brow = brow or mat('brow', '#' + ''.join('%02x' % int(int(hr[i:i + 2], 16) * 0.55) for i in (1, 3, 5)), 0.8)
    o = [blob('head', [((0, 0, 3.7), (0.15, 0, 4.4), 3.0, 3.05), ((0.7, 0, 2.2), (0.9, 0, 3.2), 1.9, 2.4), *([((2.75, 0, 2.75), (2.95, 0, 2.6), 0.3, 0.32), ((1.2, 0, 1.6), (1.4, 0, 1.4), 1.6, 1.3), ((1.3, 1.5, 2.2), (1.3, -1.5, 2.2), 1.35, 1.35)] if kid else [((2.55, 0, 3.7), (3.0, 0, 2.66), 0.28, 0.42), ((1.5, 0, 1.0), (1.8, 0, 0.9), 1.1, 0.75)]), ((-0.1, 2.75, 3.4), (-0.2, 2.95, 3.9), 0.42, 0.5), ((-0.1, -2.75, 3.4), (-0.2, -2.95, 3.9), 0.42, 0.5), ((0, 0, -0.6), (0, 0, 2), 1.35, 1.3)], 0.16, K.skin, 4)]
    for s in (-1, 1):
        o += [ball('eyew', (0.32, 0.62 * big, 0.66 * big), (2.52, 1.2 * s, 3.55), K.white, 16), ball('iris', (0.22, 0.4 * big, 0.5 * big), (2.74, 1.18 * s, 3.52), ir, 14), ball('pupil', (0.14, 0.2 * big, 0.3 * big), (2.9, 1.17 * s, 3.52), K.eye, 10), ball('spark', 0.09, (2.98, 1.08 * s, 3.74), K.white, 8)]
        o.append(tube('brow', [(2.78, 0.55 * s, 4.32), (2.7, 1.25 * s, 4.55), (2.2, 1.95 * s, 4.35)], [0.18, 0.24, 0.08], brow, 3)); o.append(tube('lid', [(2.84, 0.62 * s, 3.95), (2.86, 1.2 * s, 4.16 * 1.0), (2.45, 1.85 * s, 3.85)], [0.07, 0.11, 0.06], K.eye, 3))
    o.append(tube('mouth', [(2.62, -0.6, 1.62), (2.78, 0, 1.56), (2.62, 0.6, 1.62)], [0.05, 0.09, 0.05], mat('lip', '#7a3a34', 0.6), 3))
    if beard: o.append(blob('beard', [((1.4, 1.7, 1.9), (1.7, 0.9, 0.4), 0.8, 0.9), ((1.4, -1.7, 1.9), (1.7, -0.9, 0.4), 0.8, 0.9), ((1.9, 0, 0.7), (1.8, 0, beard), 1.2, 0.5), ((2.7, 0.2, 2.0), (2.5, 1.1, 1.6), 0.32, 0.3), ((2.7, -0.2, 2.0), (2.5, -1.1, 1.6), 0.32, 0.3), ((0.2, 2.5, 3.2), (0.9, 2.2, 1.8), 0.5, 0.7), ((0.2, -2.5, 3.2), (0.9, -2.2, 1.8), 0.5, 0.7)], 0.16, K.hair, 3))
    return o


def mop(K, tufts, base=True):
    c = [((-0.6, 0, 4.4), (-0.3, 0, 4.9), 3.2, 3.15)] if base else []
    b = blob('hair', c + tufts, 0.17, K.hair, 2)
    if base: b = cut(b, ball('cutface', (2.6, 2.35, 2.5), (3.0, 0, 2.95), K.dark, 24))
    return [b]


def spikes(n, L, z=(2.0, 6.6), back=1.0, seed=3, r=0.95):
    R = random.Random(seed); o = []
    for i in range(n):
        a = pi + R.uniform(-1.9, 1.9) * back; h = R.uniform(*z); q = Vector((cos(a) * 2.3, sin(a) * 2.5, h)); d = Vector((cos(a) * 0.8 - 0.35, sin(a) * 0.7, (h - 4.2) * 0.28 - 0.3)).normalized(); l = L * R.uniform(0.7, 1.2); o += [(q, q + d * l * 0.5, r, r * 0.65), (q + d * l * 0.5, q + d * l + Vector((0, 0, -0.35 * l * 0.4)), r * 0.65, 0.12)]
    return o


def head(K):
    h = K.k['head']; T = K.k.get('style', '')
    if h == 'hair':
        fr = [((1.6, y, 6.6), (2.9, y * 1.15 + 0.3, 5.2 - 0.25 * abs(y)), 0.95, 0.24) for y in (-2.0, -1.1, -0.2, 0.7, 1.6)] + [((0.6, 2.5 * s, 5.4), (1.4, 2.95 * s, 3.0), 0.75, 0.14) for s in (-1, 1)]
        if T == 'short': return face(K, beard=K.k.get('beard'), iris='#5a4a40') + mop(K, spikes(9, 1.6, seed=5) + [((1.3, y, 6.4), (2.2, y * 1.1, 6.0), 0.9, 0.5) for y in (-1.6, -0.5, 0.6, 1.6)])
        if T == 'long': return face(K, iris=K.k.get('iris', '#3a2a24')) + mop(K, fr + spikes(12, 4.0, (0.6, 5.0), 0.8, 8)) + ([ball('patch', (0.4, 0.95, 0.85), (2.72, 1.22, 3.55), K.dark, 14), ring('strap', loop(3.35, 3.2, 4.3, tilt=-0.2), 0.14, K.dark)] if K.k.get('patch') else [])
        return face(K, iris=K.k.get('iris', '#4a8fc0'), big=1.12) + mop(K, fr + spikes(15, 3.0, (1.6, 7.0), 1.0, 3))
    if h == 'girl': return face(K, iris='#5c9a4c', big=1.32, kid=True) + mop(K, [((1.6, y, 6.5), (2.75, y * 1.1, 5.1), 0.95, 0.4) for y in (-1.8, -0.7, 0.5, 1.6)] + [((0.2, 2.6 * s, 5), (0.7, 3.1 * s, 1.0), 0.9, 0.6) for s in (-1, 1)] + [((-2.4, 0, 4.6), (-3.4, 0, 0.8), 2.0, 1.4), ((-3.4, 0, 0.8), (-3.6, 0, -2.0), 1.4, 0.35)]) + [ring('band', [(3.3 * cos(a) - 0.3, 3.3 * sin(a), 6.4 - 0.5 * cos(a)) for a in [-2 + 4 * k / 20 for k in range(21)]], 0.34, K.trim)] + [ball('bow', (0.5, 0.9, 0.7), (-0.6, -3.3, 6.6), K.trim, 14), ball('bow', (0.7, 0.5, 0.9), (-1.6, -3.2, 7.1), K.trim, 14)]
    if h == 'helm':
        o = [lathe('helm', [(2.7, -0.2), (3.35, 0.8), (3.5, 3.4), (3.45, 4.8), (2.9, 6.6), (1.7, 7.9), (0.01, 8.4)], K.metal, (0, 0, 0), 40), ring('rim', loop(3.45, 3.45, 0.7), 0.3, K.trim), ring('rim2', loop(3.62, 3.62, 4.7), 0.24, K.trim), blob('neck', [((0, 0, -1), (0, 0, 1), 2.0, 2.2)], 0.2, K.dark, 1)]
        o += [box('slit', (0.5, 3.6, 0.62), (3.35, 0, 3.75), K.dark, 0.1)] + [ball('eye', (0.18, 0.6, 0.22), (3.55, 0.95 * s, 3.75), K.lit, 12) for s in (-1, 1)]
        o += [mesh('ridge', [(3.5, 0.0, 0.6), (3.95, 0.0, 3.0), (3.75, 0, 5.2), (2.4, 0, 7.6), (0, 0, 8.8), (-2.6, 0, 7.8), (-2.2, 0, 6.9), (0, 0, 8.1), (2.0, 0, 7.0), (3.3, 0.0, 5.0)], [tuple(range(10))], K.trim)]; o[-1].modifiers.new('s', 'SOLIDIFY').thickness = 0.5
        for i in range(6): o.append(ball('hole', 0.16, (3.3, (-1.4 + (i % 3) * 0.55) * (1 if i < 3 else -1), 2.2), K.dark, 8))
        if K.k.get('plume'): pl = mat('plume', K.k['plume'], 0.9); o.append(blob('plume', [((0.6, 0, 8.6), (-1.6, 0, 9.4), 0.55, 0.9), ((-1.6, 0, 9.4), (-4.0, 0, 7.2), 0.9, 0.8), ((-4.0, 0, 7.2), (-4.8, 0, 4.2), 0.8, 0.2)], 0.16, pl, 2))
        return o
    if h == 'hat':
        f = [blob('head', [((0, 0, 3.4), (0.15, 0, 4.2), 2.9, 2.9), ((0, 0, -0.8), (0, 0, 2), 1.4, 1.4)], 0.18, K.skin, 2), blob('wrap', [((0.3, 0, 0.9), (0.6, 0, 2.3), 2.7, 2.9)], 0.18, K.sleeve, 2)] + [ball('eye', (0.2, 0.42, 0.26), (2.95, 1.15 * s, 4.0), K.lit, 12) for s in (-1, 1)]
        V = [((4.7 + 0.75 * cos(3 * a)) * cos(a) * t, (4.7 + 0.75 * cos(3 * a)) * sin(a) * t, 5.3 + (1.5 * (0.5 - 0.5 * cos(3 * a)) + 0.35) * max(0, t - 0.55) * 2.2) for t in [0.5 + 0.1 * i for i in range(6)] for a in [2 * pi * k / 48 for k in range(48)]]
        br = mesh('brim', V, [(j * 48 + k, j * 48 + (k + 1) % 48, (j + 1) * 48 + (k + 1) % 48, (j + 1) * 48 + k) for j in range(5) for k in range(48)], K.metal, True); br.modifiers.new('s', 'SOLIDIFY').thickness = 0.3
        return f + [br, lathe('crown', [(2.95, 5.1), (2.95, 6.4), (2.5, 7.7), (1.4, 8.3), (0.01, 8.4)], K.metal, seg=36), ring('band', loop(3.02, 3.02, 5.7), 0.3, K.trim), ring('edge', [(p[0] * 1.0, p[1], p[2]) for p in V[-48:]] + [V[-48]], 0.17, K.trim)]
    if h == 'hood':
        b = blob('hood', [((-0.4, 0, 3.6), (0.2, 0, 4.4), 3.5, 3.4), ((-0.6, 0, 6.2), (-2.6, 0, 7.4), 1.9, 0.6), ((0, 0, 0), (0, 0, 2), 3.1, 3.0), ((0, 0, -1.2), (0, 0, 0), 3.7, 3.2)], 0.18, K.metal, 2); cut(b, ball('cutface', (2.6, 2.3, 2.9), (3.1, 0, 3.4), K.dark, 24))
        return [b, ball('void', (2.3, 2.3, 2.9), (0.9, 0, 3.4), K.dark, 24), ring('hem', [(2.0 + 0.55 * abs(sin(a)) * 0 + 0.9 * (1 - abs(cos(a)) * 0.1), 2.45 * cos(a), 3.4 + 2.95 * sin(a)) for a in [2 * pi * k / 30 for k in range(31)]], 0.22, K.trim)] + [ball('eye', (0.25, 0.5, 0.34), (3.1, 1.0 * s, 3.8), K.lit, 12) for s in (-1, 1)]
    if h == 'mask':
        red = mat('red', '#c0282c', 0.5); m = blob('mask', [((1.0, 0, 3.4), (1.1, 0, 4.2), 2.45, 2.4), ((1.9, 0, 1.4), (1.6, 0, 3), 1.1, 1.9), ((3.1, 0, 3.2), (3.35, 0, 2.7), 0.45, 0.45)], 0.14, K.white, 4)
        return [m] + mop(K, [((1.3, y, 6.6), (2.7, y * 1.1, 5.6), 1.0, 0.3) for y in (-1.9, -0.9, 0.2, 1.3)] + spikes(15, 3.2, (1.0, 6.8), 1.0, 12)) + [o for s in (-1, 1) for o in (ball('sock', (0.45, 0.72, 0.42), (3.1, 1.15 * s, 3.75), K.dark, 14), ball('eye', (0.18, 0.4, 0.22), (3.48, 1.1 * s, 3.75), K.lit, 12))] + [tube('tear', [(3.35, 1.2, 3.2), (3.05, 1.35, 2.0), (2.5, 1.2, 0.9)], [0.2, 0.17, 0.04], red, 3), tube('mark', [(3.2, 0, 5.8), (3.55, 0, 4.7)], [0.26, 0.05], red, 3)]
    if h in ('crown', 'king'):
        g = mat('crown', '#e0a83c' if h == 'king' else '#1a1218', 0.3, 0.9); hot = mat('hot', '#ff5a30', emit=4); o = face(K, beard=-1.6 if h == 'king' else 0.0, iris='#8a94a0' if h == 'king' else '#ff5a30') + mop(K, [((0.4, 2.6 * s, 4.6), (0.2, 3.0 * s, 0.6), 0.9, 0.5) for s in (-1, 1)] + spikes(12, 2.6, (0.4, 4.6), 0.9, 4)); cr = [lathe('band', [(3.35, 5.5), (3.5, 5.6), (3.65, 7.0), (3.4, 7.0), (3.3, 5.5)], g, seg=36)]
        for k in range(9): a = 2 * pi * k / 9; L = (1.5 if k % 2 else 2.2) if h == 'king' else (3.0 if k % 2 else 5.4); cr.append(tube('pt', [(3.5 * cos(a), 3.5 * sin(a), 6.7), (3.75 * cos(a), 3.75 * sin(a), 6.9 + L * 0.5), (3.9 * cos(a) - (0 if h == 'king' else 0.5), 3.9 * sin(a), 6.9 + L)], [0.62, 0.42, 0.05], g, 4)); cr.append(ball('gem', 0.3, (3.72 * cos(a + 0.35), 3.72 * sin(a + 0.35), 6.25), hot if h == 'crown' else mat('ruby', '#c02a3a', 0.15), 10))
        return o + cr


def torso(K):
    k = K.k; arm = k['head'] == 'helm' or k.get('plate')
    if K.robe:
        prof = [(5.6, -9.2), (5.3, -7.5), (4.2, -3.5), (3.2, 0), (3.0, 2), (3.4, 5.5), (2.9, 7.8), (1.4, 9.0), (0.01, 9.2)]; b = lathe('robe', prof, K.body, seg=48)
        for v in b.data.vertices:
            if v.co.z < 1: a = math.atan2(v.co.y, v.co.x); q = 1 + 0.09 * sin(a * 9) * min(1, (1 - v.co.z) / 6); v.co.x *= q; v.co.y *= q
        return [b, ring('belt', loop(3.2, 3.2, 1.4), 0.4, K.trim), ring('hem', [(5.62 * (1 + 0.09 * sin(a * 9)) * cos(a), 5.62 * (1 + 0.09 * sin(a * 9)) * sin(a), -9.0) for a in [2 * pi * i / 90 for i in range(91)]], 0.28, K.trim), tube('stole', [(1.3, 1.5, 8.4), (3.5, 1.2, 5.5), (3.4, 1.1, 1.5), (4.6, 1.3, -4)], 0.36, K.trim, 3), tube('stole', [(1.3, -1.5, 8.4), (3.5, -1.2, 5.5), (3.4, -1.1, 1.5), (4.6, -1.3, -4)], 0.36, K.trim, 3)]
    w = k.get('wide', 1.0)
    o = [blob('torso', [((0, 0, -0.6), (0, 0, 1.6), 2.35 * w, 2.35 * w), ((0, 0, 1.6), (0.15, 0, 6.0), 2.35 * w, 2.75 * w), ((0, 1.9 * w, 7.0), (0, -1.9 * w, 7.0), 1.6, 1.6), ((0, 0, 7.4), (0, 0, 9.0), 1.7, 1.35)], 0.17, K.body, 4)]
    o += [ring('belt', loop(2.62 * w, 2.62 * w, 1.0), 0.42, mat('belt', '#3a2620', 0.6)), box('buckle', (0.4, 1.2, 1.05), (2.95 * w, 0, 1.0), K.trim, 0.12)]
    if k.get('coat'):
        V = [((2.5 * w + 0.32 + (t * 1.9)) * cos(a) * (0.98 if t else 1), (2.5 * w + 0.32 + t * 1.5) * sin(a), 1.2 - 5.4 * t) for t in [i / 6 for i in range(7)] for a in [0.55 + (2 * pi - 1.1) * j / 30 for j in range(31)]]; c = mesh('skirt', V, [(j * 31 + i, j * 31 + i + 1, (j + 1) * 31 + i + 1, (j + 1) * 31 + i) for j in range(6) for i in range(30)], K.coat, True); c.modifiers.new('s', 'SOLIDIFY').thickness = 0.32; o.append(c)
        for s in (-1, 1): o.append(tube('lapel', [(1.5, 1.25 * s, 8.3), (2.95 * w, 1.15 * s, 6.0), (2.75 * w, 0.75 * s, 1.6)], [0.42, 0.42, 0.26], K.trim if k['head'] != 'mask' else K.coat, 3)); o += [ball('btn', 0.26, (2.92 * w, 0.0 * s, 6.4 - 1.35 * i), K.trim, 10) for i in range(4)]
        o.append(ring('collar', [(1.9 * cos(a), 2.0 * sin(a), 8.3 - 0.3 * cos(a)) for a in [0.5 + (2 * pi - 1) * i / 24 for i in range(25)]], 0.6, K.coat))
    if arm:
        b = ball('plate', (2.95 * w, 3.0 * w, 3.5), (0.15, 0, 4.9), K.metal, 36); o += [b, ring('plate2', loop(3.0 * w, 3.0 * w, 4.4, tilt=-0.2), 0.2, K.trim), tube('ridge', [(2.6 * w, 0, 7.6), (3.2 * w, 0, 5.0), (2.7 * w, 0, 2.2)], [0.15, 0.24, 0.12], K.trim, 3), ring('gorget', loop(2.1, 2.1, 8.0), 0.5, K.metal)]
        for i in range(8): a = 2 * pi * i / 8; q = box('tasset', (0.5, 1.9, 2.8), (2.75 * w * cos(a), 2.75 * w * sin(a), -1.3), K.metal, 0.2, a); q.rotation_euler = (0, 0.22, a); o.append(q)
    else: o.append(tube('sash', [(1.2, 2.2, 8.0), (2.95 * w, 0.8, 5.6), (2.75 * w, -1.2, 2.8), (1.6, -2.4, 1.2)], [0.34, 0.38, 0.38, 0.3], mat('strap', '#4a2e22', 0.6), 3))
    return o


def limbs(K, part):
    k = K.k; arm = k['head'] == 'helm' or k.get('plate'); f = k.get('beef', 1.0)
    if part == 'up': return [blob('up', [((0, 0, 0), (0, 0, -3.9), 1.35 * f, 1.15 * f)], 0.14, K.sleeve, 2)] + ([ball('pauldron', (2.0 * f, 1.9 * f, 1.75 * f), (-0.1, 0, 0.35), K.metal, 26), ring('pr', loop(2.0 * f, 1.9 * f, 0.1), 0.18, K.trim)] if arm else [ring('seam', loop(1.42 * f, 1.42 * f, -0.6), 0.15, K.trim)])
    if part == 'fore': return [blob('fore', [((0, 0, 0), (0, 0, -3.2), 1.15 * f, 0.95 * f)], 0.13, K.sleeve, 2), blob('hand', [((0, 0, -3.8), (0.15, 0, -4.4), 0.95 * f, 0.9 * f), ((0.6, -0.4, -3.9), (0.95, -0.4, -4.4), 0.36, 0.3)], 0.12, K.metal if arm else K.skin, 2), lathe('cuff', [(1.05 * f, -1.2), (1.35 * f, -1.4), (1.3 * f, -3.0), (1.1 * f, -3.2)], K.metal if arm else K.boot, seg=24), ring('cr', loop(1.36 * f, 1.36 * f, -1.5), 0.15, K.trim)]
    if part == 'thigh': return [blob('thigh', [((0, 0, 0.3), (0, 0, -4.4), 1.75 * f, 1.3 * f)], 0.14, K.leg, 2)] + ([blob('cuisse', [((0.45, 0, -0.8), (0.45, 0, -3.2), 1.5 * f, 1.15 * f)], 0.14, K.metal, 2)] if arm else [])
    if part == 'shin': return [blob('shin', [((0, 0, 0), (0, 0, -3.4), 1.25 * f, 1.05 * f)], 0.13, K.leg, 2), blob('boot', [((0, 0, -1.7), (0, 0, -4.0), 1.38 * f, 1.15 * f), ((0, 0, -4.3), (1.9, 0, -4.55), 1.05 * f, 0.85 * f)], 0.13, K.boot, 2), ring('bt', loop(1.45 * f, 1.45 * f, -1.5), 0.24, K.metal if arm else K.trim)] + ([ball('knee', (1.2 * f, 1.25 * f, 1.3 * f), (0.5, 0, 0), K.metal, 20)] if arm else [])


def place(objs, col, row, yaw=0.0, dy=0.0):
    M = Matrix.Translation((col * CELL, 0, -row * CELL + dy)) @ Matrix.Rotation(yaw, 4, 'Z')
    bpy.context.view_layer.update()
    for o in objs: o.matrix_world = M @ o.matrix_world


def studio(cols, rows, cw, ch, warm='#fff0dc', cool='#a8c0ff'):
    """부품판을 정면에서 찍는 카메라와 조명. 좌우로 뒤집어 써도 어색하지 않게 빛은 위와 뒤에서 온다."""
    w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.42, 0.46, 0.6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.55
    sunlamp(warm, 3.4, 8, (0.18, -0.75, 0.95)); sunlamp(cool, 2.6, 6, (-0.8, 0.75, 0.6)); sunlamp('#ffb070', 2.2, 6, (0.95, 0.6, 0.35))
    c = bpy.data.cameras.new('CAM-atlas'); c.type = 'ORTHO'; c.ortho_scale = max(cols * cw, rows * ch); c.clip_end = 2000; o = link(bpy.data.objects.new('CAM-atlas', c)); o.location = ((cols - 1) * cw / 2, -400, -(rows - 1) * ch / 2); o.rotation_euler = (pi / 2, 0, 0); bpy.context.scene.camera = o
    bpy.context.scene.render.film_transparent = True


def human(look):
    reset(7); K = Kit(look); H = head(K)
    place(torso(K), 0, 0, YAW); place(H, 1, 0, YAW, -4)   # 머리 칸은 목이 가운데보다 4 아래
    for i, p in enumerate(('up', 'fore', 'thigh', 'shin')): place(limbs(K, p), i % 2 + 2, i // 2, -0.25)
    if look.get('off') == 'shield':
        s = [lathe('shield', [(0.01, 1.5), (2.0, 1.4), (5.2, 0.9), (7.4, 0.0), (7.2, -0.4), (0.01, 0.8)], K.metal, seg=48), ring('rim', loop(7.3, 7.3, 0), 0.45, K.trim), lathe('boss', [(0.01, 2.6), (1.4, 2.2), (1.9, 1.3)], K.trim, seg=30), *[tube('bar', [(cos(a) * 1.8, sin(a) * 1.8, 1.5), (cos(a) * 7, sin(a) * 7, 0.3)], 0.3, K.trim, 3) for a in (0, pi / 2, pi, 3 * pi / 2)]]
        bpy.context.view_layer.update(); R = Matrix.Rotation(pi / 2, 4, 'Y') @ Matrix.Diagonal((1.25, 0.92, 1, 1))
        for o in s: o.matrix_world = R @ o.matrix_world
        place(s, 0, 1, -0.95)
    studio(4, 2, CELL, CELL)


LOOKS = {
    'hero': dict(head='hair', hair='#f1ebdf', skin='#e8b894', body='#35568c', body2='#4468a4', coat='#2b4676', leg='#2e2f42', boot='#6a4430', trim='#e0b050'),
    'soldier': dict(head='helm', metal='#6a6476', trim='#b0a4b0', eye='#ff5a2e', skin='#5a5566', body='#3b3340', body2='#4a4250', leg='#2a2430', boot='#241e22', plume='#a02a34'),
    'rifle': dict(head='hat', metal='#5a2a32', trim='#d0a044', eye='#ff6a2e', skin='#7a6a62', body='#7a2e34', body2='#94383e', coat='#5e222a', leg='#2e2834', boot='#241e22'),
    'shield': dict(head='helm', metal='#8793a0', trim='#d8dee4', eye='#ff5a2e', skin='#5a5566', body='#3d4450', body2='#4c5562', leg='#2a2f3a', boot='#20222a', off='shield'),
    'bomber': dict(head='hood', metal='#8a662e', trim='#d8a848', eye='#ffd040', skin='#7a6a62', body='#664e2a', body2='#8a662e', coat='#5a4424', leg='#3a2f24', boot='#241e22'),
    'mage': dict(head='hood', metal='#563468', trim='#d8a848', eye='#7fe0ff', skin='#8a7a92', body='#44295e', body2='#563468', leg='#2a1e38', boot='#241e22', robe=1),
    'brute': dict(head='helm', metal='#565060', trim='#d0703c', eye='#ffb040', skin='#8a6858', body='#643e36', body2='#8a6858', leg='#3a2c32', boot='#241e22', wide=1.35, beef=1.35, plume='#3a2028'),
    'captain': dict(head='hair', style='short', beard=0.2, hair='#a09a94', skin='#d8a888', body='#35568c', body2='#4468a4', coat='#2b4676', leg='#2e2f42', boot='#6a4430', trim='#e0b050', plate=1, metal='#8a92a4', wide=1.12),
    'king': dict(head='king', hair='#ece8e0', skin='#d8ae92', body='#86283a', body2='#9c3446', coat='#661e2c', leg='#3a2c34', boot='#4a3428', trim='#f0c050', wide=1.12),
    'mirel': dict(head='girl', hair='#9c5430', skin='#f2c8a6', body='#688c5e', body2='#86a878', coat='#547652', leg='#524038', boot='#7a5238', trim='#f4d880'),
    'roen': dict(head='hair', style='long', patch=1, hair='#34242a', skin='#c89070', body='#984036', body2='#b85040', coat='#742e2c', leg='#322836', boot='#2a2022', trim='#f4c864', iris='#6a4a30'),
    'ian': dict(head='mask', hair='#221d2a', metal='#2e2836', skin='#3e3844', body='#282432', body2='#3c3646', coat='#1e1b28', leg='#211e2c', boot='#16141c', trim='#c42c30', eye='#ff4030'),
    'ianFace': dict(head='hair', hair='#e4dccf', skin='#e8b894', body='#282432', body2='#3c3646', coat='#1e1b28', leg='#211e2c', boot='#16141c', trim='#c42c30', iris='#4a8fc0'),
    'valok': dict(head='crown', hair='#4e444c', metal='#443440', skin='#b09080', body='#321e2a', body2='#4e3644', coat='#22141e', leg='#22182a', boot='#160f18', trim='#e04c30', plate=1, wide=1.2, beef=1.15),
    'ashen': dict(head='crown', hair='#ece6da', metal='#443440', skin='#cbb7a8', body='#321e2a', body2='#4e3644', coat='#22141e', leg='#22182a', boot='#160f18', trim='#e04c30', plate=1, wide=1.2, beef=1.15),
    'villager': dict(head='hair', style='short', hair='#64483a', skin='#deb090', body='#847258', body2='#968468', coat='#685a48', leg='#423a36', boot='#342a26', trim='#d0b888'),
}


# ── 무기: 가로 72, 세로 16칸을 아래로 쌓는다. 손잡이(잡는 곳)는 왼쪽에서 22, 총구와 칼끝은 +x ──
ARMS = ('sword', 'great', 'gun', 'musket', 'spear', 'staff', 'hammer', 'bomb')


def blade(name, L, w, m, x0=1.6, t=0.22, tip=3.0):
    P = [(x0, 0, w), (L - tip, 0, w * 0.8), (L, 0, 0), (L - tip, 0, -w * 0.8), (x0, 0, -w)]; n = len(P)
    V = [(x, -t, z * 0.35) for x, _, z in P] + P + [(x, t, z * 0.35) for x, _, z in P]; V = V
    return mesh(name, V, [tuple(range(n))[::-1], tuple(range(2 * n, 3 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)], m)


def gun_parts():
    X = lambda *p: [(a, 0, b) for a, b in p]; bone = mat('bone', '#efe4c8', 0.5, var=0.15, scale=1.2); wood = mat('wood', '#7a4a2c', 0.5, var=0.35, scale=2.0); gold = mat('gold', '#e6b04a', 0.28, 0.95); ember = mat('ember', '#ff8a30', emit=7)
    # 아슈카: 용의 뼈로 만든 총. 총구가 용머리다.
    g = [blob('stock', [((-3.6, 0, -1.9), (-2.4, 0, -0.9), 0.95, 0.75), ((-2.4, 0, -0.9), (0.2, 0, 0.1), 0.72, 0.8), ((0.2, 0, 0.1), (4.4, 0, 0.25), 0.8, 0.62)], 0.1, wood, 2), tube('barrel', X((0.6, 0.9), (4, 0.95), (8.4, 0.95)), [0.72, 0.6, 0.62], bone, 6)]
    for i in range(7): g.append(ring('vert', [(1.6 + i * 1.02, 0.74 * cos(a), 0.93 + 0.74 * sin(a)) for a in [2 * pi * k / 16 for k in range(17)]], 0.2, bone)); g.append(tube('spine', X((1.6 + i * 1.02, 1.5), (1.1 + i * 1.02, 2.15 - 0.06 * i)), [0.24, 0.03], bone, 3))
    g += [blob('skull', [((8.2, 0, 1.05), (9.4, 0, 1.15), 0.95, 0.85), ((9.4, 0, 1.2), (12.0, 0, 0.95), 0.7, 0.42), ((8.8, 0, -0.1), (11.4, 0, -0.35), 0.34, 0.24), ((8.4, 0, 0.7), (8.8, 0, -0.1), 0.5, 0.36)], 0.09, bone, 2), ball('maw', (1.5, 0.3, 0.32), (10.6, 0, 0.32), ember, 14), *[tube('horn', [(8.5, 0.4 * s, 1.6), (7.4, 0.7 * s, 2.4), (6.0, 0.7 * s, 2.7)], [0.32, 0.22, 0.03], bone, 4) for s in (-1, 1)], ball('eye', (0.24, 0.12, 0.17), (9.5, -0.74, 1.45), ember, 12), tube('vein', [(1.2, -0.72, 0.5), (3.2, -0.7, 0.72), (5.5, -0.66, 0.5), (7.8, -0.72, 0.8)], 0.11, ember, 2), tube('hammer', X((0.9, 1.5), (0.2, 2.5), (0.9, 3.0)), [0.3, 0.26, 0.14], gold, 3), tube('guardt', X((-0.4, -0.6), (0.3, -1.7), (1.7, -1.6), (2.2, -0.4)), 0.16, gold, 3), tube('trig', X((0.9, -0.5), (0.8, -1.2)), [0.16, 0.08], gold, 2), ball('butt', (0.7, 0.9, 1.1), (-4.0, 0, -2.2), gold, 16)]
    return g


def arms():
    reset(8); steel = mat('steel', '#dfe8f2', 0.22, 1.0); gold = mat('gold', '#e6b04a', 0.28, 0.95); grip = mat('grip', '#4a2c22', 0.7); wood = mat('wood', '#7a4a2c', 0.5, var=0.35, scale=2.0); iron = mat('iron', '#8a8a96', 0.35, 0.95); bone = mat('bone', '#efe4c8', 0.5, var=0.15, scale=1.2); dark = mat('dark', '#1a1218', 0.6); ember = mat('ember', '#ff8a30', emit=7); black = mat('black', '#2c2430', 0.3, 0.9); hot = mat('hot', '#ff4a24', emit=5); blue = mat('blue', '#7fe8ff', emit=5); red = mat('red', '#b8282c', 0.8)
    X = lambda *p: [(a, 0, b) for a, b in p]; o = {}
    o['sword'] = [blade('blade', 17.4, 0.95, steel), blade('fuller', 13.5, 0.22, iron, 1.7, 0.3, 1.5), tube('guard', X((1.2, 2.4), (1.6, 1.2), (1.5, 0), (1.6, -1.2), (1.2, -2.4)), [0.32, 0.4, 0.5, 0.4, 0.32], gold, 4), tube('grip', X((-1.9, 0), (1.4, 0)), 0.5, grip, 4, 'POLY'), ball('pommel', 0.72, (-2.3, 0, 0), gold, 16)]
    o['great'] = [blade('blade', 27, 1.9, black, 2.2, 0.34, 5), tube('core', X((3, 0), (12, 0.12), (24, 0)), [0.5, 0.42, 0.1], hot, 4), *[blob('tooth', [((5 + i * 3.4, 0, 1.3 * s), (6.6 + i * 3.4, 0, 2.6 * s), 0.55, 0.08)], 0.1, black, 1) for i in range(5) for s in (-1, 1)], tube('guard', X((3.4, 3.8), (1.6, 1.6), (1.6, -1.6), (3.4, -3.8)), [0.15, 0.6, 0.6, 0.15], gold, 4), tube('grip', X((-4, 0), (1.8, 0)), 0.58, grip, 4, 'POLY'), ball('pommel', 0.95, (-4.4, 0, 0), gold, 16)]
    o['gun'] = gun_parts()
    # 플린트락 소총: 실물 비례(총 길이의 약 72%가 총열)
    o['musket'] = [blob('stock', [((-6.6, 0, -1.5), (-4.6, 0, -1.0), 0.95, 0.72), ((-4.6, 0, -1.0), (-1.4, 0, 0.0), 0.6, 0.52), ((-1.4, 0, 0.0), (2, 0, 0.1), 0.62, 0.58), ((2, 0, 0.1), (15.4, 0, 0.22), 0.52, 0.3)], 0.09, wood, 2), box('plate', (0.18, 0.9, 1.9), (-7.45, 0, -1.7), gold, 0.05), tube('barrel', X((0, 0.62), (18, 0.66)), [0.44, 0.3], iron, 6, 'POLY'), box('lock', (3.0, 0.2, 0.75), (0.1, -0.58, 0.32), iron, 0.08), tube('cock', [(-0.5, -0.72, 0.6), (-0.8, -0.72, 1.3), (-0.3, -0.72, 1.75)], [0.24, 0.2, 0.16], iron, 3), box('flint', (0.5, 0.22, 0.26), (0.05, -0.72, 1.72), dark), box('frizzen', (0.2, 0.3, 0.95), (1.0, -0.62, 1.2), iron, 0.04), tube('guard', X((-1.5, -0.5), (-0.6, -1.25), (0.6, -1.2), (1.3, -0.4)), 0.13, gold, 3), tube('trig', X((-0.3, -0.4), (-0.35, -0.95)), [0.13, 0.06], iron, 2), tube('rod', X((3, -0.34), (17, -0.02)), 0.1, iron, 2, 'POLY'), *[ring('pipe', [(x, 0.55 * cos(a), 0.3 + 0.55 * sin(a)) for a in [2 * pi * k / 14 for k in range(15)]], 0.13, gold) for x in (5.5, 10, 14.6)]]
    o['spear'] = [tube('shaft', X((-12, 0), (21, 0)), 0.42, wood, 4, 'POLY'), blade('head', 27.4, 1.15, steel, 20.6, 0.3, 4.2), ring('sock', [(20.8, 0.55 * cos(a), 0.55 * sin(a)) for a in [2 * pi * k / 14 for k in range(15)]], 0.28, gold), *[mesh('tassel', [(20.2, 0, -0.4), (18.2, 0, -0.4), (18.8, 0, -3.2), (19.4, 0, -2.4), (20.0, 0, -3.4)], [(0, 1, 2, 3, 4)], red)]]
    o['staff'] = [tube('shaft', X((-9, 0), (3, 0.2), (13, 0)), [0.34, 0.42, 0.5], dark, 4), *[tube('claw', [(12.6, 0, 0), (14.6, 1.5 * cos(a), 1.7 * sin(a)), (17.4, 1.9 * cos(a), 2.1 * sin(a)), (19.2, 0.8 * cos(a), 0.9 * sin(a))], [0.4, 0.34, 0.24, 0.05], gold, 3) for a in (0.5, 2.1, 3.7, 5.3)], ball('orb', 1.55, (16.9, 0, 0), blue, 20)]
    o['hammer'] = [tube('shaft', X((-6, 0), (18, 0)), 0.62, wood, 4, 'POLY'), box('head', (5.2, 4.6, 8.4), (18.4, 0, 0), iron, 0.7), box('band', (5.6, 5.0, 1.0), (18.4, 0, 2.4), gold, 0.2), box('band', (5.6, 5.0, 1.0), (18.4, 0, -2.4), gold, 0.2), tube('spike', X((21, 0), (24.4, 0)), [1.0, 0.05], iron, 4)]
    o['bomb'] = [ball('bomb', 2.6, (1.2, 0, 1.6), dark, 26), ring('band', [(1.2 + 2.62 * cos(a), 0, 1.6 + 2.62 * sin(a)) for a in [2 * pi * k / 30 for k in range(31)]], 0.24, gold), lathe('neck', [(0.8, 0), (0.8, 0.9), (0.4, 0.9)], gold, (1.2, 0, 3.9), 16), tube('fuse', X((1.2, 4.6), (1.6, 5.6), (2.6, 6.0)), 0.16, wood, 2), ball('spark', 0.42, (2.8, 0, 6.1), ember, 10)]
    bpy.context.view_layer.update()
    for i, n in enumerate(ARMS):
        for x in o[n]: x.matrix_world = Matrix.Translation((0, 0, -16 * i)) @ x.matrix_world
    studio(1, 8, 72, 16); bpy.context.scene.camera.location.x = 14


# ── 네발짐승: 칸 44. 몸통, 목, 머리, 꼬리 / 앞다리 위아래, 뒷다리 위아래 ──
BEASTS = {
    'horse': dict(body='#7a4e38', dark='#4a2e26', mane='#241618', eye='#1a1010', lit='#b8845c', saddle='#a02a34', hoof='#2a2022'),
    'dhorse': dict(body='#453b4c', dark='#2a2432', mane='#8a2834', eye='#ff5a2e', lit='#75687c', saddle='#3a2430', hoof='#17131a', armor='#5a5264', glow=1),
    'wolf': dict(body='#626a76', dark='#3b414d', mane='#30353f', eye='#ff5a2e', lit='#a8b2ba', glow=1),
    'stag': dict(body='#3f4a4e', dark='#252d31', mane='#1c2428', eye='#ff6a30', lit='#8fa39c', horn='#e6dcb8', glow=1, hoof='#14181a'),
}


def beast(kind):
    reset(9); k = BEASTS[kind]; b = mat('body', k['body'], 0.6, var=0.25, scale=0.7, bump=0.05); d = mat('dark', k['dark'], 0.7); mane = mat('mane', k['mane'], 0.8, var=0.3, scale=2); hoof = mat('hoof', k.get('hoof', '#222222'), 0.4); eye = mat('eye', k['eye'], 0.1, emit=6 if k.get('glow') else 0); white = mat('white', '#f0e8dc', 0.4); gold = mat('gold', '#d8a848', 0.3, 0.9); R = random.Random(4)
    wolf = kind == 'wolf'; stag = kind == 'stag'; P = [[] for _ in range(8)]
    if wolf:
        P[0] = [blob('body', [((-5.4, 0, 0), (0, 0, 0.3), 2.5, 2.7), ((0, 0, 0.3), (5.2, 0, 0.6), 2.7, 3.5), ((4.6, 0, 1.6), (6.4, 0, 2.0), 3.2, 2.7)] + [((x, y, 2.2 + 0.2 * x * 0.3), (x - 1.7, y * 1.2, 3.4 + R.random() * 0.9 + max(0, x) * 0.16), 0.9, 0.08) for x in [-5 + i * 0.95 for i in range(12)] for y in (-0.8, 0.7)] + [((x, 0, -2.0), (x - 1.2, 0, -3.6 - 0.2 * x), 0.9, 0.1) for x in (0, 2, 4, 5.5)], 0.2, b, 1)]
        P[1] = [blob('neck', [((0, 0, 0), (4, 0, 0), 2.9, 2.1)] + [((x, y, 1.3), (x - 2.0, y * 1.5, 3.1), 0.95, 0.08) for x in (0.4, 1.4, 2.4, 3.4) for y in (-0.9, 0, 0.9)] + [((x, 0, -1.4), (x - 1.0, 0, -3.1), 0.8, 0.1) for x in (0.6, 2, 3)], 0.2, mane, 1)]
        h = [((0, 0, 0), (1.2, 0, 0.1), 2.0, 1.85), ((1.6, 0, -0.1), (4.6, 0, -0.7), 1.2, 0.72)] + [((-0.4, 1.0 * s, 1.4), (-0.9, 1.35 * s, 3.4), 0.72, 0.12) for s in (-1, 1)]; P[2] = [blob('head', h, 0.14, b, 2), blob('jaw', [((0.8, 0, -1.4), (4.0, 0, -2.3), 0.62, 0.36)], 0.12, d, 1), ball('nose', 0.42, (5.1, 0, -0.5), d, 12)] + [ball('eye', (0.34, 0.2, 0.22), (1.9, 1.35 * s, 0.75), eye, 12) for s in (-1, 1)] + [tube('fang', [(x, y, -1.05), (x + 0.1, y, -2.0)], [0.2, 0.02], white, 3) for x in (2.6, 3.5, 4.4) for y in (-0.5, 0.5)]
        P[3] = [blob('tail', [((0, 0, 0), (-3, 0, 0), 0.9, 1.5), ((-3, 0, 0), (-7, 0, -0.4), 1.5, 0.25)], 0.18, mane, 2)]
        P[4] = [blob('fu', [((0, 0, 0.6), (0, 0, -4.4), 1.6, 0.8)], 0.14, b, 2)]; P[5] = [blob('fl', [((0, 0, 0), (0, 0, -4.4), 0.78, 0.55), ((0, 0, -4.7), (1.2, 0, -4.9), 0.66, 0.5)], 0.12, d, 2)]
        P[6] = [blob('hu', [((0, 0, 0.6), (0, 0, -4.4), 2.0, 0.85)], 0.14, b, 2)]; P[7] = [blob('hl', [((0, 0, 0), (0, 0, -4.4), 0.8, 0.52), ((0, 0, -4.7), (1.2, 0, -4.9), 0.66, 0.5)], 0.12, d, 2)]
    else:
        g = 0.92 if stag else 1.0
        P[0] = [blob('body', [((-5.4, 0, 0.5), (-1, 0, -0.1), 3.7 * g, 3.45 * g), ((-1, 0, -0.1), (5, 0, 0.3), 3.45 * g, 3.75 * g), ((5, 0, 0.8), (6.6, 0, 1.8), 3.3 * g, 2.6 * g), ((-6, 0, 1.2), (-7.4, 0, 0.6), 2.8 * g, 1.6 * g)] + ([((x, 0, -2.6), (x - 0.8, 0, -4.9 - R.random()), 0.9, 0.1) for x in (4, 5, 6, 6.8)] if stag else []), 0.2, b, 6)]
        if not stag:
            red = mat('saddle', k['saddle'], 0.8); V = [(x, (3.95 + 0.1 * abs(x)) * sin(a), 0.1 + (3.95) * cos(a)) for x in (-3.8, -1.9, 0, 1.9, 3.2) for a in [-1.9 + 3.8 * i / 16 for i in range(17)]]; P[0].append(mesh('cloth', V, [(j * 17 + i, j * 17 + i + 1, (j + 1) * 17 + i + 1, (j + 1) * 17 + i) for j in range(4) for i in range(16)], red, True)); P[0][-1].modifiers.new('s', 'SOLIDIFY').thickness = 0.3
            P[0] += [ring('hem', [(x, 4.2 * sin(a), 0.1 + 4.0 * cos(a)) for x, a in [(-3.8, 1.9), (3.2, 1.9)]], 0.22, gold), blob('seat', [((-1.9, 0, 4.4), (1.4, 0, 4.1), 1.2, 1.0), ((-2.3, 0, 4.7), (-2.6, 0, 5.4), 0.9, 0.5)], 0.16, d, 2), ring('girth', [(0.2, 3.75 * sin(a), 0.05 + 3.75 * cos(a)) for a in [2 * pi * i / 30 for i in range(31)]], 0.24, d), tube('strap', [(4.8, -3.6, 1.4), (6.9, -2.2, -0.4), (7.7, 0, -1.0)], 0.22, gold, 3)]
            if k.get('armor'): ar = mat('armor', k['armor'], 0.35, 0.85); P[0] += [ball('crupper', (3.6, 3.95, 3.5), (-5.0, 0, 1.0), ar, 30), ball('peytral', (2.5, 3.6, 3.2), (6.0, 0, 0.8), ar, 30)]
        P[1] = [blob('neck', [((0, 0, 0), (6.4, 0, 0.2), 2.9 * g, 1.75 * g)], 0.16, b, 2), blob('mane', [((x, 0, 1.5), (x - 1.4, R.uniform(-0.6, -1.6), 1.9 - R.random() * 1.0), 0.85, 0.16) for x in [-0.6 + 0.65 * i for i in range(13)]] + [((-0.6, 0, 1.7), (7.0, 0, 1.5), 0.8, 0.6)], 0.16, mane, 1)]
        h = [((0, 0, 0), (1.4, 0, -0.1), 1.75, 1.55), ((1.4, 0, -0.2), (5.2, 0, -0.9), 1.4, 0.85), ((5.2, 0, -0.9), (5.9, 0, -1.2), 0.9, 0.78)] + [((-0.4, 0.8 * s, 1.2), (-0.6, 1.15 * s, 3.0), 0.5, 0.1) for s in (-1, 1)]; P[2] = [blob('head', h, 0.13, b, 2)] + [ball('eye', (0.34, 0.2, 0.36), (1.9, 1.32 * s, 0.35), eye, 14) for s in (-1, 1)] + [ball('nost', (0.26, 0.14, 0.2), (5.9, 0.62 * s, -0.8), d, 10) for s in (-1, 1)]
        if stag:
            hn = mat('horn', k['horn'], 0.55, var=0.3, scale=1.0)
            for s in (-1, 1):
                B = [Vector(p) for p in ((-0.2, 0.7 * s, 1.4), (-2.2, 2.0 * s, 5.0), (-3.0, 3.4 * s, 9.5), (-1.4, 4.0 * s, 14.0), (1.0, 3.6 * s, 18.0))]; P[2].append(tube('beam', B, [0.62, 0.6, 0.5, 0.36, 0.05], hn, 5))
                for t, e in ((0.5, (4.2, 1.8 * s, 6.6)), (1.3, (3.4, 2.6 * s, 11.2)), (2.0, (-8.2, 5.4 * s, 13.6)), (2.5, (3.6, 4.6 * s, 15.6)), (3.0, (-6.0, 5.0 * s, 18.6)), (3.5, (-2.6, 3.0 * s, 19.4))): i = int(t); p = B[i].lerp(B[i + 1], t - i); e = Vector(e); P[2].append(tube('tine', [p, p.lerp(e, 0.5) + Vector((0, 0, -0.9)), e], [0.4, 0.3, 0.03], hn, 4))
        else: P[2] += [ring('bridle', [(3.4 + 0.2 * cos(a), 1.16 * sin(a), -0.55 + 1.2 * cos(a)) for a in [2 * pi * i / 20 for i in range(21)]], 0.15, gold), tube('cheek', [(3.4, -1.1, -0.3), (1.0, -1.65, 0.5), (0, -1.7, 1.0)], 0.13, gold, 2), blob('fore', [((0.2, 0, 1.6), (2.0, 0, 1.3), 0.7, 0.2)], 0.12, mane, 1)]
        if k.get('armor'): P[2].append(blob('chanfron', [((0.8, 0, 0.75), (4.8, 0, -0.05), 1.15, 0.72)], 0.12, ar, 2)); P[2].append(tube('spike', [(1.2, 0, 1.8), (2.6, 0, 4.2)], [0.4, 0.03], ar, 4))
        P[3] = [blob('tail', [((0, 0, 0), (-1.6, 0, 0.2), 0.7, 0.75), ((-1.6, 0, 0.2), (-3, 0, 0), 0.8, 0.6)] if stag else [((0, y, 0), (-3.4, y * 1.3, 0.3 + y * 0.3), 0.75, 0.95) for y in (-0.4, 0.4)] + [((-3.4, y, 0.3), (-8.6 - abs(y), y * 1.2, -0.6 + y), 0.9, 0.12) for y in (-0.7, 0, 0.7)], 0.16, mane if not stag else white, 1)]
        t = 0.72 if stag else 0.95
        P[4] = [blob('fu', [((0, 0, 1.2), (0, 0, -6.0), 2.2 * t, 0.95 * t)], 0.14, b, 2)]; P[5] = [blob('fl', [((0, 0, 0.1), (0, 0, -5.0), 1.0 * t, 0.68 * t)], 0.12, d, 2), lathe('hoof', [(0.72 * t, 0), (0.86 * t, -0.3), (1.12 * t, -1.4), (0.01, -1.4)], hoof, (0.12, 0, -4.9), 18)]
        P[6] = [blob('hu', [((0, 0, 1.4), (0, 0, -6.0), 3.1 * t, 1.05 * t)], 0.14, b, 2)]; P[7] = [blob('hl', [((0, 0, 0.1), (0, 0, -5.0), 1.08 * t, 0.7 * t)], 0.12, d, 2), lathe('hoof', [(0.74 * t, 0), (0.88 * t, -0.3), (1.14 * t, -1.4), (0.01, -1.4)], hoof, (0.12, 0, -4.9), 18)]
    c = 44 if stag else 24
    for i, p in enumerate(P):
        M = Matrix.Translation((i % 4 * c, 0, -(i // 4) * c + (-8 if stag and i == 2 else 0))) @ Matrix.Rotation(-0.22 if i not in (1, 2) else -0.32, 4, 'Z'); bpy.context.view_layer.update()
        for o in p: o.matrix_world = M @ o.matrix_world
    studio(4, 2, c, c)
