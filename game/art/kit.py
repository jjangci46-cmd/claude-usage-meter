"""장면 그림용 블렌더 도구 모음. bpy 5.2에서 확인했다."""
import bpy, math, random
from math import sin, cos, pi, radians, hypot
from mathutils import Vector, Matrix, noise

SUN = Vector((0, 1, 0.2)).normalized()   # 화면 속 해가 있는 방향
_fog = None


def rgb(h, k=1.0):
    h = h.lstrip('#')
    f = lambda c: (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) * k
    return (*[f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)], 1)


def reset(seed=1):
    global _fog
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(seed); _fog = None


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


# ── 하늘과 안개 ─────────────────────────────
class N:
    """노드 연결을 짧게 쓰기 위한 도우미"""
    def __init__(s, tree): s.t = tree
    def new(s, kind, **kw):
        n = s.t.nodes.new(kind)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, c=None, clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp); s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        if c is not None: s.put(n.inputs[2], c)
        return n.outputs[0]
    def vec(s, op, a, b):
        n = s.new('ShaderNodeVectorMath', operation=op); s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'DISTANCE', 'LENGTH') else n.outputs[0]
    def mix(s, f, a, b):
        n = s.new('ShaderNodeMix', data_type='RGBA'); s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]
    def ramp(s, f, stops, ease='EASE'):
        n = s.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = ease
        while len(r.elements) < len(stops): r.elements.new(0.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = c if len(c) == 4 else (*c, 1)
        s.put(n.inputs[0], f); return n.outputs[0]


def sky(stops, sun=None, glow='#ff9a4a', glow_k=1.0, disc=None, disc_col='#050308', ring='#ffe2a0', ring_k=6.0, cloud=0.0, cloud_col='#000000', cloud_scale=2.2, power=1.0, stars=0.0):
    """stops: (고도 0~1, 색). disc: 해의 각반지름(도). disc_col이 어두우면 검은 해가 된다."""
    global SUN
    if sun: SUN = Vector(sun).normalized()
    w = bpy.data.worlds.new('WORLD'); bpy.context.scene.world = w; w.use_nodes = True
    n = N(w.node_tree); w.node_tree.nodes.clear()
    d = n.new('ShaderNodeTexCoord').outputs['Generated']
    z = n.new('ShaderNodeSeparateXYZ'); n.put(z.inputs[0], d); z = z.outputs[2]
    col = n.ramp(n.math('MAXIMUM', z, 0.0), [(p, rgb(c)) for p, c in stops])
    dot = n.math('MAXIMUM', n.vec('DOT_PRODUCT', d, SUN), 0.0)
    if stars:
        v = n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 130; n.put(v.inputs['Vector'], d)
        s = n.math('LESS_THAN', v.outputs['Distance'], 0.05); col = n.mix(n.math('MULTIPLY', s, stars), col, (1, 1, 1, 1))
    g = n.math('ADD', n.math('MULTIPLY', n.math('POWER', dot, 14), 0.45), n.math('MULTIPLY', n.math('POWER', dot, 120), 0.9))
    col = n.mix(n.math('MULTIPLY', g, glow_k, clamp=True), col, rgb(glow, 1.6))
    if cloud:
        m = n.new('ShaderNodeMapping'); m.inputs['Scale'].default_value = (1, 1, 3.6); n.put(m.inputs[0], d)
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = cloud_scale; t.inputs['Detail'].default_value = 7; t.inputs['Roughness'].default_value = 0.58; n.put(t.inputs['Vector'], m.outputs[0])
        k = n.ramp(t.outputs[0], [(0.44, (0, 0, 0)), (0.66, (1, 1, 1))]); edge = n.mix(n.math('MULTIPLY', n.math('POWER', dot, 9), 0.75), rgb(cloud_col), rgb(glow, 1.2))
        col = n.mix(n.math('MULTIPLY', k, cloud), col, edge)
    if disc:
        a = n.math('ARCCOSINE', n.math('MINIMUM', n.vec('DOT_PRODUCT', d, SUN), 1.0)); r = radians(disc)
        halo = n.math('POWER', n.math('DIVIDE', r, n.math('MAXIMUM', a, r)), 7.0)
        col = n.mix(n.math('MULTIPLY', halo, 0.95), col, rgb(ring, ring_k))
        col = n.mix(n.math('LESS_THAN', a, r), col, rgb(disc_col, 1.0 if sum(rgb(disc_col)[:3]) < 0.3 else ring_k))
    bg = n.new('ShaderNodeBackground'); n.put(bg.inputs[0], col); bg.inputs[1].default_value = power
    o = n.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], o.inputs[0])


