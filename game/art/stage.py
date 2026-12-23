"""게임 배경. far는 원근 카메라로 찍은 먼 풍경(640x330), 이음매 없는 띠(mid, near)는 평행 카메라로 찍은 투명 그림(720x300),
ground는 땅의 단면(192x84). 단위는 모두 게임 단위이고, 띠에서는 x가 그대로 게임의 x, z = 216 - y다."""
from kit import *

W = 720; FLOOR = 36    # 띠의 폭, 땅 높이(게임 y=180)


def far_cam(lens=30, z=6.0):
    camera((0, 0, z), (0, 100, z), lens); bpy.context.scene.camera.data.shift_y = 0.294 * 330 / 640


def strip_cam(w=W, h=300, top=300):
    c = bpy.data.cameras.new('CAM-strip'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); c.clip_end = 5000; o = link(bpy.data.objects.new('CAM-strip', c)); o.location = (w / 2, -600, top - h / 2); o.rotation_euler = (pi / 2, 0, 0); bpy.context.scene.camera = o
    bpy.context.scene.render.film_transparent = True


def repeat(w=W, near=160):
    """가장자리 물체를 한 번 더 놓아 띠가 이어지게 한다."""
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects):
        if o.type in ('CAMERA',) or (o.type == 'LIGHT' and o.data.type == 'SUN') or o.hide_render: continue
        cs = [(o.matrix_world @ Vector(c)).x for c in o.bound_box] if o.type != 'LIGHT' else [o.matrix_world.translation.x]
        for d in (-w, w):
            if max(cs) + d > -near and min(cs) + d < w + near: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.matrix_world = Matrix.Translation((d, 0, 0)) @ o.matrix_world


def fire(x, y, z, s, m1, m2, power=1.0, col='#ff7a24'):
    for k in range(18):
        a = random.uniform(0, 6.28); r = s * random.uniform(0, 0.75); h = s * random.uniform(0.7, 2.7) * (1.2 - r / s); bx, by = x + cos(a) * r, y + sin(a) * r; w = s * random.uniform(0.09, 0.22)
        tube('flame', [(bx, by, z), (bx + s * 0.14 * sin(k), by, z + h * 0.35), (bx - s * 0.12, by, z + h * 0.7), (bx + s * 0.22, by, z + h)], [w * 0.8, w, w * 0.5, 0.01], m1 if k % 4 == 0 else m2, 3)
    lamp(col, 2600 * s * s * power, (x, y - s, z + s * 1.4), s)


def stones(w, m, m2, rows=8, seed=1, size=(11, 20), round_=1.0, h0=10.5):
    """땅 단면의 돌 쌓기. 윗면이 z=0에 맞는다."""
    R = random.Random(seed); z = 0
    for j in range(rows):
        h = h0 * R.uniform(0.85, 1.15); x = -R.uniform(0, 12); first = x; row = []
        while x < w + first: q = min(R.uniform(*size), w + first - x) if w + first - x > size[0] * 1.5 else w + first - x; row.append((x, q)); x += q
        for x, q in row: box('stone', (q - 0.7, 14, h - 0.7), (x + q / 2, R.uniform(-1, 1), z - h / 2 - (0 if j == 0 else R.uniform(0, 0.6))), m if R.random() < 0.7 else m2, 1.5 * round_)
        z -= h


# ── 1장 공성전 ───────────────────────────────
def siege_far():
    reset(101)
    sky([(0, '#ff9a4a'), (0.09, '#d8562e'), (0.24, '#6a2644'), (0.5, '#22183c'), (1, '#070814')], sun=(0.16, 1, 0.14), glow='#ff7a2c', glow_k=0.75, cloud=0.9, cloud_col='#140e22', cloud_scale=2.3, stars=0.3)
    fog('#4a2038', 120, 1100, glow='#f0702e', low=(30, 0.45), curve=0.9)
    stone = mat('stone', '#4a3a44', 0.9, var=0.6, scale=0.2, bump=0.4); roof = mat('roof', '#3a1c26', 0.7, var=0.5, scale=0.6); win = mat('win', '#ffa83e', emit=4); f1 = mat('hot', '#ffbe50', emit=5); f2 = mat('fire', '#ff7a1e', emit=3); red = mat('red', '#a01e24', 0.8); dark = mat('dark', '#2a2029', 0.9)
    G = lambda y: max(0, y - 160) * 0.05
    land('ground', lambda x, y: G(y) + 3 * fbm(x, y, 0.02, 4), dark, (-900, 900), (40, 1400), 12, 1.01)
    for i in range(700):
        y = 210 + random.random() ** 0.8 * 560; x = random.uniform(-0.72, 0.72) * y; w = random.uniform(10, 17); house(x, y, G(y), w, w * random.uniform(1, 1.7), random.uniform(10, 24), stone, roof, win, random.uniform(-0.6, 0.6), 0.45)
    for i in range(26): y = random.uniform(200, 700); x = random.uniform(-0.7, 0.7) * y; tower(x, y, G(y), random.uniform(7, 10), random.uniform(50, 95), stone, roof, win, 2.6, 20, 0.5, red if i % 3 == 0 else None)
    cx, cy = 150, 760; lathe('hill', [(210, 0), (165, 36), (120, 74), (92, 86), (0.01, 88)], stone, (cx, cy, G(cy)), 40)
    for a, r, h in ((0, 0, 230), (0.4, 32, 168), (1.6, 34, 150), (2.9, 38, 182), (4.1, 38, 134), (5.2, 36, 154), (0.9, 70, 96), (2.2, 72, 104), (3.4, 76, 90), (4.6, 72, 100), (5.7, 74, 86)): tower(cx + cos(a) * r, cy + sin(a) * r, G(cy) + 84, 17 if r == 0 else 10.5, h, stone, roof, win, 3.4, 24, 0.7, red if r == 0 else None)
    for x, y, s in ((-150, 260, 15), (-60, 340, 17), (70, 230, 13), (-250, 420, 20), (230, 380, 19), (10, 480, 18), (330, 560, 22), (-380, 640, 24), (-190, 560, 18), (120, 300, 12)): fire(x, y, G(y) + 12, s, f1, f2)
    sunlamp('#ff9a50', 1.6, 6); sunlamp('#6a7ad0', 0.8, 10, (-0.6, -0.8, 0.7)); far_cam(30, 16)


