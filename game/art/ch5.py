"""5장 검은 태양: 왕성 위로 일어선 재의 왕과 검은 해"""
from kit import *


def giant(body, gold, eye):
    """허리 위 높이 약 10m. +x가 정면."""
    j = [((0, 0, 0), (0, 0, 2.6), 1.7, 1.9), ((0, 0, 2.6), (0.1, 0, 4.7), 1.9, 2.15), ((0, 1.6, 5.1), (0, -1.6, 5.1), 1.15, 1.15), ((0.1, 0, 5.6), (0.25, 0, 6.7), 0.75, 0.68), ((0.35, 0, 7.1), (0.4, 0, 7.75), 0.82, 0.8), ((0.75, 0, 6.8), (0.95, 0, 6.35), 0.5, 0.34)]
    for s in (-1, 1): j += [((0, 2.5 * s, 5.2), (0.05, 3.0 * s, 4.9), 1.3, 1.2), ((0, 3.0 * s, 4.6), (0.9, 3.9 * s, 2.3), 0.85, 0.7), ((0.9, 3.9 * s, 2.3), (3.0, 3.3 * s, 0.9), 0.75, 0.55), ((3.0, 3.3 * s, 0.9), (3.7, 3.1 * s, 0.85), 0.62, 0.5)] + [((3.7, (3.1 + 0.33 * k) * s, 0.95), (4.4, (3.05 + 0.42 * k) * s, 0.25), 0.2, 0.13) for k in (-1.4, -0.5, 0.4, 1.3)]
    o = [blob('giant', j, 0.09, body, 3)]
    for s in (-1, 1):
        for k in range(4): o.append(tube('spike', [(0.1 - 0.3 * k, (2.6 + 0.45 * k) * s, 6.1 - 0.12 * k), (-0.1 - 0.3 * k, (3.0 + 0.62 * k) * s, 7.3 - 0.35 * k)], [0.3, 0.01], body, 4))
        o.append(ball('eye', (0.12, 0.17, 0.07), (1.13, 0.31 * s, 7.22), eye, 12))
        for k in range(3): o.append(tube('trim', [(0.4, (1.5 + k * 0.62) * s, 6.05 - k * 0.12), (1.2, (1.7 + k * 0.7) * s, 5.3 - k * 0.15), (1.1, (1.8 + k * 0.72) * s, 4.4)], 0.07, gold, 3))
    o.append(tube('band', [(0.4 + 0.86 * cos(a), 0.86 * sin(a), 7.85) for a in [2 * pi * k / 24 for k in range(25)]], 0.13, gold, 4, 'POLY'))
    for k in range(9): a = 2 * pi * k / 9; h = 2.2 if k == 0 else 1.7 if k % 2 else 1.25; o.append(tube('crown', [(0.4 + 0.86 * cos(a), 0.86 * sin(a), 7.8), (0.4 + 1.02 * cos(a), 1.02 * sin(a), 7.8 + h * 0.5), (0.38 + 1.12 * cos(a), 1.12 * sin(a), 7.8 + h)], [0.2, 0.13, 0.01], gold, 4))
    o.append(mesh('slit', [(1.21, -0.06, 6.95), (1.21, 0.06, 6.95), (1.3, 0.05, 6.4), (1.3, -0.05, 6.4)], [(0, 1, 2, 3)], eye))
    return bake('giant', o)


