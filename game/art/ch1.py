"""1장 불타는 성문: 밤의 왕도, 불길, 성문으로 밀려드는 군대"""
from kit import *


def build():
    reset(11)
    sky([(0, '#ff8a3a'), (0.06, '#c8452a'), (0.18, '#5c1f34'), (0.4, '#1f1230'), (1, '#07060f')], sun=(0.1, 1, 0.09), glow='#ff7a2c', glow_k=0.9, cloud=0.85, cloud_col='#170c1c', cloud_scale=2.6)
    fog('#8a2f2c', 60, 620, glow='#ff8a3c', low=(34, 0.55))
    stone = mat('stone', '#4a3a44', 0.9, var=0.6, scale=0.35, bump=0.4); dark = mat('dark', '#2a2029', 0.9, var=0.5, scale=0.6); roof = mat('roof', '#3a1c26', 0.7, var=0.5, scale=1)
    win = mat('win', '#ffb04a', emit=9); fire = mat('fire', '#ff7a1e', emit=16); hot = mat('hot', '#ffd070', emit=24); red = mat('red', '#a01e24', 0.8); iron = mat('iron', '#8a8a96', 0.35, 1.0); man = mat('man', '#17121a', 0.7); wood = mat('wood', '#20151a', 0.9)
    land('ground', lambda x, y: -1.0 + 1.2 * fbm(x, y, 0.05, 4) + max(0, y - 95) * 0.16, dark, (-260, 260), (-10, 520), 3.2, 1.012)
    # 성벽과 성문
    Y = 96
    for x0, x1 in ((-240, -17), (17, 240)): box('wall', (x1 - x0, 9, 30), ((x0 + x1) / 2, Y, 15), stone)
    box('wall', (34, 9, 11), (0, Y, 24.5), stone)
    for i in range(-60, 61): box('merlon', (2.3, 1.6, 2.6), (i * 4, Y - 4, 31.2), stone)
    for i in range(8): a = pi * (i + 0.5) / 8; box('arch', (7.2, 10.2, 2.2), (cos(a) * 14.4, Y - 0.6, 5.5 + sin(a) * 14), stone).rotation_euler = (0, -a + pi / 2, 0)
    for s in (-1, 1):
        box('jamb', (4, 10.4, 8), (s * 15.4, Y - 0.6, 3), stone)
        d = box('door', (12, 1.0, 17), (s * 13, Y - 9, 8), wood, 0.2); d.rotation_euler = (0.0, s * 0.12, s * 1.05)
    for x in (-24, 24): tower(x, Y - 2, -1, 9.5, 48, stone, roof, win, 2.4, 40, 0.5, red)
    for x in (-70, -122, -180, 70, 126, 184): tower(x, Y, -1, 7.5, 38 + random.random() * 8, stone, roof if x % 4 else None, win, 2.2, 28, 0.4, red if x % 3 else None)
    lamp('#ff8a30', 160000, (0, Y + 26, 14), 6); lamp('#ff7a20', 60000, (-8, Y - 14, 5), 3)
    # 도시와 왕성
    for i in range(330):
        y = 116 + random.random() ** 0.8 * 230; x = random.uniform(-230, 230); z = (y - 95) * 0.16 - 1; w = random.uniform(6, 11); house(x, y, z, w, w * random.uniform(1, 1.6), random.uniform(6, 13), stone, roof, win, random.uniform(-0.5, 0.5), 0.45)
    hill = lathe('hill', [(150, 0), (118, 24), (84, 52), (64, 60), (0.01, 62)], stone, (34, 372, 10), 40)
    for a, r, h in ((0, 0, 178), (0.4, 21, 128), (1.6, 22, 118), (2.9, 24, 138), (4.1, 25, 104), (5.2, 24, 116), (0.9, 46, 74), (2.2, 48, 80), (3.4, 50, 70), (4.6, 47, 78), (5.7, 49, 66)): tower(34 + cos(a) * r, 372 + sin(a) * r, 62, 12 if r == 0 else 7.5, h, stone, roof, win, 3.4, 24, 0.7, red if r == 0 else None)
    # 불길
    def flame(x, y, z, s):
        for k in range(7):
            a = random.uniform(0, 6.28); r = s * random.uniform(0, 0.5); h = s * random.uniform(1.1, 2.6); bx, by = x + cos(a) * r, y + sin(a) * r; w = s * random.uniform(0.2, 0.42)
            tube('flame', [(bx, by, z), (bx + s * 0.14 * sin(k), by, z + h * 0.35), (bx - s * 0.12, by, z + h * 0.7), (bx + s * 0.22, by, z + h)], [w * 0.8, w, w * 0.5, 0.01], hot if k < 2 else fire, 3)
        lamp('#ff7a24', 9000 * s * s, (x, y - s, z + s * 1.4), s)
    for x, y, z, s in ((-52, 124, 10, 9), (-98, 150, 14, 11), (62, 132, 11, 9), (104, 160, 16, 13), (-22, 178, 20, 10), (150, 128, 10, 10), (-150, 134, 12, 12), (12, 150, 14, 7)): flame(x, y, z, s)
    for x, y, s in ((-17, 60, 2.4), (22, 52, 2.0), (-38, 74, 2.6), (40, 72, 2.6)): flame(x, y, -0.6, s)
    # 군대
    torch = [tube('stick', [(0.3, 0.26, 0.9), (0.42, 0.26, 2.15)], 0.022, man, 2, 'POLY'), ball('fl', (0.12, 0.12, 0.24), (0.44, 0.26, 2.4), hot, 10)]
    A = bake('soldier', soldier(man, iron)); B = bake('torcher', soldier(man, iron, spear=False) + torch); pole = soldier(man, iron, spear=False)
    pole += [tube('pole', [(0.3, 0.26, 0.1), (0.3, 0.26, 4.6)], 0.03, man, 2, 'POLY'), mesh('ban', [(0.3 - 0.14 * i, 0.26 + 0.07 * sin(i * 1.1), 4.5 - (0 if e else 1.5 - (0.3 if i == 8 else 0))) for i in range(9) for e in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], red, True)]
    C = bake('banner', pole)
    for i in range(900):
        y = 14 + random.random() ** 0.75 * 72; x = random.uniform(-1, 1) * (9 + y * 0.75)
        if y < 34 and abs(x + 2.5) < 3.4: continue
        k = random.random(); put(A if k < 0.8 else B if k < 0.965 else C, (x, y, -1 + 1.2 * fbm(x, y, 0.05, 4)), pi / 2 + random.uniform(-0.25, 0.25), random.uniform(0.95, 1.12), random.uniform(-0.03, 0.1))
    # 앞에 선 기사
    cape = mat('cape', '#c4212a', 0.8); hero = bake('hero', soldier(man, iron, spear=False, cape=cape) + [tube('gun', [(-0.24, 0.24, 1.1), (0.1, 0.18, 1.9), (0.3, 0.14, 2.35)], [0.04, 0.026, 0.02], iron, 4, 'POLY')])
    put(hero, (-2.4, 9.5, -0.75), pi / 2 + 0.12, 1.12)
    lamp('#ffb070', 260, (1.4, 7.5, 2.6), 0.6)
    sunlamp('#ff9a50', 1.6, 6); sunlamp('#5a6ab0', 0.35, 10, (-0.6, -0.8, 0.7))
    camera((0.2, 1.8, 1.7), (1.5, 100, 33), 26)
