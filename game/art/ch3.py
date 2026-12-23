"""3장 천 기의 돌격: 검은 해 아래 평원을 달리는 기병과 하늘 전함"""
from kit import *


def airship(hull, trim, sail, lit, metal):
    """길이 약 64m. +x가 뱃머리."""
    o = []; L = 32; n = 26; V, F = [], []; S = 12
    w = lambda t: 6.2 * max(0.02, (1 - max(0, t) ** 2.6)) * (0.78 + 0.22 * min(1, (t + 1) * 2)); keel = lambda t: -7.2 * (1 - max(0, t) ** 3 * 0.85) * (1 - max(0, -t - 0.55) * 0.6); deck = lambda t: 1.6 * t * t + (2.6 if t < -0.62 else 0)
    for i in range(n + 1):
        t = -1 + 2 * i / n
        for k in range(S + 1): a = pi * k / S; V.append((t * L, -cos(a) * w(t) * (1 if 0 < k < S else 1.04), deck(t) + (keel(t) - deck(t)) * sin(a) ** 0.75))
    F += [(i * (S + 1) + k, (i + 1) * (S + 1) + k, (i + 1) * (S + 1) + k + 1, i * (S + 1) + k + 1) for i in range(n) for k in range(S)] + [(i * (S + 1), i * (S + 1) + S, (i + 1) * (S + 1) + S, (i + 1) * (S + 1)) for i in range(n)] + [tuple(range(S + 1))]
    h = mesh('hull', V, F, hull, True); h.data.set_sharp_from_angle(angle=radians(40)); o.append(h)
    for zf in (0.28, 0.6):
        for s in (0, 1): o.append(tube('rail', [V[i * (S + 1) + (round(zf * 6) if not s else S - round(zf * 6))] for i in range(n + 1)], 0.22, trim, 3, 'POLY'))
    for s in (-1, 1):
        for i in range(13):
            t = -0.8 + i * 0.115; x = t * L; y = s * (w(t) * 0.985); z = deck(t) * 0.4 - 1.3
            o.append(box('port', (1.0, 0.7, 0.9), (x, y, z), lit)); g = lathe('cannon', [(0.32, 0), (0.24, 2.2), (0.32, 2.3), (0.2, 2.35)], metal, (x, y, z), 12); g.rotation_euler = (-s * pi / 2, 0, 0); o.append(g)
        for i in range(6): o.append(box('win', (0.7, 0.5, 1.3), (-L * 0.98 + i * 1.7, s * w(-0.95) * 0.99, 2.1), lit))
        o.append(mesh('fin', [(-8, s * 5.4, -2.5), (-19, s * 5.0, -2.2), (-30, s * 17, -1), (-24, s * 19, 0), (-12, s * 13, -1.4)], [(0, 1, 2, 3, 4)], sail)); o += [tube('rib', [(-13, s * 5.2, -2.3), (-24 + k * 6, s * (18.4 - k * 3), -0.4)], 0.18, trim, 2, 'POLY') for k in range(3)]
    prof = [(0.05 + 10.5 * max(0, 1 - abs((z - 38) / 41) ** 2.5) ** 0.62, z) for z in [i * 78 / 40 for i in range(41)]]
    e = lathe('envelope', prof, sail, (-40, 0, 19), 36); e.rotation_euler = (0, pi / 2, 0); o.append(e)
    for z in (8, 20, 32, 44, 56, 68): r = 10.75 * max(0, 1 - abs((z - 38) / 41) ** 2.5) ** 0.62; o.append(tube('hoop', [(-40 + z, r * cos(a), 19 + r * sin(a)) for a in [2 * pi * k / 28 for k in range(29)]], 0.26, trim, 2, 'POLY'))
    for x in (-24, -14, -4, 6, 16, 25):
        for s in (-1, 1): o.append(tube('rope', [(x, s * w(x / L) * 0.95, deck(x / L) + 0.3), (x * 1.1 - 1, s * 7.4, 13)], 0.1, trim, 1, 'POLY'))
    for s in (-1, 0, 1): o.append(mesh('tail', [(-34, s * 3.4, 19 + (0 if s else 5)), (-47, s * 15, 19 + (0 if s else 18)), (-51, s * 14, 19 + (0 if s else 16)), (-41, s * 1.0, 19 + (0 if s else 1))], [(0, 1, 2, 3)], trim))
    o.append(tube('ram', [(L * 0.9, 0, 0.6), (L * 1.15, 0, 2.2), (L * 1.32, 0, 4.6)], [0.9, 0.6, 0.05], metal, 5))
    return bake('airship', o)