def siege_mid():
    reset(102); w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.12, 0.08, 0.2, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    fog('#5a2034', 560, 1300, flat=True)
    stone = mat('stone', '#5a4650', 0.9, var=0.55, scale=0.07, bump=0.6); roof = mat('roof', '#4a2230', 0.7, var=0.5, scale=0.15); win = mat('win', '#ffa83e', emit=4); f1 = mat('hot', '#ffbe50', emit=5); f2 = mat('fire', '#ff7a1e', emit=3); red = mat('red', '#b02430', 0.8); wood = mat('wood', '#3a2620', 0.9)
    box('wall', (W, 20, 90), (W / 2, 60, FLOOR + 12), stone); box('ledge', (W, 24, 3), (W / 2, 60, FLOOR + 50), stone, 1)
    for i in range(48): box('merlon', (9, 6, 10), (i * 15 + 4, 50, FLOOR + 61), stone, 0.8)
    for i in range(12):
        for j in range(3): b = box('course', (random.uniform(16, 30), 1.6, 5), (random.uniform(0, W), 49.6, FLOOR + 6 + j * 13 + random.uniform(0, 5)), stone, 0.6)
    for x, r, h, rf in ((60, 21, 118, 1), (235, 17, 96, 0), (400, 24, 132, 1), (575, 18, 104, 1)): tower(x, 48, FLOOR - 20, r, h, stone, roof if rf else None, win, 2.3, 40, 0.55, red)
    for x, s in ((150, 12), (318, 9), (500, 14), (668, 10)): fire(x, 92, FLOOR + 50, s, f1, f2, 2.2)
    for x in (120, 290, 480, 650): fire(x, 30, FLOOR + 20, 2.6, f1, f2, 9); tube('pole', [(x, 34, FLOOR - 5), (x, 32, FLOOR + 20)], 1.0, wood, 3, 'POLY')
    for x in (196, 340, 455, 625): box('banner', (13, 0.5, 40), (x, 49, FLOOR + 28), red); box('tip', (13, 0.5, 5), (x, 49, FLOOR + 6), mat('gold', '#d8a040', 0.4, 0.8))
    sunlamp('#8a90e0', 1.5, 12, (-0.5, -0.7, 0.8)); sunlamp('#ff8a4a', 2.4, 8, (0.8, 0.5, 0.35)); repeat(); strip_cam()


def siege_near():
    reset(103); w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.05, 0.03, 0.09, 1)
    stone = mat('stone', '#2a1e2a', 0.95, var=0.5, scale=0.1, bump=0.8); wood = mat('wood', '#20141a', 0.9, var=0.4, scale=0.4); red = mat('red', '#7a1a26', 0.85)
    R = random
    for cx, n in ((70, 9), (300, 12), (520, 10)):
        for i in range(n): s = R.uniform(6, 15); o = box('rubble', (s * 1.4, s, s), (cx + R.gauss(0, 34), R.uniform(0, 26), FLOOR + R.uniform(-4, 6)), stone, 1.2, R.uniform(0, 3)); o.rotation_euler = (R.uniform(-0.4, 0.4), R.uniform(-0.4, 0.4), R.uniform(0, 3))
    for x, h, ww in ((40, 66, 30), (330, 88, 24), (356, 46, 30), (560, 58, 34)):
        for j in range(int(h / 9)): box('course', (ww - R.uniform(0, 7) - j * 0.6, 14, 8.6), (x + R.uniform(-1.5, 1.5), 16, FLOOR - 4 + j * 9), stone, 1.0)
    for x, t in ((190, 0.12), (212, -0.2), (450, 0.1), (640, -0.12), (668, 0.24)):
        p = [(x, 8, FLOOR - 8), (x + 90 * sin(t), 8, FLOOR + 78)]; tube('pike', p, 0.9, wood, 3, 'POLY'); lathe('tip', [(0.01, 0), (2, 4), (0.01, 13)], stone, p[1], 8)
    for x in (128, 420, 610): tube('pole', [(x, 6, FLOOR - 8), (x, 6, FLOOR + 100)], 1.2, wood, 3, 'POLY'); mesh('flag', [(x + 1 + i * 3.4, 6 + 2 * sin(i * 0.9), FLOOR + 98 - i * 0.7 - (0 if e else 34 - (6 if i > 7 else 0) - i * 0.4) + sin(i * 0.8)) for i in range(10) for e in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(9)], red, True)
    for i in range(3): a = 90 + i * 240; [tube('stake', [(a + d, 4, FLOOR - 6), (a - d * 0.7, 4, FLOOR + 26)], 1.5, wood, 3, 'POLY') for d in (-12, 0, 12)]; tube('bar', [(a - 22, 2, FLOOR + 9), (a + 22, 2, FLOOR + 9)], 1.5, wood, 3, 'POLY')
    sunlamp('#ff7a3a', 6, 6, (0.6, 0.6, 0.6)); sunlamp('#7a68b0', 5, 20, (-0.5, -0.8, 0.6)); repeat(); strip_cam()


