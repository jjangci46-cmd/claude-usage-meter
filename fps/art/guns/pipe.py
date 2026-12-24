"""총 하나를 부품째로 만들고, 펼치고, 굽고, 내보낸다. 규격은 SPEC.md
python pipe.py build m4            모형 → $W/m4.blend
python pipe.py show m4 이름 각도,각도 [슬롯=부품 ...]   시험 그림 $W/m4_이름_각도.png (환경 N 표본수, FIN=1 이면 구운 재질과 같은 계산 재질로)
python pipe.py uv m4
python pipe.py bake m4 base|orm|normal 4096
python pipe.py export m4 ; python pipe.py pack m4"""
import sys, os, json, gzip, base64, importlib, numpy as np; from math import radians
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(A, 'guns'), A]; ROOT = os.path.dirname(A); W = os.environ.get('W', '/tmp/claude-0/s/027124233555/scratchpad/guns'); os.makedirs(W, exist_ok=True); cmd, gid = sys.argv[1:3]
import bpy; from mathutils import Vector, Matrix
SKIP = ('rounds',)                                                                                 # 그림을 따로 굽지 않는 부품


def info(): return importlib.import_module(gid)
def split(o): return o.name[4:].split('.')[0].split('|') if o.name.startswith('GEO-') and '|' in o.name else None
def parts(): return [o for o in bpy.data.objects if o.type == 'MESH' and split(o)]


def build():
    from kit import reset, group, mat
    M = info(); reset(); n = 0
    for mod, P in M.build().items():
        for part, L in P.items():
            pv = (0, 0, 0)
            if isinstance(L, tuple): L, pv = L
            if not L: print('빈 부품', mod, part); continue
            o = group(f'{mod}|{part}', L, pv); o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); n += k; b = np.array(o.bound_box); print(f'{mod}|{part}'.ljust(22), str(k).rjust(7), '삼각형  m', (-b[:, 0].max()).round(1), '~', (-b[:, 0].min()).round(1), ' y', b[:, 1].min().round(1), '~', b[:, 1].max().round(1), ' z', b[:, 2].min().round(1), '~', b[:, 2].max().round(1), flush=True)
    print('합계', n); bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{gid}.blend')


def pick(extra=()):
    """기본 조합 + 고른 부품만 보이게"""
    D = dict(getattr(info(), 'DEFAULT', {})); D.update(dict(e.split('=') for e in extra)); K = {k if not v else f'{k}/{v}' for k, v in D.items()} | {'body'}
    for o in parts(): o.hide_render = split(o)[0] not in K or split(o)[1] in SKIP; o.hide_set(o.hide_render)
    return K


