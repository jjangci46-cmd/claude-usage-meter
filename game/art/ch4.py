"""4장 용의 무덤: 산맥처럼 누운 용의 뼈와 눈보라"""
from kit import *
EXPOSURE = 0.1


def skull(bone, hollow, part=None):
    """길이 약 4.5m, +x가 주둥이. part='top'은 위턱까지, 'jaw'는 아래턱만."""
    j = [((-0.6, 0, 1.1), (0.4, 0, 1.12), 0.72, 0.68), ((0.4, 0, 0.98), (1.7, 0, 0.82), 0.6, 0.44), ((1.7, 0, 0.82), (2.75, 0, 0.66), 0.44, 0.31), ((2.45, 0, 0.92), (2.75, 0, 0.8), 0.24, 0.2), ((0.1, 0, 1.6), (1.6, 0, 1.22), 0.26, 0.14)]
    for s in (-1, 1): j += [((-0.1, 0.46 * s, 1.58), (0.95, 0.42 * s, 1.36), 0.2, 0.13), ((-0.2, 0.62 * s, 0.72), (0.95, 0.5 * s, 0.6), 0.3, 0.17), ((-0.75, 0.55 * s, 1.0), (-1.05, 0.72 * s, 0.35), 0.26, 0.16), ((-0.95, 0.66 * s, 0.25), (0.6, 0.56 * s, 0.02), 0.2, 0.19), ((0.6, 0.56 * s, 0.02), (2.5, 0.2 * s, -0.08), 0.19, 0.15)]
    if part:
        low = [c for c in j if max(c[0][2], c[1][2]) < 0.3]; j = low if part == 'jaw' else [c for c in j if c not in low]
        if part == 'jaw':
            o = [blob('jaw', j + [((2.45, 0.2, -0.06), (2.45, -0.2, -0.06), 0.16, 0.16)], 0.045, bone, 3)]
            for s in (-1, 1):
                for i in range(9): t = i / 8; x = 0.95 + t * 1.6; y = s * (0.46 - 0.25 * t); L = 0.16 + 0.16 * abs(sin(i * 2.1 + 1)); o.append(tube('tooth', [(x, y, 0.05), (x - 0.05, y, 0.1 + L)], [0.06, 0.006], bone, 3))
            return o
    b = blob('skull', j, 0.045, bone, 3)
    for s in (-1, 1):
        cut(b, ball('eye', (0.4, 0.42, 0.27), (0.62, 0.62 * s, 1.1), hollow, 20)); cut(b, ball('nose', (0.2, 0.13, 0.1), (2.62, 0.24 * s, 0.93), hollow, 14)); cut(b, ball('hole', (0.42, 0.3, 0.17), (-0.35, 0.72 * s, 1.0), hollow, 16))
    o = [b, ball('in', (0.62, 0.5, 0.3), (0.35, 0, 1.08), hollow, 16)]
    for s in (-1, 1):
        for i in range(11): t = i / 10; x = 0.85 + t * 1.98; y = s * (0.44 - 0.2 * t); L = 0.2 + 0.24 * abs(sin(i * 1.7)) + (0.2 if i in (8, 9) else 0); o.append(tube('tooth', [(x, y, 0.52 - 0.02 * t), (x + 0.02, y * 1.05, 0.52 - L * 0.6), (x - 0.05, y, 0.52 - L)], [0.075, 0.055, 0.006], bone, 3))
        for i in range(0 if part else 9): t = i / 8; x = 0.95 + t * 1.6; y = s * (0.46 - 0.25 * t); L = 0.16 + 0.16 * abs(sin(i * 2.1 + 1)); o.append(tube('tooth', [(x, y, 0.05), (x - 0.05, y, 0.1 + L)], [0.06, 0.006], bone, 3))
        o += [tube('horn', [(-0.7, 0.42 * s, 1.45), (-1.5, 0.75 * s, 2.0), (-2.6, 1.05 * s, 2.25), (-3.6, 1.0 * s, 2.0), (-4.3, 0.75 * s, 2.35)], [0.27, 0.23, 0.17, 0.1, 0.015], bone, 6), tube('horn', [(-0.6, 0.66 * s, 1.0), (-1.3, 1.05 * s, 1.1), (-2.1, 1.3 * s, 0.9)], [0.16, 0.11, 0.012], bone, 4), tube('horn', [(-0.85, 0.7 * s, 0.4), (-1.4, 0.98 * s, 0.25), (-1.9, 1.1 * s, 0.0)], [0.13, 0.08, 0.01], bone, 4)]
    return o if part else bake('skull', o)