def ground(kind):
    c = {'siege': ('#6a5660', '#54434e', '#8a727a', 'stone'), 'sun': ('#4a323c', '#38242e', '#7a4a4a', 'stone'), 'plain': ('#8a5a4c', '#744840', '#c88a5a', 'stone'), 'forest': ('#4a5a48', '#36443a', '#7a8e6a', 'soil'), 'snow': ('#8aa4bc', '#6f8ca8', '#f4f9fc', 'snow'), 'camp': ('#3a4840', '#2c3834', '#5a6e58', 'soil'), 'dawn': ('#7a6240', '#665034', '#8cb04a', 'soil')}[kind]
    reset(120); w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.3, 0.3, 0.4, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    a = mat('a', c[0], 0.9, var=0.45, scale=0.22, bump=0.7); b = mat('b', c[1], 0.9, var=0.5, scale=0.3, bump=0.7); t = mat('t', c[2], 0.85, var=0.3, scale=0.5, bump=0.5); R = random; ww = 192
    if c[3] == 'stone':
        box('back', (ww, 4, 120), (ww / 2, 9, -61), mat('gap', '#120c12', 1.0)); stones(ww, a, b, 8, 5); x = 0
        while x < ww: q = min(R.uniform(9, 17), ww - x) if ww - x > 14 else ww - x; box('cap', (q - 0.5, 16, 4.6), (x + q / 2, -1.5, -2.3), t, 1.2); x += q
        for i in range(26): s = R.uniform(0.5, 1.4); ball('peb', (s * 1.3, s, s * 0.8), (R.uniform(0, ww), -8, 0.1), a, 8)
    else:
        f = lambda x: 1.6 * sin(2 * pi * x / ww * 3) + 1.2 * sin(2 * pi * x / ww * 7 + 1)
        box('body', (ww, 12, 120), (ww / 2, 2, -62), a)
        for i in range(120): s = R.uniform(1.6, 6.5) * (0.7 if i % 3 else 1.2); z = -R.uniform(5, 78); ball('rock', (s * 1.5, 3.5, s), (R.uniform(0, ww), -4, z), b if R.random() < 0.6 else a, 14).rotation_euler = (0, R.uniform(-0.5, 0.5), 0)
        N_ = 60; hem = mesh('top', [(ww * i / N_, y, z) for i in range(N_ + 1) for y, z in ((6, 0.2), (-6.5, 0.0), (-8.2, -1.6), (-8.0, -4.6 - f(ww * i / N_)), (-6, -6.4 - f(ww * i / N_)))], [(5 * i + k, 5 * i + k + 1, 5 * i + k + 6, 5 * i + k + 5) for i in range(N_) for k in range(4)], t, True)
        if c[3] == 'soil':
            m2 = [t, mat('g1', c[2], 0.9), mat('g2', {'forest': '#93a678', 'camp': '#6f8468', 'dawn': '#b8d468'}[kind], 0.9)]
            for i in range(1500): x = R.uniform(0, ww); y = R.uniform(-8.5, -3); up = R.random() < 0.55; L = R.uniform(1.0, 3.4) * (1.25 if kind == 'dawn' else 1); z = 0 if up else -R.uniform(0.5, 5.5); d = R.uniform(-1.2, 1.2); mesh('blade', [(x - 0.22, y, z), (x + 0.22, y, z), (x + d, y - (0 if up else 1.2), z + (L if up else -L))], [(0, 1, 2)], m2[i % 3])
            if kind == 'dawn':
                for i in range(40): ball('fl', 0.55, (R.uniform(0, ww), -8, R.uniform(1.0, 3.4)), mat('p', R.choice(['#fff0f0', '#ffd86a', '#f4a0b4']), 0.8), 8)
        else:
            for i in range(26): x = R.uniform(0, ww); L = R.uniform(2.5, 8); r = R.uniform(0.5, 1.2); lathe('ice', [(0.01, -L), (r * 0.5, -L * 0.5), (r, 0)], mat('ice', '#d8ecf8', 0.12), (x, -7.6, -5.0 - f(x)), 10)
    sunlamp('#fff0dc', 3.4, 6, (-0.35, -0.75, 0.9)); sunlamp({'siege': '#ff9050', 'sun': '#ff5a30', 'plain': '#ffb060'}.get(kind, '#c0d8ff'), 1.6, 10, (0.8, -0.2, 0.7)); repeat(ww, 40); strip_cam(ww, 84, 6)


def dome(col, k=0.8):
    w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = rgb(col); b.inputs[1].default_value = k


