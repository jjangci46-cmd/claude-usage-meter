"""결말 4 재의 왕관: 무너진 왕좌와 꺼지지 않는 검은 해"""
from kit import *


def build():
    reset(111)
    sky([(0, '#d0402c'), (0.1, '#8a2230'), (0.28, '#3c1030'), (0.55, '#160a20'), (1, '#07040d')], sun=(0, 1, 0.3), glow='#ff5a30', glow_k=0.8, disc=8.2, ring='#ffd2a0', ring_k=3.0, cloud=0.7, cloud_col='#12060f', cloud_scale=2.2)
    fog('#421522', 16, 260, glow='#e0502e', low=(4, 0.3), curve=0.9)
    stone = mat('stone', '#4a3640', 0.75, var=0.5, scale=0.6, bump=0.4); floor = mat('floor', '#3a2a34', 0.35, var=0.4, scale=0.8); body = mat('body', '#241a22', 0.45, 0.6); gold = mat('gold', '#e09a44', 0.3, 1.0); ash = mat('ash', '#8a7f80', 0.95); red = mat('red', '#8a1a24', 0.85); eye = mat('eye', '#ffd070', emit=14); ember = mat('ember', '#ff7a2c', emit=6); man = mat('man', '#2a2430', 0.6, 0.4); steel = mat('steel', '#b8aca8', 0.3, 1.0); cape = mat('cape', '#4a76b8', 0.8); flame = mat('flame', '#ff9a3c', emit=5)
    for i in range(-9, 10):
        for j in range(18): box('tile', (2.96, 2.96, 0.4), (i * 3, j * 3 + 3, -0.2 + random.uniform(-0.03, 0.03)), floor, 0.05)
    for s in (-1, 1):
        for j in range(5):
            y = 12 + j * 8.5; h = 24 if (j, s) not in ((1, 1), (3, -1)) else random.uniform(7, 11); x = s * (9.4 + 0.2 * j)
            lathe('column', [(1.7, 0), (1.7, 0.7), (1.25, 1.1), (1.1, h - 0.6), (1.15, h)] + ([(1.7, h + 0.6), (1.7, h + 1.4)] if h == 24 else []), stone, (x, y, 0), 20)
            if h == 24: box('ban', (0.08, 2.0, 9.5), (x - s * 1.4, y, 14.5), red); lamp('#ff8a3c', 1500, (x - s * 2.4, y - 1.4, 3.4), 0.5); lathe('brazier', [(0.2, 0), (0.12, 1.6), (0.6, 2.0), (0.7, 2.4)], body, (x - s * 2.4, y - 1.4, 0), 14); [tube('f', [(x - s * 2.4 + 0.3 * cos(k), y - 1.4, 2.3), (x - s * 2.4 + 0.12 * cos(k * 2), y - 1.4, 2.8), (x - s * 2.4 + 0.2 * sin(k), y - 1.4, 3.1 + 0.6 * abs(sin(k * 3)))], [0.2, 0.18, 0.01], flame, 3) for k in range(6)]
    for i in range(70): s = random.uniform(0.2, 0.9); box('rubble', (s, s * 0.8, s * 0.6), (random.choice((-1, 1)) * random.uniform(4.5, 11), random.uniform(9, 44), s * 0.2), stone, 0.05, random.uniform(0, 3))
    for k in range(7): lathe('step', [(9.5 - k * 0.95, 0), (9.5 - k * 0.95, 0.5)], stone, (0, 47, k * 0.5), 48, False)
    # 뒷벽의 무너진 큰 창
    for s in (-1, 1): box('wall', (16, 2, 34), (s * 21, 58, 17), stone); box('edge', (3, 2.4, 25), (s * 12.4, 57.8, 12.5), stone, 0.2)
    for k in range(13): a = pi * (k + 0.5) / 13; b = box('arch', (3.4, 2.4, 1.6), (cos(a) * 12.6, 57.8, 24 + sin(a) * 11), stone, 0.1); b.rotation_euler = (0, -a + pi / 2, 0)
    # 왕좌
    z = 3.5; y = 48.5; box('seat', (3.6, 3, 1.6), (0, y, z + 0.8), stone, 0.1); box('back', (3.8, 0.8, 7.5), (0, y + 1.4, z + 3.8), stone, 0.15)
    for x, h in ((-1.9, 10), (-1.2, 11.4), (-0.45, 13.4), (0.45, 13.4), (1.2, 11.4), (1.9, 10)): tube('spire', [(x, y + 1.4, z + 5), (x * 1.15, y + 1.4, z + 8), (x * 1.5, y + 1.5, z + h)], [0.42, 0.32, 0.01], body, 4)
    for s in (-1, 1): box('arm', (0.7, 2.8, 0.6), (s * 1.75, y - 0.3, z + 2.3), stone, 0.1)
    j = [((0, 0, 0.5), (-0.1, 0, 1.75), 0.5, 0.6), ((-0.1, 0.62, 1.9), (-0.1, -0.62, 1.9), 0.36, 0.36), ((0, 0, 2.2), (0.08, 0, 2.55), 0.17, 0.22), ((0.1, 0, 2.62), (0.12, 0, 2.8), 0.27, 0.25)]
    for s in (-1, 1): j += [((0.1, 0.32 * s, 0.4), (1.3, 0.42 * s, 0.5), 0.32, 0.24), ((1.3, 0.42 * s, 0.5), (1.45, 0.46 * s, -0.85), 0.24, 0.17), ((1.45, 0.46 * s, -0.85), (1.85, 0.46 * s, -0.9), 0.17, 0.13), ((-0.1, 0.8 * s, 1.85), (0.1, 1.08 * s, 1.1), 0.24, 0.18), ((0.1, 1.08 * s, 1.1), (0.95, 1.1 * s, 1.0), 0.17, 0.12)]
    o = [blob('king', j, 0.05, body, 2)] + [ball('eye', (0.03, 0.05, 0.022), (0.37, 0.1 * s, 2.72), eye, 10) for s in (-1, 1)] + [tube('crown', [(0.1 + 0.27 * cos(a), 0.27 * sin(a), 2.88), (0.1 + 0.34 * cos(a), 0.34 * sin(a), 3.45 + 0.14 * (k % 2))], [0.06, 0.005], gold, 3) for k, a in enumerate([2 * pi * k / 9 for k in range(9)])] + [tube('hair', [(-0.05, 0.2 * s, 2.7), (0.0, 0.34 * s, 2.2), (0.12, 0.4 * s, 1.6)], [0.1, 0.12, 0.02], ash, 4) for s in (-1, 1)]
    put(bake('king', o), (0, y - 0.4, z + 1.6), -pi / 2, 1.35); lamp('#ffb070', 1600, (0, y - 7, z + 6), 1.5)
    put(bake('young', soldier(man, steel, spear=False, cape=cape) + [tube('gun', [(0.02, -0.34, 0.95), (0.24, -0.36, 0.62), (0.62, -0.4, 0.06)], [0.05, 0.034, 0.024], steel, 4, 'POLY')]), (0, 14.5, 0.02), pi / 2, 1.05)
    for i in range(110): yy = random.uniform(9, 50); ball('spark', random.uniform(0.005, 0.011) * yy ** 0.8, (random.uniform(-0.5, 0.5) * yy, yy, random.uniform(0.2, 0.7 * yy)), ember, 6)
    sunlamp('#ff6a3a', 3.4, 5); sunlamp('#7a5ab0', 0.6, 25, (-0.4, -1, 0.7)); lamp('#ffa070', 160, (1.8, 16.8, 2.6), 0.4)
    camera((0, 0, 2.1), (0, 100, 19), 25)
