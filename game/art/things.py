"""게임 소품, 거대 보스, 전함, 대화 초상. 한 장에 모아 투명 배경으로 그린다. 단위는 게임 단위.
각 칸은 (왼쪽, 위, 폭, 높이)이고 js/art.js의 표와 같아야 한다."""
from kit import *
import puppets
from puppets import ring, loop, Kit, head, torso, blade


def sheet_cam(w, h, k=0.55, warm=3.4):
    d = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = d; d.use_nodes = True; b = d.node_tree.nodes['Background']; b.inputs[0].default_value = (0.42, 0.46, 0.6, 1); b.inputs[1].default_value = k
    sunlamp('#fff0dc', warm, 8, (0.18, -0.75, 0.95)); sunlamp('#a8c0ff', 2.4, 6, (-0.8, 0.75, 0.6)); sunlamp('#ffb070', 2.4, 6, (0.95, 0.5, 0.35))
    c = bpy.data.cameras.new('CAM-sheet'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); c.clip_end = 3000; o = link(bpy.data.objects.new('CAM-sheet', c)); o.location = (w / 2, -900, -h / 2); o.rotation_euler = (pi / 2, 0, 0); bpy.context.scene.camera = o; bpy.context.scene.render.film_transparent = True


def move(objs, x, y, yaw=0.0, k=1.0):
    """부품의 원점을 그림의 (x, y)에 놓는다. y는 아래로 커진다."""
    bpy.context.view_layer.update(); M = Matrix.Translation((x, 0, -y)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(k, 4)
    for o in objs: o.matrix_world = M @ o.matrix_world


def rock(r, loc, m, seed=0, rough=0.3, seg=40):
    r = r if hasattr(r, '__len__') else (r, r, r); o = ball('rock', 1, loc, m, seg); o.scale = (1, 1, 1); q = Vector((seed * 7.3, seed * 1.7, seed * 3.1))
    for v in o.data.vertices:
        n = v.co.normalized(); c = Vector([max(-0.8, min(0.8, a)) for a in n]) * 1.12; d = 1 + rough * noise.fractal(n * 1.7 + q, 0.8, 2.0, 5); v.co = Vector((c.x * r[0], c.y * r[1], c.z * r[2])) * d
    return o


# ── 소품 ───────────────────────────────────
PROPS = dict(gate=(0, 0, 64, 176), bellframe=(264, 0, 100, 140), throne=(364, 0, 52, 118), banner=(416, 0, 34, 66), wreck=(64, 0, 200, 80), house=(0, 176, 64, 56), houselit=(64, 176, 64, 56), bell=(128, 176, 42, 50), bones=(170, 176, 56, 24), swords=(226, 176, 36, 30), block=(262, 176, 34, 26), barrel=(296, 176, 20, 20), stump=(316, 176, 38, 20), logs=(354, 176, 30, 14), beacon=(384, 176, 26, 30), plinth=(410, 176, 40, 18), grave=(450, 176, 24, 26), potion=(474, 176, 12, 14), torch=(486, 176, 16, 38))


def props():
    reset(21); R = random; stone = mat('stone', '#8a8088', 0.9, var=0.5, scale=0.22, bump=0.6); stone2 = mat('stone2', '#6a6270', 0.9, var=0.5, scale=0.3, bump=0.6); wood = mat('wood', '#7a5238', 0.8, var=0.5, scale=0.7, bump=0.3); dwood = mat('dwood', '#4a3226', 0.85, var=0.4, scale=0.6, bump=0.3); iron = mat('iron', '#5a5662', 0.45, 0.8, var=0.3, scale=0.5); gold = mat('gold', '#d8a448', 0.32, 0.9, var=0.3, scale=0.3); steel = mat('steel', '#c8d2dc', 0.28, 1.0); bone = mat('bone', '#e2dcc8', 0.7, var=0.35, scale=0.4, bump=0.2); red = mat('red', '#9c2432', 0.85, var=0.3, scale=0.15); black = mat('black', '#120c14', 0.9); fire = mat('fire', '#ffb050', emit=4); ash = mat('ash', '#2a2226', 0.95, var=0.4, scale=0.5); glass = mat('glass', '#e02c2c', 0.08); cork = mat('cork', '#d8c4a0', 0.8)
    at = lambda n, o, yaw=0.0: move(o, PROPS[n][0] + PROPS[n][2] / 2, PROPS[n][1] + PROPS[n][3] - 1, yaw)
    # 성문: 왼쪽 끝이 x. 벽 두께 60
    o = []
    for j in range(17):
        x = -30.0
        while x < 30: w = min(R.uniform(9, 17), 30 - x); w = w if 30 - x - w > 5 else 30 - x; z = j * 10 + 5; inside = abs(x + w / 2) < 24 and z < 72; o += [] if inside else [box('b', (w - 0.6, 14, 9.4), (x + w / 2, R.uniform(-0.6, 0.6), z), stone if R.random() < 0.7 else stone2, 1.0)]; x += w
    for k in range(13): a = pi * (k + 0.5) / 13; b = box('arch', (7.6, 17, 8), (cos(a) * 27, -1, 72 + sin(a) * 27), stone, 1.0); b.rotation_euler = (0, -a + pi / 2, 0); o.append(b)
    o += [box('dark', (54, 2, 104), (0, 6, 50), black)] + [tube('bar', [(-20 + i * 8, -1, 0), (-20 + i * 8, -1, 94)], 1.2, iron, 3, 'POLY') for i in range(6)] + [tube('bar', [(-24, -1.6, 10 + i * 15), (24, -1.6, 10 + i * 15)], 1.0, iron, 3, 'POLY') for i in range(6)]
    o += [box('merlon', (12, 14, 6), (-22 + i * 22, 0, 171), stone, 1) for i in range(3)]; at('gate', o)
    # 종루
    o = [box('post', (7, 7, 100), (s * 30, 0, 50), wood, 0.8) for s in (-1, 1)] + [box('beam', (74, 7, 6), (0, 0, 90), wood, 0.8), box('beam', (68, 5, 4), (0, -2, 102), dwood, 0.5)] + [b for s in (-1, 1) for b in [box('foot', (14, 12, 5), (s * 30, 0, 2.5), stone, 1), tube('brace', [(s * 30, 0, 70), (s * 14, 0, 89)], 1.7, dwood, 3, 'POLY')]]
    for s in (-1, 1): r = box('roof', (56, 24, 3), (s * 23.5, 0, 118), stone2, 0.6); r.rotation_euler = (0, s * 0.56, 0); o.append(r)
    o += [tube('ridge', [(0, -13, 133.5), (0, 13, 133.5)], 2, dwood, 4, 'POLY')]; at('bellframe', o)
    b = [lathe('bell', [(4, 0), (6.5, -1), (8.5, -5), (10, -14), (12, -23), (16, -30), (17, -33), (15.5, -33), (13, -28)], gold, seg=56), ring('band', loop(11.2, 11.2, -20), 0.5, gold), ring('band', loop(9.2, 9.2, -8), 0.45, gold), ball('clap', 3.4, (0, 0, -36), iron, 20), tube('loop', [(-3, 0, 0), (-2.4, 0, 3.4), (2.4, 0, 3.4), (3, 0, 0)], 1.1, iron, 4)]; move(b, 128 + 21, 176 + 6)
    # 왕좌
    o = [box('back', (30, 7, 72), (0, 4, 36), black, 1.2), box('seat', (38, 20, 7), (0, -6, 26), stone2, 1.4), box('base', (44, 24, 6), (0, -5, 3), stone2, 1.2), box('leg', (32, 16, 20), (0, -3, 14), black, 1), box('cush', (26, 14, 3), (0, -8, 31), red, 1.2), box('cushb', (22, 1.5, 34), (0, 0, 52), red, 0.6)] + [box('arm', (5, 18, 5), (s * 17, -6, 42), stone2, 1.2) for s in (-1, 1)] + [ball('knob', 3.4, (s * 17, -15, 43), gold, 18) for s in (-1, 1)]
    for a, h in ((-15, 100), (-8, 84), (0, 114), (8, 84), (15, 100)): o.append(lathe('spire', [(2.8, 66), (2.0, 80), (2.6, 82), (0.01, h)], black, (a, 4, 0), 14)); o.append(ring('sr', [(a + 2.5 * cos(t), 4 + 2.5 * sin(t), 81) for t in [2 * pi * i / 16 for i in range(17)]], 0.5, gold))
    at('throne', o)
    # 깃발
    V = [(-14 + i * 2.2 * (1 if True else 0), 1.4 * sin(i * 0.8 + j * 0.25), 59 - j * 3.4 - (0.02 * i * i) * (1 if j < 10 else 1) - (4.5 * abs(sin(i * pi / 10)) * -1 if j == 10 else 0)) for j in range(11) for i in range(11)]
    o = [mesh('flag', V, [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(10) for i in range(10)], red, True), tube('pole', [(-15, 0, 0), (-15, 0, 60)], 0.9, dwood, 4, 'POLY'), tube('bar', [(-16, 0, 59.5), (9, 0, 59)], 0.6, dwood, 3, 'POLY'), lathe('tip', [(0.01, 60), (1.5, 61.5), (0.01, 65)], gold, (-15, 0, 0), 12), ball('sun', (5, 0.6, 5), (-3, -2.2, 42), black, 28)] + [tube('ray', [(-3 + 6 * cos(a), -2.2, 42 + 6 * sin(a)), (-3 + 8.4 * cos(a), -2.2, 42 + 8.4 * sin(a))], [0.6, 0.05], black, 2, 'POLY') for a in [2 * pi * i / 10 for i in range(10)]]; at('banner', o)
    # 추락한 전함의 잔해
    o = [tube('rib', [(-86 + i * 15 + R.uniform(-2, 2), 8, -2), (-88 + i * 15, 0, 18 + 24 * sin((i + 1) / 13 * pi)), (-80 + i * 15 + R.uniform(-3, 5), -2, 30 + 40 * sin((i + 1) / 13 * pi) * R.uniform(0.6, 1))], [1.8, 1.5, 0.6], iron, 4) for i in range(12)]
    for i in range(60): x = R.uniform(-88, 88); h = 46 * sin((x + 96) / 192 * pi) ** 0.8; b = box('plank', (R.uniform(16, 40), 1.4, R.uniform(3, 5)), (x, R.uniform(-3, 9), 0.6 + (h - 1) * R.random() ** 1.7), dwood if i % 3 else wood, 0.4); b.rotation_euler = (R.uniform(-0.3, 0.3), R.uniform(-0.35, 0.35), 0); o.append(b)
    V = [(-70 + i * 8, 2 + 3 * sin(i * 1.3 + j), 4 + (1 - j / 4) * 56 * sin((i + 1.5) / 14 * pi) * (0.86 + 0.14 * sin(i * 2.3))) for j in range(5) for i in range(12)]; o.append(mesh('sail', V, [(j * 12 + i, j * 12 + i + 1, (j + 1) * 12 + i + 1, (j + 1) * 12 + i) for j in range(4) for i in range(11) if (i * 3 + j) % 5], mat('sail', '#5a1f30', 0.9, var=0.5, scale=0.1), True)); o += [ring('wheel', [(66 + 11 * cos(a), -6, 11 + 11 * sin(a)) for a in [2 * pi * i / 24 for i in range(25)]], 1.2, iron)] + [tube('spoke', [(66, -6, 11), (66 + 11 * cos(a), -6, 11 + 11 * sin(a))], 0.7, iron, 2, 'POLY') for a in [2 * pi * i / 8 for i in range(8)]] + [lathe('gun', [(3, 0), (2.2, 18), (2.8, 19), (1.6, 19)], iron, (-60, -9, 3), 20)]; o[-1].rotation_euler = (0, -1.2, 0); at('wreck', o)
    # 집
    for n, lit in (('house', 0), ('houselit', 1)):
        R.seed(5); o = [box('wall', (40, 20, 27), (0, 2, 13), mat('plaster', '#a89680', 0.9, var=0.4, scale=0.2, bump=0.4))] + [box('beam', (2.4, 1.6, 27), (x, -8.6, 13), dwood, 0.3) for x in (-19, -6.5, 6.5, 19)] + [box('beam', (40, 1.6, 2.4), (0, -8.6, z), dwood, 0.3) for z in (1.4, 13.5, 26)] + [box('base', (42, 22, 4), (0, 2, 1), stone2, 0.8)]
        for s in (-1, 1):
            for j in range(7): t = j / 7; b = box('tile', (56, 5.2, 1.4), (0, 0, 0), stone2, 0.4); b.location = (0, 2 + s * (15.5 - t * 15), 26 + t * 20); b.rotation_euler = (-s * 0.9 * -1, 0, 0); o.append(b)
        o += [box('chim', (6, 6, 16), (12, 5, 46), stone, 0.6), box('door', (8, 1.4, 16), (13, -8.4, 8), dwood, 0.4)] + [box('win', (8, 1.0, 9), (x, -8.2, 18), fire if lit else black, 0.2) for x in (-12.5, 0)] + [box('cross', (0.8, 1.4, 9), (x, -8.4, 18), dwood) for x in (-12.5, 0)] + [box('cross', (8, 1.4, 0.8), (x, -8.4, 18), dwood) for x in (-12.5, 0)]; at(n, o)
    # 뼈
    o = [tube('rib', [(-22 + i * 7, 4, 0), (-24 + i * 7, 2, 9 - abs(i - 2)), (-18 + i * 7, -3, 17 - 2 * abs(i - 2))], [1.5, 1.2, 0.3], bone, 5) for i in range(5)] + [blob('vert', [((-26 + i * 6, 4, 1), (-23 + i * 6, 4, 1), 1.8, 1.6) for i in range(7)], 0.4, bone, 2), blob('skull', [((16, -2, 4.4), (18, -2, 4.6), 4.0, 3.8), ((20, -2, 3), (22, -2, 2.4), 2.2, 1.8)], 0.3, bone, 2), ball('sock', (1.2, 1, 1.3), (18.6, -5.6, 4.6), black, 12), ball('sock', (0.7, 0.6, 0.8), (22.4, -4.2, 3), black, 10)]; at('bones', o)
    # 꽂힌 검
    o = []
    for d in (-9, 0, 9): s = [blade('blade', 20, 1.0, steel), tube('guard', [(1.6, 0, 2.6), (1.6, 0, -2.6)], 0.5, gold, 4, 'POLY'), tube('grip', [(-2, 0, 0), (1.4, 0, 0)], 0.55, dwood, 4, 'POLY'), ball('pom', 0.8, (-2.5, 0, 0), gold, 14)]; bpy.context.view_layer.update(); M = Matrix.Translation((d * 1.3, R.uniform(-2, 2), 21 + R.uniform(-2, 2))) @ Matrix.Rotation(pi / 2 - d * 0.022, 4, 'Y'); [setattr(q, 'matrix_world', M @ q.matrix_world) for q in s]; o += s
    at('swords', o)
    o = [tube('stake', [(-9 + k * 7 + d, -3 + k * 3, 0), (-9 + k * 7 - d, 3 - k * 3, 21)], [1.5, 0.8], wood, 4, 'POLY') for k in range(4) for d in (-5, 5)] + [tube('log', [(-14, 0, 10.5), (15, 0, 10.5)], 2.1, dwood, 5, 'POLY')] + [ring('rope', [(x + 0.4 * cos(a), 2.4 * cos(a), 10.5 + 2.4 * sin(a)) for a in [2 * pi * i / 16 for i in range(17)]], 0.6, cork) for x in (-9, -2, 5, 12)]; at('block', o)
    o = [lathe('barrel', [(5.6, 0), (7.0, 4), (7.3, 8), (7.0, 12), (5.6, 16.4), (4.9, 16.4), (4.9, 15.6), (0.01, 15.6)], wood, seg=40)] + [ring('hoop', loop(r, r, z), 0.45, iron) for r, z in ((6.4, 2), (7.35, 6), (7.35, 10.4), (6.3, 14.4))]; at('barrel', o)
    o = [lathe('stump', [(10.5, 0), (8.6, 3), (8.1, 10.6), (7.6, 11.6), (0.01, 11.6)], dwood, seg=40), lathe('ringw', [(7.4, 11.6), (7.2, 11.9), (0.01, 11.9)], wood, seg=36)] + [tube('root', [(s * 6, -3, 4), (s * 11, -5, 1.6), (s * 17, -6, 0)], [2.6, 1.8, 0.4], dwood, 5) for s in (-1, 1)]; at('stump', o, 0.2)
    o = [tube('log', [(-11, -3, 2), (11, 3, 4)], 2.2, dwood, 5, 'POLY'), tube('log', [(-11, 3, 4.4), (11, -3, 2)], 2.2, wood, 5, 'POLY'), tube('log', [(-3, -6, 1.6), (3, 6, 5.5)], 2.0, dwood, 5, 'POLY')] + [rock((R.uniform(1.8, 2.8), 2, R.uniform(1.4, 2)), (-13 + i * 3.7, -6 + 2 * sin(i), 1.2), stone, i, 0.2, 20) for i in range(8)] + [ball('coal', (4, 3, 1), (0, 0, 5), fire, 16)]; at('logs', o)
    o = [lathe('base', [(9, 0), (9, 1.6), (6.5, 3.2), (3, 4.6), (2.2, 6), (2.0, 14), (3, 17)], iron, seg=36), lathe('bowl', [(3, 16), (6, 17), (9.4, 21.5), (9.9, 23.4), (9.0, 23.4), (7, 20.5), (0.01, 20)], iron, seg=40), ring('lip', loop(9.7, 9.7, 23.2), 0.6, gold), ring('band', loop(2.8, 2.8, 10), 0.6, gold)] + [ball('coal', (2, 2, 1.4), (4.5 * cos(a), 4.5 * sin(a), 22), fire if i % 2 else ash, 12) for i, a in enumerate([0, 1, 2, 3, 4, 5])]; at('beacon', o)
    o = [box('p', (36, 14, 4), (0, 0, 2), stone, 0.9), box('p', (31, 12, 8), (0, 0, 8), stone, 0.7), box('p', (35, 14, 3.4), (0, 0, 13.4), stone, 0.8)]; at('plinth', o)
    g = box('slab', (13, 4, 24), (0, 0, 9), stone, 2.6); g.rotation_euler = (0, 0.05, 0.25); o = [g, box('cross', (1.4, 1, 9), (0, -2.4, 13), stone2, 0.3), box('cross', (6, 1, 1.4), (0, -2.4, 14.6), stone2, 0.3)] + [rock((R.uniform(1.5, 3), 2, 1.6), (-8 + i * 4, -3, 0.6), stone2, i + 9, 0.2, 20) for i in range(5)]; at('grave', o)
    o = [ball('flask', (3.7, 3.7, 3.6), (0, 0, 4.2), glass, 28), lathe('neck', [(1.5, 6.6), (1.2, 8.6), (1.7, 9.2)], glass, seg=20), lathe('cork', [(1.15, 8.8), (1.3, 10.8), (0.01, 10.8)], cork, seg=16), ring('tie', loop(1.6, 1.6, 7.8), 0.3, gold)]; at('potion', o)
    o = [tube('shaft', [(0, 0, 0), (0, 0, 26)], [1.1, 1.4], dwood, 4, 'POLY'), lathe('cup', [(1.6, 25), (3.4, 29), (3.6, 31), (2.8, 31), (2, 29)], iron, seg=24), ring('r', loop(1.7, 1.7, 20), 0.4, iron), ball('coal', (2.6, 2.6, 1.4), (0, 0, 31), fire, 14)]; at('torch', o)
    sheet_cam(512, 232)


# ── 공성 거인: 몸통(원점은 발밑 y=176), 머리, 위팔, 아래팔, 주먹, 편 손 ──
def giant():
    reset(31); R = random; a = mat('rock', '#7a6a74', 0.92, var=0.6, scale=0.09, bump=1.4); b = mat('rock2', '#5a4c5c', 0.92, var=0.6, scale=0.12, bump=1.4); hot = mat('hot', '#ff5a10', emit=1.7); iron = mat('iron', '#5a4a4c', 0.5, 0.8, var=0.4, scale=0.2); dark = mat('dark', '#100a12', 1.0)
    o = [rock((44, 26, 34), (4, 0, 92), a, 1, 0.22, 64), rock((32, 22, 26), (2, 0, 46), b, 2, 0.25, 56), rock((30, 22, 28), (4, 0, 8), a, 3, 0.25, 56), rock((23, 20, 17), (-34, -4, 110), a, 4, 0.25, 48), rock((23, 20, 17), (42, 0, 108), b, 5, 0.25, 48)]
    for i in range(26): o.append(rock((R.uniform(5, 11), 7, R.uniform(4, 9)), (R.uniform(-30, 38), -17 + R.uniform(-3, 5), R.uniform(16, 112)), a if i % 2 else b, i + 6, 0.3, 24))
    for x, h, w in ((-34, 142, 7), (-22, 150, 8), (26, 148, 8), (40, 140, 7), (50, 128, 6)): q = rock((w, w * 0.8, 17), (x, 6, h - 22), b, int(w * 9 + x), 0.3, 28); q.rotation_euler = (0, x * 0.006, 0); o.append(q)
    for i in range(6): x = R.uniform(-24, 34); z = R.uniform(24, 96); o.append(tube('crack', [(x, -25, z), (x + R.uniform(-7, 7), -26, z - 8), (x + R.uniform(-9, 9), -24, z - 18)], [0.4, 1.0, 0.2], hot, 3))
    # 가슴의 화로와 쇠창살(삼킨 성문)
    o += [ball('pit', (18, 10, 18), (-6, -20, 84), dark, 40), ball('coal', (12, 4, 12), (-6, -27, 84), hot, 30), ring('rim', [(-6 + 18.5 * cos(t), -26, 84 + 18.5 * sin(t)) for t in [2 * pi * i / 40 for i in range(41)]], 2.6, iron)] + [tube('bar', [(-14 + 8 * i, -32, 67), (-14 + 8 * i, -32, 101)], 1.2, iron, 4, 'POLY') for i in range(3)]
    o += [tube('chain', [(-40, -20, 112), (-20, -28, 60), (10, -30, 48), (40, -22, 100)], 1.8, iron, 4)]
    move(o, 56, 160)                                                                       # 칸 (0,0,120,200)
    h = [rock((20, 17, 19), (0, 0, 14), a, 41, 0.2, 48), rock((21, 13, 7), (1, -8, 21), b, 42, 0.3, 36), rock((15, 14, 8), (1, -6, 1), b, 43, 0.25, 36), rock((6, 5, 13), (-15, 2, 28), b, 44, 0.3, 24), rock((6, 5, 11), (14, 2, 28), b, 45, 0.3, 24), rock((4, 5, 5), (0, -17, 12), a, 46, 0.2, 20)] + [ball('eye', (4.4, 2.4, 2.0), (x, -17, 14.5), hot, 18) for x in (-9, 6)] + [ball('mouth', (9, 3, 2.2), (-2, -18.4, 3.4), hot, 20)] + [rock((1.6, 2, 2.6), (-9 + i * 4.4, -20, 4.8 - (i % 2) * 3), a, 50 + i, 0.2, 14) for i in range(5)]; move(h, 152, 52)   # 칸 (120,0,64,64), 목은 (152,52)
    u = [rock((13, 12, 16), (0, 0, -6), a, 61, 0.25, 40), rock((11, 10, 18), (1, 0, -28), b, 62, 0.25, 40), rock((8, 8, 6), (-4, -8, -20), a, 63, 0.3, 24)]; move(u, 208, 20)                                       # 칸 (184,0,48,80)
    f = [rock((12, 11, 11), (0, 0, 0), b, 64, 0.25, 36), rock((13, 12, 19), (0, 0, -22), a, 65, 0.25, 44), ring('cuff', loop(13, 12, -34), 2.4, iron), tube('crack', [(-4, -12, -12), (0, -13, -20), (-3, -13, -30)], [0.3, 1.0, 0.2], hot, 3)]; move(f, 256, 20)                               # 칸 (232,0,48,80)
    k = [rock((17, 15, 14), (0, 0, 2), a, 71, 0.2, 44)] + [rock((5.4, 6, 8), (-13 + i * 8.6, -9, -5 - (i in (1, 2)) * 1.5), b if i % 2 else a, 72 + i, 0.2, 26) for i in range(4)] + [rock((5, 6, 8), (14, -8, 2), b, 77, 0.2, 24), tube('crack', [(-8, -15.5, 6), (0, -16.4, 3), (8, -15, 7)], [0.2, 0.9, 0.2], hot, 3)]; move(k, 312, 32)                                                         # 칸 (280,0,64,64), 가운데 (312,32)
    p = [rock((17, 13, 14), (0, 0, 4), a, 81, 0.2, 44)] + [rock((5, 6, 11), (-13 + i * 8.6, -3, -14 - (i in (1, 2)) * 3), b if i % 2 else a, 82 + i, 0.2, 26) for i in range(4)] + [rock((9, 6, 5), (18, -3, 0), b, 87, 0.2, 24)]; move(p, 376, 32)                                          # 칸 (344,0,64,64)
    sheet_cam(408, 200)


# ── 발로크 거신: 상반신(원점은 얼굴), 주먹, 편 손, 팔 ──
def god():
    reset(32); R = random; bk = mat('black', '#4a2c3e', 0.42, 0.55, var=0.4, scale=0.06, bump=0.5); dk = mat('dk', '#2a1724', 0.5, 0.4, var=0.4, scale=0.1, bump=0.4); gold = mat('gold', '#c87a34', 0.35, 0.95, var=0.3, scale=0.2); hot = mat('hot', '#ff3a0c', emit=1.7); bone = mat('bone', '#c8b098', 0.6, var=0.4, scale=0.3); void = mat('void', '#080408', 1.0); ro = mat('robe', '#6a1620', 0.85, var=0.4, scale=0.1)
    o = [blob('bust', [((-60, 10, -76), (60, 10, -76), 34, 34), ((-34, 10, -58), (34, 10, -58), 26, 26), ((0, 10, -120), (0, 10, -190), 66, 74), ((0, 6, -46), (0, 4, -20), 20, 20)], 2.2, dk, 4), lathe('plate', [(56, -170), (60, -120), (52, -86), (30, -58), (22, -48)], bk, (0, 2, 0), 64)]
    for k in range(5): z = -70 - k * 24; w = 34 + k * 7; o.append(tube('rib', [(-w, -36 - k * 3, z + 10), (0, -62 - k * 2, z - 6), (w, -36 - k * 3, z + 10)], [1, 2.2, 1], gold, 4))
    o += [ball('core', (9, 5, 13), (0, -61, -104), hot, 28), ring('coreR', [(12 * cos(t), -61, -104 + 16 * sin(t)) for t in [2 * pi * i / 32 for i in range(33)]], 2.2, gold)]
    for s in (-1, 1):
        for j, (x, z, r) in enumerate(((72, -58, 31), (88, -70, 30), (101, -86, 27))): b = ball('pauld', (r, r * 0.95, r * 0.72), (s * x, -4 - j * 2, z), bk, 44); b.rotation_euler = (0, s * (0.35 + j * 0.2), 0); o.append(b); o.append(ring('pr', [(s * x + r * 0.97 * cos(t) * cos(0.4), -4 - j * 2 + r * 0.95 * sin(t), z - 3 - s * r * 0.35 * cos(t)) for t in [2 * pi * i / 40 for i in range(41)]], 1.3, gold))
        for i in range(4): x = 56 + i * 16; o.append(tube('spk', [(s * x, 2, -42 - i * 7), (s * (x + 7), 4, -20 - i * 9), (s * (x + 8), 6, 6 - i * 13)], [6.5, 4, 0.2], dk, 6))
        o.append(tube('cape', [(s * 54, 26, -36), (s * 108, 22, -84), (s * 122, 20, -190)], [12, 16, 24], ro, 5))
    # 얼굴: 해골 같은 투구
    o.append(blob('skull', [((0, 0, 2), (0, 0, 14), 30, 29), ((0, -8, -14), (0, -10, -30), 21, 15), ((-20, -10, -8), (-9, -17, -20), 9, 7), ((20, -10, -8), (9, -17, -20), 9, 7), ((-25, -14, 7), (-6, -28, 1), 6.5, 5.5), ((25, -14, 7), (6, -28, 1), 6.5, 5.5), ((0, -28, 4), (0, -30, -8), 4.6, 3.2)], 1.1, bk, 3))
    for s in (-1, 1): e = ball('sock', (11.5, 5, 6.4), (s * 15, -27.5, -7), void, 24); e.rotation_euler = (0, s * 0.3, 0); f = ball('eye', (8.6, 3, 3.1), (s * 15, -31.5, -7), hot, 24); f.rotation_euler = (0, s * 0.34, 0); o += [e, f, tube('cheek', [(s * 26, -18, -14), (s * 18, -24, -26), (s * 9, -25, -38)], [1.2, 1.8, 0.6], gold, 3)]
    o += [ball('mouth', (17, 7, 8), (0, -20, -31), void, 28)] + [tube('tooth', [(-15 + i * 3.75, -26.6 + abs(i - 4) * 0.7, -26.5), (-15 + i * 3.75, -27.4 + abs(i - 4) * 0.7, -33 - (i % 2) * 2)], [1.7, 0.3], bone, 4) for i in range(9)] + [tube('toothl', [(-13 + i * 3.75, -26, -39.5), (-13 + i * 3.75, -26.4, -34.4)], [1.5, 0.3], bone, 4) for i in range(8)]
    o += [lathe('band', [(30.5, 18), (32, 19), (33, 27), (31, 27), (30, 18)], gold, seg=60)]
    for k in range(13): t = 2 * pi * k / 13 - pi / 2; L = (58 if k == 0 else 42 if k % 2 else 27); q = Vector((cos(t), sin(t), 0)); o.append(tube('crown', [q * 31 + Vector((0, 0, 24)), q * 36 + Vector((0, 0, 24 + L * 0.5)), q * (41 if k else 34) + Vector((0, 0, 24 + L))], [6.4, 4.4, 0.2], bk, 6)); o.append(ball('gem', (2.4, 2.4, 3.2), (q * 33.4 + Vector((0, 0, 22))), hot, 14))
    move(o, 140, 90)                                                                         # 칸 (0,0,280,280), 얼굴 원점 (140,90)
    def hand(open_):
        q = [blob('palm', [((-11, 0, 4), (11, 0, 4), 12, 12), ((-9, 0, -2), (9, 0, -2), 11, 11), ((0, 2, 12), (0, 2, 24), 11, 12)], 0.8, bk, 3), ring('cuff', loop(14, 14, 22), 2.4, gold), ring('kn', [(-15, -11, 3), (-5, -14, 4), (5, -14, 4), (15, -11, 3)], 1.3, gold)]
        for i in range(4):
            x = -13.5 + i * 9
            q += [blob('fing', [((x, -4, -4), (x * 1.15, -6, -17), 5.2, 4.4), ((x * 1.15, -6, -17), (x * 1.2, -9, -28), 4.4, 3)], 0.6, dk, 2), tube('claw', [(x * 1.2, -9, -28), (x * 1.22, -12, -35)], [2.6, 0.1], gold, 4)] if open_ else [blob('fing', [((x, -9, -3), (x, -14, -9), 5.4, 5), ((x, -14, -9), (x, -10, -15), 5, 4.2)], 0.6, dk, 2), ball('stud', 2.0, (x, -17.6, -5), gold, 14)]
        q += [blob('thumb', [((13, -6, 2), (22, -10, -8), 5.4, 4.6), ((22, -10, -8), (21 if open_ else 12, -14, -17), 4.4, 3)], 0.6, dk, 2)]; return q
    move(hand(False), 316, 36); move(hand(True), 316, 112)                                      # 칸 (280,0,72,72) 가운데 (316,36), (280,72,72,80) 가운데 (316,112)
    u = [blob('arm', [((0, 0, 0), (0, 0, -60), 12, 10)], 0.9, dk, 3)] + [q for i in range(4) for q in (lathe('lame', [(12.5 - i * 0.6, 0), (14.4 - i * 0.6, -3), (13.4 - i * 0.6, -13)], bk, (0, 0, 2 - i * 15), 36), ring('lr', loop(14.4 - i * 0.6, 14.4 - i * 0.6, -1 - i * 15), 0.9, gold))]; move(u, 316, 180)                                      # 칸 (292,160,48,90), 위 관절 (316,180), 길이 60
    sheet_cam(352, 280, 0.5)


def t_hole(c, q): return noise.fractal(Vector((c.x * 0.09 + q * 5, c.z * 0.09, 3)), 0.8, 2.0, 3) > 0.42


# ── 세리온: 머리뼈, 아래턱, 등뼈, 갈비, 날개 ──
def serion():
    import ch4
    reset(33); bone = mat('bone', '#e6ece8', 0.6, var=0.35, scale=0.12, bump=0.5); dim = mat('dim', '#a8c0cc', 0.7, var=0.4, scale=0.15, bump=0.5); hollow = mat('hollow', '#0a1a28', 1.0); film = mat('film', '#5a8aa8', 0.7, var=0.5, scale=0.08)
    for n, y in (('top', 40), ('jaw', 40)):
        o = ch4.skull(bone if n == 'top' else dim, hollow, n); move(o, 52 if n == 'top' else 142, y, -0.32, 10.5)      # 칸 (0,0,96,56)과 (96,0,84,56). 목 원점 x=52, 142 / y=40은 아래턱 바닥
    v = [blob('vert', [((-3.6, 0, 0), (3.6, 0, 0), 5.0, 5.6), ((0, 0, 4), (-3, 0, 14), 2.4, 0.5), ((0, -4, 1), (-1, -8.5, 3), 2.0, 0.9), ((0, 4, 1), (-1, 8.5, 3), 2.0, 0.9)], 0.35, bone, 2), ring('disc', [(5.4, 3.9 * cos(t), 3.9 * sin(t)) for t in [2 * pi * i / 20 for i in range(21)]], 0.9, dim)]; move(v, 196, 22, -0.3)     # 칸 (180,0,32,36)
    r = [tube('rib', [(0, s * 2, 0), (-5, s * 9, -6), (-5, s * 10, -17), (4, s * 4, -27)], [1.9, 1.7, 1.4, 0.3], bone if s < 0 else dim, 6) for s in (1, -1)]; move(r, 232, 6, -0.3)                                               # 칸 (212,0,36,40), 위 관절 (232,6)
    # 날개: 어깨 (0,0), 뒤(-x)와 위로 펼친다
    S, E, T = Vector((0, 0, 0)), Vector((-13, -3, 40)), Vector((-46, -5, 53)); tips = [Vector((-92, -2, 34)), Vector((-84, -1, 4)), Vector((-62, 0, -12)), Vector((-34, 1, -14))]
    w = [tube('hum', [S, S.lerp(E, 0.5) + Vector((3, 0, 0)), E], [3.8, 2.6, 3.2], bone, 7), tube('rad', [E, E.lerp(T, 0.5) + Vector((0, 0, 3)), T], [3.0, 2.0, 2.4], bone, 7), tube('thumb', [T, T + Vector((3, 0, 6)), T + Vector((9, 0, 9))], [1.8, 1.2, 0.1], bone, 5)]; M = [T, T, T, E]
    fg = lambda a, b, t: a.lerp(b, t) + Vector((-6, 0, 7)) * sin(pi * t) * 0.8
    for a, b in zip(M, tips): w.append(tube('fing', [fg(a, b, i / 6) for i in range(7)], [1.9, 1.5, 1.6, 1.2, 1.0, 0.7, 0.1], bone, 5))
    edge = list(zip(M, tips)) + [(S, Vector((-16, 2, -10)))]
    for q in range(4):
        (a0, b0), (a1, b1) = edge[q], edge[q + 1]; n = 34; V = []; F = []
        for i in range(n + 1):
            t = i / n
            for j in range(n + 1): u = j / n; p = fg(a0, b0, t).lerp(fg(a1, b1, t) if q < 3 else a1.lerp(b1, t), u); p.y += 1.2 + 2.2 * sin(pi * u); p += (a0 - b0).normalized() * 16 * sin(pi * u) * t ** 2.2; V.append(p)
        for i in range(n):
            for j in range(n):
                c = V[i * (n + 1) + j]
                if t_hole(c, q) and i > n * 0.3: continue   # 찢어진 구멍
                F.append((i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j))
        w.append(mesh('film', V, F, film, True))
    move(w, 352, 74)                                                                         # 칸 (248,0,116,96), 어깨 (352,74)
    sheet_cam(364, 96, 0.75)


def airship():
    """하늘 전함. 가운데가 기낭의 중심, 뱃머리는 -x. 칸 (0,0,260,112), 원점 (118,44)."""
    reset(34); R = random; sail = mat('sail', '#6e2a3c', 0.85, var=0.4, scale=0.03, bump=0.3); trim = mat('trim', '#c87a4a', 0.4, 0.9); hull = mat('hull', '#4a2c2a', 0.8, var=0.5, scale=0.12, bump=0.4); metal = mat('metal', '#7a7078', 0.4, 0.9); lit = mat('lit', '#ffc060', emit=5); black = mat('black', '#140a10', 0.7); red = mat('red', '#a02a34', 0.8)
    r = lambda z: 30 * max(0.0, 1 - abs(z / 104) ** 2.4) ** 0.6; e = lathe('env', [(max(0.02, r(-104 + 208 * i / 60)), -104 + 208 * i / 60) for i in range(61)], sail, seg=72); e.rotation_euler = (0, pi / 2, 0); o = [e]
    for i in range(-4, 5): x = i * 22; q = r(x) + 0.3; o.append(ring('hoop', [(x, q * cos(t), q * sin(t)) for t in [2 * pi * k / 48 for k in range(49)]], 0.8, trim))
    for a in (0.0, 0.55, 1.1, 1.65, -0.5, -1.0): o.append(tube('seam', [(-102 + 204 * i / 30, -(r(-102 + 204 * i / 30) + 0.2) * cos(a), (r(-102 + 204 * i / 30) + 0.2) * sin(a)) for i in range(31)], 0.35, trim, 2, 'POLY'))
    o += [lathe('nose', [(9, 0), (6, 5), (1.5, 9), (0.01, 18)], metal, (-98, 0, 0), 24)]; o[-1].rotation_euler = (0, -pi / 2, 0)
    # 검은 해 문장
    o += [ball('disc', (13, 3, 13), (-30, -30, 3), black, 40), ring('dr', [(-30 + 14 * cos(t), -30.2 + 0.6 * abs(sin(t)), 3 + 14 * sin(t)) for t in [2 * pi * k / 40 for k in range(41)]], 1.0, trim)] + [tube('ray', [(-30 + 15 * cos(t), -29, 3 + 15 * sin(t)), (-30 + 20 * cos(t), -28, 3 + 20 * sin(t))], [1.4, 0.1], trim, 3, 'POLY') for t in [2 * pi * k / 12 for k in range(12)]]
    for p in ([(86, 0, 6), (124, 0, 36), (130, 0, 32), (120, 0, 0)], [(86, 0, -6), (122, 0, -32), (128, 0, -28), (120, 0, 0)], [(84, -8, 0), (118, -34, -6), (128, -32, -5), (112, -2, 0)]): m = mesh('fin', p, [(0, 1, 2, 3)], red); m.modifiers.new('s', 'SOLIDIFY').thickness = 1.2; o += [m, tube('fe', p[:3], 0.9, trim, 3, 'POLY')]
    # 곤돌라
    n = 30; V = []; S = 10; wd = lambda t: 11 * (1 - max(0, -t) ** 3) * (0.86 + 0.14 * (1 - t)); kl = lambda t: -19 * (1 - max(0, -t) ** 2.4 * 0.8) * (1 - max(0, t - 0.7) * 0.4)
    for i in range(n + 1):
        t = -1 + 2 * i / n
        for k in range(S + 1): a = pi * k / S; V.append((-3 + t * 55, -cos(a) * wd(t), -33 + (2.5 * t * t) + kl(t) * sin(a) ** 0.7))
    h = mesh('hull', V, [(i * 11 + k, i * 11 + k + 1, (i + 1) * 11 + k + 1, (i + 1) * 11 + k) for i in range(n) for k in range(S)] + [tuple(range(n * 11, n * 11 + 11))], hull, True); o += [h] + [tube('rail', [V[i * 11 + k] for i in range(n + 1)], 0.8, trim, 3, 'POLY') for k in (0, 2)] + [box('deck', (104, 18, 1.4), (-3, 0, -33), hull)]
    o += [box('win', (5.6, 2, 4.4), (-37 + i * 15, -10.6, -39), lit, 0.6) for i in range(6)] + [box('fr', (7.2, 1.4, 6), (-37 + i * 15, -10.0, -39), trim, 0.5) for i in range(6)] + [tube('rope', [(-44 + i * 13, -9, -32), (-52 + i * 15, -16, -22)], 0.4, black, 2, 'POLY') for i in range(8)] + [tube('strut', [(x, 0, -34), (x, 0, -24)], 1.4, metal, 3, 'POLY') for x in (-40, -14, 12, 38)]
    for x in (-40, -8, 24): g = lathe('gun', [(3.2, 0), (2.4, 11), (3.1, 12), (3.1, 14), (1.8, 14)], metal, (x + 2, -7, -51), 20); g.rotation_euler = (0, -2.05, 0); o += [g, ball('mount', (5.6, 5, 4), (x + 1, -7, -50), metal, 22)]
    o += [lathe('engine', [(4, 0), (5, 3), (4.6, 12), (2, 16)], metal, (50, -6, -39), 22)]; o[-1].rotation_euler = (0, pi / 2, 0)
    move(o, 118, 44); sheet_cam(260, 112, 0.6)


FACES = ('hero', 'captain', 'king', 'mirel', 'roen', 'ian', 'ianFace', 'valok', 'gun', 'skull', 'soldier', 'villager')


def faces():
    """대화 초상 4x3칸. 한 칸은 가로 14이고, 어깨 아래는 옆 칸과 겹치지 않게 세로로 28씩 띄운 뒤 위 14만 잘라 쓴다."""
    import ch4
    reset(35); C = 14
    for i, n in enumerate(FACES):
        x, y = (i % 4 + 0.5) * C, (i // 4) * 28 + 10.6
        if n == 'gun': move(puppets.gun_parts(), x - 9.4 * 1.75, y - 1.6, 0.0, 1.75)
        elif n == 'skull': b = mat('bone', '#e6ece8', 0.6, var=0.35, scale=0.5, bump=0.3); q = ch4.skull(b, mat('hollow', '#0a1a28', 1.0), 'top') + ch4.skull(b, None, 'jaw'); q += [ball('eye', 0.15, (0.8, -0.86, 1.12), mat('blue', '#4fd0ff', emit=3), 14)]; move(q, x - 0.9, y - 0.6, -0.62, 2.55)
        else:
            L = dict(puppets.LOOKS[n]); K = Kit(L); K.portrait = True; big = n in ('king', 'valok'); k = 1.12 if big else 1.3; h = head(K); t = torso(K); off = [o for o in t if any(w in o.name for w in ('skirt', 'belt', 'buckle', 'tasset', 'lapel'))]; t = [o for o in t if o not in off]; [bpy.data.objects.remove(o) for o in off]
            for s in (-1, 1): a = puppets.limbs(K, 'up'); bpy.context.view_layer.update(); [setattr(o, 'matrix_world', Matrix.Translation((0, 3.7 * L.get('wide', 1.0) * s, 6.6)) @ Matrix.Rotation(-0.28 * s, 4, 'X') @ o.matrix_world) for o in a]; t += a
            y += 1.4 if big else 0; move(h, x - 0.3, y, -1.12, k); move(t, x - 0.3, y + 8.7 * k, -0.95, k)
    d = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = d; d.use_nodes = True; b = d.node_tree.nodes['Background']; b.inputs[0].default_value = (0.34, 0.38, 0.6, 1); b.inputs[1].default_value = 0.4
    sunlamp('#ffe8cc', 3.6, 10, (-0.75, -0.8, 0.75)); sunlamp('#ff8a4a', 4.5, 6, (0.95, 0.35, 0.35)); sunlamp('#8ab0ff', 2.2, 6, (-0.8, 0.8, 0.6))
    c = bpy.data.cameras.new('CAM-sheet'); c.type = 'ORTHO'; c.ortho_scale = 84; c.clip_end = 3000; o = link(bpy.data.objects.new('CAM-sheet', c)); o.location = (28, -900, -42); o.rotation_euler = (pi / 2, 0, 0); bpy.context.scene.camera = o; bpy.context.scene.render.film_transparent = True


JOBS = {'props': (props, 512, 232, 5), 'giant': (giant, 408, 200, 4.5), 'god': (god, 352, 280, 4.5), 'serion': (serion, 364, 96, 6), 'airship': (airship, 260, 112, 5), 'faces': (faces, 56, 84, 18)}
