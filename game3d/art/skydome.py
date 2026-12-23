"""게임을 둘러싼 360도 하늘: 검은 태양, 불타는 구름, 먼 성과 산. python skydome.py 출력.webp [너비]"""
import sys, os, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/art'))
from kit import *
import kit
from PIL import Image


def burning(sun):
    """아래 도시의 불빛에 물든 구름과 검은 태양"""
    kit.SUN = Vector(sun).normalized(); w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True; n = N(w.node_tree); w.node_tree.nodes.clear()
    d = n.new('ShaderNodeTexCoord').outputs['Generated']; z = n.new('ShaderNodeSeparateXYZ'); n.put(z.inputs[0], d); z = n.math('MAXIMUM', z.outputs[2], 0.0); dot = n.math('MAXIMUM', n.vec('DOT_PRODUCT', d, kit.SUN), 0.0)
    col = n.ramp(z, [(0, rgb('#ff9a48', 1.5)), (0.06, rgb('#f0662c', 1.2)), (0.2, rgb('#c0403a', 1.15)), (0.42, rgb('#6e2c5c', 1.2)), (0.7, rgb('#33285e', 1.2)), (1, rgb('#15163a'))])
    col = n.mix(n.math('MULTIPLY', n.math('POWER', dot, 9), 0.8, clamp=True), col, rgb('#ff8a3a', 2.4))
    def cloud(up, sc, det=8):
        q = n.vec('ADD', d, (0, 0, up)); m = n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1, 1, 2.9); n.put(m.inputs[0], q); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = det; t.inputs['Roughness'].default_value = 0.6; t.inputs['Distortion'].default_value = 0.35; n.put(t.inputs['Vector'], m.outputs[0]); return t.outputs[0]
    a, b = cloud(0, 2.3), cloud(0.045, 2.3); lit = n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', b, a), 6.0), 0.44, clamp=True); low = n.math('SUBTRACT', 1.0, n.math('MULTIPLY', z, 1.05), clamp=True); lit = n.math('MULTIPLY', lit, n.math('ADD', n.math('MULTIPLY', low, 0.85), n.math('MULTIPLY', n.math('POWER', dot, 5), 0.9)), clamp=True)
    cc = n.ramp(lit, [(0, rgb('#1a0f22')), (0.3, rgb('#7a2432', 1.1)), (0.6, rgb('#d0522a', 1.3)), (1, rgb('#ffb060', 2.6))]); k = n.ramp(a, [(0.41, (0, 0, 0)), (0.6, (1, 1, 1))]); col = n.mix(n.math('MULTIPLY', k, 0.93), col, cc)
    ang = n.math('ARCCOSINE', n.math('MINIMUM', n.vec('DOT_PRODUCT', d, kit.SUN), 1.0)); r = radians(6.4); halo = n.math('POWER', n.math('DIVIDE', r, n.math('MAXIMUM', ang, r)), 6.0); col = n.mix(n.math('MULTIPLY', halo, 0.95), col, rgb('#ffdcae', 3.9)); col = n.mix(n.math('LESS_THAN', ang, r), col, rgb('#060308'))
    bg = n.new('ShaderNodeBackground'); n.put(bg.inputs[0], col); o = n.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], o.inputs[0])


