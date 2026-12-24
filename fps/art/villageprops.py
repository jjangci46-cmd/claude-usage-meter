"""사막 마을 소품: Poly Haven(CC0) 모형을 줄여 담고, 야자수와 모래주머니는 직접 만든다. python villageprops.py 받은폴더 무늬폴더 출력.blend"""
import bpy, sys, os, json, numpy as np; from math import sin, cos, pi, radians; from mathutils import Matrix, Vector; from PIL import Image
src, tx, out = sys.argv[1:4]
T = dict(Barrel_01=1500, Barrel_02=1500, barrel_03=1473, wooden_crate_01=1800, wooden_crate_02=1800, concrete_road_barrier=2600, metal_toolbox=1800, cardboard_box_01=900, plastic_crate_02=1800, plastic_crate_01=1500, old_tyre=1200, old_military_crate=2200, propane_tank=1500, metal_jerrycan=1600, hand_truck=2600, covered_car=5200, Television_01=1200, painted_wooden_bench=630, cement_bag=844,
         antique_ceramic_vase_01=1500, brass_pot_01=1100, brass_vase_03=900, ceramic_vase_01=1300, jug_01=1200, wicker_basket_01=2600, wicker_basket_02=2400, wooden_bucket_01=1100, wine_barrel_01=1700, wooden_table_02=196, WoodenTable_01=952, WoodenTable_02=1514, wooden_stool_01=1100, tea_set_01=3000, wooden_lantern_01=1500, planter_pot_clay=900, painted_wooden_chair_01=724, painted_wooden_table=600, painted_wooden_stool=676, painted_wooden_shelves=524, painted_wooden_cabinet=2227, Ottoman_01=1500, wooden_display_shelves_01=2200, GothicBed_01=4200, wooden_ladder=1500, watering_can_metal_01=1500,
         dead_tree_trunk_02=4200, dry_branches_medium_01=3000, shrub_02=3600, rock_07=1100, namaqualand_boulder_02=2400, namaqualand_rocks_01=2600, stone_01=900, quiver_tree_02=9000)
PICK = dict(old_military_crate=lambda q: q.endswith('_a')); L = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
def fin(o, n, t):
    tri = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tri > t: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = t / tri; q.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    v = np.array([p.co for p in o.data.vertices]); lo, hi = v.min(0), v.max(0); o.data.transform(Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))); print(n, tri, '→', sum(len(p.vertices) - 2 for p in o.data.polygons), '점', len(o.data.vertices), '크기', (hi - lo).round(2).tolist(), '재질', len(o.data.materials), flush=True)
for n, t in T.items():
    if not os.path.exists(f'{src}/{n}/m.gltf'): print('없다', n); continue
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{src}/{n}/m.gltf'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH' and PICK.get(n, lambda q: True)(o.name)]
    for o in ms: m = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(m); o.matrix_world = Matrix()
    for o in new:
        if o not in ms: bpy.data.objects.remove(o, do_unlink=True)
    if len(ms) > 1: bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join()
    o = ms[0]; o.name = o.data.name = n; fin(o, n, t)


def own(n, V, F, U, MI, mats, smooth=True):
    """직접 만든 모형. mats: [(이름, {base, normal, orm 그림})]"""
    d = f'{src}/{n}'; os.makedirs(d + '/textures', exist_ok=True); me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([U[i] for f in F for i in f], np.float32).ravel()); G = []
    for k, im in mats:
        m = bpy.data.materials.new(k); m.use_nodes = True; me.materials.append(m); G.append(dict(name=k, pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0)))
        for q, a in im.items(): f = os.path.abspath(f'{d}/textures/{k}_{q}_1k.jpg'); a.save(f, quality=92); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f); q == 'diff' and m.node_tree.links.new(t.outputs[0], next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
    me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [smooth] * len(F)); json.dump(dict(materials=G), open(d + '/m.gltf', 'w')); me.update(); print(n, '삼각형', sum(len(f) - 2 for f in F), '점', len(V)); return o