# ── 2장 숲 ──────────────────────────────────
def forest_far():
    from ch2 import tree
    reset(201); sky([(0, '#e3e4c2'), (0.14, '#c6d3b8'), (0.38, '#8fa89c'), (1, '#4c686a')], sun=(0.16, 1, 0.24), glow='#fff2c4', glow_k=0.7, disc=3.2, disc_col='#fff6d8', ring='#fff2c8', ring_k=1.5, cloud=0.4, cloud_col='#9db3a2')
    fog('#a3b7a4', 30, 420, glow='#f1ecca', low=(22, 0.7), curve=0.75); bark = mat('bark', '#22302e', 0.95, var=0.4, scale=0.6); soil = mat('soil', '#34463e', 0.95, two='#56685a', scale=0.2, bump=0.4); hill = mat('hill', '#3a5450', 0.95)
    H = lambda x, y: 5 * fbm(x, y, 0.012, 4) + max(0, y - 120) * 0.03; land('ground', H, soil, (-420, 420), (10, 520), 5, 1.01); land('hills', lambda x, y: -30 + 120 * max(0, fbm(x, y, 0.004, 6, 3) + 0.35), hill, (-900, 900), (430, 1100), 14)
    T = [tree(bark, random.uniform(20, 30), random.uniform(0.6, 0.95), i + 40) for i in range(6)]
    for i in range(190): y = random.uniform(60, 400); x = random.uniform(-0.75, 0.75) * y; put(random.choice(T), (x, y, H(x, y)), random.uniform(0, 6.28), random.uniform(1.2, 2.1))
    sunlamp('#fff0c4', 2.4, 4, (0.16, 1, 0.5)); sunlamp('#9fc0c4', 0.8, 20, (-0.4, -1, 0.9)); far_cam(30, 7)


def forest_mid():
    from ch2 import tree
    reset(202); dome('#9fb6b0', 0.9); fog('#93a99c', 520, 860, flat=True, most=0.75); bark = mat('bark', '#3a4a46', 0.95, var=0.5, scale=0.12, bump=0.8); moss = mat('moss', '#5a7060', 0.95)
    T = [tree(bark, random.uniform(20, 27), random.uniform(0.5, 0.8), i + 60) for i in range(7)]
    for i in range(15): x = i * 48 + random.uniform(-14, 14); y = random.uniform(-40, 170); put(T[i % 7], (x, y, FLOOR - 4), random.uniform(0, 6.28), random.uniform(6.5, 9.5))
    for i in range(50): r = random.uniform(5, 16); ball('bush', (r * 1.5, r, r * 0.7), (random.uniform(0, W), random.uniform(20, 120), FLOOR - 3), moss, 14)
    sunlamp('#fff4d0', 2.4, 8, (0.4, 0.7, 0.8)); sunlamp('#a8c4c8', 1.0, 20, (-0.4, -1, 0.7)); repeat(); strip_cam()


def forest_near():
    from ch2 import tree
    reset(203); dome('#4a6460', 0.5); bark = mat('bark', '#1c2826', 0.95, var=0.5, scale=0.1, bump=1.0); st = mat('st', '#2c3a38', 0.95, var=0.4, scale=0.2, bump=0.4)
    T = [tree(bark, random.uniform(20, 26), random.uniform(0.7, 1.0), i + 80) for i in range(4)]
    for x, k, s in ((60, 0, 13), (230, 1, 12), (415, 2, 14.5), (600, 3, 12.5)): put(T[k], (x, 0, FLOOR - 10), x, s)
    for x in (140, 330, 505, 690): b = box('grave', (13, 5, 24), (x, -12, FLOOR + 6), st, 2.2); b.rotation_euler = (0, random.uniform(-0.2, 0.2), random.uniform(-0.3, 0.3))
    sunlamp('#d8e4c4', 3.2, 8, (0.5, 0.6, 0.6)); sunlamp('#7a9a98', 4.5, 20, (-0.4, -1, 0.7)); repeat(); strip_cam()


# ── 3장 평원 ─────────────────────────────────
def plain_far():
    from ch3 import airship
    reset(301); sky([(0, '#ffd884'), (0.09, '#f58b45'), (0.24, '#c0433a'), (0.5, '#5c1d40'), (1, '#1a0c2a')], sun=(0.1, 1, 0.2), glow='#ffb050', glow_k=0.85, disc=3.4, ring='#ffe9b0', ring_k=3.2, cloud=0.8, cloud_col='#6a2140', cloud_scale=2.2)
    fog('#a8483c', 140, 1900, glow='#ffae58', low=(16, 0.6), curve=0.85); soil = mat('soil', '#6a3432', 0.95, two='#9a5638', scale=0.05, bump=0.6); mt = mat('mt', '#5a2438', 0.95, var=0.3, scale=0.01); stone = mat('stone', '#5a2e38', 0.9); roof = mat('roof', '#4a1e2c', 0.8); win = mat('win', '#ffd07a', emit=3)
    land('ground', lambda x, y: 4 * fbm(x, y, 0.008, 5) * min(1, y / 200), soil, (-1100, 1100), (10, 1300), 9, 1.01); land('mount', lambda x, y: -40 + 260 * max(0, fbm(x, y, 0.0026, 6, 5) + 0.25) * min(1, max(0, (y - 1100) / 300)), mt, (-1700, 1700), (1080, 2300), 16)
    for i in range(40): a = random.uniform(0, 6.28); r = random.uniform(0, 70); tower(-330 + cos(a) * r, 880 + sin(a) * r, 0, random.uniform(5, 9), random.uniform(34, 120 - r), stone, roof if i % 3 else None, win, 2.8, 14, 0.5)
    A = airship(mat('hull', '#2c141c', 0.8, var=0.4, scale=0.6), mat('trim', '#8a4a34', 0.6), mat('sail', '#5a1f30', 0.85, var=0.4, scale=0.25), mat('lit', '#ffb84e', emit=5), mat('metal', '#5a4a4a', 0.4, 1.0))
    for x, y, z, k in ((-250, 620, 215, 1.3), (330, 760, 270, 1.5), (60, 1000, 330, 1.2), (-520, 1000, 260, 1.4)): put(A, (x, y, z), pi + random.uniform(-0.3, 0.3), k)
    sunlamp('#ffb060', 3.4, 3, (0.1, 1, 0.42)); sunlamp('#c89a90', 1.0, 20, (0.4, -1, 0.7)); far_cam(30, 14)


