"""결말 1 천 개의 종: 새벽의 왕도, 종탑의 종, 하늘로 오르는 백만 개의 불빛"""
from kit import *


def build():
    reset(77)
    sky([(0, '#fff0b8'), (0.08, '#ffd08a'), (0.2, '#f0a088'), (0.42, '#8a86b4'), (1, '#3a4f8c')], sun=(-0.05, 1, 0.13), glow='#fff0b0', glow_k=0.9, disc=3.0, disc_col='#fff8dc', ring='#fff0b8', ring_k=2.4, cloud=0.6, cloud_col='#c08aa0', cloud_scale=2.2)
    fog('#d8a89c', 60, 900, glow='#ffe6a8', low=(26, 0.55), curve=0.8)
    stone = mat('stone', '#8a7470', 0.9, var=0.45, scale=0.4, bump=0.3); roof = mat('roof', '#8a4038', 0.8, var=0.4, scale=0.8); win = mat('win', '#ffcf6a', emit=3); red = mat('red', '#c8323a', 0.8); bronze = mat('bronze', '#c08a3c', 0.3, 1.0, var=0.35, scale=3); wood = mat('wood', '#4a3024', 0.9); light = mat('light', '#ffd878', emit=7); dark = mat('dark', '#4a3c44', 0.9, var=0.5, scale=1.2, bump=0.3); snow = mat('snow', '#e8dcd8', 0.8)
    Z = lambda y: -44 + max(0, y - 60) * 0.1
    land('ground', lambda x, y: Z(y) + 2 * fbm(x, y, 0.03, 4), snow, (-500, 500), (20, 900), 7, 1.01)
    for i in range(620):
        y = 60 + random.random() ** 0.75 * 380; x = random.uniform(-1, 1) * (50 + y * 0.8); w = random.uniform(8, 13); house(x, y, Z(y), w, w * random.uniform(1, 1.6), random.uniform(7, 15), stone, roof, win, random.uniform(-0.6, 0.6), 0.6)
    for i in range(26): y = random.uniform(90, 400); x = random.uniform(-1, 1) * (20 + y * 0.72); tower(x, y, Z(y), random.uniform(3.6, 5), random.uniform(34, 56), stone, roof, win, 3.2, 20, 0.6, red if i % 3 == 0 else None)
    y = 440; lathe('hill', [(150, 0), (110, 26), (84, 44), (0.01, 46)], stone, (110, y, Z(y)), 40)
    for a, r, h in ((0, 0, 118), (0.4, 24, 84), (1.6, 25, 76), (2.9, 28, 92), (4.1, 28, 66), (5.2, 27, 78), (0.9, 54, 46), (3.4, 56, 44), (4.6, 54, 50)): tower(110 + cos(a) * r, y + sin(a) * r, Z(y) + 44, 13 if r == 0 else 8, h, stone, roof, win, 3.2, 24, 0.7, red if r == 0 else None)
    # 종탑 안
    for x in (-7.2, 7.2): box('pillar', (1.5, 1.5, 14), (x, 12, 1), dark, 0.12); box('cap', (2.0, 2.0, 0.5), (x, 12, 5.0), dark, 0.1)
    for k in range(12): a = pi * (k + 0.5) / 12; b = box('arch', (2.05, 1.5, 1.1), (cos(a) * 7.0, 12, 5.2 + sin(a) * 4.6), dark, 0.06); b.rotation_euler = (0, -a + pi / 2, 0)
    box('sill', (20, 1.6, 0.5), (0, 11.6, -2.2), dark, 0.1); box('beam', (14, 0.5, 0.5), (0, 12, 6.6), wood, 0.05)
    b = lathe('bell', [(0.02, 2.62), (0.5, 2.56), (0.75, 2.3), (0.84, 1.6), (0.98, 0.95), (1.32, 0.3), (1.56, 0), (1.42, 0.04), (0.85, 0.9), (0.66, 2.2)], bronze, (1.9, 12, 3.4), 64); b.rotation_euler = (0, 0.3, 0); b2 = ball('clap', 0.24, (1.7, 12, 3.3), bronze); tube('rope', [(1.6, 12, 3.2), (0.2, 11.7, 0.9), (-1.75, 11.25, -0.72)], 0.05, wood, 3)
    # 기사, 미렐, 이안
    man = mat('man', '#3a3440', 0.5, 0.5); steel = mat('steel', '#c8c0b8', 0.3, 1.0); cape = mat('cape', '#d8242c', 0.8); blue = mat('blue', '#3a5a9a', 0.8); dress = mat('dress', '#f0b84c', 0.9)
    put(bake('ren', soldier(man, steel, spear=False, cape=cape)), (-3.2, 11.2, -1.95), pi / 2 - 0.2, 1.05); put(bake('ian', soldier(man, steel, spear=False, cape=blue)), (-4.5, 11.3, -1.95), pi / 2 - 0.1, 1.08)
    put(bake('girl', [blob('girl', [((0, 0, 0.15), (0, 0, 0.85), 0.27, 0.12), ((0, 0.13, 0.86), (0, -0.13, 0.86), 0.07, 0.07), ((0, 0, 1.12), (0, 0, 1.16), 0.125, 0.12), ((0, -0.16, 0.85), (0.16, -0.24, 1.2), 0.05, 0.04)], 0.03, dress, 2), ball('hair', (0.15, 0.145, 0.15), (-0.03, 0, 1.18), wood, 14)]), (-2.2, 11.2, -1.95), pi / 2 - 0.3, 1.05)
    for i in range(1500): y = 40 + random.random() ** 0.7 * 420; ball('light', random.uniform(0.0011, 0.0024) * y, (random.uniform(-0.75, 0.75) * y, y, Z(y) + 8 + random.random() ** 1.7 * y * 0.62), light, 6)
    sunlamp('#ffe0a0', 4.2, 2, (-0.12, 1, 0.3)); sunlamp('#a8b4e8', 1.5, 25, (0.3, -1, 0.8)); lamp('#ffd8a0', 420, (-1.0, 8.6, 1.5), 1.0)
    camera((0, 0, 0.6), (0, 100, 8), 27)