im = lambda n, q, m='RGB', s=1024: Image.open(f'{tx}/{n}/{q}.jpg').convert(m).resize((s, s), Image.LANCZOS)
def arm(n, s=512, k=1.): z = np.zeros((s, s), np.uint8); return Image.fromarray(np.dstack([np.asarray(im(n, 'AO', 'L', s)), np.clip(np.asarray(im(n, 'Rough', 'L', s)) * k, 0, 255).astype(np.uint8), z]))
def tint(a, c, k=1.): a = np.asarray(a).astype(float) / 255; l = (a ** 2.2).mean(2, keepdims=True); l = l / l.mean(); return Image.fromarray((np.clip(np.array(c) * (1 + (l - 1) * k), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
R = np.random.RandomState(4)
# 야자 잎 무늬: 가운데가 밝고 끝이 마른 누런빛
def leaftex(dry):
    s = 512; y, x = np.mgrid[0:s, 0:s] / s; v = np.random.RandomState(1).rand(1, s) * .5 + .5; v = np.repeat(v, s, 0); g = np.stack([.090 + .02 * v, .135 + .05 * v, .030 + .012 * v], -1) if not dry else np.stack([.30 + .10 * v, .215 + .07 * v, .10 + .035 * v], -1); t = np.clip((y - .80) / .2, 0, 1)[..., None]; g = g * (1 - t) + np.array([.30, .21, .08]) * t; g *= (.75 + .5 * np.abs(x - .5)[..., None]); return Image.fromarray((np.clip(g, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
flat = Image.new('RGB', (64, 64), (128, 128, 255)); rough = lambda r: Image.new('RGB', (64, 64), (255, int(r * 255), 0))
def palm(n, H, bend, fr, seed):
    R = np.random.RandomState(seed); V, F, U, M = [], [], [], []; ns, sg = 12, int(H / .22); c = lambda t: np.array([bend * t ** 2, bend * .3 * sin(t * 3), H * t])
    for i in range(sg + 1):                                                                        # 줄기: 잎 떨어진 자리가 층층이 남았다
        t = i / sg; r = (.20 - .06 * t + .10 * max(0, 1 - t * 9) ** 2) * (1.10 if i % 2 else .93); p = c(t)
        for k in range(ns + 1): a = 2 * pi * k / ns; q = r * (1 + .05 * sin(a * 3 + i * 1.7)); V.append(p + [q * cos(a), q * sin(a), (.03 if i % 2 else 0) * sin(a * 2 + i)]); U.append((k / ns * 1.0, t * H / 1.3))
    for i in range(sg):
        for k in range(ns): a = i * (ns + 1) + k; F.append((a, a + 1, a + ns + 2, a + ns + 1)); M.append(0)
    top = c(1.)
    def frond(az, el, L, droop, mat, w0):
        """깃 모양 잎: 가운데 줄기와 양쪽의 가는 잎"""
        d = np.array([cos(az), sin(az), 0]); s = np.array([-sin(az), cos(az), 0]); N = 26; P = []
        for i in range(N + 1): t = i / N; P.append(top + d * L * (cos(el) * t - .10 * droop * t ** 3) + np.array([0, 0, .1 + L * (sin(el) * t - droop * t ** 2.1)]))
        for i in range(N):                                                                         # 잎줄기
            a, b = P[i], P[i + 1]; r = .022 * (1 - i / N) + .004; k = len(V); V.extend([a + s * r, a - s * r, a - [0, 0, r * 1.6], b + s * r * .9, b - s * r * .9, b - [0, 0, r * 1.4]]); U.extend([(.48, .1), (.52, .1), (.5, .1), (.48, .2), (.52, .2), (.5, .2)]); F.extend([(k, k + 3, k + 4, k + 1), (k + 1, k + 4, k + 5, k + 2), (k + 2, k + 5, k + 3, k)]); M.extend([mat] * 3)
        for i in range(3, N):
            t = i / N; a = P[i]; T_ = P[min(N, i + 1)] - P[i - 1]; T_ /= np.linalg.norm(T_); l = w0 * (sin(pi * min(1, t * .86 + .12)) ** .8) * R.uniform(.85, 1.1); up = np.cross(s, T_)
            for e in (-1, 1):
                q = s * e * .80 + T_ * .55 + up * (-.22 + .18 * R.rand()); q /= np.linalg.norm(q); w = T_ * .030; m = a + q * l * .55 + up * .02; z = a + q * l + np.array([0, 0, -.20 * l]); k = len(V); V.extend([a - w * .6, a + w * .6, m + w, m - w, z]); U.extend([(.3, .1), (.7, .1), (.75, .55), (.25, .55), (.5, .98)]); F.extend([(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)] if e > 0 else [(k + 3, k + 2, k + 1, k), (k + 4, k + 2, k + 3)]); M.extend([mat] * 2)
    for i in range(fr): u = i / fr; frond(i * 2.39996 + R.uniform(-.2, .2), radians(74 - 88 * u + R.uniform(-6, 6)), R.uniform(2.2, 2.7) * (.82 + .25 * sin(pi * min(1, u + .25))), .42 + .30 * u, 1, .42)
    for i in range(7): frond(i * 2.2 + .5, radians(-52 - R.uniform(0, 22)), R.uniform(1.5, 2.0), .10, 2, .28)
    o = own(n, V, F, U, M, [('palm_trunk', dict(diff=im('palm_tree_bark', 'Color').point(lambda v: int(v * .86)), nor_gl=im('palm_tree_bark', 'Normal'), arm=arm('palm_tree_bark'))), ('palm_leaf', dict(diff=leaftex(False), nor_gl=flat, arm=rough(.62))), ('palm_dry', dict(diff=leaftex(True), nor_gl=flat, arm=rough(.9)))]); return o
palm('palm_01', 6.2, .55, 22, 1); palm('palm_02', 4.6, -.35, 19, 2)


def bag():
    """모래주머니: 배가 부른 납작한 자루. 양 끝이 접혀 있다"""
    nx, ny = 15, 14; V, U, F = [], [], []; R = np.random.RandomState(3); a, b, h = .27, .165, .068
    for j in range(ny + 1):
        for i in range(nx + 1):
            u = i / nx * 2 - 1; t = j / ny * 2 * pi; e = (1 - abs(u) ** 5) ** .5 * (1 - .14 * abs(u) ** 2); f = max(.10, e); y = b * f * np.sign(cos(t)) * abs(cos(t)) ** .72; z = h * f * np.sign(sin(t)) * abs(sin(t)) ** .85; n_ = 1 + .05 * sin(u * 9 + 2) * sin(t * 3) + .04 * sin(u * 17 + t * 2); V.append(np.array([a * u + .01 * sin(t * 2), y * n_, z * n_ + h - .010 * cos(u * 3)])); U.append((u * .5 * .9, j / ny * .8))
    for j in range(ny):
        for i in range(nx): k = j * (nx + 1) + i; F.append((k, k + nx + 1, k + nx + 2, k + 1))
    own('sandbag_01', V, F, U, [0] * len(F), [('sandbag', dict(diff=tint(im('rough_linen', 'Color'), (.36, .285, .185), 1.6), nor_gl=im('rough_linen', 'Normal'), arm=arm('rough_linen', k=1.1)))])
bag(); bpy.ops.wm.save_as_mainfile(filepath=out)
