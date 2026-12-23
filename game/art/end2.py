"""결말 3 이름 없는 기사: 사과꽃 언덕의 아침"""
from kit import *
from ch2 import tree


def build():
    reset(99)
    sky([(0, '#fff4cc'), (0.1, '#ffdca0'), (0.28, '#f0b8a4'), (0.55, '#9ab4d8'), (1, '#5a86c4')], sun=(-0.36, 1, 0.16), glow='#fff2c0', glow_k=0.9, disc=2.8, disc_col='#fffae0', ring='#fff2c0', ring_k=2.4, cloud=0.55, cloud_col='#f4d0c4', cloud_scale=1.8)
    fog('#e8cdb8', 30, 800, glow='#fff0c4', low=(12, 0.5), curve=0.85)
    grass = mat('grass', '#7a9a48', 0.95, two='#a8b05a', scale=0.6, bump=0.3); mt = mat('mt', '#8a88a8', 0.95, snow=('#fff6ec', 0.7)); bark = mat('bark', '#5a4038', 0.95, var=0.4, scale=3, bump=0.3); petal = mat('petal', '#ffe4e4', 0.8); pink = mat('pink', '#f4a8b4', 0.8); blade = mat('blade', '#6a8a3c', 0.9); blade2 = mat('blade2', '#b8b85c', 0.9); fl = mat('fl', '#fff4d0', 0.8)
    H = lambda x, y: 3.4 * math.exp(-((x - 3) ** 2 + (y - 19) ** 2) / 90) + 0.5 * fbm(x, y, 0.08, 4) + 9 * fbm(x, y, 0.01, 4, 6) * min(1, max(0, y - 40) / 80) - 0.02 * max(0, y - 30)
    land('ground', H, grass, (-300, 300), (-6, 520), 1.2, 1.012); land('mount', lambda x, y: -70 + 300 * max(0, fbm(x, y, 0.003, 6, 3) + 0.25), mt, (-1300, 1300), (560, 1700), 15, 1.0)
    # 사과나무
    T = tree(bark, 6.2, 0.36, 5); o = put(T, (4.4, 19.5, H(4.4, 19.5) - 0.1), 0.6, 1.0); tips = [v.co.copy() for v in T.vertices if v.co.z > 3.4]
    leaf = lambda m: mesh('petal', [(0, 0, 0), (0.09, 0.05, 0.03), (0.11, -0.04, 0.05), (0.02, -0.09, 0.02), (-0.07, -0.05, 0.05), (-0.08, 0.05, 0.03), (0, 0.1, 0.04)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6), (0, 6, 1)], m)
    ds = [bake('petal', [leaf(m)]) for m in (petal, petal, pink)]
    for i in range(5200): p = random.choice(tips); q = o.matrix_basis @ p; put(random.choice(ds), (q.x + random.gauss(0, 0.26), q.y + random.gauss(0, 0.26), q.z + random.gauss(0.05, 0.22)), random.uniform(0, 6.28), random.uniform(1.0, 2.1), random.uniform(-1, 1))
    for i in range(420): y = random.uniform(7, 30); x = random.uniform(-0.6, 0.6) * y + 1; put(random.choice(ds), (x, y, H(x, y) + (0.04 if i % 3 else random.uniform(0.3, 4))), random.uniform(0, 6.28), random.uniform(0.7, 1.3), random.uniform(-1, 1))
    # 풀
    gs = [bake('grass', [mesh('g', sum([[(r * cos(a), r * sin(a), 0), (r * cos(a) + 0.02, r * sin(a), 0), (r * cos(a) + 0.1 * cos(a * 3), r * sin(a), h)] for a, r, h in [(random.uniform(0, 6.28), random.uniform(0, 0.16), random.uniform(0.12, 0.34)) for _ in range(12)]], []), [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(12)], m)]) for m in (blade, blade, blade2)]
    for i in range(6500): y = 5 + random.random() ** 0.8 * 34; x = random.uniform(-0.75, 0.75) * y; put(random.choice(gs), (x, y, H(x, y) - 0.02), random.uniform(0, 6.28), random.uniform(0.8, 1.5))
    for i in range(240): y = 5 + random.random() * 26; x = random.uniform(-0.7, 0.7) * y; ball('flower', 0.045, (x, y, H(x, y) + random.uniform(0.2, 0.36)), fl, 6)
    # 나무 아래 앉은 기사와 기대 놓은 총
    man = mat('man', '#4a4450', 0.55, 0.3); steel = mat('steel', '#b8b0a8', 0.3, 1.0); cape = mat('cape', '#d8242c', 0.8); wood = mat('wood', '#6a3e24', 0.6); skinm = mat('skin', '#e8b898', 0.7); hair = mat('hair', '#4a2c22', 0.8)
    sit = [((0, 0, 0.22), (-0.06, 0, 0.72), 0.17, 0.19), ((-0.06, 0.2, 0.76), (-0.06, -0.2, 0.76), 0.1, 0.1), ((0.02, 0.1, 0.16), (0.46, 0.14, 0.5), 0.11, 0.08), ((0.46, 0.14, 0.5), (0.6, 0.14, 0.05), 0.08, 0.06), ((0.6, 0.14, 0.05), (0.74, 0.14, 0.04), 0.06, 0.05), ((0.02, -0.1, 0.14), (0.5, -0.16, 0.16), 0.11, 0.08), ((0.5, -0.16, 0.16), (0.9, -0.16, 0.07), 0.08, 0.06), ((-0.06, 0.24, 0.74), (0.12, 0.3, 0.5), 0.07, 0.06), ((0.12, 0.3, 0.5), (0.4, 0.18, 0.56), 0.055, 0.05), ((-0.06, -0.24, 0.74), (0.02, -0.34, 0.42), 0.07, 0.06), ((0.02, -0.34, 0.42), (0.18, -0.36, 0.2), 0.055, 0.05)]
    K = bake('hero', [blob('sit', sit, 0.026, man, 2), ball('face', (0.105, 0.095, 0.125), (-0.03, 0, 1.0), skinm, 18), ball('hair', (0.125, 0.115, 0.125), (-0.06, 0, 1.035), hair, 18), mesh('cape', [(-0.2 - 0.05 * i - 0.02 * i * i, (0.22 + 0.035 * i) * (k - 2) / 2, max(0.03, 0.78 - 0.13 * i) + 0.02 * sin(k * 2 + i)) for i in range(8) for k in range(5)], [(5 * i + k, 5 * i + k + 1, 5 * i + k + 6, 5 * i + k + 5) for i in range(7) for k in range(4)], cape, True)])
    kx, ky = 2.7, 17.6; put(K, (kx, ky, H(kx, ky)), pi - 0.45, 1.25)
    g = [tube('barrel', [(0, 0, 0.62), (0, 0, 1.55)], 0.02, steel, 5, 'POLY'), tube('stock', [(-0.09, 0, 0), (-0.05, 0, 0.26), (0, -0.0, 0.42), (0.0, 0, 1.2)], [0.06, 0.05, 0.034, 0.026], wood, 5)]; G = put(bake('gun', g), (kx + 1.0, ky + 0.3, H(kx + 1, ky + 0.3)), 0, 1.25, 0.34)
    sunlamp('#fff0c0', 4.4, 2, (-0.55, 0.75, 0.42)); sunlamp('#b0c4f0', 1.5, 25, (0.3, -1, 0.9))
    camera((0, 0, 2.6), (6, 100, 17), 27)
