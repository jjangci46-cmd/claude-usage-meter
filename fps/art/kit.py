"""블렌더 모델링 도구. 단위는 mm. x 는 앞(총구 끝이 0, 뒤가 음수), y 는 왼쪽, z 는 위(총열 축이 0). 사진에서 잰 값은 (총구에서 뒤로 잰 거리 m, 높이 z)로 적는다"""
import bpy, bmesh, math, numpy as np
from math import sin, cos, pi, radians, hypot
from mathutils import Vector, Matrix
MATS = {}


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()


def mat(n):
    if n not in MATS: MATS[n] = bpy.data.materials.new('MAT-' + n)
    return MATS[n]


def fillet(P, seg=6):
    """(a, b[, r]) 점들의 모서리를 반지름 r 로 둥글린다"""
    O = []; n = len(P)
    for i in range(n):
        p = P[i]; a, b = Vector(p[:2]), None; r = p[2] if len(p) > 2 else 0
        if not r: O.append((a.x, a.y)); continue
        u, v = Vector(P[i - 1][:2]) - a, Vector(P[(i + 1) % n][:2]) - a; lu, lv = u.length, v.length; u /= lu; v /= lv; ang = math.acos(max(-1, min(1, u.dot(v))))
        if ang > pi - .02: O.append((a.x, a.y)); continue
        t = min(r / math.tan(ang / 2), lu * .49, lv * .49); r = t * math.tan(ang / 2); c = a + (u + v).normalized() * (r / sin(ang / 2)); s, e = a + u * t - c, a + v * t - c; w = math.atan2(s.x * e.y - s.y * e.x, s.dot(e)); k = max(2, int(seg * abs(w) / (pi / 2)) + 1)
        for j in range(k + 1): q = w * j / k; O.append((c.x + s.x * cos(q) - s.y * sin(q), c.y + s.x * sin(q) + s.y * cos(q)))
    return O


def obj(n, v, f, m, smooth=True):
    me = bpy.data.meshes.new('GEO-' + n); me.from_pydata([tuple(p) for p in v], [], [tuple(q) for q in f]); me.validate(); o = bpy.data.objects.new('GEO-' + n, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat(m)); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); return o


def prism(n, P, m, y0, y1, seg=6):
    """옆모습 (m, z[, r]) 을 y0..y1 로 두껍게"""
    Q = fillet(P, seg); k = len(Q); v = [(-a, y0, b) for a, b in Q] + [(-a, y1, b) for a, b in Q]; return obj(n, v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)


def bar(n, P, m, m0, m1, seg=6):
    """앞에서 본 단면 (y, z[, r]) 을 m0..m1 로 길게"""
    Q = fillet(P, seg); k = len(Q); v = [(-m0, a, b) for a, b in Q] + [(-m1, a, b) for a, b in Q]; return obj(n, v, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)], m)


def lathe(n, P, m, at=(0, 0, 0), axis='x', seg=64, R=None):
    """[(축을 따라, 반지름)] 회전체. axis x 는 뒤로 갈수록 m 이 커진다"""
    v, f = [], []; k = len(P)
    for a, r in P: v += [(a, r * cos(2 * pi * j / seg), r * sin(2 * pi * j / seg)) for j in range(seg)]
    f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(k - 1) for j in range(seg)]
    if P[0][1] > 1e-6 and P[0] != P[-1]: f.append(tuple(range(seg)))
    if P[-1][1] > 1e-6 and P[0] != P[-1]: f.append(tuple(range((k - 1) * seg, k * seg)))
    V_ = []
    for a, y, z in v:
        q = {'x': (-a, y, z), 'y': (y, a, z), 'z': (y, z, a)}[axis]
        if R is not None: q = R @ Vector(q)
        V_.append((q[0] + at[0], q[1] + at[1], q[2] + at[2]))
    return obj(n, V_, f, m)


def box(n, m0, m1, y0, y1, z0, z1, m, R=None):
    c = Vector((-(m0 + m1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); h = (abs(m1 - m0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2); v = [Vector((sx * h[0], sy * h[1], sz * h[2])) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; v = [((R @ q) if R else q) + c for q in v]; return obj(n, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)


def loft(n, rings, m, caps=True, close=True):
    k = len(rings[0]); v = [p for r in rings for p in r]; f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(rings) - 1) for j in range(k if close else k - 1)]
    if caps: f += [tuple(range(k)), tuple(range((len(rings) - 1) * k, len(rings) * k))]
    return obj(n, v, f, m)


def apply(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); old = o.data; o.modifiers.clear(); o.data = me; bpy.data.meshes.remove(old); return o


def cut(o, *C, op='DIFFERENCE', keep=False):
    for c in C:
        q = o.modifiers.new('b', 'BOOLEAN'); q.operation = op; q.solver = 'EXACT'; q.object = c; q.use_self = False; apply(o)
        if not keep: bpy.data.objects.remove(c, do_unlink=True)
    return o


def join(o, *C): return cut(o, *C, op='UNION')


def bevel(o, w=.4, seg=2, ang=32):
    """모서리를 실제로 깎는다"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-3); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-3); bmesh.ops.dissolve_limit(bm, angle_limit=radians(.6), verts=bm.verts, edges=bm.edges); bm.to_mesh(o.data); bm.free()
    q = o.modifiers.new('v', 'BEVEL'); q.width = w; q.segments = seg; q.limit_method = 'ANGLE'; q.angle_limit = radians(ang); q.use_clamp_overlap = True; q.miter_outer = 'MITER_ARC'; q.profile = .62; return apply(o)


def smooth(o, ang=34):
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=radians(ang)); return o


def weighted(o):
    smooth(o); q = o.modifiers.new('n', 'WEIGHTED_NORMAL'); q.keep_sharp = True; q.weight = 60; return apply(o)


def text(n, s, size, at, R, m, depth=.06):
    c = bpy.data.curves.new(n, 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.resolution_u = 3; o = bpy.data.objects.new('GEO-' + n, c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o, do_unlink=True); o = bpy.data.objects.new('GEO-' + n, me); bpy.context.scene.collection.objects.link(o); me.transform(Matrix.Translation(at) @ R.to_4x4()); me.materials.clear(); me.materials.append(mat(m)); return o


def picatinny(n, m0, count, zt, m, turn=0, flip=False, base=2.0, end=2.4):
    """규격 레일: 홈 간격 10.007, 홈 너비 5.23, 깊이 3. turn 도만큼 총열 축을 돌린다"""
    P = [(-7.8, zt), (7.8, zt), (10.6, zt - 2.75), (10.6, zt - 3.4), (7.9, zt - 6.0), (7.9, zt - 6.0 - base), (-7.9, zt - 6.0 - base), (-7.9, zt - 6.0), (-10.6, zt - 3.4), (-10.6, zt - 2.75)]; L = (count - 1) * 10.007 + 4.777; o = bar(n, P, m, m0, m0 + L)
    for i in range(count - 1): cut(o, box('c', m0 + 4.777 + i * 10.007, m0 + 10.007 + i * 10.007, -20, 20, zt - 3.0, zt + 5, m))
    if turn: o.data.transform(Matrix.Rotation(radians(turn), 4, 'X'))
    return o


def group(n, L, pivot=(0, 0, 0)):
    """여러 덩이를 한 물체로 묶는다 (재질은 유지)"""
    L = [o for o in L if o]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    o = L[0]; o.name = o.data.name = 'GEO-' + n; o['pivot'] = list(pivot); return o
