"""「막차의 주인」 하늘. python nightsky.py seoul|dark 출력.webp  (NPY: 빛 굽기에 쓸 원본)"""
import sys, os
HERE_ = os.path.abspath(__file__)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game3d/art'))
import numpy as np
from PIL import Image


def dark(out, W=1024):
    """실내용: 거의 검은 하늘"""
    y = np.linspace(1, -1, W // 2)[:, None, None]; c = np.array([.016, .022, .045]) * (1 + .5 * np.clip(y, 0, 1)) * np.ones((1, W, 1)); return c.astype(np.float32)


def seoul():
    from skies import base, ground, fbm, fog, mat, sunlamp, rgb, N, bpy, hypot, cos, sin, pi, random, box, tube, lathe, Vector, kit
    sun = (.42, -.62, .66); base([(0, '#5a4a8a', 1.0), (.04, '#3a3478', .9), (.14, '#1c2458', .9), (.40, '#0c1236'), (1, '#050818')], sun, '#8fa8ff', .35, 1.7, disc_col='#f4f6ff', ring='#c8d8ff', ring_k=1.4, clouds=[('#141a3a', '#6a78c0', 1.5, .05, .50, .75), ('#1c1c44', '#9a7ac0', 3.2, .035, .56, .5)], stars=.35); fog('#3a3a78', 180, 1300, glow='#7a6ac0', low=(-6, .35), curve=.85)
    def tower_mat(name, wall, warm, cool, k, fz=.30, fx=.34):
        m = bpy.data.materials.new(name); m.use_nodes = True; n = N(m.node_tree); m.node_tree.nodes.clear(); g = n.new('ShaderNodeNewGeometry'); s = n.new('ShaderNodeSeparateXYZ'); n.put(s.inputs[0], g.outputs['Position']); u = n.math('MULTIPLY', n.math('ADD', s.outputs[0], s.outputs[1]), fx); v = n.math('MULTIPLY', s.outputs[2], fz); cu, cv = n.math('FLOOR', u), n.math('FLOOR', v); w = n.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '3D'; c = n.new('ShaderNodeCombineXYZ'); n.put(c.inputs[0], cu); n.put(c.inputs[1], cv); oi = n.new('ShaderNodeObjectInfo'); n.put(c.inputs[2], n.math('MULTIPLY', oi.outputs['Random'], 91.0)); n.put(w.inputs[0], c.outputs[0]); r = w.outputs[0]
        fu, fv = n.math('FRACT', u), n.math('FRACT', v); inside = n.math('MULTIPLY', n.math('MULTIPLY', n.math('GREATER_THAN', fu, .22), n.math('LESS_THAN', fu, .82)), n.math('MULTIPLY', n.math('GREATER_THAN', fv, .30), n.math('LESS_THAN', fv, .80))); side = n.math('LESS_THAN', n.math('ABSOLUTE', (lambda q: (n.put(q.inputs[0], g.outputs['Normal']), q.outputs[2])[1])(n.new('ShaderNodeSeparateXYZ'))), .5); lit = n.math('MULTIPLY', n.math('MULTIPLY', inside, n.math('GREATER_THAN', r, 1 - k)), side)
        col = n.mix(n.math('GREATER_THAN', n.math('FRACT', n.math('MULTIPLY', r, 57.0)), .45), rgb(cool), rgb(warm)); e = n.new('ShaderNodeEmission'); n.put(e.inputs[0], col); n.put(e.inputs[1], n.math('MULTIPLY', lit, 1.5)); d = n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = rgb(wall); a = n.new('ShaderNodeAddShader'); m.node_tree.links.new(e.outputs[0], a.inputs[0]); m.node_tree.links.new(d.outputs[0], a.inputs[1])
        # 멀수록 밤안개에 잠긴다
        cd = n.new('ShaderNodeCameraData'); f = n.math('MULTIPLY', n.math('DIVIDE', cd.outputs['View Distance'], 1150.0, clamp=True), .82); fe = n.new('ShaderNodeEmission'); fe.inputs[0].default_value = rgb('#2c2c66'); fe.inputs[1].default_value = .55; mx = n.new('ShaderNodeMixShader'); n.put(mx.inputs[0], f); m.node_tree.links.new(a.outputs[0], mx.inputs[1]); m.node_tree.links.new(fe.outputs[0], mx.inputs[2]); o = n.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(mx.outputs[0], o.inputs[0]); return m
    M_ = [tower_mat('a', '#1c1e30', '#ffcf8a', '#bcd4ff', .34), tower_mat('b', '#242638', '#ffe2b0', '#d8e6ff', .22, .30, .22), tower_mat('c', '#141624', '#ffb46a', '#8fc0ff', .46, .22, .50)]; land_ = mat('land', '#0c0e1c', .95); red = mat('red', '#ff3a3a', emit=8)
    h = lambda x, y: -4 + max(0, hypot(x - 120, y + 560) * -0.5 + 150) * .9 + max(0, hypot(x, y) - 900) * .28 * abs(fbm(x, y, .004, 5, 3)); ground(h, land_)
    for i in range(760):
        a = random.uniform(-pi, pi); d = 62 + 820 * random.random() ** 1.15; x, y = d * cos(a), d * sin(a); g = h(x, y)
        if abs(x) < 16 or g > 10: continue
        big = random.random() < .10 + .10 * (d > 260); q = random.uniform(60, 150) if big else random.uniform(16, 58) * (1 if d > 110 else .75); w, l = random.uniform(16, 32), random.uniform(16, 32); m = random.choice(M_); box('b', (w, l, q), (x, y, g + q / 2), m)
        if big or random.random() < .3: box('r', (w * .5, l * .5, 5), (x, y, g + q + 2.5), M_[2]); random.random() < .5 and big and (tube('an', [(x, y, g + q + 5), (x, y, g + q + 20)], [.4, .15], land_, 2), box('rl', (1.1, 1.1, 1.1), (x, y, g + q + 20), red))
    # 산 위의 탑
    x, y = 120, -560; g = h(x, y); lathe('tw', [(5, g), (3.4, g + 50), (3.2, g + 74), (9, g + 80), (10, g + 88), (8, g + 96), (3, g + 100), (2, g + 130), (.4, g + 170)], tower_mat('t', '#8a8cb0', '#ffd8a0', '#9fd0ff', .7, .4, .6), (x, y, 0), 18)
    sunlamp('#9ab0ff', .9, 8, sun); sunlamp('#a06ad8', .5, 14, (-.4, .7, .4))


if __name__ == '__main__':
    name, out = sys.argv[1:3]
    if name == 'dark': a = dark(out)
    else:
        import skies as K; from skies import *
        import bpy; W = int(sys.argv[3]) if len(sys.argv) > 3 else 3072; K.reset(21); seoul(); c = bpy.data.cameras.new('CAM-pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_end = 20000; o = K.link(bpy.data.objects.new('CAM-pano', c)); o.location = (0, 0, 5); o.rotation_euler = (np.pi / 2, 0, np.pi); s = bpy.context.scene; s.camera = o; s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('SAMPLES', 16)); s.cycles.use_denoising = True; s.cycles.max_bounces = 2; s.render.resolution_x = W; s.render.resolution_y = W // 2; s.render.filepath = out + '.exr'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.view_settings.view_transform = 'Raw'; bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(os.path.abspath(out + '.exr')); a = np.empty(W * (W // 2) * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(W // 2, W, 4)[::-1, ::-1, :3]; os.remove(out + '.exr')
    np.save(os.environ.get('NPY', out) + '.npy', a.astype(np.float16)); r = np.random.RandomState(3); d = (r.rand(*a.shape[:2], 1) - r.rand(*a.shape[:2], 1)) * .7; Image.fromarray((np.sqrt(np.clip(a, 0, 4) / 4) * 255 + d + .5).clip(0, 255).astype(np.uint8)).save(out, quality=92, method=6); print(name, a.shape, a.mean((0, 1)).round(3), os.path.getsize(out) // 1024, 'KB')