def plain_mid():
    reset(302); dome('#a85a5a', 0.6); fog('#c0583e', 560, 1150, flat=True, most=0.8); stone = mat('stone', '#7a4244', 0.9, var=0.55, scale=0.06, bump=0.7); vine = mat('vine', '#4a3a30', 0.95)
    for i in range(12):
        x = i * 60; box('pier', (15, 16, 100), (x, 60, FLOOR + 30), stone, 1.5); box('cap', (19, 20, 5), (x, 60, FLOOR + 70), stone, 1)
        for k in range(9): a = pi * (k + 0.5) / 9; b = box('arch', (8.4, 15, 6), (x + 30 + cos(a) * 24, 60, FLOOR + 74 + sin(a) * 24), stone, 0.8); b.rotation_euler = (0, -a + pi / 2, 0)
        if i not in (4, 5):
            box('deck', (60.5, 18, 9), (x + 30, 60, FLOOR + 107), stone, 0.8); box('rail', (60.5, 4, 5), (x + 30, 50, FLOOR + 116), stone, 0.8)
            for k in range(4): box('fill', (random.uniform(11, 15), 14, 8), (x + (k - 1.5) * 9 * 0.6, 60, FLOOR + 97 + random.uniform(-3, 2)), stone, 1)
    for i in range(16): s = random.uniform(5, 13); o = box('rubble', (s * 1.3, s, s), (270 + random.gauss(30, 34), random.uniform(30, 60), FLOOR + random.uniform(-5, 4)), stone, 1.2); o.rotation_euler = (random.random(), random.random(), random.random())
    sunlamp('#ffb060', 3.4, 5, (0.6, 0.55, 0.6)); sunlamp('#a86a90', 1.1, 20, (-0.5, -1, 0.6)); repeat(); strip_cam()


def plain_near():
    reset(303); dome('#6a3040', 0.5); stone = mat('stone', '#4a2834', 0.9, var=0.5, scale=0.1, bump=0.8)
    box('rail', (W, 7, 5), (W / 2, 10, FLOOR + 17), stone, 1); box('base', (W, 8, 6), (W / 2, 10, FLOOR), stone, 1)
    for i in range(12): box('post', (11, 11, 30), (i * 60 + 8, 9, FLOOR + 9), stone, 1.4); lathe('fin', [(5.5, 0), (5.5, 2), (2.6, 3.4), (4.6, 7), (3.4, 10.5), (0.01, 12)], stone, (i * 60 + 8, 9, FLOOR + 24), 20)
    for i in range(60): lathe('bal', [(1.8, 0), (1.0, 2), (2.0, 6), (1.0, 11), (1.8, 13)], stone, (i * 12 + 2, 10, FLOOR + 2), 14)
    sunlamp('#ffa050', 5, 6, (0.6, 0.5, 0.6)); sunlamp('#a06a90', 5, 20, (-0.5, -1, 0.6)); repeat(); strip_cam()


# ── 4장 설원 ─────────────────────────────────
def snow_far():
    import ch4
    ch4.build(True); sunlamp('#eaf6ff', 2.6, 3, (-0.75, 0.45, 0.6)); sunlamp('#5f8fd0', 0.7, 20, (0.6, -1, 0.6)); far_cam(26, 7)