def show():
    name, views = sys.argv[3], sys.argv[4].split(','); bpy.ops.wm.open_mainfile(filepath=f'{W}/{gid}.blend'); sc = bpy.context.scene; K = pick(sys.argv[5:]); sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('N', 10)); sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(os.environ.get('EX', .4))
    from bake import P as MP, shade
    if os.environ.get('FIN'):
        bpy.data.images.new('bake', 8, 8)
        for q in list(bpy.data.materials):
            if not q.name.startswith('MAT-'): continue
            n = q.name[4:].split('.')[0]; b, m, r, *_ = MP[n]; q.use_nodes = True; shade(n, 'base', gid) if q.name == 'MAT-' + n else None; nt = q.node_tree; e = [x for x in nt.nodes if x.type == 'EMISSION'][0]; c = e.inputs[0].links[0].from_socket; pb = nt.nodes.new('ShaderNodeBsdfPrincipled'); pb.inputs['Metallic'].default_value = m; pb.inputs['Roughness'].default_value = r; nt.links.new(c, pb.inputs['Base Color']); nt.links.new(pb.outputs[0], [x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL'][0].inputs[0])
    else:
        for q in bpy.data.materials:
            if q.name.startswith('MAT-'): b, m, r, *_ = MP[q.name[4:].split('.')[0]]; q.use_nodes = True; p = q.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*[v * 1.15 for v in b], 1); p.inputs['Metallic'].default_value = m; p.inputs['Roughness'].default_value = r
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; h = f'{os.path.dirname(W)}/hdr_studio.f32'; a = np.fromfile(h, np.float32); X = int((len(a) / 3 * 2) ** .5); a = a.reshape(X // 2, X, 3); im = bpy.data.images.new('h', X, X // 2, float_buffer=True); im.pixels.foreach_set(np.concatenate([a, np.ones((X // 2, X, 1), np.float32)], 2).ravel()); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = im; bg = nt.nodes['Background']; nt.links.new(e.outputs[0], bg.inputs[0]); lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader'); b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (.62, .63, .64, 1); nt.links.new(lp.outputs[0], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(b2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
    B = np.array([o.matrix_world @ Vector(c) for o in parts() if not o.hide_render for c in o.bound_box]); lo, hi = B.min(0), B.max(0); c = (lo + hi) / 2; L = max(hi - lo); cam = bpy.data.objects.new('CAM', bpy.data.cameras.new('CAM')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = 1; cam.data.clip_end = 90000
    # 이름: 보는 방향, 크기. side 오른쪽 옆, left 왼쪽 옆, q/ql 비스듬히, rear 뒤에서, top 위, front 앞, 그리고 z:m,y,z,거리,방위,높이 로 확대
    V = dict(side=(-90, 0, 1), left=(90, 0, 1), q=(-50, 18, 0), ql=(50, 18, 0), rear=(-155, 24, 0), rearl=(155, 24, 0), top=(0, 90, 1), front=(0, 4, 1), under=(-60, -30, 0))
    for v in views:
        if v.startswith('z:'): m, y, z, dist, az, el = map(float, v[2:].split('/')); t = Vector((-m, y, z)); orth = 0; tag = 'zoom' + str(views.index(v))
        else: az, el, orth = V[v]; t = Vector(c); dist = L * 1.18; tag = v
        az_, el_ = radians(az), radians(el); d = Vector((np.cos(az_) * np.cos(el_), np.sin(az_) * np.cos(el_), np.sin(el_))); cam.location = t + d * (dist if not orth else L * 3); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler() if v != 'top' else (0, 0, 0); cam.data.type = 'ORTHO' if orth else 'PERSP'; cam.data.ortho_scale = L * 1.06; cam.data.angle = radians(38); sc.render.resolution_x, sc.render.resolution_y = (1500, max(420, int(1500 * (hi[2] - lo[2]) / L * 1.15))) if orth and v in ('side', 'left') else (1300, 800); sc.render.filepath = f'{W}/{gid}_{name}_{tag}.png'; bpy.ops.render.render(write_still=True)


def weigh(L):
    """눈앞에 오는 몸통에 그림을 더 주고, 어깨 뒤의 개머리판에는 덜 준다"""
    if gid in ('mp5', 'ak') and not os.environ.get('WGT') or getattr(info(), 'ATTACH', False): return
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in L: k = dict(body=1.35, iron=1.25, front=.85, mag=.72, stock=.5).get(split(o)[0].split('/')[0], 1.); d = o.data.uv_layers[0].data; q = np.empty(len(d) * 2, np.float32); d.foreach_get('uv', q); d.foreach_set('uv', q * k)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.select_all(action='SELECT')


def uv():
    from kit import apply
    bpy.ops.wm.open_mainfile(filepath=f'{W}/{gid}.blend'); L = [o for o in parts() if split(o)[1] not in SKIP]
    for o in L:
        q = o.modifiers.new('t', 'TRIANGULATE'); q.quad_method = q.ngon_method = 'BEAUTY'
        if hasattr(q, 'keep_custom_normals'): q.keep_custom_normals = True
        apply(o); d = o.data; bad = [p.index for p in d.polygons if p.area < 1e-2 and p.area < 2e-6 * max((d.vertices[a].co - d.vertices[b].co).length_squared for a, b in p.edge_keys)]                    # 넓이 없는 조각 하나가 그림 전체를 차지하는 일을 막는다
        if bad: import bmesh; b = bmesh.new(); b.from_mesh(d); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in bad], context='FACES_ONLY'); b.to_mesh(d); b.free(); print('  없앤 조각', o.name, len(bad))
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT'); [(o.hide_set(False), o.select_set(True)) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(float(os.environ.get('ANG', 58))), island_margin=.0006, area_weight=.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); weigh(L); bpy.ops.uv.pack_islands(rotate=True, margin=float(os.environ.get('MG', .0011)), shape_method=os.environ.get('SHAPE', 'CONVEX')); bpy.ops.object.mode_set(mode='OBJECT'); ar = sum(p.area for o in L for p in o.data.polygons); u = 0
    for o in L: d = o.data; q = np.empty(len(d.loops) * 2, np.float32); d.uv_layers[0].data.foreach_get('uv', q); q = q.reshape(-1, 2); d.calc_loop_triangles(); t = np.array([list(x.loops) for x in d.loop_triangles]); a, c, e = q[t[:, 0]], q[t[:, 1]], q[t[:, 2]]; u += np.abs((c[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (c[:, 1] - a[:, 1]) * (e[:, 0] - a[:, 0])).sum() / 2
    print(gid, '넓이 mm2', round(ar), '채움', round(float(u), 2), '4096일 때 mm 당 칸', round(4096 * (u / ar) ** .5, 2)); bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{gid}_uv.blend')


def bake():
    """부품끼리는 서로 가리지 않게, 부품 하나씩 굽는다"""
    from bake import shade
    what, size = sys.argv[3], int(sys.argv[4]); bpy.ops.wm.open_mainfile(filepath=f'{W}/{gid}_uv.blend'); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = int(os.environ.get('N', 6 if what != 'normal' else 3)); sc.cycles.use_denoising = False; im = bpy.data.images.new('bake', size, size, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; [shade(q.name[4:].split('.')[0], what, gid) for q in list(bpy.data.materials) if q.name.startswith('MAT-') and '.' not in q.name]; mods = {}
    for o in parts():
        if split(o)[1] not in SKIP: mods.setdefault(split(o)[0], []).append(o)
    first = True
    for k, L in mods.items():
        for o in parts(): o.hide_render = o not in L; o.hide_set(False)
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.bake(type='NORMAL' if what == 'normal' else 'EMIT', margin=10, use_clear=first); first = False
    a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{W}/{gid}_{what}.npy', a.reshape(size, size, 4)[::-1, :, :3].astype(np.float16)); print(gid, what, a.reshape(-1, 4)[:, :3].mean(0).round(3), flush=True)


C = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float); KIND = {'poly': 1, 'polytex': 1, 'checker': 1, 'tan': 1, 'tantex': 1, 'od': 1, 'rubber': 2, 'phos': 3, 'blued': 3, 'steel': 4, 'stainless': 4, 'brass': 4, 'mirror': 5, 'wood': 6, 'wooddark': 6}
def export():
    from kit import apply
    M = info(); bpy.ops.wm.open_mainfile(filepath=f'{W}/{gid}_uv.blend'); buf, off = [], 0
    def put(a):
        nonlocal off
        b = a.tobytes(); pad = (4 - len(b) % 4) % 4; buf.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]
    enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16)
    def mesh(o, tang=True):
        me = o.data; me.calc_loop_triangles(); n = len(me.loops); g = lambda k, m, src=me.loops, t=np.float32: (lambda q: (src.foreach_get(k, q), q.reshape(-1, m) if m > 1 else q)[1])(np.empty(n * m, t)); li = g('vertex_index', 1, t=np.int32); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = g('vector', 3, me.corner_normals); uv = g('uv', 2, me.uv_layers[0].data) if me.uv_layers else np.zeros((n, 2), np.float32); tg = np.tile(np.float32([1, 0, 0, 1]), (n, 1))
        if me.uv_layers and tang: me.calc_tangents(); tg = np.concatenate([g('tangent', 3), g('bitangent_sign', 1)[:, None]], 1)
        tri = np.array([t.loops for t in me.loop_triangles], np.int32).ravel(); mi = np.array([t.material_index for t in me.loop_triangles]); kn = np.array([KIND.get(m.name[4:].split('.')[0], 0) for m in me.materials] or [0]); lm = np.zeros(n, np.int32); lm[tri.reshape(-1, 3)] = kn[mi][:, None]; pv = np.array(o.get('pivot', [0, 0, 0]), np.float32); q = lambda a, d: np.round(a, d)
        key = np.concatenate([q(co[li], 4), q(nr, 3 if tang else 1), q(uv, 5), q(tg, 2) if tang else tg * 0, lm[:, None]], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); P = (co[li][ix] - pv) @ C.T * .001; lo = P.min(0); k = float((P.max(0) - lo).max()) or 1.; idx = inv.reshape(-1)[tri].astype(np.uint16 if len(u) < 65536 else np.uint32); r = dict(v=len(u), i=len(idx), lo=lo.round(6).tolist(), k=k, pivot=(pv @ C.T * .001).round(6).tolist(), w=idx.dtype.itemsize, p=put(np.round((P - lo) / k * 65535).astype(np.uint16)), n=put(enc(nr[ix] @ C.T)), uv=put(np.round(np.clip(uv[ix] * [1, -1] + [0, 1], 0, 1) * 65535).astype(np.uint16)), ix=put(idx))
        if tang: r['t'] = put(np.concatenate([enc(tg[ix][:, :3] @ C.T), enc(tg[ix][:, 3:])], 1)); r['kind'] = put(lm[ix].astype(np.uint8))
        return r
    G = {}; tot = 0
    for o in sorted(parts(), key=lambda o: o.name): k = '|'.join(split(o)); G[k] = mesh(o); tot += G[k]['i'] // 3
    # 적이 들거나 그림자를 드리울 때 쓰는 가벼운 총
    if getattr(M, 'DEFAULT', None) is not None and not getattr(M, 'ATTACH', False):
        K = pick(); L = [o for o in parts() if not o.hide_render]; bpy.ops.object.select_all(action='DESELECT')
        for o in L: o.select_set(True)
        bpy.context.view_layer.objects.active = L[0]; bpy.ops.object.join() if len(L) > 1 else None; o = L[0]; o['pivot'] = [0, 0, 0]; t = sum(len(p.vertices) - 2 for p in o.data.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, 7500 / t); m.delimit = {'UV'}; apply(o); lo = mesh(o, False)
    else: lo = None
    S = {k: ([float(x) for x in ((-np.array([-v[0], v[1], v[2]]) * [1, 0, 0] * 0) if False else (np.array([-v[0], v[1], v[2]]) @ C.T * .001))] + [float(x) for x in v[3:]]) for k, v in getattr(M, 'SOCKETS', {}).items()}; out = dict(id=gid, name=getattr(M, 'NAME', gid), default=getattr(M, 'DEFAULT', {}), sockets=S, mesh=G, lo=lo, gz=base64.b64encode(gzip.compress(b''.join(buf), 9)).decode()); os.makedirs(f'{ROOT}/data/w', exist_ok=True); json.dump(out, open(f'{ROOT}/data/w/{gid}.json', 'w'))
    if lo:                                                                                         # 적이 드는 총은 이 작은 파일만 읽는다
        m = {k: v for k, v in lo.items()}; raw = b''.join(buf); nb, o2 = [], 0
        for k in ('p', 'n', 'uv', 'ix'): o, n = lo[k]; sz = n * (4 if k == 'ix' and lo['w'] == 4 else 2); b = raw[o:o + sz]; m[k] = [o2, n]; b += b'\0' * ((4 - len(b) % 4) % 4); nb.append(b); o2 += len(b)
        json.dump(dict(id=gid, sockets=S, default=out['default'], lo=m, gz=base64.b64encode(gzip.compress(b''.join(nb), 9)).decode()), open(f'{ROOT}/data/w/{gid}_lo.json', 'w'))
    print(gid, '부품', len(G), '삼각형', tot, '가벼운 총', lo and lo['i'] // 3, os.path.getsize(f'{ROOT}/data/w/{gid}.json') // 1024, 'KB')


def pack():
    from PIL import Image
    q = int(os.environ.get('Q', 86)); r = np.random.RandomState(1); os.makedirs(f'{ROOT}/data/w', exist_ok=True)
    for w in ('base', 'orm', 'normal'):
        a = np.load(f'{W}/{gid}_{w}.npy').astype(np.float32); s = a.shape[0]
        if w != 'base' and s > 2048: a = a.reshape(s // 2, 2, s // 2, 2, 3).mean((1, 3))
        a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055) if w == 'base' else a; d = (r.rand(*a.shape[:2], 1) - .5) if w != 'normal' else 0; f = f'{ROOT}/data/w/{gid}_{w}.webp'; Image.fromarray((np.clip(a, 0, 1) * 255 + d + .5).clip(0, 255).astype(np.uint8)).save(f, quality=q + (5 if w == 'normal' else 0), method=5); print(gid, w, a.shape[0], os.path.getsize(f) // 1024, 'KB'); im = Image.open(f).convert('RGB').resize((1024, 1024), Image.LANCZOS); gid in ('attach', 'nades', 'g17', 'm1911', 'deagle') or im.save(f'{ROOT}/data/w/{gid}_lo_{w}.webp', quality=82, method=5)


dict(build=build, show=show, uv=uv, bake=bake, export=export, pack=pack)[cmd]()
