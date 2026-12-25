"""무대의 재질(튕기는 빛 계산용)과 빛. bake 에서 쓴다"""
import bpy, json, numpy as np; from math import radians, sin, cos; from mathutils import Vector, Matrix
SUN = Vector((cos(radians(37)) * .88, -cos(radians(37)) * .475, -sin(radians(37)))).normalized(); SUN_E, SKY = 13., 1.05
COL = dict(floor=(.20, .19, .175), block=(.30, .285, .25), iron=(.17, .175, .17), steel=(.10, .13, .11), plaster=(.42, .40, .37), shutter=(.26, .27, .28), contain=(.035, .075, .11), wood=(.30, .21, .13), dark=(.03, .03, .03), pipe=(.20, .20, .20), trim=(.17, .17, .16), ground=(.34, .32, .28), glass=(.5, .5, .5), lampglow=(1, 1, 1), skyglass=(1, 1, 1), road=(.10, .10, .10), yard=(.20, .195, .185), brick=(.22, .10, .075), plain=(.46, .45, .42), lino=(.20, .21, .20), ceil=(.55, .54, .51), roof=(.16, .16, .16), door=(.20, .11, .06), paintw=(.30, .33, .30), white=(.55, .55, .53), fence=(.26, .25, .23), tankw=(.50, .50, .47), containr=(.17, .045, .03), containg=(.05, .11, .06), containw=(.30, .30, .28), floodglow=(.6, .6, .55), ysign=(.42, .42, .40), yfol=(.12, .14, .06), ydec=(.16, .155, .145),
    sand=(.42, .30, .185), adobe=(.40, .275, .165), stucco=(.52, .44, .33), limew=(.62, .58, .50), ochre=(.46, .32, .17), clay=(.56, .475, .365), mudroof=(.36, .26, .165), flag=(.30, .235, .165), timber=(.23, .175, .12), doorb=(.07, .16, .18), doorg=(.10, .16, .10), reed=(.36, .265, .165), cloth=(.50, .43, .31), clothr=(.42, .15, .08), clothb=(.14, .22, .30), rug=(.24, .07, .05), fstone=(.34, .26, .17), tankb=(.03, .035, .04), bark=(.2, .15, .1), mud=(.34, .25, .16),
    wtile=(.56, .55, .49), tileb=(.40, .42, .39), terr=(.33, .32, .30), gran=(.20, .19, .19), mosa=(.30, .29, .27), tact=(.52, .36, .04), stain=(.42, .42, .42), conc=(.21, .205, .195), ball=(.10, .10, .095), panel=(.55, .55, .51), sdoor=(.24, .28, .27), pipered=(.26, .035, .025), duct=(.36, .37, .37), lockm=(.42, .44, .43), seatc=(.05, .15, .16), body=(.42, .44, .44), trw=(.56, .55, .50), trfl=(.17, .17, .17), rubber=(.025, .025, .027), strap=(.5, .5, .46), sign=(.35, .35, .34), signon=(.35, .35, .34), signbat=(.3, .35, .33), tubeon=(.8, .8, .8), tubeoff=(.5, .5, .48), cartube=(.8, .8, .75), redlamp=(.3, .02, .015), cer=(.6, .6, .57), esc=(.13, .13, .135), dsteel=(.06, .062, .064), cpan=(.58, .58, .55), emlamp=(.8, .8, .75), mirr=(.5, .5, .5))
