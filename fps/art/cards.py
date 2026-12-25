"""풀과 나무 모형(Poly Haven, CC0)을 옆에서 찍어 오려 낸 그림으로 만든다. python cards.py 받은폴더 출력폴더 이름[:조각,조각] ...
조각을 안 적으면 통째로 찍는다. 그림은 <이름>_<번호>.png, 크기(m)는 cards.json"""
import bpy, sys, os, json, numpy as np; from mathutils import Vector, Matrix
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); J = json.load(open(f'{out}/cards.json')) if os.path.exists(f'{out}/cards.json') else {}; PX = int(os.environ.get('PX', 640))
for a in sys.argv[3:]:
    n, _, pk = a.partition(':'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{src}/{n}/m.gltf'); sc = bpy.context.scene; O = [o for o in sc.objects if o.type == 'MESH']; print(n, [(o.name, [round(v, 2) for v in o.dimensions]) for o in O][:14], flush=True)
    if pk == '?': continue
    sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('N', 12)); sc.cycles.use_denoising = False; sc.cycles.max_bounces = 3; sc.render.film_transparent = True; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); sc.view_settings.view_transform = 'Standard'
    for m in bpy.data.materials:                                                                    # 빛깔만 남긴다: 거친 면으로 바꿔 고른 빛에서 찍는다
        if not m.use_nodes: continue
        t = m.node_tree; b = next((x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'), None)
        if b: b.inputs['Roughness'].default_value = 1; [t.links.remove(l) for i in ('Roughness', 'Metallic', 'Normal') for l in list(b.inputs[i].links)]; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = 0
    G = [[o for o in O if o.name.split('.')[0].endswith(p)] for p in pk.split(',')] if pk else [O]; c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.clip_end = 500
    for k, g in enumerate(G):
        for o in O: o.hide_render = o not in g
        V = np.concatenate([np.array([o.matrix_world @ Vector(q) for q in o.bound_box]) for o in g]); lo, hi = V.min(0), V.max(0); W, H = hi[0] - lo[0], hi[2] - lo[2]; s = max(W, H); sc.render.resolution_x, sc.render.resolution_y = max(16, int(PX * W / s)), max(16, int(PX * H / s)); c.data.ortho_scale = s; c.location = ((lo[0] + hi[0]) / 2, lo[1] - 60, (lo[2] + hi[2]) / 2); c.rotation_euler = (np.pi / 2, 0, 0); sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = os.path.abspath(f'{out}/{n}_{k}.png'); bpy.ops.render.render(write_still=True); J[f'{n}_{k}'] = [round(float(W), 3), round(float(H), 3)]; print('그림', n, k, J[f'{n}_{k}'], flush=True)
    json.dump(J, open(f'{out}/cards.json', 'w'))