def snow_mid():
    reset(402); dome('#7aa4c4', 0.8); fog('#8fb4cc', 540, 1000, flat=True, most=0.8); bone = mat('bone', '#a8b4b4', 0.8, var=0.5, scale=0.08, snow=('#f2f8fa', 0.55), bump=0.6); snow = mat('snow', '#e4eef4', 0.8, bump=0.6, scale=0.1)
    for i in range(6):
        x = i * 120 + 30; h = random.uniform(130, 175); s = 1 if i % 2 else 1
        tube('rib', [(x, 60, FLOOR - 14), (x + 26 * s, 66, FLOOR + h * 0.35), (x + 22 * s, 70, FLOOR + h * 0.75), (x - 14 * s, 72, FLOOR + h), (x - 46 * s, 74, FLOOR + h * 1.02)], [9, 8, 6.5, 4.5, 1.2], bone, 8); tube('rib', [(x + 34, 140, FLOOR - 14), (x + 56, 146, FLOOR + h * 0.3), (x + 52, 150, FLOOR + h * 0.62), (x + 20, 152, FLOOR + h * 0.84), (x - 6, 154, FLOOR + h * 0.84)], [7, 6, 5, 3.4, 0.8], bone, 8)
    for i in range(9): x = i * 80 + 20; blob('vert', [((x - 16, 100, FLOOR + 1), (x + 16, 100, FLOOR + 3), 12, 11), ((x, 100, FLOOR + 6), (x - 10, 100, FLOOR + 32), 6, 1.6)], 1.2, bone, 3)
    land('drift', lambda x, y: FLOOR - 4 + 7 * sin(2 * pi * x / W * 3 + 1) * 0.5 + 5 * sin(2 * pi * x / W * 7) * 0.5, snow, (-160, W + 160), (20, 100), 6)
    sunlamp('#f0f8ff', 2.8, 5, (-0.6, -0.2, 0.9)); sunlamp('#6a9ad8', 1.4, 20, (0.8, -0.6, 0.3)); repeat(near=200); strip_cam()


def snow_near():
    reset(403); dome('#3a5a80', 0.6); ice = mat('ice', '#3a6288', 0.3, var=0.4, scale=0.08, snow=('#dcebf4', 0.6), bump=0.8); bone = mat('bone', '#5a7890', 0.8, var=0.4, scale=0.1, snow=('#dcebf4', 0.6), bump=0.6)
    for cx, n in ((90, 5), (330, 4), (560, 6)):
        for i in range(n): x = cx + (i - n / 2) * 17 + random.uniform(-6, 6); h = random.uniform(18, 62); r = random.uniform(8, 14); o = lathe('crag', [(r * 1.4, -8), (r, h * 0.35), (r * 0.6, h * 0.75), (0.01, h)], ice, (x, random.uniform(0, 20), FLOOR - 4), 6, False); o.rotation_euler = (0, random.uniform(-0.25, 0.25), random.random() * 3)
    for x in (210, 470): tube('rib', [(x, 8, FLOOR - 14), (x + 20, 8, FLOOR + 60), (x + 6, 8, FLOOR + 120), (x - 34, 8, FLOOR + 150)], [11, 9.5, 7, 1.5], bone, 8)
    sunlamp('#d8ecff', 3.4, 6, (-0.5, 0.1, 0.9)); sunlamp('#5a8ac8', 2.4, 20, (0.8, -0.7, 0.3)); repeat(); strip_cam()


# ── 5장 검은 태양 ───────────────────────────────
def sun_far():
    import ch5
    ch5.build(True); far_cam(26, 10)


def sun_mid():
    reset(502); dome('#4a1624', 0.7); fog('#5a1a26', 540, 1050, flat=True, most=0.75); stone = mat('stone', '#46303a', 0.85, var=0.55, scale=0.07, bump=0.7); roof = mat('roof', '#2e1822', 0.7); win = mat('win', '#ff7a34', emit=4); red = mat('red', '#a0202a', 0.8); gold = mat('gold', '#c87a34', 0.4, 0.9)
    box('wall', (W, 16, 70), (W / 2, 80, FLOOR + 8), stone)
    for i in range(48): box('merlon', (9, 6, 9), (i * 15 + 4, 72, FLOOR + 47), stone, 0.8)
    for x, r, h, rf in ((55, 17, 140, 1), (200, 13, 100, 1), (330, 21, 165, 1), (470, 14, 88, 0), (610, 18, 132, 1)): tower(x, 66, FLOOR - 16, r, h, stone, roof if rf else None, win, 3.3, 32, 0.5, red)
    for x in (128, 265, 400, 545, 680):
        for k in range(11): a = pi * (k + 0.5) / 11; b = box('arch', (6.6, 5, 4), (x + cos(a) * 19, 70, FLOOR + 10 + sin(a) * 26), stone, 0.6); b.rotation_euler = (0, -a + pi / 2, 0)
        box('glow', (32, 1, 40), (x, 71.6, FLOOR), mat('inner', '#a02a1c', emit=0.9)); lamp('#ff5a24', 26000, (x, 52, FLOOR + 12), 6)
    sunlamp('#ff5a34', 3.2, 8, (0.1, 0.8, 0.5)); sunlamp('#8a5ab0', 1.4, 20, (-0.6, -0.8, 0.7)); repeat(); strip_cam()


def sun_near():
    reset(503); dome('#2a0c18', 0.6); stone = mat('stone', '#2c1a22', 0.85, var=0.5, scale=0.1, bump=0.8); iron = mat('iron', '#1c1218', 0.5, 0.6)
    for x, h in ((40, 150), (180, 84), (330, 170), (470, 60), (610, 128)):
        lathe('col', [(13, 0), (13, 5), (9.5, 8), (8.4, h)] + ([(12, h + 5), (12, h + 10)] if h > 120 else []), stone, (x, 10, FLOOR - 6), 24)
        for i in range(5): s = random.uniform(5, 11); o = box('rub', (s * 1.3, s, s), (x + random.gauss(0, 24), random.uniform(-4, 20), FLOOR + random.uniform(-5, 2)), stone, 1.2); o.rotation_euler = (random.random(), random.random(), random.random())
    for x in (110, 260, 400, 540, 680): [tube('chain', [(x + d, 0, FLOOR - 6), (x + d * 0.4, 0, FLOOR + 40 + abs(d)), (x + d * 1.4, 0, FLOOR + 62)], [1.6, 1.2, 0.1], iron, 3) for d in (-14, 0, 14)]
    sunlamp('#ff5030', 6, 6, (0.4, 0.6, 0.6)); sunlamp('#8a5298', 6, 20, (-0.6, -0.8, 0.6)); repeat(); strip_cam()


