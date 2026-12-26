"""세간의 점마다 받는 빛을 굽는다(블렌더 Cycles). 해의 직접광은 게임이 그리므로 뺀다. python bake.py 맵 작업폴더 표본수 (day|night)...
점 자리에 바로 대고 구우면 닿은 면에 묻혀 까매지므로, 점마다 면 가운데 쪽으로 조금 옮기고 4mm 띄운 작은 세모에 굽는다.
작업폴더에 맵_was.npz(지난번에 구운 점)가 있으면 자리와 방향이 그대로인 점은 지난 빛을 쓰고 새 점만 굽는다. 모두 다시 구우려면 FULL=1"""
import sys, os, json, bpy, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/..']; import light; from mapio import *; from PIL import Image
name, W, N = sys.argv[1], sys.argv[2], int(sys.argv[3]); Zr = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); d = np.load(f'{W}/{name}.npz'); m = Map(name); m.hide = json.load(open(f'{W}/{name}_box.json'))['hide']; m.cut(json.load(open(f'{W}/{name}_box.json')).get('cut', []))
def mesh(n, P, I, mi=None, MS=()):
    me = bpy.data.meshes.new(n); me.vertices.add(len(P)); me.vertices.foreach_set('co', (P @ Zr.T).astype(np.float32).ravel()); me.loops.add(len(I) * 3); me.loops.foreach_set('vertex_index', I.astype(np.int32).ravel()); me.polygons.add(len(I)); me.polygons.foreach_set('loop_start', np.arange(len(I), dtype=np.int32) * 3); mi is not None and me.polygons.foreach_set('material_index', mi.astype(np.int32)); me.update(calc_edges=True); [me.materials.append(q) for q in MS]; o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
def diff(n, c): q = bpy.data.materials.new(n); q.use_nodes = True; t = q.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); b = t.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (*c, 1) if c is not None else (1, 1, 1, 1); t.links.new(b.outputs[0], o.inputs[0]); return q, b, t
def buried(e, n, K=10):
    """벽이나 바닥 속에 묻혀 빛을 잴 수 없는 점: 쏜 빛의 절반이 벽의 뒷면에 닿는다"""
    k = ~np.isin(m.mat, SOFT + ('hid',)); I = m.I[k]; T = m.P[I]; g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); g /= np.linalg.norm(g, axis=1)[:, None] + 1e-15; g = np.where(((g * m.N[I[:, 0]]).sum(1) < 0)[:, None], -g, g); R = Rays(m.P, I); rs = np.random.RandomState(3); w = np.zeros(len(e)); up = np.where(np.abs(n[:, 1:2]) < .9, [[0, 1., 0]], [[1., 0, 0]]); tx = np.cross(up, n); tx /= np.linalg.norm(tx, axis=1)[:, None] + 1e-12; ty = np.cross(n, tx)
    for i in range(K): r1 = (i + rs.rand(len(e))) / K; r2 = rs.rand(len(e)) * 6.2832; q = np.sqrt(r1); dr = tx * (q * np.cos(r2))[:, None] + ty * (q * np.sin(r2))[:, None] + n * np.sqrt(1 - r1)[:, None]; dist, h = R.cast(e, dr); w += (dist < 3) & (h >= 0) & ((g[np.maximum(h, 0)] * dr).sum(1) > .05)
    return w >= K * .5
def reuse(t):
    """(다시 구울 점, 지난 빛)"""
    f, g = f'{W}/{name}_was.npz', f'{W}/{name}_{t}.npy'; n = len(d['P']); no = np.ones(n, bool), None
    if os.environ.get('FULL') or not (os.path.exists(f) and os.path.exists(g)): return no
    o, L = np.load(f), np.load(g)
    if len(o['P']) != len(L): return no
    key = lambda q: [(*a, *b) for a, b in zip(np.round(q['P'] * 1000).astype(int).tolist(), np.round(q['N'] * 40).astype(int).tolist())]; D = dict(zip(key(o), range(len(L)))); j = np.array([D.get(k, -1) for k in key(d)]); print(name, t, '새 점', int((j < 0).sum()), '/', n, flush=True); return j < 0, np.where((j < 0)[:, None], 0, L[j])
