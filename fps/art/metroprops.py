"""지하철역 소품: Poly Haven(CC0) 모형을 줄여 담고, 변기와 세면기는 직접 빚는다. 모래주머니는 사막 마을 것을 가져온다. python metroprops.py 받은폴더 출력.blend 마을소품.blend"""
import bpy, sys, os, json, numpy as np; from math import sin, cos, pi, radians; from mathutils import Matrix, Vector; from PIL import Image
src, out, vil = sys.argv[1:4]
T = dict(Barrel_01=1500, Barrel_02=1500, barrel_03=1473, wooden_crate_02=1800, concrete_road_barrier=2600, metal_toolbox=1800, cardboard_box_01=900, plastic_crate_02=1800, old_military_crate=2200, metal_jerrycan=1600, hand_truck=2600, Television_01=1200, korean_fire_extinguisher_01=1500, metal_trash_can=1500, steel_frame_shelves_01=1500, worn_metal_rack=1500, metal_office_desk=1800, metal_tool_chest=2000, power_box_01=900, utility_box_01=1200, utility_box_02=1200, security_camera_01=900, security_camera_02=900, GreenChair_01=1800, SchoolChair_01=1400, plastic_monobloc_chair_01=1500, potted_plant_01=3000, desk_lamp_arm_01=1300, trashbag=1200, tool_cart=1800, metal_stool_01=900, metal_stool_02=900, classic_laptop=700, vintage_suitcase=1300, street_rat=1500, portable_generator=2400, CashRegister_01=1500, old_tyre=1200)
PICK = dict(old_military_crate=lambda q: q.endswith('_a'), metal_trash_can=lambda q: 'rust' not in q, vintage_suitcase=lambda q: '_01_' in q); SCALE = dict(steel_frame_shelves_01=.1, classic_laptop=.58, street_rat=2.3); bpy.ops.wm.read_factory_settings(use_empty=True)
def fin(o, n, t):
    tri = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tri > t: q = o.modifiers.new('d', 'DECIMATE'); q.ratio = t / tri; q.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
    o.data.transform(Matrix.Scale(SCALE.get(n, 1), 4)); v = np.array([p.co for p in o.data.vertices]); lo, hi = v.min(0), v.max(0); o.data.transform(Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))); print(n, tri, '→', sum(len(p.vertices) - 2 for p in o.data.polygons), '크기', (hi - lo).round(2).tolist(), '재질', len(o.data.materials), flush=True)
for n, t in T.items():
    if not os.path.exists(f'{src}/{n}/m.gltf'): print('없다', n); continue
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{src}/{n}/m.gltf'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH' and PICK.get(n, lambda q: True)(o.name)]
    for o in ms: m = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(m); o.matrix_world = Matrix()
    for o in new:
        if o not in ms: bpy.data.objects.remove(o, do_unlink=True)
    if len(ms) > 1: bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]; bpy.ops.object.join()
    o = ms[0]; o.name = o.data.name = n; fin(o, n, t)


# ── 도기: 타원 고리를 쌓아 만든다. (가운데 x, y, 높이, 반지름 x, 반지름 y, 네모진 정도)
def ring(cx, cy, z, a, b, p=2.4, n=18): return [np.array([cx + a * np.sign(cos(t)) * abs(cos(t)) ** (2 / p), cy + b * np.sign(sin(t)) * abs(sin(t)) ** (2 / p), z]) for t in np.linspace(0, 2 * pi, n + 1)]
def loft(n, parts):
    V, F, U = [], [], []
    for L in parts:
        k = len(V); m = len(L[0])
        for j, r in enumerate(L):
            for i, p in enumerate(r): V.append(p); U.append((i / m * .8, j / len(L) * .8))
        for j in range(len(L) - 1):
            for i in range(m - 1): a = k + j * m + i; F.append((a, a + 1, a + m + 1, a + m))
    d = f'{src}/{n}'; os.makedirs(d + '/textures', exist_ok=True); me = bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.array([U[i] for f in F for i in f], np.float32).ravel()); m = bpy.data.materials.new('ceramic'); m.use_nodes = True; me.materials.append(m)
    R = np.random.RandomState(2); g = np.asarray(Image.fromarray((R.rand(24, 24) * 255).astype(np.uint8)).resize((256, 256), Image.BICUBIC)).astype(float) / 255; c = np.clip(np.stack([212 - 26 * g ** 3, 212 - 30 * g ** 3, 204 - 44 * g ** 3], -1), 0, 255).astype(np.uint8)
    for q, a in (('diff', Image.fromarray(c)), ('nor_gl', Image.new('RGB', (64, 64), (128, 128, 255))), ('arm', Image.new('RGB', (64, 64), (255, 46, 0)))): f = os.path.abspath(f'{d}/textures/ceramic_{q}_1k.jpg'); a.save(f, quality=92); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f)
    json.dump(dict(materials=[dict(name='ceramic', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0))]), open(d + '/m.gltf', 'w')); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.update(); print(n, '삼각형', sum(len(f) - 2 for f in F))