def build(far=False):
    reset(44)
    sky([(0, '#c4dfe2'), (0.09, '#7fb0c4'), (0.24, '#33688e'), (0.5, '#142f58'), (1, '#070f26')], sun=(-0.3, 1, 0.2), glow='#e6f6f2', glow_k=0.6, disc=2.3, disc_col='#0a1426', ring='#f2ffff', ring_k=2.6, cloud=0.5, cloud_col='#2a5478', cloud_scale=2.0, stars=0.6)
    fog('#6f9fb8', 30, 640, glow='#dcefee', low=(16, 0.6), curve=0.85)
    snow = mat('snow', '#dfeaf0', 0.75, two='#c2d6e4', scale=0.12, bump=0.35); bone = mat('bone', '#b9b7a4', 0.75, var=0.45, scale=0.22, snow=('#eef5f8', 0.62), bump=0.25); hollow = mat('hollow', '#0c1626', 1.0); man = mat('man', '#1a1c26', 0.7); cape = mat('cape', '#cf2029', 0.8); steel = mat('steel', '#a8b4c0', 0.35, 1.0); dress = mat('dress', '#e6b95c', 0.9); wood = mat('wood', '#241f1c', 0.9); rock = mat('rock', '#3a5068', 0.9, snow=('#e6f0f5', 0.7), var=0.4, scale=0.05)
    H = lambda x, y: 1.0 * fbm(x, y, 0.05, 4) + 7 * fbm(x, y, 0.009, 4, 3) * min(1, max(0, y - 14) / 60) + 0.00022 * x * x + max(0, y - 150) * 0.05
    land('ground', H, snow, (-420, 420), (-6, 1000), 1.8, 1.011)
    land('mount', lambda x, y: -40 + 330 * max(0, fbm(x, y, 0.0026, 6, 9) + 0.22) * min(1, max(0, (y - 1000) / 420)), rock, (-1700, 1700), (980, 2300), 18, 1.0)
    # 등뼈와 갈비: 오른쪽 앞에서 왼쪽 뒤 산맥으로 굽이친다
    path = lambda t: Vector((62 - 150 * t + 95 * sin(t * 3.3), 104 + 520 * t, 0))
    n = 46
    for i in range(n):
        t = i / (n - 1); p = path(t); q = path(t + 0.01) - p; d = q.normalized(); side = Vector((-d.y, d.x, 0)); body = sin(min(1, max(0, (t - 0.03) / 0.8)) * pi) ** 0.6 if t > 0.03 else 0
        g = H(p.x, p.y); top = g + 6 + 64 * body + (10 if t < 0.1 else 0); r = 2.6 + 3.4 * body; c = p + Vector((0, 0, top))
        blob('spine', [(c - d * 3.6, c + d * 3.6, r, r * 0.92), (c, c + Vector((0, 0, r * 2.6)) - d * 2.5, r * 0.5, r * 0.22)], 0.8, bone, 2)
        if body > 0.25 and i % 2 == 0:
            W = 44 * body
            for s in (-1, 1): e = c + side * s * W * 0.62; tube('rib', [c + side * s * r * 0.5, c + side * s * W * 0.55 + Vector((0, 0, 7 * body)), c + side * s * W * 0.98 - Vector((0, 0, top * 0.24)), c + side * s * W * 0.96 - Vector((0, 0, (top - g) * 0.68)), c + side * s * W * 0.6 - Vector((0, 0, top - g + 5))], [2.7 * body + 0.5, 2.6 * body + 0.4, 2.3 * body + 0.3, 1.8 * body + 0.2, 0.7], bone, 5)
    # 날개뼈 하나가 하늘로 솟아 있다
    A = path(0.3) + Vector((-10, 0, 60)); K = A + Vector((-74, 30, 82)); tube('arm', [A, A + Vector((-38, 10, 30)), K], [4, 3, 2.6], bone, 6)
    for dx, dz in ((-96, 12), (-104, -40), (-78, -84), (-34, -104)): tube('finger', [K, K + Vector((dx * 0.55, 14, dz * 0.4 + 16)), K + Vector((dx, 26, dz))], [2.2, 1.5, 0.3], bone, 5)
    SK = skull(bone, hollow); o = put(SK, (34, 62, H(34, 62) + 1.6), pi + 0.72, 9.6, 0.04)
    if far: return
    # 일행
    K = bake('hero', soldier(man, steel, spear=False, cape=cape) + [tube('gun', [(-0.24, 0.24, 1.0), (0.05, 0.2, 1.75), (0.3, 0.16, 2.4)], [0.045, 0.028, 0.02], steel, 4, 'POLY')])
    put(K, (-2.5, 19.5, H(-2.5, 19.5) - 0.1), pi / 2 - 0.45)
    G = bake('girl', [blob('girl', [((0, 0, 0.15), (0, 0, 0.85), 0.27, 0.12), ((0, 0.13, 0.86), (0, -0.13, 0.86), 0.07, 0.07), ((0, 0, 1.12), (0, 0, 1.16), 0.125, 0.12)], 0.03, dress, 2), ball('hair', (0.15, 0.145, 0.15), (-0.03, 0, 1.18), wood, 14)]); put(G, (-1.3, 19, H(-1.3, 19) - 0.08), pi / 2 - 0.4)
    sunlamp('#eaf6ff', 2.6, 3, (-0.75, 0.45, 0.6)); sunlamp('#5f8fd0', 0.7, 20, (0.6, -1, 0.6))
    camera((0, 0, 2.6), (4, 100, 28), 25)
