"""무대의 간접광을 굽는다. 햇빛 직접광은 게임이 실시간으로 그리므로 뺀다. python stagebake.py 맵.blend 폴더 (arch|props|probe) (ind|dir) 표본수 (day|night). 빛 지도 크기는 SIZE"""
import bpy, sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import light
path, out, what, kind, N = sys.argv[1:6]; night = sys.argv[6:] == ['night']; tag = '_n' if night else ''; bpy.ops.wm.open_mainfile(filepath=path); light.SOFT = what == 'probe'; sun, L = light.setup(night); sc = bpy.context.scene; sc.cycles.samples = int(N); sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
b = sc.render.bake; b.use_pass_direct = kind == 'dir'; b.use_pass_indirect = kind == 'ind'; b.use_pass_color = False; b.margin = 2; b.use_clear = True; sun.hide_render = kind == 'dir'; flt = {'DIRECT'} if kind == 'dir' else {'INDIRECT'}; arch = bpy.data.objects['GEO-arch'] if 'GEO-arch' in bpy.data.objects else bpy.data.objects['arch']; size = int(os.environ.get('SIZE', 2048))
# 유리는 빛을 막지 않게 뺀다
if True:
    import bmesh
    bm = bmesh.new(); bm.from_mesh(arch.data); g = [i for i, m in enumerate(arch.data.materials) if m.name[4:] in ('glass', 'skyglass')]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in g], context='FACES'); bm.to_mesh(arch.data); bm.free()
sel = lambda O: (bpy.ops.object.select_all(action='DESELECT'), [o.select_set(True) for o in O], setattr(bpy.context.view_layer.objects, 'active', O[0]))
if what == 'arch':
    I = bpy.data.images.new('lm', size, size, float_buffer=True, alpha=True); I.colorspace_settings.name = 'Non-Color'; arch.data.uv_layers['LM'].active = True; arch.data.uv_layers['LM'].active_render = True
    for m in arch.data.materials: n = m.node_tree; t = n.nodes.new('ShaderNodeTexImage'); t.image = I; n.nodes.active = t
    sel([arch]); bpy.ops.object.bake(type='DIFFUSE', pass_filter=flt, margin=2, use_clear=True); a = np.empty(size * size * 4, np.float32); I.pixels.foreach_get(a); a = a.reshape(size, size, 4); np.save(f'{out}/lm_{kind}{tag}.npy', a); print('빛 지도', kind, a[..., :3][a[..., 3] > .5].mean(0).round(3), a[..., :3].max().round(2))
elif what == 'props':
    O = sorted([o for o in bpy.data.objects if o.name[0] == 'P' and o.name[1:4].isdigit()], key=lambda o: o.name); R = {}
    # 하나로 합쳐 한 번에 굽는다. 점마다 어느 소품의 몇 번째 점인지 적어 두었다가 되돌린다
    for k, o in enumerate(O):
        o.data = o.data.copy(); [o.data.color_attributes.remove(c) for c in list(o.data.color_attributes)]; n = len(o.data.vertices); a = o.data.attributes.new('oid', 'INT', 'POINT'); a.data.foreach_set('value', np.full(n, k, np.int32)); a = o.data.attributes.new('vid', 'INT', 'POINT'); a.data.foreach_set('value', np.arange(n, dtype=np.int32))
    N_ = [(o.name, len(o.data.vertices)) for o in O]; sel(O); bpy.ops.object.join(); o = O[0]; c = o.data.color_attributes.new('b', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = c; o.data.attributes.active_color_name = 'b'; print('합침', len(o.data.vertices), flush=True)
    sc.render.bake.target = 'VERTEX_COLORS'; sel([o]); bpy.ops.object.bake(type='DIFFUSE', pass_filter=flt, target='VERTEX_COLORS', use_clear=True); n = len(o.data.vertices); a = np.empty(n * 4, np.float32); o.data.color_attributes['b'].data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3]; oi, vi = np.empty(n, np.int32), np.empty(n, np.int32); o.data.attributes['oid'].data.foreach_get('value', oi); o.data.attributes['vid'].data.foreach_get('value', vi)
    for k, (nm, m) in enumerate(N_): R[nm] = np.zeros((m, 3), np.float32); q = oi == k; R[nm][vi[q]] = a[q]
    np.savez(f'{out}/props_{kind}{tag}.npz', **R); print('소품', kind, len(R), np.mean([v.mean() for v in R.values()]).round(3))
else:
    G = [[x, y, z] for z in (.5, 1.6, 3.4) for y in np.arange(1.5, 46, 2.5) for x in np.arange(-12., 12.1, 3.)] if sc.get('map', 'warehouse') == 'warehouse' else [[x, y, z] for z in (.5, 1.7, 3.6, 5.2) for y in np.arange(1.2, 79.1, 2.6) for x in np.arange(-39., 39.1, 2.6)] if sc['map'] == 'village' else [[x, y, z] for z in (.5, 1.7, 3.6) for y in np.arange(1.5, 95.1, 2.6) for x in np.arange(-42.6, 42.7, 2.84)]; D = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]; V, Fs = [], []
    for p in G:
        for d in D: d = np.array(d, float); s = np.array([0, 0, 1.]) if abs(d[2]) < .5 else np.array([1., 0, 0]); t = np.cross(d, s); c = np.array(p) + d * .02; k = len(V); V += [tuple(c + (s * i + t * j) * .015) for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; q = [k, k + 1, k + 2, k + 3]; n = np.cross(np.array(V[k + 1]) - V[k], np.array(V[k + 2]) - V[k]); Fs.append(q if n @ d > 0 else q[::-1])
    me = bpy.data.meshes.new('pr'); me.from_pydata(V, [], Fs); o = bpy.data.objects.new('probe', me); sc.collection.objects.link(o); m = bpy.data.materials.new('pm'); m.use_nodes = True; me.materials.append(m); c = me.color_attributes.new('b', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = c; sc.render.bake.target = 'VERTEX_COLORS'; sel([o]); bpy.ops.object.bake(type='DIFFUSE', pass_filter=flt, target='VERTEX_COLORS', use_clear=True); a = np.empty(len(V) * 4, np.float32); c.data.foreach_get('color', a); a = a.reshape(-1, 6, 4, 4)[..., :3].mean(2); np.savez(f'{out}/probe_{kind}{tag}.npz', a=a, g=np.array(G)); print('측정점', kind, a.shape, a.mean().round(3))