def fog(col, near, far, glow=None, low=None, most=0.97, curve=1.0, flat=False):
    """거리 안개. glow는 해 쪽 안개색, low=(높이, 세기)는 바닥에 깔리는 안개."""
    global _fog
    _fog = dict(col=rgb(col), near=near, far=far, glow=rgb(glow or col, 1.25), low=low, most=most, curve=curve, flat=flat)


def mat(name, col, rough=0.8, metal=0.0, emit=0.0, var=0.0, scale=1.0, snow=None, use_fog=True, bump=0.0, two=None):
    m = bpy.data.materials.new('MAT-' + name); m.use_nodes = True; t = m.node_tree; n = N(t); t.nodes.clear()
    out = n.new('ShaderNodeOutputMaterial'); geo = n.new('ShaderNodeNewGeometry'); base = rgb(col)
    if emit:
        sh = n.new('ShaderNodeEmission'); sh.inputs[0].default_value = base; sh.inputs[1].default_value = emit
    else:
        sh = n.new('ShaderNodeBsdfPrincipled'); sh.inputs['Roughness'].default_value = rough; sh.inputs['Metallic'].default_value = metal
        c = base
        if var or two or bump:
            tx = n.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value = scale; tx.inputs['Detail'].default_value = 6; n.put(tx.inputs['Vector'], geo.outputs['Position'])
            if two: c = n.mix(n.ramp(tx.outputs[0], [(0.4, (0, 0, 0)), (0.6, (1, 1, 1))]), base, rgb(two))
            if var: c = n.mix(n.math('MULTIPLY', tx.outputs[0], var), c, (0, 0, 0, 1))
            if bump:
                b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = min(1, bump); b.inputs['Distance'].default_value = bump; n.put(b.inputs['Height'], tx.outputs[0]); t.links.new(b.outputs[0], sh.inputs['Normal'])
        if snow:
            z = n.new('ShaderNodeSeparateXYZ'); n.put(z.inputs[0], geo.outputs['Normal'])
            c = n.mix(n.ramp(z.outputs[2], [(snow[1], (0, 0, 0)), (min(1, snow[1] + 0.2), (1, 1, 1))]), c, rgb(snow[0]))
        n.put(sh.inputs['Base Color'], c)
    sh = sh.outputs[0]
    if _fog and use_fog:
        F = _fog; cam = n.new('ShaderNodeCameraData'); d = cam.outputs['View Z Depth' if F['flat'] else 'View Distance']
        f = n.math('POWER', n.math('DIVIDE', n.math('SUBTRACT', d, F['near']), F['far'] - F['near'], clamp=True), F['curve'])
        if F['low']:
            z = n.new('ShaderNodeSeparateXYZ'); n.put(z.inputs[0], geo.outputs['Position'])
            k = n.math('SUBTRACT', 1.0, n.math('DIVIDE', z.outputs[2], F['low'][0], clamp=True)); k = n.math('MULTIPLY', n.math('MULTIPLY', k, F['low'][1]), n.math('DIVIDE', d, F['far'] * 0.5, clamp=True))
            f = n.math('SUBTRACT', 1.0, n.math('MULTIPLY', n.math('SUBTRACT', 1.0, f), n.math('SUBTRACT', 1.0, k)))
        f = n.math('MULTIPLY', f, F['most'] * (0.55 if emit else 1), clamp=True)
        dot = n.math('MAXIMUM', n.vec('DOT_PRODUCT', geo.outputs['Incoming'], -SUN), 0.0)
        e = n.new('ShaderNodeEmission'); n.put(e.inputs[0], n.mix(n.math('POWER', dot, 10), F['col'], F['glow']))
        x = n.new('ShaderNodeMixShader'); n.put(x.inputs[0], f); t.links.new(sh, x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); sh = x.outputs[0]
    t.links.new(sh, out.inputs[0]); return m


# ── 형태 ───────────────────────────────────
def mesh(name, verts, faces, m=None, smooth=False, loc=(0, 0, 0)):
    d = bpy.data.meshes.new('GEO-' + name); d.from_pydata(verts, [], faces); d.update()
    if smooth: d.shade_smooth()
    if m: d.materials.append(m)
    o = bpy.data.objects.new('GEO-' + name, d); o.location = loc; return link(o)


