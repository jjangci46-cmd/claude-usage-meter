"""장갑: 높은 모형의 주름과 재봉선을 낮은 모형의 그림으로 굽고 웹용으로 내보낸다. python glovebake.py 폴더 data폴더 크기"""
import bpy, sys, os, json, gzip, base64, numpy as np; from math import radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import obj, smooth, reset; from PIL import Image
src, out, size = sys.argv[1], sys.argv[2], int(sys.argv[3]); d = np.load(f'{src}/glove_L.npz'); J = {s: json.load(open(f'{src}/glove_{s}.json')) for s in 'LR'}; reset(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 8; sc.cycles.use_denoising = False
lo = obj('low', d['low_V'], [tuple(f) for f in d['low_F']], 'low'); hi = obj('high', d['high_V'], [tuple(f) for f in d['high_F']], 'high'); smooth(lo, 180); smooth(hi, 180); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=radians(66), island_margin=.002); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
K = d['high_K']; a = hi.data.color_attributes.new('k', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([K[:, 1:4], np.ones((len(K), 1))], 1).astype(np.float32).ravel())
def mat(o, kind):
    m = bpy.data.materials.new(kind); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); u = n.nodes.new('ShaderNodeOutputMaterial'); im = n.nodes.new('ShaderNodeTexImage'); im.image = I; n.nodes.active = im; e = n.nodes.new('ShaderNodeEmission')
    if kind == 'mask': q = n.nodes.new('ShaderNodeVertexColor'); q.layer_name = 'k'; n.links.new(q.outputs[0], e.inputs[0])
    if kind == 'ao': q = n.nodes.new('ShaderNodeAmbientOcclusion'); q.samples = 12; q.inputs['Distance'].default_value = 16; q2 = n.nodes.new('ShaderNodeAmbientOcclusion'); q2.samples = 8; q2.inputs['Distance'].default_value = 2.4; c = n.nodes.new('ShaderNodeCombineXYZ'); n.links.new(q.outputs['AO'], c.inputs[0]); n.links.new(q2.outputs['AO'], c.inputs[1]); n.links.new(c.outputs[0], e.inputs[0])
    n.links.new(e.outputs[0], u.inputs[0]); o.data.materials.clear(); o.data.materials.append(m)
R = {}
for kind in ('mask', 'ao', 'normal'):
    I = bpy.data.images.new(kind, size, size, float_buffer=True, alpha=False); I.colorspace_settings.name = 'Non-Color'; mat(hi, kind); mat(lo, 'low_' + kind); bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    bpy.ops.object.bake(type='NORMAL' if kind == 'normal' else 'EMIT', use_selected_to_active=True, cage_extrusion=1.6, max_ray_distance=4.0, margin=8, use_clear=True); q = np.empty(size * size * 4, np.float32); I.pixels.foreach_get(q); R[kind] = q.reshape(size, size, 4)[::-1, :, :3]; print(kind, R[kind].mean((0, 1)).round(3), flush=True)
os.makedirs(f'{out}/glove', exist_ok=True); sv = lambda a, n, q: (Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{out}/glove/{n}.webp', quality=q, method=5), print(n, os.path.getsize(f'{out}/glove/{n}.webp') // 1024, 'KB'))
sv(R['normal'], 'normal', 92); sv(R['mask'], 'mask', 86); sv(np.dstack([R['ao'][..., 0], R['ao'][..., 1], R['mask'][..., 0]]), 'ao', 86)

A = []; off = 0
def put(a):
    global off
    b = a.tobytes(); pad = (4 - len(b) % 4) % 4; A.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]
C = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float); enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16)
def mesh(o, W, ao=None):
    me = o.data; me.calc_loop_triangles(); n = len(me.loops); g = lambda k, m, t=np.float32, c=me.loops: (lambda q: (c.foreach_get(k, q), q.reshape(-1, m) if m > 1 else q)[1])(np.empty(n * m, t)); li = g('vertex_index', 1, np.int32); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); us = np.float32([1, 1]) if uv.max() <= 1 else uv.max(0); me.calc_tangents(); tg = g('tangent', 3); sg = g('bitangent_sign', 1); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri)
    key = np.concatenate([li[:, None], np.round(uv, 5), np.round(sg[:, None])], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = li[ix]; P = co[v] @ C.T * .001; l, k = P.min(0), (P.max(0) - P.min(0)).max(); w = W[v]; b = np.argsort(-w, 1)[:, :4]; bw = np.take_along_axis(w, b, 1); bw /= bw.sum(1, keepdims=True); q = inv.reshape(-1)[tri]
    r = dict(v=len(u), i=len(q), lo=l.round(6).tolist(), k=float(k), us=us.tolist(), w=2 if len(u) < 65536 else 4, p=put(np.round((P - l) / k * 65535).astype(np.uint16)), n=put(enc(nr[ix] @ C.T)), t=put(np.concatenate([enc(tg[ix] @ C.T), enc(sg[ix][:, None])], 1)), uv=put(np.round(np.clip((uv[ix] / us) * [1, -1] + [0, 1], 0, 1) * 65535).astype(np.uint16)), b=put(b.astype(np.uint8)), bw=put(np.round(bw * 255).astype(np.uint8)), ix=put(q.astype(np.uint16 if len(u) < 65536 else np.uint32)))
    if ao is not None: r['ao'] = put(np.round(np.clip(ao[v], 0, 1) * 255).astype(np.uint8))
    print(o.name, r['v'], '점', r['i'] // 3, '삼각형'); return r
G = {'glove': mesh(lo, d['low_W'])}
# 소매: 끝을 장갑에 맞게 오므리고 안쪽 단을 만든다
d2 = np.load(f'{src}/sl_a.npz'); P = d2['SV'].copy(); seg = int(d2['seg']); rings = len(P) // seg; hd = d['head']; fa = hd[0] - hd[1]; fa /= np.linalg.norm(fa); o0 = hd[1] + fa * 33; s = (P - o0) @ fa; ax = o0 + np.outer(s, fa); rad = P - ax; P = ax + rad * (np.interp(s, [0, 8, 34], [.90, .91, 1.]))[:, None]; G0 = P.reshape(rings, seg, 3); c0 = G0[0].mean(0); inn = [c0 + (G0[0] - c0) * k + fa * z for k, z in ((.93, 22), (.95, 12), (.965, 3), (.985, .2))]; Q = np.concatenate([np.stack(inn), G0]); m = len(Q); V = Q.reshape(-1, 3); Fs = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(m - 1) for j in range(seg)]
sl = obj('sleeve', V, Fs, 'sl'); smooth(sl, 180); me = sl.data; ul = me.uv_layers.new(name='UVMap'); ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(1))]); lp = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lp); jj = lp % seg; jj = jj.reshape(-1, 4); jj = np.where((jj.max(1, keepdims=True) == seg - 1) & (jj.min(1, keepdims=True) == 0) & (jj == 0), seg, jj).ravel(); uvs = np.stack([jj / seg * 300., ln[lp // seg]], 1).astype(np.float32); ul.data.foreach_set('uv', uvs.ravel())
q = sl.modifiers.new('t', 'TRIANGULATE'); from kit import apply; apply(sl); nr = np.empty(len(V) * 3, np.float32); me = sl.data; me.vertices.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
from mathutils.bvhtree import BVHTree; from mathutils import Vector
T = BVHTree.FromPolygons([tuple(p) for p in V], Fs); rs = np.random.RandomState(3); D = rs.normal(size=(40, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); ao = np.zeros(len(V))
for i in range(len(V)):
    n_ = nr[i]; e = D + n_ * 1.02; e /= np.linalg.norm(e, axis=1, keepdims=True); p = Vector(V[i] + n_ * .25); ao[i] = np.mean([0. if (h := T.ray_cast(p, Vector(x), 14.))[0] is not None and h[3] < 14 and 1 else 1. for x in e])
print('소매 가림', ao.mean().round(3), ao.min().round(3)); W = np.zeros((len(V), len(J['L']['bones']))); W[:, 0] = 1; G['sleeve'] = mesh(sl, W, ao)
def poses(j):
    h = np.array(j['head']); r = {}
    for k, M in j['pose'].items():
        X = [np.array(m[0]) for m in M]; w = j['bones'].index('wrist'); loc = []
        for i, b in enumerate(j['bones']): L = X[w] if b == 'wrist' else X[w].T @ X[0] if i == 0 else X[j['par'][i]].T @ X[i]; loc.append((C @ L @ C.T).round(5).ravel().tolist())
        r[k] = dict(at=((C @ (X[w] @ h[w] + np.array(M[w][1]))) * .001).round(6).tolist(), loc=loc)
    return r
bo = J['L']['bones']; json.dump(dict(about='장갑과 소매. 인체 바탕은 MakeHuman(CC0)', bones=bo, par=[1 if i == 0 else -1 if b == 'wrist' else p for i, (b, p) in enumerate(zip(bo, J['L']['par']))], head=(np.array(J['L']['head']) @ C.T * .001).round(6).tolist(), pose={s: poses(J[s]) for s in 'LR'}, mesh=G, gz=base64.b64encode(gzip.compress(b''.join(A), 9)).decode()), open(f'{out}/glove.json', 'w')); print(os.path.getsize(f'{out}/glove.json') // 1024, 'KB')