def build():
    reset(33)
    sky([(0, '#ffd27a'), (0.07, '#f58b45'), (0.19, '#c0433a'), (0.4, '#5c1d40'), (1, '#1a0c2a')], sun=(-0.1, 1, 0.235), glow='#ffb050', glow_k=0.85, disc=3.3, ring='#ffe9b0', ring_k=3.2, cloud=0.8, cloud_col='#6a2140', cloud_scale=2.4)
    fog('#b04a3c', 30, 620, glow='#ffae58', low=(9, 0.7), curve=0.9)
    soil = mat('soil', '#5a2c30', 0.95, two='#8a4a34', scale=0.35, bump=0.4); stone = mat('stone', '#4a2632', 0.9, var=0.5, scale=0.4); horse = mat('horse', '#2a161c', 0.6); pale = mat('pale', '#6a4238', 0.6); man = mat('man', '#5a5260', 0.4, 0.7); steel = mat('steel', '#c8b8b0', 0.3, 1.0); red = mat('red', '#c41f28', 0.8); gold = mat('gold', '#d88a34', 0.8); white = mat('white', '#cfc8ba', 0.6)
    H = lambda x, y: 0.8 * fbm(x, y, 0.03, 5) + 5 * fbm(x, y, 0.006, 3, 2) * min(1, max(0, y - 30) / 90)
    land('ground', H, soil, (-420, 420), (-6, 900), 2.0, 1.012)
    # 산과 수도교
    mt = mat('mt', '#5a2438', 0.95); land('mount', lambda x, y: -30 + 150 * max(0, fbm(x, y, 0.0032, 6, 5) + 0.28) * min(1, max(0, (y - 900) / 260)), mt, (-1500, 1500), (880, 1900), 16, 1.0)
    for i in range(-14, 15):
        x = i * 17; y = 235 + i * 3.2; z = H(x, y) - 2; box('pier', (4.2, 6, 34), (x, y, z + 17), stone, rot=0.19)
        for lv, (r, zc) in enumerate(((6.3, 22),)):
            for k in range(7): a = pi * (k + 0.5) / 7; b = box('arch', (3.4, 5.6, 1.6), (x + 8.5 + cos(a) * r, y + 1.6, z + zc + sin(a) * r), stone); b.rotation_euler = (0, -a + pi / 2, 0.19)
        if i not in (3, 4): box('deck', (17.6, 7, 6), (x + 8.5, y + 1.6, z + 32), stone, rot=0.19)
    # 하늘 전함
    P = airship(mat('hull', '#2c141c', 0.8, var=0.4, scale=0.6), mat('trim', '#8a4a34', 0.6), mat('sail', '#5a1f30', 0.85, var=0.4, scale=0.25), mat('lit', '#ffb84e', emit=5), mat('metal', '#5a4a4a', 0.4, 1.0))
    a = put(P, (54, 175, 78), pi + 0.42, 1.5, 0.05); b = put(P, (-150, 520, 190), pi + 0.6, 1.25); c = put(P, (190, 640, 215), pi + 0.3, 1.25)
    for x, z in ((16, -70), (-34, -76)):   # 포격
        lamp('#ff8a30', 26000, (x, 172, 6), 4); [tube('blast', [(x, 172, 0), (x + cos(q) * 5, 172 + sin(q) * 5, 7 + 3 * sin(q * 3)), (x + cos(q) * 9, 172 + sin(q) * 9, 8 + 5 * sin(q * 2 + 1))], [2.4, 1.8, 0.1], mat('boom', '#ff9a34', emit=4), 3) for q in [k * 0.7 for k in range(9)]]
    # 기병
    R = [bake('rider', rider(pale if k == 2 else horse, man, steel, k * 1.26, True, (red, gold, red, None, red)[k])) for k in range(5)]
    for i in range(620):
        y = 16 + random.random() ** 0.62 * 175; x = random.uniform(-1, 1) * (12 + y * 0.72)
        if y < 30 and x < 3: continue
        put(random.choice(R), (x, y, H(x, y) + abs(random.gauss(0, 0.1))), 0.5 + random.uniform(-0.1, 0.1), random.uniform(0.95, 1.1))
    hero = bake('hero', rider(white, man, steel, 0.5, False, red) + [tube('gun', [(0.34, -0.3, 1.98), (0.7, -0.3, 2.45), (1.25, -0.3, 3.2)], [0.06, 0.035, 0.024], steel, 4, 'POLY')])
    put(hero, (-2.1, 9.8, H(-2.1, 9.8) + 0.15), 0.42)
    for x, y, r in ((5.0, 13.5, 1), (-8.4, 16.5, 3), (0.9, 20, 0), (-4.6, 22, 4), (8.6, 20, 2)): put(R[r], (x, y, H(x, y) + 0.1), 0.45, 1.02)
    sunlamp('#ffb060', 3.4, 3, (-0.3, 1, 0.42)); sunlamp('#c89a90', 1.0, 20, (0.4, -1, 0.7))
    camera((0, 0, 1.25), (4, 100, 27), 27)