def box(name, size, loc, m, bevel=0.0, rot=0.0):
    x, y, z = [s / 2 for s in size]
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, loc=loc); o.rotation_euler.z = rot
    if bevel: b = o.modifiers.new('bevel', 'BEVEL'); b.width = bevel; b.segments = 3
    return o


def lathe(name, prof, m, loc=(0, 0, 0), seg=32, smooth=True):
    v = [(r * cos(2 * pi * i / seg), r * sin(2 * pi * i / seg), z) for r, z in prof for i in range(seg)]
    f = [(k * seg + i, k * seg + (i + 1) % seg, (k + 1) * seg + (i + 1) % seg, (k + 1) * seg + i) for k in range(len(prof) - 1) for i in range(seg)]
    if prof[0][0] > 0.001: f.append(tuple(range(seg))[::-1])
    if prof[-1][0] > 0.001: f.append(tuple(range((len(prof) - 1) * seg, len(prof) * seg)))
    o = mesh(name, v, f, m, smooth, loc)
    if smooth: o.data.set_sharp_from_angle(angle=radians(38))
    return o


def tube(name, pts, radii, m, seg=6, kind='NURBS'):
    c = bpy.data.curves.new('GEO-' + name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = seg; c.use_fill_caps = True; c.resolution_u = 8
    s = c.splines.new(kind); s.points.add(len(pts) - 1)
    for p, q, r in zip(s.points, pts, radii if hasattr(radii, '__len__') else [radii] * len(pts)): p.co = (*q, 1); p.radius = r
    if kind == 'NURBS': s.order_u = min(4, len(pts)); s.use_endpoint_u = True
    if m: c.materials.append(m)
    return link(bpy.data.objects.new('GEO-' + name, c))


def ball(name, r, loc, m, seg=24):
    r = r if hasattr(r, '__len__') else (r, r, r); h = seg // 2
    o = lathe(name, [(max(0.0005, sin(pi * i / h)), -cos(pi * i / h)) for i in range(h + 1)], m, loc, seg); o.scale = r; return o


def blob(name, caps, voxel, m, smooth=3):
    """양 끝 굵기가 다른 캡슐들을 하나의 매끈한 몸으로 합친다. caps: (a, b, ra, rb)"""
    V, F = [], []; S = 22
    for a, b, ra, rb in caps:
        a, b = Vector(a), Vector(b); ax = b - a; L = ax.length or 1e-4; ax = ax / L if L > 1e-3 else Vector((0, 0, 1)); q = ax.to_track_quat('Z', 'Y'); base = len(V); rings = []
        for i in range(1, 6): t = -pi / 2 + i * pi / 12; rings.append((ra * cos(t), ra * sin(t)))
        rings += [(ra, 0.0), (rb, L)]
        for i in range(1, 6): t = i * pi / 12; rings.append((rb * cos(t), L + rb * sin(t)))
        for r, z in rings:
            for k in range(S): V.append(a + q @ Vector((r * cos(2 * pi * k / S), r * sin(2 * pi * k / S), z)))
        for j in range(len(rings) - 1):
            for k in range(S): F.append((base + j * S + k, base + j * S + (k + 1) % S, base + (j + 1) * S + (k + 1) % S, base + (j + 1) * S + k))
        F.append(tuple(base + k for k in range(S))[::-1]); F.append(tuple(base + (len(rings) - 1) * S + k for k in range(S)))
    o = mesh(name, V, F, m, True)
    r = o.modifiers.new('remesh', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = voxel; r.use_smooth_shade = True
    if smooth: s = o.modifiers.new('smooth', 'SMOOTH'); s.iterations = smooth; s.factor = 0.5
    return o


def cut(o, other):
    b = o.modifiers.new('cut', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = other; other.hide_render = True; other.hide_viewport = False; return o


def bake(name, objs):
    """여러 물체를 메시 하나로 굳혀 수백 번 복제할 수 있게 한다."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, M, S, mats = [], [], [], [], []
    for o in objs:
        if o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); b = len(V); w = o.matrix_world; ms = [s for s in o.data.materials]
        for x in ms:
            if x not in mats: mats.append(x)
        V += [w @ v.co for v in me.vertices]
        for p in me.polygons: F.append([b + i for i in p.vertices]); M.append(mats.index(ms[p.material_index]) if ms else 0); S.append(p.use_smooth)
        e.to_mesh_clear()
    d = bpy.data.meshes.new('GEO-' + name); d.from_pydata(V, [], F)
    for x in mats: d.materials.append(x)
    d.polygons.foreach_set('material_index', M); d.polygons.foreach_set('use_smooth', S); d.update()
    for o in objs: bpy.data.objects.remove(o)
    return d


def put(d, loc, rot=0.0, scale=1.0, tilt=0.0):
    o = bpy.data.objects.new(d.name, d); o.location = loc; o.rotation_euler = (0, tilt, rot); o.scale = (scale,) * 3 if not hasattr(scale, '__len__') else scale; return link(o)


def land(name, h, m, x=(-200, 200), y=(-20, 400), step=2.0, grow=1.0):
    """높이 함수 h(x, y)로 땅을 만든다. grow>1이면 멀수록 성기게."""
    ys, yy, s = [], y[0], step
    while yy < y[1]: ys.append(yy); yy += s; s *= grow
    nx = int((x[1] - x[0]) / step) + 1; xs = [x[0] + i * step for i in range(nx)]
    return mesh(name, [(a, b, h(a, b)) for b in ys for a in xs], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(ys) - 1) for i in range(nx - 1)], m, True)


def fbm(x, y, s=0.01, o=5, seed=0): return noise.fractal(Vector((x * s, y * s, seed * 7.31)), 1.0, 2.0, o)


# ── 사람과 말, 건물 ───────────────────────────
def soldier(m, metal, pose='stand', spear=True, cape=None, scale_head=1.0):
    j = [((0, 0.1, 0.0), (0.02, 0.1, 0.5), 0.075, 0.085), ((0.02, 0.1, 0.5), (0, 0.08, 0.95), 0.085, 0.115), ((0, 0.1, 0.02), (0.14, 0.1, 0.02), 0.06, 0.05),
         ((0.05, -0.1, 0.0), (0.04, -0.1, 0.5), 0.075, 0.085), ((0.04, -0.1, 0.5), (0, -0.08, 0.95), 0.085, 0.115), ((0.05, -0.1, 0.02), (0.2, -0.1, 0.02), 0.06, 0.05),
         ((0, 0, 0.95), (0, 0, 1.4), 0.16, 0.19), ((0, 0.22, 1.44), (0, -0.22, 1.44), 0.11, 0.11), ((0, 0, 1.5), (0, 0, 1.6), 0.07, 0.07), ((0.01, 0, 1.7), (0.01, 0, 1.76), 0.12 * scale_head, 0.11 * scale_head),
         ((0, 0.25, 1.42), (0.06, 0.32, 1.12), 0.075, 0.065), ((0.06, 0.32, 1.12), (0.28, 0.26, 1.18), 0.06, 0.05), ((0, -0.25, 1.42), (0.02, -0.32, 1.12), 0.075, 0.065), ((0.02, -0.32, 1.12), (0.2, -0.3, 0.98), 0.06, 0.05)]
    o = [blob('body', j, 0.035, m, 2)]
    if spear: o += [tube('spear', [(0.3, 0.26, 0.1), (0.3, 0.26, 2.9)], 0.018, m, 2, 'POLY'), lathe('tip', [(0.001, 0), (0.045, 0.1), (0.001, 0.34)], metal, (0.3, 0.26, 2.88), 6)]
    if cape:
        V = [(-0.14 - 0.42 * t * t - 0.03 * sin(u * 9), (0.25 + 0.14 * t) * (u * 2 - 1), 1.46 - 1.2 * t) for t in [i / 7 for i in range(8)] for u in [k / 8 for k in range(9)]]
        o.append(mesh('cape', V, [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(7) for i in range(8)], cape, True))
    return o


def rider(horse, man, metal, ph=0.0, lance=True, cloth=None):
    s = sin(ph); c = cos(ph)
    j = [((-0.62, 0, 1.28), (0.0, 0, 1.24), 0.33, 0.3), ((0, 0, 1.24), (0.55, 0, 1.3), 0.3, 0.33), ((0.62, 0, 1.4), (1.12, 0, 1.92), 0.24, 0.14), ((1.1, 0, 1.96), (1.36, 0, 1.84), 0.15, 0.12), ((1.36, 0, 1.84), (1.62, 0, 1.66), 0.115, 0.085), ((1.08, 0.07, 2.04), (1.06, 0.09, 2.18), 0.045, 0.02), ((1.08, -0.07, 2.04), (1.06, -0.09, 2.18), 0.045, 0.02),
         ((-0.85, 0, 1.42), (-1.2, 0, 1.36), 0.1, 0.11), ((-1.2, 0, 1.36), (-1.6, 0, 1.08), 0.11, 0.04)]
    for y, k in ((0.17, s), (-0.17, s * 0.6 + c * 0.6)):   # 앞다리
        a = (0.55, y, 1.12); b = (0.86 + 0.24 * k, y, 0.82 + 0.1 * k); e = (1.05 + 0.46 * k, y, 0.42 + 0.24 * abs(k)); f = (e[0] + 0.1, y, e[2] - 0.12); j += [(a, b, 0.15, 0.09), (b, e, 0.075, 0.05), (e, f, 0.055, 0.07)]
    for y, k in ((0.17, c), (-0.17, -s * 0.5 + c * 0.5)):   # 뒷다리
        a = (-0.62, y, 1.14); b = (-0.72 - 0.16 * k, y, 0.74); e = (-1.08 - 0.42 * k, y, 0.46 + 0.1 * k); f = (e[0] - 0.12, y, e[2] - 0.16); j += [(a, b, 0.2, 0.11), (b, e, 0.085, 0.055), (e, f, 0.05, 0.07)]
    o = [blob('horse', j, 0.045, horse, 2)]
    lean = 0.24
    h = [((-0.05, 0, 1.62), (lean, 0, 2.2), 0.17, 0.19), ((lean, 0.22, 2.24), (lean, -0.22, 2.24), 0.1, 0.1), ((lean + 0.06, 0, 2.32), (lean + 0.1, 0, 2.52), 0.075, 0.125), ((lean + 0.12, 0, 2.55), (lean + 0.12, 0, 2.6), 0.125, 0.11),
         ((-0.02, 0.18, 1.6), (0.28, 0.33, 1.3), 0.12, 0.09), ((0.28, 0.33, 1.3), (0.12, 0.34, 0.9), 0.08, 0.06), ((-0.02, -0.18, 1.6), (0.28, -0.33, 1.3), 0.12, 0.09), ((0.28, -0.33, 1.3), (0.12, -0.34, 0.9), 0.08, 0.06),
         ((lean, -0.26, 2.2), (lean + 0.04, -0.38, 1.92), 0.075, 0.065), ((lean + 0.04, -0.38, 1.92), (lean + 0.36, -0.34, 1.96), 0.06, 0.055), ((lean, 0.26, 2.2), (0.5, 0.2, 1.86), 0.07, 0.055)]
    o.append(blob('man', h, 0.035, man, 2))
    if lance: o += [tube('lance', [(-0.6, -0.36, 1.84), (3.1, -0.34, 2.3)], 0.024, man, 2, 'POLY')]
    if lance and cloth: o.append(mesh('flag', [(2.7 - 0.13 * i, -0.34 + 0.05 * sin(i * 1.3), 2.25 - 0.016 * i + (0.0 if e else -0.36 + 0.03 * i)) for i in range(9) for e in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], cloth, True))
    if cloth: o.append(mesh('cloak', [(lean - 0.12 - 0.17 * i, (0.23 + 0.02 * i) * (k - 1), 2.24 - 0.05 * i - 0.02 * i * i + 0.05 * sin(i * 1.4 + k)) for i in range(7) for k in range(3)], [(3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3) for i in range(6) for k in range(2)], cloth, True))
    return o


def tower(x, y, z, r, h, stone, roof=None, win=None, roof_h=2.2, seg=24, lit=0.5, flag=None):
    lathe('tower', [(r * 1.12, 0), (r, h * 0.06), (r * 0.94, h * 0.9), (r * 1.2, h * 0.95), (r * 1.2, h), (r * 1.0, h)], stone, (x, y, z), seg)
    n = max(8, int(seg * 0.6)); T = []
    for i in range(n): a = 2 * pi * i / n; box('merlon', (r * 0.24, 2 * pi * r * 1.12 / n * 0.55, r * 0.3), (x + cos(a) * r * 1.1, y + sin(a) * r * 1.1, z + h + r * 0.14), stone, rot=a)
    if roof: lathe('roof', [(r * 1.02, 0), (r * 0.98, r * 0.12), (r * 0.42, r * roof_h * 0.55), (0.001, r * roof_h)], roof, (x, y, z + h + r * 0.1), seg)
    if flag: top = z + h + r * (roof_h if roof else 0.2); tube('pole', [(x, y, top - 0.2), (x, y, top + r * 1.1)], r * 0.03, stone, 2, 'POLY'); mesh('flag', [(x + r * 0.16 * i, y + r * 0.08 * sin(i * 1.2), top + r * 1.05 - r * 0.03 * i - (0 if e else r * 0.46)) for i in range(9) for e in (0, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], flag, True)
    if win:
        for k in range(int(h / (r * 0.9))):
            for i in range(9):
                if random.random() < lit * 0.5: a = 2 * pi * i / 9 + k * 0.5; rr = r * 0.985; box('win', (r * 0.06, r * 0.13, r * 0.3), (x + cos(a) * rr, y + sin(a) * rr, z + h * 0.1 + k * r * 0.9), win, rot=a)


def house(x, y, z, w, d, h, wall, roof, win=None, rot=0.0, lit=0.5):
    R = Matrix.Rotation(rot, 4, 'Z'); T = Matrix.Translation((x, y, z)) @ R; e = w * 0.09; rh = w * 0.62
    a = mesh('house', [(sx * w / 2, sy * d / 2, zz) for zz in (-1.5, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(0, -d / 2, h + rh), (0, d / 2, h + rh)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (6, 7, 9)], wall)
    b = mesh('roof', [(s * (w / 2 + e), yy, zz) for yy in (-d / 2 - e, d / 2 + e) for s, zz in ((-1, h - e), (0, h + rh + e * 0.8), (1, h - e))] + [(s * (w / 2 + e), yy, zz) for yy in (-d / 2 - e, d / 2 + e) for s, zz in ((-1, h - e * 2), (0, h + rh - e * 0.4), (1, h - e * 2))], [(0, 1, 4, 3), (1, 2, 5, 4), (6, 9, 10, 7), (7, 10, 11, 8), (0, 6, 7, 1), (1, 7, 8, 2), (3, 4, 10, 9), (4, 5, 11, 10), (0, 3, 9, 6), (2, 8, 11, 5)], roof)
    a.matrix_world = T; b.matrix_world = T
    if win:
        for sx in (-0.26, 0.26):
            for zz in (0.35, 0.72):
                if random.random() < lit: o = box('win', (w * 0.15, 0.08, h * 0.2), (0, 0, 0), win); o.matrix_world = T @ Matrix.Translation((sx * w, -d / 2 - 0.03, h * zz))
    return a, b


# ── 촬영 ───────────────────────────────────
def sunlamp(col, power, angle=2.0, direction=None):
    l = bpy.data.lights.new('LGT-sun', 'SUN'); l.color = rgb(col)[:3]; l.energy = power; l.angle = radians(angle)
    o = link(bpy.data.objects.new('LGT-sun', l)); o.rotation_euler = Vector(direction or SUN).to_track_quat('Z', 'Y').to_euler(); return o


def lamp(col, power, loc, size=1.0):
    l = bpy.data.lights.new('LGT-point', 'POINT'); l.color = rgb(col)[:3]; l.energy = power; l.shadow_soft_size = size; o = link(bpy.data.objects.new('LGT-point', l)); o.location = loc; return o


def area(col, power, loc, to, size):
    l = bpy.data.lights.new('LGT-area', 'AREA'); l.color = rgb(col)[:3]; l.energy = power; l.size = size; o = link(bpy.data.objects.new('LGT-area', l)); o.location = loc; o.rotation_euler = (Vector(to) - o.location).to_track_quat('-Z', 'Y').to_euler(); return o


def camera(loc, to, lens=35, roll=0.0):
    c = bpy.data.cameras.new('CAM-main'); c.lens = lens; c.clip_end = 20000; o = link(bpy.data.objects.new('CAM-main', c)); o.location = loc
    q = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y'); o.rotation_euler = (q.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler(); bpy.context.scene.camera = o; return o


def shoot(path, samples=48, w=1000, h=640, exposure=0.0, look='AgX - Medium High Contrast'):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = 0.03; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 2; s.cycles.sample_clamp_indirect = 4
    s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.render.filepath = path; s.render.image_settings.file_format = 'PNG'
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = look; s.view_settings.exposure = exposure
    bpy.ops.render.render(write_still=True)