def build():
    reset(21); sun = (-0.36, -0.86, 0.5)
    burning(sun)
    fog('#7a2c2c', 90, 900, glow='#ff8038', low=(40, 0.45), curve=0.85)
    stone = mat('stone', '#38293a', 0.9, var=0.5, scale=0.2); dark = mat('dark', '#1c131f', 0.9, var=0.4, scale=0.05); roof = mat('roof', '#2c1620', 0.7); win = mat('win', '#ffa83e', emit=6); fire = mat('fire', '#ff7a1e', emit=7); hot = mat('hot', '#ffc05a', emit=9); red = mat('red', '#8a1a20', 0.8)
    def h(x, y): d = hypot(x, y); return -14 + max(0, d - 150) * 0.05 + max(0, d - 380) * 0.32 * (0.5 + 0.9 * abs(fbm(x, y, 0.004, 6, 3))) + 8 * fbm(x, y, 0.02, 4)
    n, m = 150, 220; V = []; rr = [2 * (1200 / 2) ** (i / (n - 1)) for i in range(n)]
    for r in rr:
        for j in range(m): a = 2 * pi * j / m; x, y = r * cos(a), r * sin(a); V.append((x, y, h(x, y)))
    mesh('land', V, [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)], dark, True)
    def flame(x, y, z, s):
        for k in range(14):
            a = random.uniform(0, 6.28); r = s * random.uniform(0, 0.8); q = s * random.uniform(0.7, 2.4) * (1.2 - r / s); bx, by = x + cos(a) * r, y + sin(a) * r; w = s * random.uniform(0.09, 0.2)
            tube('flame', [(bx, by, z), (bx + s * 0.14 * sin(k), by, z + q * 0.35), (bx - s * 0.12, by, z + q * 0.7), (bx + s * 0.22, by, z + q)], [w * 0.8, w, w * 0.5, 0.01], hot if k % 4 == 0 else fire, 2)
        lamp('#ff7a24', 5200 * s * s, (x * 0.97, y * 0.97, z + s * 1.6), s)
    for i in range(520):                                                           # 도시: 앞쪽(성문 너머)에 빽빽하게
        a = random.gauss(-pi / 2 - 0.2, 0.95) if random.random() < 0.72 else random.uniform(-pi, pi); d = random.uniform(230, 560); x, y = d * cos(a), d * sin(a); w = random.uniform(8, 15); house(x, y, h(x, y), w, w * random.uniform(1, 1.6), random.uniform(8, 18), stone, roof, win, a + pi / 2 + random.uniform(-0.5, 0.5), 0.5)
    for i in range(46):
        a = random.gauss(-pi / 2 - 0.2, 1.2) if i < 32 else random.uniform(-pi, pi); d = random.uniform(210, 480); x, y = d * cos(a), d * sin(a); tower(x, y, h(x, y), random.uniform(5, 9), random.uniform(34, 70), stone, roof, win, 2.8, 18, 0.5, red if i % 3 == 0 else None)
    cx, cy = 300 * cos(-pi / 2 + 0.52), 300 * sin(-pi / 2 + 0.52); lathe('hill', [(150, -20), (110, 24), (76, 52), (56, 60), (0.01, 62)], stone, (cx, cy, 0), 40)   # 왕성
    for a, r, q in ((0, 0, 150), (0.4, 21, 104), (1.6, 22, 98), (2.9, 24, 112), (4.1, 25, 86), (5.2, 24, 96), (0.9, 46, 60), (2.2, 48, 66), (3.4, 50, 58), (4.6, 47, 64), (5.7, 49, 54)): tower(cx + cos(a) * r, cy + sin(a) * r, 60, 11 if r == 0 else 7, q, stone, roof, win, 3.2, 20, 0.7, red if r == 0 else None)
    for i in range(26): a = random.gauss(-pi / 2 - 0.2, 1.3); d = random.uniform(240, 460); x, y = d * cos(a), d * sin(a); flame(x, y, h(x, y) + 5, random.uniform(5, 12))
    sunlamp('#ff9450', 2.2, 5, sun); sunlamp('#5a62b0', 0.35, 12, (0.6, 0.8, 0.7))
    c = bpy.data.cameras.new('CAM-pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 20000; o = link(bpy.data.objects.new('CAM-pano', c)); o.location = (0, 0, 6); o.rotation_euler = (pi / 2, 0, pi); bpy.context.scene.camera = o


if __name__ == '__main__':
    out = sys.argv[1]; W = int(sys.argv[2]) if len(sys.argv) > 2 else 4096; build(); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SAMPLES', 14)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.cycles.sample_clamp_indirect = 4; s.render.resolution_x = W; s.render.resolution_y = W // 2; s.render.filepath = out + '.exr'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Raw'; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(os.path.abspath(out + '.exr')); a = np.empty(W * (W // 2) * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(W // 2, W, 4)[::-1, ::-1, :3]; np.save(out + '.npy', a.astype(np.float16)); os.remove(out + '.exr')
    i = int(np.argmin(a[:W // 4].sum(-1) + 9 * (np.abs(np.linspace(0, 1, W)[None] - 0.44) > 0.1))); print('해 근처', divmod(i, W), a.max(), a.mean((0, 1)))
    Image.fromarray((np.sqrt(np.clip(a, 0, 4) / 4) * 255 + 0.5).astype(np.uint8)).save(out, quality=93, method=6)
