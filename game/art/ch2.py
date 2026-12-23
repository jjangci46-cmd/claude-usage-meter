"""2장 종이 울리지 않는 숲: 안개 낀 죽은 숲과 산처럼 큰 사슴"""
from kit import *
EXPOSURE = -0.1


def tree(m, h, r, seed):
    R = random.Random(seed); o = []
    def grow(p, d, L, r, k):
        q = [p]; v = d.copy()
        for _ in range(4): v = (v + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-0.3, 0.6))) * 0.17).normalized(); q.append(q[-1] + v * L / 4)
        o.append(tube('limb', q, [r, r * 0.86, r * 0.7, r * 0.54, r * 0.34], m, 2 if k else 4))
        if k < 3:
            for i in range(2 if k else 7):
                t = R.uniform(0.45, 1) if k == 0 else R.uniform(0.35, 1); j = min(3, int(t * 4)); s = q[j].lerp(q[j + 1], t * 4 - j); a = R.uniform(0, 6.28); side = Vector((cos(a), sin(a), R.uniform(0.15, 0.75))).normalized()
                grow(s, (v * 0.35 + side).normalized(), L * R.uniform(0.32, 0.5), r * 0.36, k + 1)
    grow(Vector((0, 0, -1)), Vector((R.uniform(-0.08, 0.08), 0, 1)), h, r, 0)
    for i in range(6): a = i * 1.05 + R.random(); o.append(tube('root', [(0, 0, 1.5), (cos(a) * r * 1.3, sin(a) * r * 1.3, 0.5), (cos(a) * r * 3.6, sin(a) * r * 3.6, -0.5)], [r * 0.7, r * 0.42, r * 0.14], m, 2))
    return bake('tree', o)


def stag(m, horn):
    j = [((-1.1, 0, 2.0), (0.2, 0, 2.02), 0.42, 0.44), ((0.2, 0, 2.02), (0.85, 0, 2.15), 0.44, 0.5), ((0.95, 0, 2.35), (1.4, 0, 3.2), 0.4, 0.23), ((1.0, 0, 2.0), (1.3, 0, 2.7), 0.36, 0.22), ((1.42, 0, 3.32), (1.7, 0, 3.28), 0.2, 0.17), ((1.7, 0, 3.28), (2.08, 0, 3.08), 0.14, 0.09),
         ((-1.45, 0, 2.15), (-1.62, 0, 1.9), 0.1, 0.05)]
    for s in (-1, 1):
        j += [((1.35, 0.16 * s, 3.42), (1.18, 0.5 * s, 3.5), 0.08, 0.03), ((0.8, 0.24 * s, 1.95), (0.84 + 0.12 * s, 0.24 * s, 1.05), 0.22, 0.1), ((0.84 + 0.12 * s, 0.24 * s, 1.05), (0.8 + 0.2 * s, 0.24 * s, 0.1), 0.08, 0.06), ((0.8 + 0.2 * s, 0.24 * s, 0.1), (0.9 + 0.2 * s, 0.24 * s, 0.04), 0.08, 0.07),
              ((-1.08, 0.24 * s, 1.95), (-0.95 - 0.12 * s, 0.25 * s, 1.25), 0.34, 0.16), ((-0.95 - 0.12 * s, 0.25 * s, 1.25), (-1.3 - 0.12 * s, 0.25 * s, 0.85), 0.13, 0.085), ((-1.3 - 0.12 * s, 0.25 * s, 0.85), (-1.2 - 0.12 * s, 0.25 * s, 0.08), 0.075, 0.06), ((-1.2 - 0.12 * s, 0.25 * s, 0.08), (-1.1 - 0.12 * s, 0.25 * s, 0.04), 0.08, 0.07)]
    o = [blob('stag', j, 0.05, m, 2)]
    for s in (-1, 1):
        B = [Vector(p) for p in ((1.38, 0.1 * s, 3.45), (1.1, 0.55 * s, 3.95), (0.95, 1.15 * s, 4.5), (1.15, 1.6 * s, 5.2), (1.45, 1.62 * s, 6.0))]
        o.append(tube('beam', B, [0.09, 0.085, 0.075, 0.055, 0.02], horn, 4))
        for b, d, L in ((0.6, (0.9, 0.25 * s, 0.75), 0.9), (1.4, (0.45, -0.2 * s, 1), 1.15), (2.0, (0.2, 0.55 * s, 1), 1.2), (2.5, (-0.25, -0.35 * s, 1), 1.25), (3.0, (0.1, 0.75 * s, 0.9), 0.95), (3.4, (-0.1, -0.6 * s, 0.9), 0.75)):
            k = int(b); p = B[k].lerp(B[k + 1], b - k); d = Vector(d).normalized(); e = p + d * L + Vector((0, 0, L * 0.25)); o.append(tube('tine', [p, p + d * L * 0.5, e], [0.06, 0.045, 0.012], horn, 3))
            if L > 1: q = p + d * L * 0.55; o.append(tube('tip', [q, q + Vector((0.1, 0.3 * s, 0.25)), q + Vector((0.14, 0.38 * s, 0.6))], [0.035, 0.028, 0.008], horn, 2))
    return bake('stag', o)


