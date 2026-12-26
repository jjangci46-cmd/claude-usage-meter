"""kit.Bag 을 블렌더 물체로 옮기고 미리 보기를 찍는다"""
import bpy, json, numpy as np; from kit import *
Z = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)                                          # 게임 축 → 블렌더 축
def mats(at):
    out = []
    for k, f in enumerate(('fit_base.png', 'fit2_base.png')):
        m = bpy.data.materials.new(f'fit{k}'); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{at}/{f}'); c = n.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'c'; x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; n.links.new(t.outputs[0], x.inputs[6]); n.links.new(c.outputs[0], x.inputs[7]); n.links.new(x.outputs[2], b.inputs['Base Color']); r = n.nodes.new('ShaderNodeVertexColor'); r.layer_name = 'k'; s = n.nodes.new('ShaderNodeSeparateColor'); n.links.new(r.outputs[0], s.inputs[0]); n.links.new(s.outputs[0], b.inputs['Roughness']); n.links.new(s.outputs[1], b.inputs['Metallic']); out.append(m)
    return out
def tomesh(L, name, M):
    o = 0; P, N, U, C, K, I, S = [], [], [], [], [], [], []
    for q in L: P.append(q['P']); N.append(q['N']); U.append(q['U']); C.append(q['C']); K.append(q['K']); I.append(q['I'] + o); S.append(np.full(len(q['I']), q.get('sheet', 0))); o += len(q['P'])
    P, N, U, C, K, I, S = map(np.concatenate, (P, N, U, C, K, I, S)); me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', (P @ Z.T).astype(np.float32).ravel()); me.loops.add(len(I) * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(len(I), dtype=np.int32) * 3); me.polygons.foreach_set('material_index', S.astype(np.int32)); me.update(calc_edges=True); u = me.uv_layers.new(name='UVMap'); q = U[I.ravel()].copy(); q[:, 1] = 1 - q[:, 1]; u.data.foreach_set('uv', q.astype(np.float32).ravel())
    for n, a in (('c', C), ('k', np.column_stack([K, np.zeros(len(K))]))): t = me.color_attributes.new(n, 'FLOAT_COLOR', 'POINT'); t.data.foreach_set('color', np.column_stack([a, np.ones(len(a))]).astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(I)); me.normals_split_custom_set_from_vertices((N @ Z.T).tolist()); [me.materials.append(m) for m in M]; ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def cam(p, t, fov=50): from mathutils import Vector; c = bpy.data.cameras.new('c'); c.angle = radians(fov); o = bpy.data.objects.new('c', c); p, t = Z @ A(*p), Z @ A(*t); o.location = p; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector(t - p).to_track_quat('-Z', 'Y'); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
def shoot(f, w=1600, h=1000, spp=24):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.threads_mode = 'FIXED'; s.render.threads = 3; s.render.resolution_x, s.render.resolution_y = w, h; s.render.filepath = f; s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'AgX'; bpy.ops.render.render(write_still=True)