# ── 야영지와 새벽 ─────────────────────────────
def pine(m, h, r):
    """가지 끝이 들쭉날쭉하게 처진 침엽수."""
    o = [tube('trunk', [(0, 0, -2), (0, 0, h * 0.5)], r * 0.09, m, 3, 'POLY')]; K = 26; J = 11
    for k in range(J):
        t = k / J; z = h * (0.12 + 0.84 * t); q = r * (1 - t) ** 0.9 + r * 0.04; V = [(0, 0, h * 0.17 * (1.1 - 0.5 * t))]
        for i in range(K): a = 2 * pi * i / K + k; e = random.uniform(0.8, 1.12) if i % 2 else random.uniform(0.5, 0.66); V.append((q * e * cos(a), q * e * sin(a), (-0.05 * h if i % 2 else 0.015 * h) * (1 - 0.5 * t)))
        o.append(mesh('bough', V, [(0, 1 + i, 1 + (i + 1) % K) for i in range(K)], m, True, (0, 0, z)))
    return bake('pine', o)


def leafy(m, r=1.0, n=7):
    """잎이 뭉친 둥근 나무 머리."""
    o = []
    for i in range(n):
        q = r * random.uniform(0.42, 0.7); c = Vector((random.uniform(-0.6, 0.6) * r, random.uniform(-0.6, 0.6) * r, random.uniform(-0.2, 0.7) * r)); b = ball('leaf', 1, (0, 0, 0), m, 28); b.scale = (1, 1, 1)
        for v in b.data.vertices: v.co = c + v.co.normalized() * q * (1 + 0.42 * noise.fractal(v.co * 2.6 + c * 3, 0.7, 2.1, 5))
        o.append(b)
    return bake('leafy', o)


def camp_far():
    reset(601); sky([(0, '#4a6a86'), (0.12, '#2c4666'), (0.32, '#152440'), (1, '#050816')], sun=(-0.3, 1, 0.3), glow='#9ac0e0', glow_k=0.35, cloud=0.35, cloud_col='#1c2c48', cloud_scale=2.0, stars=1.6)
    fog('#2c4460', 60, 900, low=(20, 0.5), curve=0.85); snow = mat('snow', '#7a94b4', 0.9, two='#5a7498', scale=0.03, bump=0.5); rock = mat('rock', '#24344c', 0.95, snow=('#9ab4d0', 0.72), var=0.3, scale=0.01); pn = mat('pine', '#142230', 0.95)
    land('ground', lambda x, y: 6 * fbm(x, y, 0.01, 4) + max(0, y - 150) * 0.05, snow, (-800, 800), (10, 900), 7, 1.01); land('mount', lambda x, y: -40 + 360 * max(0, fbm(x, y, 0.0028, 6, 11) + 0.24) * min(1, max(0, (y - 780) / 300)), rock, (-1500, 1500), (760, 1900), 15)
    P = [pine(pn, random.uniform(24, 34), random.uniform(6.5, 9)) for _ in range(4)]
    for i in range(420): y = random.uniform(90, 640); x = random.uniform(-0.75, 0.75) * y; put(random.choice(P), (x, y, 6 * fbm(x, y, 0.01, 4) + max(0, y - 150) * 0.05 - 1), random.random() * 6, random.uniform(0.8, 1.7))
    sunlamp('#a8c8f0', 1.5, 4, (-0.6, 0.3, 0.8)); far_cam(30, 8)


def camp_mid():
    reset(602); dome('#1c2c48', 0.9); fog('#1c2e46', 540, 1100, flat=True, most=0.7); pn = mat('pine', '#24384a', 0.95, var=0.3, scale=0.1); snow = mat('snow', '#8aa4c0', 0.9, bump=0.5, scale=0.1); cl = mat('canvas', '#a08a6a', 0.9, var=0.3, scale=0.1); wood = mat('wood', '#4a3428', 0.9)
    P = [pine(pn, random.uniform(90, 130), random.uniform(24, 32)) for _ in range(4)]
    for i in range(16): put(P[i % 4], (i * 45 + random.uniform(-12, 12), random.uniform(40, 220), FLOOR - 4), random.random() * 6, random.uniform(0.75, 1.3))
    land('drift', lambda x, y: FLOOR - 3 + 3 * sin(2 * pi * x / W * 4), snow, (-160, W + 160), (10, 120), 8)
    for x in (150, 520): mesh('tent', [(x - 34, 0, FLOOR - 4), (x + 34, 0, FLOOR - 4), (x, 0, FLOOR + 42), (x - 30, 70, FLOOR - 4), (x + 38, 70, FLOOR - 4), (x + 4, 70, FLOOR + 40)], [(0, 2, 5, 3), (1, 4, 5, 2), (0, 1, 2)], cl); mesh('door', [(x - 11, -0.6, FLOOR - 4), (x + 11, -0.6, FLOOR - 4), (x, -0.6, FLOOR + 30)], [(0, 1, 2)], mat('door', '#e8963c', emit=1.6)); tube('pole', [(x, -1, FLOOR - 4), (x, -1, FLOOR + 48)], 1, wood, 3, 'POLY'); lamp('#ff9a4a', 9000, (x, -14, FLOOR + 10), 4)
    sunlamp('#a8c8f0', 1.6, 6, (-0.6, -0.3, 0.8)); repeat(); strip_cam()