MOON = Vector((-cos(radians(48)) * .55, -cos(radians(48)) * .83, -sin(radians(48)))).normalized()
# 사막 마을의 해: 더 높고 노랗다. 하늘 사진의 해 높이(43도)에 맞춘다
SUN_V = Vector((cos(radians(43)) * .62, cos(radians(43)) * .785, -sin(radians(43)))).normalized()
SOFT = False
def sunof(name, night): return MOON if night else SUN_V if name == 'village' else SUN
def setup(night=False):
    """재질, 하늘, 해(밤에는 달), 등. 돌려주는 것: (해, 등 목록)"""
    sc = bpy.context.scene; out = sc.get('map', 'warehouse') != 'warehouse'; vil = sc.get('map') == 'village'; sc.render.engine = 'CYCLES'; c = sc.cycles; c.max_bounces = 7; c.diffuse_bounces = 6; c.glossy_bounces = 1; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6 if not night else 1.5; c.use_light_tree = True
    for m in bpy.data.materials:
        if not m.name.startswith('ARC-'): continue
        m.use_nodes = True; n = m.node_tree; n.nodes.clear(); o = n.nodes.new('ShaderNodeOutputMaterial'); k = m.name[4:]; clear = k in ('glass', 'skyglass'); b = n.nodes.new('ShaderNodeBsdfTransparent' if clear else 'ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (1, 1, 1, 1) if clear else (*COL[k], 1); n.links.new(b.outputs[0], o.inputs[0])
        if k in ('yfol', 'ydec'):                                                                   # 오려 낸 그림과 얼룩은 빛을 받기만 하고 남을 가리지 않는다
            p = n.nodes.new('ShaderNodeLightPath'); q = n.nodes.new('ShaderNodeMath'); q.operation = 'MAXIMUM'; z = n.nodes.new('ShaderNodeBsdfTransparent'); x = n.nodes.new('ShaderNodeMixShader'); n.links.new(p.outputs['Is Shadow Ray'], q.inputs[0]); n.links.new(p.outputs['Ray Depth'], q.inputs[1]); n.links.new(q.outputs[0], x.inputs[0]); n.links.new(b.outputs[0], x.inputs[1]); n.links.new(z.outputs[0], x.inputs[2]); n.links.new(x.outputs[0], o.inputs[0])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; sky = .010 if night else SKY; met = sc.get('map') == 'metro'; bg.inputs[0].default_value = (.42, .58, 1., 1) if night else ((.80, .88, 1., 1) if vil else (.75, .87, 1., 1)); bg.inputs[1].default_value = sky if out and not met else 0
    s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.data.energy = 0 if met else .22 if night else SUN_E; s.data.color = (.55, .70, 1.) if night else ((1., .87, .68) if vil else (1., .90, .76)); s.data.angle = radians(.55); s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = sunof(sc.get('map'), night).to_track_quat('-Z', 'Y'); sc.collection.objects.link(s); L = []; k_ = .34 if night else 1.                                        # 밤에는 켜진 등이 적고 어둡다
    for idx, (k, v) in enumerate(json.loads(sc['lights'])):
        if k == 'mt':                                                                                # 지하철역의 등: 자리, 크기, 빛깔, 켜졌을 때와 정전 때의 세기, 보는 쪽
            e = v[9] if night else v[8] * 3
            if e <= 0: continue
            d = bpy.data.lights.new(k, 'AREA'); d.shape = 'RECTANGLE'; d.energy = e; d.color = v[5:8]; o = bpy.data.objects.new(k, d); o.location = v[:3]; n = Vector(v[10:13]).normalized(); X = Vector((1, 0, 0)) if abs(n.z) > .5 or abs(n.y) > .5 else Vector((0, 1, 0)); X = (X - n * X.dot(n)).normalized(); o.matrix_world = Matrix((X, (-n).cross(X), -n)).transposed().to_4x4(); o.location = v[:3]; d.size, d.size_y = v[3:5]
        elif k == 'sky':
            P = [Vector(p) for p in v]; u, h = P[1] - P[0], P[3] - P[0]; d = bpy.data.lights.new(k, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = u.length, h.length; d.energy = 4 * sky * u.length * h.length; d.color = tuple(bg.inputs[0].default_value)[:3] if night else (.80, .90, 1.); o = bpy.data.objects.new(k, d); n = u.cross(h).normalized(); X = u.normalized(); cn = sum(P, Vector()) / 4
            inside = Vector((0, 23, 3))
            if out: z = [z for z in json.loads(sc['zones'])[1:] if z[1] - 1 < cn.x < z[2] + 1 and z[3] - 1 < cn.y < z[4] + 1]; inside = Vector(((z[0][1] + z[0][2]) / 2, (z[0][3] + z[0][4]) / 2, 1.5)) if z else cn + n
            inward = -n if (inside - cn).dot(-n) > 0 else n; M = Matrix((X, (-inward).cross(X), -inward)).transposed().to_4x4(); M.translation = cn + inward * (.03 if not out else .10); o.matrix_world = M
            if out: d.cycles.is_portal = True                                                       # 하늘빛은 하늘에서 오고, 이 네모는 길 안내만 한다
        elif k == 'port':                                                                            # 문과 창: 하늘빛의 길 안내. 다섯째 점이 방 안쪽
            P = [Vector(p) for p in v[:4]]; u, h = P[1] - P[0], P[3] - P[0]; d = bpy.data.lights.new(k, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = u.length, h.length; d.cycles.is_portal = True; o = bpy.data.objects.new(k, d); n = u.cross(h).normalized(); cn = sum(P, Vector()) / 4; n = n if (Vector(v[4]) - cn).dot(n) > 0 else -n; X = u.normalized(); M = Matrix((X, (-n).cross(X), -n)).transposed().to_4x4(); M.translation = cn - n * .12; o.matrix_world = M
        elif k == 'room':                                                                            # 낮에 방 안을 조금 밝히는 빛
            if night: continue
            if SOFT: d = bpy.data.lights.new(k, 'AREA'); d.size = v[3] ** .5 * .8; d.energy = 2.2 * v[3]; d.color = (1., .92, .80); o = bpy.data.objects.new(k, d); o.location = (v[0], v[1], 2.45)     # 측정점은 등에 너무 가까우면 밝기를 잘못 읽는다
            else: d = bpy.data.lights.new(k, 'POINT'); d.energy = 4.5 * v[3]; d.color = (1., .92, .80); d.shadow_soft_size = .5; o = bpy.data.objects.new(k, d); o.location = v[:3]
        elif k == 'flood':
            if not night: continue
            d = bpy.data.lights.new(k, 'SPOT'); d.energy = 900; d.color = (1., .72, .42); d.spot_size = radians(138); d.spot_blend = .6; d.shadow_soft_size = .12; o = bpy.data.objects.new(k, d); o.location = v
        elif k == 'tube':
            if night and idx % 3: continue
            d = bpy.data.lights.new(k, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = 1.1, .22; d.energy = 46 * k_; d.color = (.92, 1., .96); o = bpy.data.objects.new(k, d); o.location = v
        else:
            if night and k == 'lamp' and idx % 2 or vil and not night: continue                      # 마을의 등은 밤에만 켠다
            d = bpy.data.lights.new(k, 'POINT'); d.energy = dict(lamp=95, bulb=60, wall=26)[k] * (k_ if k != 'wall' else 1.4); d.color = (1., .80, .56) if k != 'lamp' else (1., .90, .74); d.shadow_soft_size = .09; o = bpy.data.objects.new(k, d); o.location = v
        sc.collection.objects.link(o); L.append(o)
    return s, L
