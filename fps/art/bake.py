"""재질을 계산해 그림으로 굽는다. python bake.py 모델.blend 출력폴더 조각(A|B) 그림(uv|base|orm|normal) 크기"""
import bpy, sys, os, numpy as np; from math import radians, pi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class N:
    """노드를 식처럼 쓴다"""
    def __init__(s, nt): s.t = nt; s.co = nt.nodes.new('ShaderNodeTexCoord').outputs['Object']; q = s.new('SeparateXYZ', s.co); s.x, s.y, s.z = q.outputs
    def new(s, k, *a, **p):
        n = s.t.nodes.new('ShaderNode' + k); [setattr(n, q, v) for q, v in p.items()]
        for i, v in enumerate(a):
            if v is None: continue
            if hasattr(v, 'links') and hasattr(v, 'is_output'): s.t.links.new(v, n.inputs[i])
            else: n.inputs[i].default_value = v
        return n
    def m(s, op, a, b=None, c=None, clamp=False): return s.new('Math', a, b, c, operation=op, use_clamp=clamp).outputs[0]
    def add(s, a, b): return s.m('ADD', a, b)
    def mul(s, a, b): return s.m('MULTIPLY', a, b)
    def step(s, v, a, b): n = s.new('MapRange', v, a, b, 0., 1., interpolation_type='SMOOTHSTEP'); return n.outputs[0]
    def inv(s, a): return s.m('SUBTRACT', 1., a)
    def noise(s, scale, det=4., st=(1, 1, 1), rot=(0, 0, 0), rough=.55, off=0.):
        v = s.new('Mapping', s.co, (off, off * 1.7, off * .6), rot, st).outputs[0]; n = s.new('TexNoise', noise_dimensions='3D'); s.t.links.new(v, n.inputs['Vector']); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rough; return n.outputs[0]
    def mix(s, f, a, b): n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; [(s.t.links.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v if i == 0 else (*v, 1))) for i, v in ((0, f), (6, a), (7, b))]; return n.outputs[2]
    def rgb(s, a, b, c): return s.new('CombineXYZ', a, b, c).outputs[0]
    # 튀어나온 모서리: 둥글린 법선과 원래 법선이 다른 만큼
    def edge(s, r, k=1.): b = s.new('Bevel', r, samples=6).outputs[0]; g = s.new('NewGeometry').outputs['Normal']; d = s.new('VectorMath', b, g, operation='DOT_PRODUCT').outputs['Value']; return s.m('MULTIPLY', s.m('SUBTRACT', 1., d), k, clamp=True)
    def ao(s, d, inside=False): n = s.new('AmbientOcclusion', samples=8, inside=inside); n.inputs['Distance'].default_value = d; return n.outputs['AO']


# 이름: 바탕색, 금속성, 거칠기, 닳은 뒤 색, 닳은 뒤 거칠기, 닳는 정도, 결 세기
P = dict(anod=((.0300, .0318, .0345), .55, .46, (.36, .365, .37), .34, .55, .5), phos=((.0370, .0375, .0365), .62, .54, (.40, .39, .37), .30, .50, .8), poly=((.0195, .0205, .0205), 0., .56, (.060, .062, .062), .42, .35, 1.), rubber=((.0145, .0145, .0145), 0., .82, (.04, .04, .04), .7, .2, .6), magal=((.0660, .0710, .0720), .60, .44, (.42, .425, .43), .30, .75, .4), steel=((.115, .112, .106), .95, .36, (.45, .44, .42), .22, .5, .3), paint=((.52, .52, .47), 0., .60, (.10, .10, .10), .5, .5, .2), optic=((.0215, .0225, .0245), .35, .44, (.20, .205, .21), .34, .42, .5), brass=((.52, .33, .115), 1., .25, (.7, .48, .2), .18, .3, .2), mirror=((.88, .88, .88), 1., .06, (.88, .88, .88), .06, 0., 0.),
         blued=((.0260, .0285, .0350), .80, .33, (.44, .44, .44), .24, .55, .35), polytex=((.0195, .0205, .0205), 0., .62, (.060, .062, .062), .46, .25, 1.), checker=((.0205, .0212, .0212), 0., .58, (.062, .064, .064), .44, .30, .8), tan=((.300, .225, .140), 0., .58, (.46, .37, .26), .5, .35, 1.), tantex=((.290, .218, .136), 0., .64, (.45, .36, .25), .52, .25, 1.), od=((.075, .080, .048), 0., .58, (.17, .18, .13), .5, .35, 1.),
         wood=((.150, .058, .022), 0., .40, (.34, .20, .11), .52, .45, .5), wooddark=((.075, .032, .015), 0., .42, (.22, .13, .075), .52, .45, .5), stainless=((.50, .50, .49), 1., .30, (.62, .62, .61), .2, .4, .2), glassy=((.012, .012, .014), 0., .08, (.02, .02, .02), .1, 0., 0.), firered=((.215, .098, .086), .15, .54, (.34, .33, .32), .40, .40, .5), purple=((.090, .032, .150), 0., .52, (.20, .16, .24), .5, .30, .3), tape=((.225, .230, .235), 0., .40, (.13, .13, .125), .6, .30, .7), redplug=((.45, .03, .02), 0., .5, (.5, .1, .08), .5, .2, .2), greenshell=((.05, .15, .05), 0., .45, (.1, .2, .1), .5, .2, .3), redshell=((.205, .022, .017), 0., .46, (.4, .1, .08), .45, .2, .3), copper=((.62, .30, .17), 1., .28, (.7, .4, .25), .2, .3, .2), olive=((.060, .068, .032), .25, .55, (.30, .30, .26), .4, .45, .5), yellow=((.55, .36, .03), 0., .5, (.5, .4, .2), .5, .3, .3), white=((.62, .62, .60), 0., .55, (.4, .4, .4), .5, .3, .3))


