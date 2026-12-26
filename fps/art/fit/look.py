"""브라우저 없이 놓인 모습을 본다(블렌더 Cycles). python look.py 맵 작업폴더 나올이름 '[[x,y,z,보는x,y,z,화각],...]' — 벽은 평균 빛깔, 세간은 무늬 그대로"""
import sys, os, json, bpy, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']; import light; from mapio import *; from tobl import *; from PIL import Image
name, W, out, cs = sys.argv[1:5]; d = np.load(f'{W}/{name}.npz'); J = json.load(open(f'{W}/{name}_box.json')); m = Map(name); m.hide = J['hide']; m.cut(J.get('cut', [])); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc['map'] = name; sc['lights'] = json.dumps(m.j['lights']); sc['zones'] = json.dumps(m.j['zones']); un = [n for n in dict.fromkeys(m.names) if n in light.COL]; ix = {n: i for i, n in enumerate(un)}; [bpy.data.materials.new('ARC-' + n) for n in un]
def mesh(n, P, I, mi=None, MS=()): me = bpy.data.meshes.new(n); me.vertices.add(len(P)); me.vertices.foreach_set('co', (P @ Z.T).astype(np.float32).ravel()); me.loops.add(len(I) * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(len(I), dtype=np.int32) * 3); mi is not None and me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update(calc_edges=True); [me.materials.append(q) for q in MS]; o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
k = np.isin(m.mat, un) & (np.ptp(m.P[m.I], axis=1).max(1) > 1e-5); mesh('arch', m.P, m.I[k], np.array([ix.get(n, 0) for n in m.names])[m.G[k]], [bpy.data.materials['ARC-' + n] for n in un]); light.SOFT = False; sun, L = light.setup(False)
for n in m.j['props']:
    P, I, _, _ = m.prop(n, True); h = m.hidden(n); t = m.j['props'][n]['mats'][0][0].get('base'); c = (np.asarray(Image.open(f'{ROOT}/data/stage/{t}.webp').convert('RGB').resize((8, 8))) / 255.) ** 2.2 if t else np.full((1, 1, 3), .3); q = bpy.data.materials.new('P'); q.use_nodes = True; q.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (*c.mean((0, 1)), 1); V, F = [], []; o = 0
    for i, M in enumerate(m.ats(n)):
        if i not in h: V.append(P @ M[:3, :3].T + M[:3, 3]); F.append(I + o); o += len(P)
    V and mesh('P' + n, np.concatenate(V), np.concatenate(F), None, [q])
S = np.zeros(len(d['I']), int)
for t, sh, v0, vn, i0, n in J['chunk']: S[i0:i0 + n] = sh
tomesh([dict(P=d['P'].astype(float), N=d['N'].astype(float), U=d['U'], C=d['C'], K=d['K'], I=d['I'][S == q], sheet=q) for q in (0, 1) if (S == q).any()], 'fit', mats(W + '/at')); sc.view_settings.exposure = float(os.environ.get('EX', 1.2))
for i, c in enumerate(json.loads(cs)): cam(c[:3], c[3:6], c[6] * 1.45 if len(c) > 6 else 85); shoot(f'{out}_{i}.jpg', 800, 450, int(os.environ.get('SPP', 10)))