def build(far=False):
    reset(55)
    sky([(0, '#e04a2c'), (0.1, '#96242c'), (0.26, '#4a1230'), (0.5, '#1c0a22'), (1, '#07040d')], sun=(0.0, 1, 0.33 if far else 0.5), glow='#ff5a2c', glow_k=0.7, disc=8 if far else 9.5, ring='#ffd9a0', ring_k=3.4, cloud=0.75, cloud_col='#12060f', cloud_scale=2.4)
    fog('#4a1626', 80, 1250, glow='#e8502c', low=(30, 0.4), curve=0.9)
    stone = mat('stone', '#33222e', 0.9, var=0.5, scale=0.3, bump=0.3); roof = mat('roof', '#2a141e', 0.8); win = mat('win', '#ff9a3c', emit=3.5); red = mat('red', '#a01e24', 0.8); man = mat('man', '#1a141c', 0.7); steel = mat('steel', '#a89aa0', 0.35, 1.0); cape = mat('cape', '#d8242c', 0.8); ember = mat('ember', '#ff7a2c', emit=6)
    body = mat('giant', '#1a0f18', 0.6, 0.3, var=0.3, scale=0.08); gold = mat('gold', '#e08a34', 0.35, 1.0); eye = mat('eye', '#ffdc8c', emit=14)
    Z = lambda y: max(0, y - 60) * 0.12
    land('ground', lambda x, y: -14 + Z(y) + 2 * fbm(x, y, 0.03, 4), stone, (-420, 420), (10, 800), 6, 1.01)
    for i in range(520):
        y = 62 + random.random() ** 0.75 * 330; x = random.uniform(-1, 1) * (40 + y * 0.75); w = random.uniform(7, 12); house(x, y, Z(y) - 13, w, w * random.uniform(1, 1.6), random.uniform(7, 16), stone, roof, win, random.uniform(-0.5, 0.5), 0.35)
    for x, y, r, h in ((-58, 120, 7, 62), (66, 128, 7, 70), (-96, 190, 9, 84), (108, 200, 9, 92), (-34, 210, 6, 62), (40, 220, 6, 66), (-150, 260, 9, 110), (164, 280, 9, 120)): tower(x, y, Z(y) - 14, r, h, stone, roof, win, 3.0, 24, 0.4, red)
    # 왕성
    y = 400; z = Z(y) - 14; lathe('hill', [(190, 0), (150, 26), (120, 46), (0.01, 50)], stone, (0, y, z), 40)
    for i in range(-9, 10): box('wall', (13.5, 8, 34 + (i % 3) * 2), (i * 13, y - 70 + abs(i) * 2, z + 50), stone)
    for i in range(-8, 9, 2): tower(i * 14.5, y - 74 + abs(i) * 2, z + 36, 7.5, 44 + (i % 4) * 6, stone, roof, win, 2.8, 20, 0.7, red if i % 4 == 0 else None)
    if not far: put(giant(body, gold, eye), (0, y + 60, z - 6), -pi / 2, 31)
    lamp('#ff5a24', 9e5, (0, y - 30, z + 74), 20); lamp('#ff7a30', 1.1e6, (-120, y - 20, z + 190), 10); lamp('#ff7a30', 1.1e6, (120, y - 20, z + 190), 10)
    if far: sunlamp('#ff6a3a', 3.0, 5); sunlamp('#7a5ab0', 0.8, 20, (-0.5, -1, 0.7)); return
    # 부서진 다리와 기사
    for i in range(16): box('slab', (random.uniform(3.6, 4.2), 2.2, 0.8), (random.uniform(-0.12, 0.12), 4 + i * 2.25, -0.5 + 0.03 * sin(i * 2)), stone, 0.08, random.uniform(-0.03, 0.03))
    for i in range(9):
        for s in (-1, 1):
            if (i, s) in ((3, 1), (6, -1), (7, -1)): continue
            box('post', (0.42, 0.42, 1.0), (s * 1.85, 5 + i * 3.9, 0.25), stone, 0.05); ball('cap', 0.24, (s * 1.85, 5 + i * 3.9, 0.9), stone, 14)
    for i in range(5): box('pier', (3.4, 3, 30), (0, 9 + i * 7.5, -16), stone)
    K = bake('hero', soldier(man, steel, spear=False, cape=cape) + [tube('gun', [(0.02, -0.34, 0.95), (0.24, -0.36, 0.62), (0.62, -0.4, 0.06)], [0.05, 0.034, 0.024], steel, 4, 'POLY')])
    put(K, (-0.15, 14.5, -0.1), pi / 2, 1.05)
    for i in range(170): y = random.uniform(12, 120); ball('spark', random.uniform(0.004, 0.011) * y ** 0.8, (random.uniform(-0.7, 0.7) * y, y, random.uniform(-1, 0.8) * y * 0.5 + 2), ember, 6)
    sunlamp('#ff6a3a', 3.0, 5); sunlamp('#7a5ab0', 0.8, 20, (-0.5, -1, 0.7)); lamp('#ff9a60', 520, (2.4, 17.2, 3.2), 0.5); lamp('#a088d0', 160, (-2.6, 10.5, 3.4), 0.8)
    camera((0, 0, 2.0), (0, 100, 31), 22)
