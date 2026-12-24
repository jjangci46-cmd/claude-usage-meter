"""무대의 재질(튕기는 빛 계산용)과 빛. bake 에서 쓴다"""
import bpy, json, numpy as np; from math import radians, sin, cos; from mathutils import Vector, Matrix
SUN = Vector((cos(radians(37)) * .88, -cos(radians(37)) * .475, -sin(radians(37)))).normalized(); SUN_E, SKY = 13., 1.05
COL = dict(floor=(.20, .19, .175), block=(.30, .285, .25), iron=(.17, .175, .17), steel=(.10, .13, .11), plaster=(.42, .40, .37), shutter=(.26, .27, .28), contain=(.035, .075, .11), wood=(.30, .21, .13), dark=(.03, .03, .03), pipe=(.20, .20, .20), trim=(.17, .17, .16), ground=(.34, .32, .28), glass=(.5, .5, .5), lampglow=(1, 1, 1), skyglass=(1, 1, 1))
def setup(sky_env=True):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.max_bounces = 7; c.diffuse_bounces = 6; c.glossy_bounces = 1; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
    for m in bpy.data.materials:
        if not m.name.startswith('ARC-'): continue
        m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); k = m.name[4:]
        b = n.nodes.new('ShaderNodeBsdfTransparent' if k in ('glass', 'skyglass') else 'ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (1, 1, 1, 1) if k in ('glass', 'skyglass') else (*COL[k], 1); n.links.new(b.outputs[0], o.inputs[0])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.75, .87, 1., 1); w.node_tree.nodes['Background'].inputs[1].default_value = SKY if sky_env else 0
    s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = SUN_E; s.data.color = (1., .90, .76); s.data.angle = radians(.55); s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = SUN.to_track_quat('-Z', 'Y'); sc.collection.objects.link(s); L = []
    for k, v in json.loads(sc['lights']):
        if k == 'sky':
            if sky_env: continue
            P = [Vector(p) for p in v]; u, h = P[1] - P[0], P[3] - P[0]; d = bpy.data.lights.new(k, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = u.length, h.length; d.energy = 4 * SKY * u.length * h.length; d.color = (.80, .90, 1.); o = bpy.data.objects.new(k, d); n = u.cross(h).normalized(); X = u.normalized(); Y = n.cross(X); M = Matrix((X, Y, n)).transposed().to_4x4(); c = sum(P, Vector()) / 4; inward = -n if (Vector((0, 23, 3)) - c).dot(-n) > 0 else n
            M = Matrix((X, (-inward).cross(X), -inward)).transposed().to_4x4(); M.translation = c + inward * .03; o.matrix_world = M
        else: d = bpy.data.lights.new(k, 'POINT'); d.energy = dict(lamp=95, bulb=60, wall=26)[k]; d.color = (1., .80, .56) if k != 'lamp' else (1., .90, .74); d.shadow_soft_size = .09; o = bpy.data.objects.new(k, d); o.location = v
        sc.collection.objects.link(o); L.append(o)
    return s, L
