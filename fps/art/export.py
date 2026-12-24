"""블렌더 모형 → 웹용 숫자. python export.py 모델_uv.blend 출력.json
좌표를 게임용으로 돌린다: 앞은 -z, 위는 y, 오른쪽은 x, 단위 m"""
import bpy, sys, json, gzip, base64, numpy as np
bpy.ops.wm.open_mainfile(filepath=sys.argv[1]); out = {}; A = []; off = 0


def put(a):
    global off
    b = a.tobytes(); pad = (4 - len(b) % 4) % 4; A.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]


for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; me.calc_loop_triangles(); n = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); li = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', li); nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); uv = np.zeros((n, 2), np.float32)
    if me.uv_layers: q = np.empty(n * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', q); uv = q.reshape(-1, 2) * [1, -1] + [0, 1]
    if me.uv_layers and o.name != 'GEO-case': me.calc_tangents(); tg = np.empty(n * 3, np.float32); me.loops.foreach_get('tangent', tg); sg = np.empty(n, np.float32); me.loops.foreach_get('bitangent_sign', sg); tg = np.concatenate([tg.reshape(-1, 3), sg[:, None]], 1)
    else: tg = np.tile(np.float32([1, 0, 0, 1]), (n, 1))
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri); pv = np.array(o.get('pivot', [0, 0, 0]), np.float32); names = [m.name[4:] for m in me.materials]; mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi)
    key = np.concatenate([co[li], np.round(nr, 3), np.round(uv, 5), np.round(tg, 2)], 1); u, ix, inv = np.unique(np.round(key, 5), axis=0, return_index=True, return_inverse=True); p = co[li][ix] - pv; R = lambda v: np.stack([-v[:, 1], v[:, 2], -v[:, 0]], 1); lm = np.zeros(n, np.int32); lm[tri.reshape(-1, 3)] = mi[:, None]; dn = {'poly': 1, 'rubber': 2, 'anod': 0, 'phos': 3, 'magal': 0, 'optic': 0, 'steel': 4, 'paint': 0, 'brass': 4, 'mirror': 5}; kind = np.array([dn.get(q, 0) for q in names] or [0])
    P = R(p) * .001; lo, hi = P.min(0), P.max(0); k = (hi - lo).max(); T = R(tg[ix][:, :3]); enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16); idx = inv.reshape(-1)[tri]; idx = idx.astype(np.uint16 if len(u) < 65536 else np.uint32); d = dict(v=len(u), i=len(idx), lo=lo.round(6).tolist(), k=float(k), pivot=(R(pv[None])[0] * .001).round(6).tolist(), atlas=o.get('atlas', 'A'), w=idx.dtype.itemsize)
    d['p'] = put(np.round((P - lo) / k * 65535).astype(np.uint16)); d['n'] = put(enc(R(nr[ix]))); d['t'] = put(np.concatenate([enc(T), enc(tg[ix][:, 3:])], 1)); d['uv'] = put(np.round(np.clip(uv[ix], 0, 1) * 65535).astype(np.uint16)); d['kind'] = put(kind[lm[ix]].astype(np.uint8)); d['ix'] = put(idx); out[o.name[4:]] = d; print(o.name, d['v'], '점', d['i'] // 3, '삼각형')
raw = b''.join(A); json.dump(dict(about='소총 모형. gz 는 숫자 배열을 gzip 으로 줄인 것 (js/gun.js 가 읽는다)', mesh=out, gz=base64.b64encode(gzip.compress(raw, 9)).decode()), open(sys.argv[2], 'w')); import os; print(os.path.getsize(sys.argv[2]) // 1024, 'KB')
