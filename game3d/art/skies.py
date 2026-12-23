"""장마다 다른 360도 하늘. python skies.py 이름 출력.webp   (이름: bell ch0 ch2 ch3 ch4 ch5 camp dawn)
게임 좌표 (x, y위, z앞) = 블렌더 (x, -y, z)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/art'))
from kit import *
import kit
from PIL import Image


def base(stops, sun, glow, glow_k=1.0, disc=None, disc_col='#050308', ring='#ffe2a0', ring_k=5.0, clouds=(), stars=0.0, aurora=None, spiral=None):
    """겹구름, 별, 오로라까지 있는 하늘"""
    kit.SUN = Vector(sun).normalized(); w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; n = N(w.node_tree); w.node_tree.nodes.clear(); d = n.new('ShaderNodeTexCoord').outputs['Generated']; sep = n.new('ShaderNodeSeparateXYZ'); n.put(sep.inputs[0], d); z = n.math('MAXIMUM', sep.outputs[2], 0.0); dot = n.math('MAXIMUM', n.vec('DOT_PRODUCT', d, kit.SUN), 0.0)
    col = n.ramp(z, [(p, rgb(c, k[0] if k else 1)) for p, c, *k in stops])
    if stars:
        for sc, th, k in ((150, .045, 1.0), (62, .032, 1.8)): v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; n.put(v.inputs['Vector'], d); s = n.math('LESS_THAN', v.outputs['Distance'], th); col = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', s, stars * k), n.math('MULTIPLY', z, 2.2, clamp=True), clamp=True), col, (1.6, 1.7, 2.0, 1))
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.0; t.inputs['Detail'].default_value = 9; t.inputs['Roughness'].default_value = .66; n.put(t.inputs['Vector'], d); band = n.math('POWER', n.math('SUBTRACT', 1.0, n.math('ABSOLUTE', n.vec('DOT_PRODUCT', d, Vector((.55, .30, -.45)).normalized())), clamp=True), 7); col = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', band, n.ramp(t.outputs[0], [(.38, (0, 0, 0)), (.75, (1, 1, 1))])), stars * .55, clamp=True), col, (.55, .62, .95, 1))
    g = n.math('ADD', n.math('MULTIPLY', n.math('POWER', dot, 6), .42), n.math('MULTIPLY', n.math('POWER', dot, 60), .7)); col = n.mix(n.math('MULTIPLY', g, glow_k, clamp=True), col, rgb(glow, 1.7))
    if aurora:
        for k, (c, h0, sc, ph) in enumerate(aurora):
            m = n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (sc, sc, .16); m.inputs['Location'].default_value = (ph, k * 2.0, 0); n.put(m.inputs[0], d); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 2.2; t.inputs['Detail'].default_value = 5; t.inputs['Distortion'].default_value = 1.4; n.put(t.inputs['Vector'], m.outputs[0]); line = n.math('POWER', n.math('SUBTRACT', 1.0, n.math('MULTIPLY', n.math('ABSOLUTE', n.math('SUBTRACT', t.outputs[0], .5)), 9.0), clamp=True), 2.2); fall = n.ramp(z, [(0, (0, 0, 0)), (h0, (1, 1, 1)), (min(.98, h0 + .42), (0, 0, 0))]); col = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', line, fall), .85, clamp=True), col, rgb(c, 1.9))
    for cc, lit, sc, up, thr, k in clouds:
        def cl(u): q = n.vec('ADD', d, (0, 0, u)); m = n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1, 1, 3.0); n.put(m.inputs[0], q); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = 8; t.inputs['Roughness'].default_value = .58; t.inputs['Distortion'].default_value = .4; n.put(t.inputs['Vector'], m.outputs[0]); return t.outputs[0]
        a, b = cl(0), cl(up); li = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', b, a), 6.5), .42, clamp=True); li = n.math('MULTIPLY', li, n.math('ADD', .35, n.math('MULTIPLY', n.math('POWER', dot, 3), 1.2)), clamp=True); cx = n.mix(li, rgb(cc), rgb(lit, 1.7)); m_ = n.ramp(a, [(thr, (0, 0, 0)), (thr + .16, (1, 1, 1))]); col = n.mix(n.math('MULTIPLY', m_, k), col, cx)
    if disc:
        ang = n.math('ARCCOSINE', n.math('MINIMUM', n.vec('DOT_PRODUCT', d, kit.SUN), 1.0)); r = radians(disc); halo = n.math('POWER', n.math('DIVIDE', r, n.math('MAXIMUM', ang, r)), 6.0 if disc < 9 else 9.0); col = n.mix(n.math('MULTIPLY', halo, .95), col, rgb(ring, ring_k)); col = n.mix(n.math('LESS_THAN', ang, r), col, rgb(disc_col, 1.0 if sum(rgb(disc_col)[:3]) < .3 else ring_k))
    bg = n.new('ShaderNodeBackground'); n.put(bg.inputs[0], col); o = n.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], o.inputs[0])


def ground(h, m, rmax=1400, n=130, k=200, r0=2):
    V_ = []; rr = [r0 * (rmax / r0) ** (i / (n - 1)) for i in range(n)]
    for r in rr:
        for j in range(k): a = 2 * pi * j / k; x, y = r * cos(a), r * sin(a); V_.append((x, y, h(x, y)))
    return mesh('land', V_, [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n - 1) for j in range(k)], m, True)


def pine(m):
    o = [tube('t', [(0, 0, 0), (0, 0, 16)], [.35, .06], m, 2)]
    for i in range(9): z = 2.4 + i * 1.55; o.append(lathe('c', [(.02, z + 2.6), (2.9 * (1 - i / 10.5), z), (.05, z + .5)], m, seg=9, smooth=False))
    return bake('pine', o)


def ch2():
    sun = (.42, -.80, .42); base([(0, '#a8d8c4', 1.1), (.05, '#6fb0a8'), (.16, '#2f6a78'), (.40, '#173a56'), (1, '#0a1630')], sun, '#c8fff0', .55, 4.2, ring='#e8fff4', ring_k=2.6, clouds=[('#0f2836', '#9fe0d0', 2.0, .04, .50, .75)], stars=.55); fog('#5a968e', 60, 620, low=(26, .75), curve=.7); m = mat('m', '#0c2026', .95); m2 = mat('land', '#122a2c', .95, var=.4, scale=.05)
    h = lambda x, y: -6 + max(0, hypot(x, y) - 90) * .10 + max(0, hypot(x, y) - 300) * .28 * (.4 + abs(fbm(x, y, .005, 5, 2))) + 6 * fbm(x, y, .02, 4); ground(h, m2); p = pine(m)
    for i in range(1500): a = random.uniform(-pi, pi); d = 46 + 420 * random.random() ** 1.3; x, y = d * cos(a), d * sin(a); put(p, (x, y, h(x, y) - .4), random.uniform(0, 6), random.uniform(.8, 2.0), random.uniform(-.04, .04))
    sunlamp('#a8e8dc', 1.0, 8, sun)


def ch3():
    sun = (0, -.955, .235); base([(0, '#ffb878', 1.7), (.045, '#ff8a68', 1.4), (.13, '#d8647c', 1.15), (.30, '#7a5aa0', 1.1), (.60, '#3a4a92'), (1, '#1c2a62')], sun, '#ffd08a', 1.0, 5.2, ring='#ffe8b8', ring_k=5.0, clouds=[('#7a4a78', '#ffc890', 1.7, .045, .47, .92), ('#4a3a72', '#ff9a80', 3.8, .03, .52, .6)]); fog('#e89a7a', 120, 1500, glow='#ffc890', low=(-30, .85), curve=.75); m = mat('rock', '#5a3f5a', .95, var=.5, scale=.01); sn = mat('peak', '#c8b4d0', .9); cl = mat('sea', '#f0b8a0', 1.0)
    def h(x, y): d = hypot(x, y); return -86 + 7 * fbm(x, y, .012, 5) + max(0, d - 420) * .15 * abs(fbm(x, y, .0035, 6, 4)) * 1.5
    ground(h, m, 1800, 150, 260)
    for i in range(60): a = random.uniform(-pi, pi); d = random.uniform(160, 620); x, y = d * cos(a), d * sin(a); r = random.uniform(10, 34); q = random.uniform(20, 74); lathe('mesa', [(r * 1.7, -92), (r * 1.15, -92 + q * .3), (r * .95, -92 + q * .85), (r * .8, -92 + q), (.01, -92 + q * 1.02)], m, (x, y, 0), 11, False)
    sunlamp('#ffb070', 3.4, 3, sun); sunlamp('#6a7ad0', .7, 14, (.4, .8, .7))


def ch4():
    sun = (-.55, -.74, .38); base([(0, '#cfe8f8', 1.15), (.05, '#8fc0e8'), (.16, '#4a78c0'), (.40, '#22386e'), (1, '#0c1434')], sun, '#e0f4ff', .7, 4.6, ring='#f0faff', ring_k=3.6, clouds=[('#5a7ab0', '#f0f8ff', 2.2, .04, .54, .55)], stars=1.0, aurora=[('#4affc0', .22, 1.1, .3), ('#5ab0ff', .30, .8, 1.7), ('#b08aff', .38, .9, 3.1)]); fog('#a8c8ec', 140, 1500, low=(-4, .5), curve=.8); m = mat('snow', '#c8dcf4', .9, var=.25, scale=.01); r_ = mat('rock', '#4a5a7a', .95, var=.4, scale=.02); b = mat('bone', '#e8e0d0', .8)
    def h(x, y): d = hypot(x, y); return -10 + max(0, d - 130) * .06 + max(0, d - 260) * .24 * (.35 + abs(fbm(x, y, .0045, 7, 7))) * 1.3 + 5 * fbm(x, y, .02, 4)
    ground(h, m, 1700, 170, 280)
    for q in range(3):
        a0 = (-1.9, -.7, 1.4)[q]; d = (270, 340, 300)[q]; cx, cy = d * cos(a0), d * sin(a0)
        for i in range(9):
            t = i / 8 - .5; x, y = cx - sin(a0) * t * 200, cy + cos(a0) * t * 200
            for e in (-1, 1): k = 1 - abs(t) * .9; tube('rib', [(x + cos(a0) * e * 26 * k, y + sin(a0) * e * 26 * k, h(x, y) - 4), (x + cos(a0) * e * 44 * k, y + sin(a0) * e * 44 * k, h(x, y) + 40 * k), (x + cos(a0) * e * 24 * k, y + sin(a0) * e * 24 * k, h(x, y) + 78 * k), (x, y, h(x, y) + 88 * k)], [4.4 * k, 4.0 * k, 2.6 * k, .6], b, 3)
    sunlamp('#d8ecff', 2.0, 6, sun); sunlamp('#5a8ae0', .6, 12, (.5, .6, .6))


def ch5():
    sun = (0, -.90, .435); base([(0, '#ff5a3a', 1.5), (.05, '#c8283a', 1.2), (.16, '#6a1638', 1.1), (.38, '#2c0e34'), (1, '#0a0618')], sun, '#ff6a4a', 1.15, 13.5, ring='#ffb48a', ring_k=6.5, clouds=[('#1c0a20', '#ff6a4a', 1.5, .05, .44, .95), ('#120616', '#d83a4a', 3.4, .035, .50, .7)]); fog('#7a1c2c', 90, 1000, glow='#ff6a44', low=(-10, .6), curve=.8); st = mat('stone', '#241626', .9, var=.4, scale=.1); rf = mat('roof', '#160a16', .8); win = mat('win', '#ff8a4a', emit=4); rd = mat('red', '#6a0f1c', .8); lnd = mat('land', '#140a14', .95)
    h = lambda x, y: -34 + max(0, hypot(x, y) - 260) * .10 + max(0, hypot(x, y) - 480) * .4 * abs(fbm(x, y, .004, 6, 3)) + 4 * fbm(x, y, .02, 4); ground(h, lnd)
    for i in range(560): a = random.uniform(-pi, pi); d = random.uniform(80, 460); x, y = d * cos(a), d * sin(a); w = random.uniform(8, 15); house(x, y, h(x, y), w, w * random.uniform(1, 1.6), random.uniform(8, 18), st, rf, win, random.uniform(0, 6), .35)
    for i in range(70): a = random.uniform(-pi, pi); d = random.uniform(110, 430); x, y = d * cos(a), d * sin(a); tower(x, y, h(x, y), random.uniform(4, 8), random.uniform(36, 80), st, rf, win, 3.0, 16, .4, rd if i % 4 == 0 else None)
    sunlamp('#ff5a40', 2.4, 10, sun); sunlamp('#6a4ab0', .5, 12, (.6, .7, .6))


def ch0():
    """팔 년 전 겨울. 해가 아직 하늘에 있다"""
    sun = (-.36, -.80, .34); base([(0, '#f2e6dc', 1.25), (.05, '#e2dfe6', 1.12), (.18, '#b4c0d8'), (.46, '#8a9cc2'), (1, '#5d74a6')], sun, '#ffe6c4', .95, 3.0, disc_col='#fff4de', ring='#ffeccc', ring_k=8.0, clouds=[('#9fabc4', '#fff6ec', 1.5, .05, .40, .92), ('#b9c3d6', '#ffffff', 3.4, .035, .50, .6)]); fog('#cdd5e4', 110, 1000, glow='#ffe9d0', low=(-6, .5), curve=.85); st = mat('stone', '#8a8794', .9, var=.3, scale=.1); rf = mat('roof', '#e8eef8', .9); win = mat('win', '#ffcf86', emit=2.4); g_ = mat('land', '#dfe7f4', .95); m = mat('pine', '#5a6a78', .95)
    h = lambda x, y: -14 + max(0, hypot(x, y) - 170) * .05 + max(0, hypot(x, y) - 400) * .46 * abs(fbm(x, y, .004, 6, 3)) + 5 * fbm(x, y, .02, 4); ground(h, g_)
    for i in range(520): a = random.uniform(-pi, pi); d = random.uniform(75, 420); x, y = d * cos(a), d * sin(a); w = random.uniform(8, 13); house(x, y, h(x, y), w, w * random.uniform(1, 1.6), random.uniform(7, 13), st, rf, win, random.uniform(0, 6), .22)
    for i in range(26): a = random.uniform(-pi, pi); d = random.uniform(130, 400); x, y = d * cos(a), d * sin(a); tower(x, y, h(x, y), random.uniform(4, 7), random.uniform(30, 56), st, rf, win, 3.0, 16, .25)
    cx, cy = 300 * cos(-1.25), 300 * sin(-1.25)
    for a, r, q in ((0, 0, 104), (.4, 22, 66), (2.0, 24, 74), (3.6, 24, 62), (5.0, 25, 70)): tower(cx + cos(a) * r, cy + sin(a) * r, h(cx, cy), 11 if r == 0 else 7, q, st, rf, win, 3.0, 18, .3)
    p = pine(m)
    for i in range(500): a = random.uniform(-pi, pi); d = 240 + 300 * random.random(); x, y = d * cos(a), d * sin(a); put(p, (x, y, h(x, y) - .4), random.uniform(0, 6), random.uniform(1.2, 2.4), 0)
    sunlamp('#fff0dc', 3.2, 4, sun); sunlamp('#a8bcec', .9, 14, (.4, .6, .7))


def bell():
    """종탑에서 내려다본 밤의 왕도. 창문은 모두 꺼져 있고, 불은 게임에서 하나씩 켠다. 창문 자리를 NPY.homes.json 으로 남긴다"""
    import json
    sun = (0, -.94, .335); base([(0, '#6a2440', 1.0), (.05, '#4a1c46'), (.16, '#2a1644'), (.40, '#131036'), (1, '#070718')], sun, '#c8506a', .75, 8.2, ring='#ffc0a0', ring_k=4.6, clouds=[('#120c22', '#a03a5a', 1.6, .05, .45, .9), ('#0c0818', '#6a2a58', 3.4, .035, .52, .6)], stars=.8); fog('#4a2048', 300, 1500, glow='#c04a5a', low=(-34, .35), curve=.9); st = mat('stone', '#3a2c48', .9, var=.4, scale=.1); rf = mat('roof', '#231a36', .8); win = mat('win', '#ff9a4a', emit=0); red = mat('hot', '#ff7a4a', emit=5); lnd = mat('land', '#15101e', .95)
    h = lambda x, y: -38 + max(0, hypot(x, y) - 200) * .045 + max(0, hypot(x, y) - 560) * .45 * abs(fbm(x, y, .004, 6, 3)) + 5 * fbm(x, y, .02, 4); ground(h, lnd); H = []
    for i in range(1050):
        a = random.gauss(-pi / 2, .72); d = 95 + 440 * random.random() ** .9; x, y = d * cos(a), d * sin(a)
        if hypot(x, y + 330) < 60: continue
        w = random.uniform(8, 15); hh = random.uniform(8, 19); house(x, y, h(x, y), w, w * random.uniform(1, 1.6), hh, st, rf, win, random.uniform(0, 6), 0); k = 1 - (w * .62) / d; H.append((round(x * k, 1), round(h(x, y) + hh * random.uniform(.45, .85), 1), round(-y * k, 1)))
    for i in range(46): a = random.gauss(-pi / 2, .9); d = random.uniform(150, 480); x, y = d * cos(a), d * sin(a); q = random.uniform(26, 52); hypot(x, y + 330) > 70 and (tower(x, y, h(x, y), random.uniform(4, 7), q, st, rf, win, 3.0, 16, 0), H.append((round(x * .985, 1), round(h(x, y) + q * .86, 1), round(-y * .985, 1))))
    for a, r, q in ((0, 0, 150), (.4, 30, 96), (1.3, 34, 84), (2.2, 32, 104), (3.6, 32, 88), (5.0, 33, 98)): tower(cos(a) * r, -330 + sin(a) * r, h(0, -330), 13 if r == 0 else 8, q, st, rf, red if r == 0 else win, 3.0, 18, .5 if r == 0 else .12)
    json.dump(H, open(os.environ.get('NPY', 'bell') + '.homes.json', 'w')); sunlamp('#ff6a5a', 2.6, 8, sun); sunlamp('#6a5ad0', 1.5, 12, (.4, .7, .6))


def camp():
    sun = (-.6, -.55, .32); base([(0, '#e89a6a', 1.0), (.04, '#a86a7a'), (.12, '#4a4a86'), (.32, '#1e2c60'), (1, '#080f2a')], sun, '#ffb888', .45, 3.4, ring='#ffe0c0', ring_k=2.4, clouds=[('#1c2348', '#c88a8a', 2.0, .04, .56, .5)], stars=1.3); fog('#3a4678', 160, 1500, low=(-20, .5), curve=.8); m = mat('m', '#141b38', .95); g_ = mat('g', '#1a2440', .95)
    h = lambda x, y: -30 + max(0, hypot(x, y) - 200) * .05 + max(0, hypot(x, y) - 330) * .5 * abs(fbm(x, y, .004, 6, 9)) * 1.4 + 5 * fbm(x, y, .015, 4); ground(h, g_); p = pine(m)
    for i in range(1100): a = random.uniform(-pi, pi); d = 70 + 420 * random.random(); x, y = d * cos(a), d * sin(a); put(p, (x, y, h(x, y) - .4), random.uniform(0, 6), random.uniform(.9, 1.9), 0)
    sunlamp('#8a9ae0', .8, 8, sun)


def dawn():
    sun = (-.42, -.82, .40); base([(0, '#fff0c8', 1.5), (.05, '#ffe0b0', 1.3), (.16, '#a8d8f4', 1.15), (.45, '#5aa4ec'), (1, '#2f6ad0')], sun, '#fff4d0', 1.1, 3.4, disc_col='#fff6d8', ring='#fff0c0', ring_k=9.0, clouds=[('#c8d8f0', '#ffffff', 1.8, .05, .50, .92), ('#dce6f6', '#fff4e0', 4.2, .03, .56, .6)]); fog('#e8f0e0', 180, 1800, glow='#fff0c8', curve=.85); g_ = mat('g', '#6aa84a', .95, var=.3, scale=.02); m = mat('t', '#4a8a4a', .95); fl = mat('f', '#ffd0dc', .9); st = mat('s', '#e8dcc8', .9); rf = mat('r', '#c86a4a', .8); win = mat('w', '#fff0c0', emit=1)
    h = lambda x, y: -12 + 13 * fbm(x, y, .006, 4) * min(1, hypot(x, y) / 120) + max(0, hypot(x, y) - 500) * .42 * abs(fbm(x, y, .0035, 6, 5)); ground(h, g_)
    def blob_(m): return bake('tr', [tube('t', [(0, 0, 0), (.2, 0, 4)], [.4, .25], mat('b', '#6a4a3a'), 2)] + [ball('b', random.uniform(1.8, 2.8), (random.uniform(-1.8, 1.8), random.uniform(-1.8, 1.8), random.uniform(4.4, 7)), m, 12) for _ in range(7)])
    A, B_ = blob_(m), blob_(fl)
    for i in range(900): a = random.uniform(-pi, pi); d = 60 + 460 * random.random(); x, y = d * cos(a), d * sin(a); put(B_ if random.random() < .30 else A, (x, y, h(x, y) - .3), random.uniform(0, 6), random.uniform(.8, 1.7), 0)
    for i in range(40): a = random.gauss(-pi / 2 + .5, .25); d = random.uniform(150, 240); x, y = d * cos(a), d * sin(a); house(x, y, h(x, y), 8, 11, 7, st, rf, win, random.uniform(0, 6), .3)
    cx, cy = 420 * cos(-2.2), 420 * sin(-2.2)
    for a, r, q in ((0, 0, 90), (.4, 18, 60), (2.0, 20, 66), (3.6, 20, 58), (5.0, 21, 62)): tower(cx + cos(a) * r, cy + sin(a) * r, h(cx, cy), 9 if r == 0 else 6, q, st, rf, win, 3.0, 18, .3)
    sunlamp('#fff0d0', 4.0, 2, sun); sunlamp('#a8c8ff', 1.0, 14, (.4, .6, .7))


if __name__ == '__main__':
    name, out = sys.argv[1:3]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 3072; reset(21); globals()[name](); c = bpy.data.cameras.new('CAM-pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 20000; o = link(bpy.data.objects.new('CAM-pano', c)); o.location = (0, 0, 6); o.rotation_euler = (pi / 2, 0, pi); s = bpy.context.scene; s.camera = o
    s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SAMPLES', 12)); s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.cycles.sample_clamp_indirect = 4; s.render.resolution_x = W; s.render.resolution_y = W // 2; s.render.filepath = out + '.exr'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Raw'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(os.path.abspath(out + '.exr')); a = np.empty(W * (W // 2) * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(W // 2, W, 4)[::-1, ::-1, :3]; np.save(os.environ.get('NPY', out) + '.npy', a.astype(np.float16)); os.remove(out + '.exr'); print(name, '밝기', a.mean((0, 1)).round(3), a.max().round(2)); dn = np.random.RandomState(3); d = (dn.rand(W // 2, W, 1) - dn.rand(W // 2, W, 1)) * .7; Image.fromarray((np.sqrt(np.clip(a, 0, 4) / 4) * 255 + d + .5).clip(0, 255).astype(np.uint8)).save(out, quality=93, method=6)