for night in [t == 'night' for t in sys.argv[4:]]:
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc['map'] = name; sc['lights'] = json.dumps(m.j['lights']); sc['zones'] = json.dumps(m.j['zones']); names = m.names; un = [n for n in dict.fromkeys(names) if n in light.COL]; ix = {n: i for i, n in enumerate(un)}; [bpy.data.materials.new('ARC-' + n) for n in un]
    keep = np.isin(m.mat, un) & (np.ptp(m.P[m.I], axis=1).max(1) > 1e-5); mesh('GEO-arch', m.P, m.I[keep], np.array([ix.get(n, 0) for n in names])[m.G[keep]], [bpy.data.materials['ARC-' + n] for n in un]); light.SOFT = False; sun, L = light.setup(night)
    if name == 'village' and any(l[0] == 'flood' for l in m.j['lights']): pass
    for n in m.j['props']:                                                                          # 소품은 평균 빛깔로
        P, I, _, _ = m.prop(n, True); h = m.hidden(n); t = m.j['props'][n]['mats'][0][0].get('base'); c = (np.asarray(Image.open(f'{ROOT}/data/stage/{t}.webp').convert('RGB').resize((8, 8))) / 255.) ** 2.2 if t else np.full((1, 1, 3), .3); mt, _, _ = diff('P' + n, c.mean((0, 1))); V, F = [], []; o = 0
        for i, M in enumerate(m.ats(n)):
            if i not in h: V.append(P @ M[:3, :3].T + M[:3, 3]); F.append(I + o); o += len(P)
        if V: mesh('P' + n, np.concatenate(V), np.concatenate(F), None, [mt])
    q, bs, t = diff('fit', None); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'c'; t.links.new(a.outputs[0], bs.inputs[0]); fo = mesh('fit', d['P'], d['I'], None, [q]); ca = fo.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.column_stack([np.clip(d['C'], 0, .85) * .75, np.ones(len(d['C']))]).astype(np.float32).ravel())
    # 받는 세모
    new, was = reuse('night' if night else 'day'); P, Nn, I = d['P'].astype(float), d['N'].astype(float), d['I']; T = P[I]; ce = T.mean(1); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) + 1e-9; s = np.zeros_like(P); w = np.zeros(len(P))
    for k in range(3): np.add.at(s, I[:, k], ce * ar[:, None]); np.add.at(w, I[:, k], ar)
    c = s / np.maximum(w, 1e-12)[:, None] - P; l = np.linalg.norm(c, axis=1)[:, None]; sh = np.minimum(l * .22, .15); e = P + c / (l + 1e-9) * sh + Nn * (.004 + .03 * sh); up = np.where(np.abs(Nn[:, 1:2]) < .8, [[0, 1., 0]], [[1., 0, 0]]); u = np.cross(up, Nn); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; v = np.cross(Nn, u); bad = buried(e, Nn); new = new | bad | ((l[:, 0] * .22 > .035) & bool(os.environ.get('WIDE'))); r = .0015; Q = np.stack([e + u * r, e - u * r * .5 + v * r * .87, e - u * r * .5 - v * r * .87], 1)[new].reshape(-1, 3); po = mesh('probe', Q, np.arange(len(Q)).reshape(-1, 3), None, [diff('w', (1, 1, 1))[0]])
    for k in ('visible_diffuse', 'visible_shadow', 'visible_glossy', 'visible_transmission'): setattr(po, k, False)
    cc = po.data.color_attributes.new('b', 'FLOAT_COLOR', 'POINT'); po.data.color_attributes.active_color = cc; sc.cycles.samples = N; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('TH', 2)); bk = sc.render.bake; bk.use_pass_color = False; bk.target = 'VERTEX_COLORS'; bpy.ops.object.select_all(action='DESELECT'); po.select_set(True); bpy.context.view_layer.objects.active = po; tot = 0
    for kind in ('dir', 'ind'):
        bk.use_pass_direct = kind == 'dir'; bk.use_pass_indirect = kind == 'ind'; sun.hide_render = kind == 'dir'; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT'} if kind == 'dir' else {'INDIRECT'}, target='VERTEX_COLORS', use_clear=True); a = np.empty(len(Q) * 4, np.float32); cc.data.foreach_get('color', a); a = a.reshape(-1, 3, 4)[..., :3].mean(1); tot = tot + a; print(name, 'night' if night else 'day', kind, a.mean().round(4), flush=True)
    if was is not None: z = was.astype(np.float64); z[new] = tot; tot = z
    # 같은 물건 안에서 이웃한 점끼리 조금 섞어 잡티를 던다
    E = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); q = (np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) < .25) & ((Nn[E[:, 0]] * Nn[E[:, 1]]).sum(1) > .8); E = E[q]
    for _ in range(2): s = tot.copy() * 2; w = np.full(len(P), 2.); np.add.at(s, E[:, 0], tot[E[:, 1]]); np.add.at(w, E[:, 0], 1); np.add.at(s, E[:, 1], tot[E[:, 0]]); np.add.at(w, E[:, 1], 1); tot = np.where(new[:, None], s / w[:, None], tot)
    # 묻힌 점은 이웃한 성한 점에서 빛을 얻는다
    A2 = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); A2 = np.concatenate([A2, A2[:, ::-1]]); good = ~bad; print(name, '묻힌 점', int(bad.sum()), flush=True)
    for _ in range(8):
        k = good[A2[:, 1]] & ~good[A2[:, 0]]; s = np.zeros_like(P); w = np.zeros(len(P)); np.add.at(s, A2[k, 0], tot[A2[k, 1]]); np.add.at(w, A2[k, 0], 1.); z = w > 0; tot[z] = s[z] / w[z][:, None]; good |= z
        if not k.any(): break
    if (~good).any():
        from scipy.spatial import cKDTree; j = np.where(~bad)[0]; dd, h = cKDTree(np.hstack([P[j], Nn[j] * .5])).query(np.hstack([P, Nn * .5])[~good]); tot[~good] = np.where((dd < .8)[:, None], tot[j][np.minimum(h, len(j) - 1)], tot[~good])
    np.save(f'{W}/{name}_{"night" if night else "day"}.npy', tot.astype(np.float32))
