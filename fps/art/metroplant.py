"""지하철역 화분: 통째로 줄이면 화분이 찢어져서, 잎은 하나씩 윗면만 남겨 줄이고 화분과 줄기는 모양이 남게 따로 줄인다. metroprops.py 다음에 돌린다. python metroplant.py 받은폴더 소품.blend"""
import bpy, sys, os, numpy as np; from mathutils import Matrix, Vector
src, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); bpy.ops.wm.open_mainfile(filepath=out)
old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{src}/potted_plant_01/m.gltf'); new = [o for o in bpy.data.objects if o not in old]; G = {o.name.split('_01_')[1].split('.')[0]: o for o in new if o.type == 'MESH'}; print('X', list(G))
for o in G.values(): m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
def dec(o, t):
    tri = sum(len(p.vertices) - 2 for p in o.data.polygons); q = o.modifiers.new('d', 'DECIMATE'); q.ratio = min(1, t / tri); q.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='d')
def islands(me):
    n = len(me.vertices); co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); u, inv = np.unique(co.round(5), axis=0, return_inverse=True); inv = inv.ravel(); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', e); e = inv[e].reshape(-1, 2); k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u), len(u))), False); return co, lab[inv], k
def weld(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT')
def keep(o, faces):
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); s = set(faces.tolist()); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in s], context='FACES'); bm.to_mesh(o.data); bm.free()
# 잎: 덩어리마다 가장 얇은 방향을 찾아 위를 보는 면만
L = G['leaves']; co, lab, k = islands(L.data); nf = len(L.data.polygons); fn = np.empty(nf * 3); L.data.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); fv = np.array([p.vertices[0] for p in L.data.polygons]); fl = lab[fv]; ok = np.zeros(nf, bool)
for i in range(k):
    p = co[lab == i]; a = np.linalg.svd(p - p.mean(0), full_matrices=False)[2][2]; f = np.nonzero(fl == i)[0]; n = fn[f]
    if a[2] < 0: a = -a
    ok[f] = (n @ a) > .12
print('X 잎', k, '윗면', ok.sum(), '/', nf); keep(L, np.nonzero(ok)[0]); weld(L); dec(L, k * 14)
P = G['pebbles']; co, lab, k = islands(P.data); top = np.array([co[lab == i][:, 2].mean() for i in range(k)]); fv = np.array([p.vertices[0] for p in P.data.polygons]); zc = np.sort(top)[-150:].min(); keep(P, np.nonzero(top[lab[fv]] >= zc)[0]); weld(P); dec(P, 150 * 8); print('X 자갈', k, '높이', top.min().round(3), zc.round(3), top.max().round(3))
weld(G['pot']); dec(G['pot'], 620); weld(G['stem']); dec(G['stem'], 520)
# 흙: 자갈 밑을 막는 판
pc = np.array([v.co for v in G['pot'].data.vertices]); c = (pc.min(0) + pc.max(0)) / 2; z = float(zc) - .006; rr = float(np.percentile(np.linalg.norm(co[lab == 0][:, :2] - co[lab == 0][:, :2].mean(0), axis=1), 90)); R = max(np.linalg.norm(co[:, :2] - c[:2], axis=1)) ; V = [(c[0], c[1], z)] + [(c[0] + R * np.cos(t), c[1] + R * np.sin(t), z) for t in np.linspace(0, 2 * np.pi, 17)[:-1]]; me = bpy.data.meshes.new('soil'); me.from_pydata(V, [], [(0, 1 + i, 1 + (i + 1) % 16) for i in range(16)]); uv0 = P.data.uv_layers.active.data; u0 = np.array([uv0[i].uv for i in range(0, len(uv0), 7)]).mean(0); q = me.uv_layers.new(name=P.data.uv_layers.active.name); q.data.foreach_set('uv', np.array([(u0[0] + .01 * V[l.vertex_index][0], u0[1] + .01 * V[l.vertex_index][1]) for l in me.loops], np.float32).ravel()); me.materials.append(P.data.materials[0]); so = bpy.data.objects.new('soil', me); bpy.context.scene.collection.objects.link(so)
ms = [L, P, G['pot'], G['stem'], so]; [print('X', o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), len(o.data.uv_layers)) for o in ms]
for o in ms: o.data.uv_layers.active.name = 'UVMap'
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = L; bpy.ops.object.join()
for o in new:
    try: o != L and o.name in bpy.data.objects and bpy.data.objects.remove(o, do_unlink=True)
    except ReferenceError: pass
b = bpy.data.objects.get('potted_plant_01'); M0 = [m for m in b.data.materials]; print('X 옛 재질', [m.name for m in M0], [m.name for m in L.data.materials]); old_ = b.data; bpy.data.objects.remove(b, do_unlink=True); bpy.data.meshes.remove(old_)
v = np.array([p.co for p in L.data.vertices]); lo, hi = v.min(0), v.max(0); L.data.transform(Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))); L.name = L.data.name = 'potted_plant_01'; L.data.polygons.foreach_set('use_smooth', [True] * len(L.data.polygons)); print('X 끝', sum(len(p.vertices) - 2 for p in L.data.polygons), (hi - lo).round(2))
bpy.ops.wm.save_as_mainfile(filepath=out)