# 앉는 변기: 앞은 -y. 받침, 몸통, 앉을깨, 물통
loft('metro_toilet', [[ring(0, .02, 0, .11, .24), ring(0, .02, .10, .10, .22), ring(0, 0, .22, .13, .24), ring(0, -.03, .34, .185, .27), ring(0, -.03, .385, .195, .28), ring(0, -.03, .395, .185, .27), ring(0, -.03, .39, .13, .205), ring(0, -.02, .30, .10, .15), ring(0, 0, .20, .04, .06), ring(0, 0, .20, .0, .0)], [ring(0, -.03, .395, .20, .285), ring(0, -.03, .42, .20, .285), ring(0, -.03, .428, .185, .27), ring(0, -.03, .42, .125, .20), ring(0, -.03, .395, .125, .20)], [ring(0, .29, .36, .20, .085, 5), ring(0, .29, .70, .205, .09, 5), ring(0, .29, .705, .215, .10, 5), ring(0, .29, .735, .215, .10, 5), ring(0, .29, .745, .19, .08, 5), ring(0, .29, .745, 0, 0, 5)]])
loft('metro_urinal', [[ring(0, -.10, 0, .12, .09, 3), ring(0, -.13, .06, .165, .13, 3), ring(0, -.15, .22, .18, .155, 3.4), ring(0, -.14, .34, .185, .145, 3.6), ring(0, -.10, .55, .18, .10, 4), ring(0, -.08, .74, .17, .08, 4), ring(0, -.08, .77, .14, .06, 4), ring(0, -.08, .775, 0, 0, 4)], [ring(0, -.19, .335, .145, .11, 3), ring(0, -.18, .22, .11, .08, 3), ring(0, -.17, .14, .0, .0, 3)]])
loft('metro_sink', [[ring(0, .01, -.12, .14, .10, 2.6), ring(0, .01, -.09, .20, .15, 2.6), ring(0, 0, -.03, .245, .186, 2.6), ring(0, 0, .012, .255, .195, 2.6), ring(0, 0, .02, .24, .18, 2.6), ring(0, -.01, .012, .215, .15, 2.6), ring(0, -.01, -.06, .17, .115), ring(0, -.01, -.105, .05, .04), ring(0, -.01, -.105, 0, 0)], [ring(0, .155, .015, .022, .022, 2, 9), ring(0, .15, .14, .015, .015, 2, 9), ring(0, .11, .19, .014, .014, 2, 9), ring(0, .03, .17, .013, .013, 2, 9), ring(0, .02, .15, 0, 0, 2, 9)]])
with bpy.data.libraries.load(vil) as (a, b): b.objects = ['sandbag_01']
for o in b.objects: bpy.context.scene.collection.objects.link(o); o.name = o.data.name = 'sandbag_01'
for i in bpy.data.images:
    if 'sandbag' in i.filepath: i.filepath = os.path.abspath(f'{src}/sandbag_01/textures/{os.path.basename(i.filepath)}')
bpy.ops.wm.save_as_mainfile(filepath=out)