def dawn_far():
    reset(701); sky([(0, '#fff2c4'), (0.12, '#ffdc9c'), (0.3, '#f0c0a4'), (0.58, '#94b4dc'), (1, '#4f80c0')], sun=(0.16, 1, 0.2), glow='#fff2c0', glow_k=0.9, disc=3.2, disc_col='#fffae0', ring='#fff2c0', ring_k=2.4, cloud=0.6, cloud_col='#f4d0c4', cloud_scale=1.8)
    fog('#dcc8b0', 110, 1500, glow='#fff0c4', low=(18, 0.45), curve=0.85); grass = mat('grass', '#7a9a48', 0.95, two='#a8b45a', scale=0.03, bump=0.5); mt = mat('mt', '#8088a8', 0.95, snow=('#fff6ec', 0.68)); stone = mat('stone', '#c8b498', 0.9); roof = mat('roof', '#b0584a', 0.8); win = mat('win', '#ffe8b0', emit=1.5); leaf = mat('leaf', '#5a8040', 0.95); pink = mat('pink', '#f4c4cc', 0.9)
    H = lambda x, y: 16 * fbm(x, y, 0.006, 4, 6) + max(0, y - 200) * 0.03; land('ground', H, grass, (-900, 900), (10, 1000), 8, 1.01); land('mount', lambda x, y: -40 + 340 * max(0, fbm(x, y, 0.0027, 6, 3) + 0.24) * min(1, max(0, (y - 900) / 300)), mt, (-1600, 1600), (880, 2000), 15)
    for i in range(30): a = random.uniform(0, 6.28); r = random.uniform(0, 60); x, y = 250 + cos(a) * r, 620 + sin(a) * r; tower(x, y, H(x, y), random.uniform(5, 8), random.uniform(30, 110 - r), stone, roof, win, 2.8, 16, 0.4)
    LT = [leafy(leaf) for _ in range(4)] + [leafy(pink) for _ in range(2)]
    for i in range(420): y = random.uniform(120, 720); x = random.uniform(-0.75, 0.75) * y; q = random.uniform(3.4, 7); put(random.choice(LT), (x, y, H(x, y) + q * 0.8), random.random() * 6, q)
    sunlamp('#fff0c0', 4.2, 2, (0.5, 0.8, 0.5)); sunlamp('#b0c4f0', 1.3, 25, (0.3, -1, 0.9)); far_cam(30, 14)


def dawn_mid():
    from ch2 import tree
    reset(702); dome('#c8d4e8', 0.9); fog('#ecdcb8', 540, 1200, flat=True, most=0.6); grass = mat('grass', '#84a84c', 0.95, two='#b4bc62', scale=0.06, bump=0.6); bark = mat('bark', '#6a4c40', 0.95, var=0.4, scale=0.3, bump=0.4); ps = [mat('p' + str(i), c, 0.85) for i, c in enumerate(('#ffeaea', '#ffd8de', '#f4aab8'))]
    land('hill', lambda x, y: FLOOR - 2 + 5 * sin(2 * pi * x / W * 2 + 0.6) + 2 * sin(2 * pi * x / W * 5), grass, (-160, W + 160), (10, 200), 8)
    T = [tree(bark, 6.2, 0.4, i + 5) for i in range(3)]; tips = [[v.co.copy() for v in t.vertices if v.co.z > 3.4] for t in T]; ds = [bake('petal', [ball('b', (0.2, 0.2, 0.16), (0, 0, 0), m, 6)]) for m in ps]
    for i in range(6):
        k = i % 3; x = i * 120 + random.uniform(-20, 20) + 40; o = put(T[k], (x, random.uniform(30, 120), FLOOR - 1), i * 1.1, random.uniform(8.5, 11)); M = o.matrix_basis
        for j in range(420): p = M @ random.choice(tips[k]); put(random.choice(ds), (p.x + random.gauss(0, 2.6), p.y + random.gauss(0, 2.6), p.z + random.gauss(0.6, 2.2)), 0, random.uniform(7, 15))
    sunlamp('#fff2c8', 3.6, 4, (0.5, -0.1, 0.9)); sunlamp('#a8c0f0', 1.2, 20, (-0.6, -0.9, 0.4)); repeat(); strip_cam()


JOBS = {}
for _k in ('siege', 'forest', 'plain', 'snow', 'sun', 'camp', 'dawn'):
    JOBS[_k + '_far'] = (globals()[_k + '_far'], 2240, 1155); JOBS[_k + '_mid'] = (globals()[_k + '_mid'], 2160, 900); JOBS[_k + '_ground'] = (lambda k=_k: ground(k), 1152, 504)
    if _k + '_near' in globals(): JOBS[_k + '_near'] = (globals()[_k + '_near'], 1440, 600)