def shade(name, what, gid='m4'):
    q = bpy.data.materials['MAT-' + name]; q.use_nodes = True; nt = q.node_tree; nt.nodes.clear(); n = N(nt); base, met, ro, bc, br, wear, grain = P[name]; out = nt.nodes.new('ShaderNodeOutputMaterial'); im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images['bake']; nt.nodes.active = im
    if what == 'normal':
        h = n.mul(n.noise(.55, 3., off=3.), .012 * grain)                                             # 주물의 옅은 굴곡
        if name in ('polytex', 'tantex'): h = n.add(h, n.mul(n.step(n.noise(2.1, 1.5, off=9.), .42, .66), .16)); h = n.add(h, n.mul(n.noise(5., 1., off=4.), .05))   # 사출 성형의 오돌토돌한 면
        if name == 'checker':                                                                      # 옆면의 격자 새김
            a, b = n.add(n.x, n.z), n.add(n.x, n.mul(n.z, -1.)); h = n.add(h, n.mul(n.mul(n.step(n.m('ABSOLUTE', n.m('SINE', n.mul(a, 1.45))), .15, .75), n.step(n.m('ABSOLUTE', n.m('SINE', n.mul(b, 1.45))), .15, .75)), .30))
        if name in ('wood', 'wooddark'): h = n.add(h, n.mul(n.noise(1.1, 4., (.07, 1.3, 1.3), off=14.), .09))
        if name == 'poly' and gid == 'm4':                                                                       # 손잡이의 미끄럼 무늬
            m, z = n.mul(n.x, -1.), n.z; a = n.add(n.mul(n.add(m, -588.), .543), n.mul(n.add(z, 100.), -.840)); b = n.add(n.mul(n.add(m, -588.), .840), n.mul(n.add(z, 100.), .543)); R = n.mul(n.mul(n.step(b, -23.2, -22.2), n.inv(n.step(b, 4.2, 5.2))), n.mul(n.step(a, -33.5, -32.5), n.inv(n.step(a, 26.5, 27.5)))); w = n.m('SINE', n.mul(n.add(b, n.mul(n.m('SINE', n.mul(a, 1.9)), .16)), 3.35)); u = n.m('SINE', n.mul(a, 3.0)); k = n.mul(n.step(w, -.25, .55), n.step(u, -.45, .35)); h = n.add(h, n.mul(n.mul(k, R), .34)); h = n.add(h, n.mul(n.noise(2.6, 2., off=9.), .035))
        if name == 'optic' and gid == 'm4':                                                                      # 건전지 뚜껑의 다이아몬드 널링
            m = n.mul(n.x, -1.); an = n.m('ARCTAN2', n.add(n.y, 5.5), n.add(n.z, -90.)); R = n.mul(n.mul(n.step(m, 417., 417.6), n.inv(n.step(m, 430., 430.5))), n.step(n.z, 78.6, 79.)); k = n.mul(n.m('ABSOLUTE', n.m('SINE', n.add(n.mul(an, 26.), n.mul(m, 2.45)))), n.m('ABSOLUTE', n.m('SINE', n.add(n.mul(an, 26.), n.mul(m, -2.45))))); h = n.add(h, n.mul(n.mul(k, R), .42))
        if name in ('anod', 'phos', 'magal', 'optic'): sc = n.step(n.noise(1.5, 1.6, (1, 1, .05), (.55, .62, .4), off=7.), .742, .762); h = n.add(h, n.mul(sc, -.02))
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.; bp.inputs['Distance'].default_value = 1.; nt.links.new(h, bp.inputs['Height']); bs = nt.nodes.new('ShaderNodeBsdfDiffuse'); nt.links.new(bp.outputs[0], bs.inputs['Normal']); nt.links.new(bs.outputs[0], out.inputs[0]); return
    e = n.edge(.9, 3.4); e2 = n.edge(.35, 5.0); big = n.noise(.045, 5., off=5.); mid = n.noise(.32, 6., rough=.65, off=11.); fin = n.noise(1.7, 5., rough=.7, off=2.); cav = n.inv(n.ao(7.)); tight = n.inv(n.ao(1.8))
    w = n.step(n.add(n.mul(e, 1.0), n.add(n.mul(n.add(mid, -.5), 1.5), n.mul(n.add(big, -.5), 1.1))), .66 + .30 * (1 - wear), .86 + .34 * (1 - wear)); w = n.m('MAXIMUM', w, n.mul(n.step(n.add(e2, n.mul(n.add(fin, -.5), 1.0)), .80, 1.0), n.step(big, .40, .58))); w = n.mul(w, min(1., wear * 1.5))
    s1 = n.step(n.noise(1.5, 1.6, (1, 1, .05), (.55, .62, .4), off=7.), .742, .762); s2 = n.step(n.noise(1.3, 1.6, (1, 1, .06), (-.8, .9, 1.3), off=17.), .745, .765); s3 = n.step(n.noise(1.7, 1.6, (1, 1, .04), (1.25, -.45, .7), off=31.), .75, .768); scr = n.mul(n.m('MAXIMUM', s1, n.m('MAXIMUM', s2, s3)), n.step(big, .42, .62)); scr = n.mul(scr, .20 * min(1., wear * 1.6)); w = n.m('MAXIMUM', w, scr, clamp=True)
    dust = n.mul(n.m('MAXIMUM', n.mul(tight, .85), n.mul(cav, .42)), n.step(n.noise(.10, 4., off=40.), .38, .66)); dust = n.mul(dust, .55); smear = n.step(n.noise(.028, 3., (1, 1, 1.6), off=50.), .42, .64)
    soot = n.mul(n.step(n.x, -46., -4.), n.step(n.noise(.12, 3., off=60.), .25, .7)) if name == 'phos' else 0.
    if what == 'base':
        c = n.mix(n.step(big, .30, .72), tuple(v * .86 for v in base), tuple(v * 1.16 for v in base)); c = n.mix(n.mul(n.step(fin, .45, .75), .28), c, tuple(v * 1.45 for v in base)); c = n.mix(n.mul(w, .82), c, bc); c = n.mix(dust, c, (.105, .092, .072))
        if name == 'phos': c = n.mix(n.mul(soot, .7), c, (.010, .010, .010))
        if name in ('wood', 'wooddark'):                                                              # 나뭇결
            g = n.noise(.28, 6., (.045, 1., 1.), off=3., rough=.6); g2 = n.noise(1.5, 3., (.03, 1.2, 1.2), off=21.); k_ = tuple(v * .34 for v in base); c = n.mix(n.mul(n.step(g, .40, .66), .85), c, k_); c = n.mix(n.mul(n.step(g2, .52, .68), .40), c, tuple(v * .5 for v in base))
        em = c
    else:
        a = n.m('MULTIPLY', n.ao(14.), n.add(n.mul(n.ao(3.), .5), .5)); r = n.add(ro - .06, n.add(n.mul(n.add(mid, -.5), .16), n.mul(smear, .11))); r = n.add(n.mul(r, n.inv(w)), n.mul(w, br)); r = n.m('ADD', r, n.mul(dust, .42), clamp=True); mt = n.m('ADD', n.mul(met, n.inv(w)), n.mul(w, 1. if met > 0 else 0.)); mt = n.mul(mt, n.inv(n.mul(dust, 1.3)))
        if name == 'phos': r = n.m('ADD', r, n.mul(soot, .22), clamp=True)
        em = n.rgb(a, r, mt)
    x = nt.nodes.new('ShaderNodeEmission'); nt.links.new(em, x.inputs[0]); nt.links.new(x.outputs[0], out.inputs[0])