def build():
    reset(22)
    sky([(0, '#dfe0bc'), (0.12, '#c3d0b4'), (0.35, '#8fa89c'), (1, '#4f6b6c')], sun=(-0.055, 1, 0.3), glow='#fff2c4', glow_k=0.7, disc=3.6, disc_col='#fff6d8', ring='#fff2c8', ring_k=1.5, cloud=0.35, cloud_col='#9db3a2')
    fog('#9fb3a0', 10, 150, glow='#f1ecca', low=(9, 0.75), curve=0.85)
    bark = mat('bark', '#26302e', 0.95, var=0.5, scale=1.4, bump=0.5); soil = mat('soil', '#2c3a34', 0.95, two='#56685a', scale=0.7, bump=0.5); fur = mat('fur', '#16282a', 0.9, var=0.3, scale=0.5); horn = mat('horn', '#1c2c2a', 0.7)
    bronze = mat('bronze', '#7d6a3c', 0.4, 0.8, var=0.5, scale=3); wood = mat('wood', '#241f1c', 0.9); man = mat('man', '#1a1d22', 0.7); cape = mat('cape', '#c1272e', 0.8); steel = mat('steel', '#9aa4a8', 0.35, 1.0); dress = mat('dress', '#e2c27a', 0.9); eye = mat('eye', '#fff4b8', emit=7)
    H = lambda x, y: 0.7 * fbm(x, y, 0.06, 5) + 0.05 * max(0, abs(x) - 5) ** 1.3 * (1 if y < 60 else 0.5) + max(0, y - 40) * 0.05
    land('ground', H, soil, (-90, 90), (-6, 190), 0.8, 1.012)
    T = [tree(bark, random.uniform(17, 27), random.uniform(0.45, 0.75), i) for i in range(6)]
    for x, y, s in ((-8.4, 13, 1.0), (9.6, 15.5, 1.05), (-13.5, 21, 1.1), (15, 24, 1.1), (-6.2, 34, 0.9)): put(random.choice(T), (x, y, H(x, y)), random.uniform(0, 6.28), s)
    n = 0
    while n < 120:
        y = random.uniform(28, 150); x = random.uniform(-1, 1) * (12 + y * 0.8)
        if abs(x) < 3 + y * 0.19: continue
        put(random.choice(T), (x, y, H(x, y)), random.uniform(0, 6.28), random.uniform(0.85, 1.5)); n += 1
    D = stag(fur, horn); put(D, (-1.5, 74, H(0, 74) - 0.4), -pi / 2 - 0.62, 4.6)
    # 종을 매단 문
    bx, by = 5.6, 16; z = H(bx, by)
    for s in (-1, 1): box('post', (0.36, 0.36, 6), (bx + s * 1.8, by, z + 2.4), wood, 0.04)
    box('beam', (5.0, 0.42, 0.42), (bx, by, z + 5.3), wood, 0.05); box('beam', (4.2, 0.3, 0.26), (bx, by, z + 4.5), wood, 0.04)
    lathe('bell', [(0.02, 1.7), (0.3, 1.66), (0.46, 1.45), (0.52, 1.0), (0.62, 0.55), (0.86, 0.16), (0.98, 0), (0.88, 0.02), (0.5, 0.6), (0.4, 1.4)], bronze, (bx, by, z + 2.6), 48); ball('clap', 0.15, (bx, by, z + 2.6), bronze)
    # 기사와 미렐
    K = bake('hero', soldier(man, steel, spear=False, cape=cape) + [tube('gun', [(-0.24, 0.24, 1.0), (0.05, 0.2, 1.75), (0.3, 0.16, 2.4)], [0.045, 0.028, 0.02], steel, 4, 'POLY')])
    put(K, (-1.5, 13.5, H(-1.5, 13.5)), pi / 2 - 0.1)
    G = bake('girl', [blob('girl', [((0, 0, 0.15), (0, 0, 0.85), 0.27, 0.12), ((0, 0.13, 0.86), (0, -0.13, 0.86), 0.07, 0.07), ((0, 0, 1.12), (0, 0, 1.16), 0.125, 0.12), ((0, 0.16, 0.85), (0.08, 0.2, 0.5), 0.05, 0.04), ((0, -0.16, 0.85), (0.08, -0.2, 0.5), 0.05, 0.04)], 0.03, dress, 2), ball('hair', (0.15, 0.145, 0.15), (-0.03, 0, 1.18), wood, 14)])
    put(G, (-0.45, 13.3, H(-0.45, 13.3)), pi / 2 + 0.1)
    sunlamp('#fff0c4', 2.6, 4, (0.1, 1, 0.55)); sunlamp('#9fc0c4', 0.8, 20, (-0.4, -1, 0.9))
    camera((0, 0, 1.75), (0.2, 60, 13.5), 30)