# 눈에 가까운 부품은 A(촘촘히), 먼 부품은 B
def atlas(o): return o.get('atlas', 'A')


def unwrap(path, out):
    """조각마다 겹치지 않게 펼친다"""
    bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.context.scene; import bmesh
    from kit import apply
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        q = o.modifiers.new('t', 'TRIANGULATE'); q.quad_method = 'BEAUTY'; q.ngon_method = 'BEAUTY'
        if hasattr(q, 'keep_custom_normals'): q.keep_custom_normals = True
        apply(o)
    b = bpy.data.objects['GEO-body']; me = b.data
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); far = [f for f in bm.faces if (-f.calc_center_median().x < 222) or (-f.calc_center_median().x > 594) or (f.calc_center_median().y < -31.5 and -f.calc_center_median().x < 322) or (f.calc_center_median().z < -31 and -f.calc_center_median().x < 300)]; bm.free()
    bpy.ops.object.select_all(action='DESELECT'); b.select_set(True); bpy.context.view_layer.objects.active = b; idx = {f.index for f in far} if False else None
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bm = bmesh.from_edit_mesh(me)
    for f in bm.faces:
        c = f.calc_center_median(); f.select = bool((-c.x < 222) or (-c.x > 594) or (c.y < -31.5 and -c.x < 322) or (c.z < -31 and -c.x < 300))
    bmesh.update_edit_mesh(me); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); B = [o for o in bpy.data.objects if o.name.startswith('GEO-body') and o is not b][0]; B.name = B.data.name = 'GEO-far'; B['atlas'] = 'B'; B['pivot'] = [0, 0, 0]
    for k in 'AB':
        L = [o for o in bpy.data.objects if o.type == 'MESH' and atlas(o) == k and o.name != 'GEO-case']; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
        for o in L:
            while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
            o.data.uv_layers.new(name='UVMap')
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(58), island_margin=.0006, area_weight=.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.0011, shape_method='CONVEX'); bpy.ops.object.mode_set(mode='OBJECT')
        ar = sum(p.area for o in L for p in o.data.polygons); uv = 0
        for o in L:
            d = o.data; q = np.empty(len(d.loops) * 2, np.float32); d.uv_layers[0].data.foreach_get('uv', q); q = q.reshape(-1, 2); d.calc_loop_triangles(); t = np.array([list(x.loops) for x in d.loop_triangles]); a, c, e = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]; uv += np.abs((c[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (c[:, 1] - a[:, 1]) * (e[:, 0] - a[:, 0])).sum() / 2
        print(k, len(L), '넓이 mm2', round(ar), '채움', round(float(uv), 3), '4096일 때 mm 당 칸', round(4096 * (uv / ar) ** .5, 2))
    bpy.ops.wm.save_as_mainfile(filepath=out)


def bake(path, out, k, what, size):
    bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('N', 6 if what != 'normal' else 3)); sc.cycles.use_denoising = False; im = bpy.data.images.new('bake', size, size, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'
    for q in list(bpy.data.materials): q.name.startswith('MAT-') and shade(q.name[4:], what)
    L = [o for o in bpy.data.objects if o.type == 'MESH' and atlas(o) == k and o.name != 'GEO-case']; hide = ('GEO-case', 'GEO-dust') if False else ('GEO-case',); [setattr(bpy.data.objects[h], 'hide_render', True) for h in hide]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; sc.render.bake.margin = 10; sc.render.bake.use_clear = True
    bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', margin=10, use_clear=True); a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{out}/{k}_{what}.npy', a.reshape(size, size, 4)[::-1, :, :3].astype(np.float16)); print(k, what, a.reshape(-1, 4)[:, :3].mean(0).round(3))


if __name__ == '__main__':
    p, out, k, w, s = sys.argv[1:6]; unwrap(p, out) if w == 'uv' else bake(p, out, k, w, int(s))
