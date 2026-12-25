"""무대 → 웹. python stageexport.py 맵.blend 구운폴더 받은소품폴더 data폴더 이름 (geo|day|night ...)
geo: data/map/이름.json (모양, 걷는 자리, 칸마다 보이는 소품)   day/night: 이름_day.json + 이름_day.webp (구운 빛)"""
import bpy, sys, os, json, gzip, base64, glob, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import light
path, bk, md, out, name = sys.argv[1:6]; WHAT = sys.argv[6:]; bpy.ops.wm.open_mainfile(filepath=path); [os.makedirs(f'{out}/{d}', exist_ok=True) for d in ('stage', 'map')]; A = []; off = 0; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); LMK = 10. if WHAT != ['night'] else 1.                 # 빛 지도의 가장 밝은 값
def put(a):
    global off
    b = a.tobytes(); pad = (4 - len(b) % 4) % 4; A.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]
enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
def tomap(a): return srgb(np.clip(a / LMK, 0, 1) ** .5)                                             # 제곱근으로 담아 어두운 곳의 단계를 촘촘히 한다. 게임이 다시 제곱한다
def mesh(me, uv2=None, split=True):
    me.calc_loop_triangles(); n = len(me.loops); li = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', li); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); g = lambda i: (lambda q: (me.uv_layers[i].data.foreach_get('uv', q), q.reshape(-1, 2))[1])(np.empty(n * 2, np.float32)); uv = g(0); u2 = g(uv2) if uv2 else np.zeros((n, 2), np.float32); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi)
    key = np.concatenate([np.round(co[li], 4) if uv2 else li[:, None], np.round(nr, 2), np.round(uv, 5), np.round(u2, 6)], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); return co[li[ix]] @ C.T, nr[ix] @ C.T, uv[ix], u2[ix], inv.reshape(-1)[tri], mi, li[ix]
WELD = True                                                                          # 먼 모형: 무늬 이음매에서 갈라진 점을 붙인 다음 줄인다(그대로 줄이면 이음매마다 찢어진다). 다른 맵에 켜려면 모양과 두 빛을 함께 다시 내보낸다
def weld(me):
    import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free(); a = me.attributes.get('custom_normal'); a and me.attributes.remove(a); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=.7)
THIN = dict(potted_plant_01=.5, plastic_crate_02=.55, portable_generator=.5, hand_truck=.45, power_box_01=.7, worn_metal_rack=.5, desk_lamp_arm_01=.6, metal_stool_01=.6, garden_hose_wall_mounted_01=.4, exterior_aircon_unit=.35)      # 가는 살이 많아 많이 줄이면 끊기는 것
def pack(P, N, U, U2, I, extra={}, fine=False):
    lo, k = P.min(0), float((P.max(0) - P.min(0)).max()); ul, uk = U.min(0), float((U.max(0) - U.min(0)).max() or 1); r = dict(v=len(P), lo=lo.round(5).tolist(), k=k, ul=ul.round(5).tolist(), uk=uk, w=2 if len(P) < 65536 else 4, p=put(np.zeros(3, np.uint16) if fine else np.round((P - lo) / k * 65535).astype(np.uint16)), n=put(enc(N)), uv=put(np.round((U - ul) / uk * 65535).astype(np.uint16)), ix=put(I.astype(np.uint16 if len(P) < 65536 else np.uint32)), **extra)
    if U2 is not None: r['u2'] = put(np.round(U2 * 65535).astype(np.uint16))
    if fine: r['pf'] = put(P.astype(np.float32))                                                          # 건물은 자리를 깎지 않고 담는다. 16비트로 깎으면(마을은 7mm) 이음매마다 실틈이 생긴다
    return r
arch = [o for o in bpy.data.objects if o.name in ('arch', 'GEO-arch')][0]; P, N, U, U2, I, mi, _ = mesh(arch.data, 1); T = I.reshape(-1, 3); sec = np.zeros(len(T), np.int64); names = [m.name[4:] for m in arch.data.materials]; U2 = np.stack([U2[:, 0], 1 - U2[:, 1]], 1); gr = []
if 'sec' in arch.data.attributes: a_ = np.empty(len(arch.data.polygons), np.int32); arch.data.attributes['sec'].data.foreach_get('value', a_); pi_ = np.empty(len(T), np.int32); arch.data.loop_triangles.foreach_get('polygon_index', pi_); sec = a_[pi_].astype(np.int64)
od = np.lexsort((sec, mi)); T = T[od]; mi = mi[od]; sec = sec[od]                                      # 재질마다, 실내 맵은 구역마다 한 덩어리
for i, n in enumerate(names):
    for k in np.unique(sec[mi == i]): w = np.nonzero((mi == i) & (sec == k))[0]; gr.append([n, int(w[0] * 3), int(len(w) * 3)] + ([int(k)] if 'sec' in arch.data.attributes else []))
def grain():
    """나무 결을 들보와 기둥의 길이 방향으로 돌린다. timber 그림의 결은 세로(v)인데 긴 면의 무늬는 길이가 u 로 붙어 있다"""
    if 'timber' not in names: return
    t = T[mi == names.index('timber')]; a, b, c = P[t[:, 0]], P[t[:, 1]], P[t[:, 2]]; ua, ub, uc = U[t[:, 0]], U[t[:, 1]], U[t[:, 2]]; e1, e2, d1, d2 = b - a, c - a, ub - ua, uc - ua; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; ok = np.abs(det) > 1e-9
    q = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / np.where(ok, det, 1)[:, None]; q /= np.linalg.norm(q, axis=1)[:, None] + 1e-9; L = np.stack([e1, e2, c - b], 1); n = np.linalg.norm(L, axis=2); k = n.argsort(1)[:, 1]; D = L[np.arange(len(L)), k] / (n[np.arange(len(L)), k][:, None] + 1e-9)
    f = ok & (n[np.arange(len(L)), k] > 1.6 * n.min(1)) & (np.abs((q * D).sum(1)) > .75); v = np.unique(t[f]); U[v] = U[v][:, ::-1]; print('나무 결을 돌린 면', int(f.sum()), '/', len(t))
def normals():
    """한 변이 0 으로 접힌 사각형에서는 꼭짓점 방향이 깨져 그 면만 까맣게 보인다. 면과 어긋난 점을 면의 방향으로 고친다"""
    a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; F = np.cross(b - a, c - a); L = np.linalg.norm(F, axis=1); soft_ = [i for i, n in enumerate(names) if n in ('yfol', 'cloth', 'clothr', 'clothb', 'rug', 'strap') or n.startswith('contain')]; ok = (L > 2e-6) & ~np.isin(mi, soft_); G = F / np.maximum(L, 1e-12)[:, None]; bad = ((N[T] * G[:, None]).sum(2) < .35) & ok[:, None]; v = np.unique(T[bad]); S = np.zeros_like(N, float); f = np.nonzero(ok)[0]
    for k in range(3): np.add.at(S, T[f, k], F[f])
    l = np.linalg.norm(S, axis=1); v = v[l[v] > 1e-9]; N[v] = S[v] / l[v][:, None]; print('방향을 고친 점', len(v))
grain(); normals(); A_ = pack(P, N, U, U2, T.ravel(), dict(groups=gr), fine=True); PA, TA, U2A = P, T, U2; print('건물', A_['v'], '점', len(T), '삼각형', flush=True)
NM = 'glass', 'skyglass', 'ysign', 'yfol', 'ydec'; sc = bpy.context.scene; ZN = json.loads(sc['zones']) if 'zones' in sc else [['hall', -13, 13, 0, 46, 8.4]]; BIG = name != 'warehouse'
def lightmap(tag):
    """네모마다 따로 문질러 알갱이를 없앤다. 옆 네모와 섞이지 않는다"""
    a, b = np.load(f'{bk}/lm_ind{tag}.npy'), np.load(f'{bk}/lm_dir{tag}.npy'); size = a.shape[0]; w = ((a[..., 3] > .5) | (b[..., 3] > .5)).astype(np.float32); ind, dr = np.minimum(a[..., :3], 30), np.minimum(b[..., :3], 60); out_ = np.zeros_like(ind); me = arch.data; uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['LM'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * size
    if 'isl' in me.attributes:                                                                     # 판으로 된 맵: 조각마다가 아니라 판마다 문지른다
        s = np.empty(len(me.polygons), np.int32); me.attributes['isl'].data.foreach_get('value', s); n = np.empty(len(s), np.int32); me.polygons.foreach_get('loop_total', n); L = np.repeat(s, n); od = np.argsort(L, kind='stable'); parts = np.split(od, np.nonzero(np.diff(L[od]))[0] + 1)
    else: parts = [slice(p.loop_start, p.loop_start + p.loop_total) for p in me.polygons]
    for p in parts:
        q = uv[p]; x0, y0 = np.floor(q.min(0) - .6).astype(int); x1, y1 = np.ceil(q.max(0) + .6).astype(int); x0, y0 = max(x0, 0), max(y0, 0); S = (slice(y0, y1), slice(x0, x1)); m = w[S]; out_[S] = soft(ind[S], m, SI, SI * 4.5) + soft(dr[S], m, SD, SD * 8)
    s_ = out_[::-1]; e = tomap(s_) * 255 + np.random.RandomState(1).rand(size, size, 1) - .5; f = f'{out}/map/{name}_{"night" if tag else "day"}.webp'; Image.fromarray(np.clip(e + .5, 0, 255).astype(np.uint8)).save(f, quality=97, method=5); print('빛 지도', os.path.getsize(f) // 1024, 'KB', '최대', out_.max().round(2), '평균', out_[w > 0].mean().round(3))
SI, SD = (3.6, 1.3) if BIG else (1.0, .8)
def soft(a, m, s, c):
    """밝기는 조금, 색은 많이 문지른다. 표본이 적어 생기는 색 얼룩이 사라진다"""
    g = lambda x, q: gaussian_filter(x * m, q, mode='nearest') / np.maximum(gaussian_filter(m, q, mode='nearest'), 1e-3); L = a @ np.array([.3, .6, .1], a.dtype); l = np.maximum(g(L, s), 0); d = np.maximum(g(L, c), 1e-6); return np.stack([g(a[..., i], c) / d * l for i in range(3)], -1)
pr = {}
for o in sorted([o for o in bpy.data.objects if o.name[0] == 'P' and o.name[1:4].isdigit()], key=lambda o: o.name): pr.setdefault(o.name[5:].split('.')[0], []).append(o)
from scipy.spatial import cKDTree as KD
J, LI, ofs = {}, [], 0
for n, O in pr.items():
    me = O[0].data; P, N, U, _, I, mi, li = mesh(me); T = I.reshape(-1, 3); od = np.argsort(mi, kind='stable'); T = T[od]; mi = mi[od]; ms = []
    for i, m in enumerate(me.materials):
        w = np.nonzero(mi == i)[0]
        if not len(w): continue
        t = {}
        for q in m.node_tree.nodes:
            if q.type != 'TEX_IMAGE' or not q.image: continue
            f = os.path.basename(q.image.filepath); k = 'base' if '_diff' in f else 'normal' if '_nor' in f else 'orm' if '_arm' in f else 'emi' if '_emissive' in f else None
            if k: t[k] = f.replace('.jpg', '').replace('_1k', '')
        gm = {x['name']: x for x in json.load(open(f'{md}/{n}/m.gltf'))['materials']}.get(m.name.split('.')[0], {}); pb = gm.get('pbrMetallicRoughness', {}); ms.append([t, int(w[0] * 3), int(len(w) * 3), dict(c=pb.get('baseColorFactor', [1, 1, 1, 1])[:3], m=pb.get('metallicFactor', 1), g=int(m.name.split('.')[0].endswith('_glass')))])
        for k, f in t.items():
            g = f'{out}/stage/{f}.webp'
            if not os.path.exists(g): im = Image.open(f'{md}/{n}/textures/{f}_1k.jpg').convert('RGB'); im.save(g, quality=dict(base=84, normal=88, orm=80, emi=80)[k], method=5)
    U = np.stack([U[:, 0], 1 - U[:, 1]], 1); M = [np.array((C4 := np.block([[C, np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]])) @ np.array(o.matrix_world) @ np.linalg.inv(C4)).round(5).T.ravel().tolist() for o in O]; J[n] = pack(P, N, U, None, T.ravel(), dict(mats=ms, at=sum(M, []), lo_=P.min(0).round(4).tolist(), hi_=P.max(0).round(4).tolist(), row=ofs)); LI.append(([o.name for o in O], li)); ofs += len(P) * len(O)
    if len(T) > 700:                                                                               # 멀리서 쓸 가벼운 모형. 빛은 가장 가까운 원래 점의 것
        q = bpy.data.objects.new('lod', me.copy()); sc.collection.objects.link(q); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = max(THIN.get(n, .16), 400 / len(T)) if WELD else max(.12, 260 / len(T)); WELD and weld(q.data); d.delimit = {'UV'}; dg = bpy.context.evaluated_depsgraph_get(); m2 = bpy.data.meshes.new_from_object(q.evaluated_get(dg)); P2, N2, U2_, _, I2, mi2, li2 = mesh(m2); T2 = I2.reshape(-1, 3); od = np.argsort(mi2, kind='stable'); T2 = T2[od]; mi2 = mi2[od]; g = [next(([int(np.nonzero(mi2 == i)[0][0] * 3), int((mi2 == i).sum() * 3)] for _ in [0] if (mi2 == i).any()), [0, 0]) for i, m in enumerate(me.materials) if (mi == i).any()]; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); near = KD(co.reshape(-1, 3)).query(P2 @ C)[1]; J[n]['lod'] = pack(P2, N2, np.stack([U2_[:, 0], 1 - U2_[:, 1]], 1), None, T2.ravel(), dict(g=g, row=ofs)); LI.append(([o.name for o in O], near)); ofs += len(P2) * len(O); bpy.data.objects.remove(q)
    print(n, len(O), '개', len(P), '점', len(T), '삼각형', J[n].get('lod', {}).get('ix', [0, 0])[1] // 3)

import hashlib; LAY = hashlib.md5(np.round(U2A * 65535).astype(np.uint16).tobytes() + json.dumps([J[n]['at'] for n in J]).encode()).hexdigest()[:12]                                    # 모양과 빛이 같은 판에서 나왔는지 견주는 표시
def lights(tag):
    global A, off
    A = []; off = 0; pi, pd = np.load(f'{bk}/props_ind{tag}.npz'), np.load(f'{bk}/props_dir{tag}.npz'); W = 1024; c = np.concatenate([(pi[o] + pd[o])[li] for O, li in LI for o in O]); h = -(-len(c) // W); c = np.concatenate([c, np.zeros((W * h - len(c), 3))]); e = np.clip(tomap(c) * 255 + .5, 0, 255).astype(np.uint8); J_l = dict(w=W, h=h, d=put(np.concatenate([e, np.full((len(e), 1), 255, np.uint8)], 1)))
    a = np.load(f'{bk}/probe_ind{tag}.npz'); q = a['a'] + np.load(f'{bk}/probe_dir{tag}.npz')['a']; g = a['g']; q = q[:, [0, 1, 4, 5, 3, 2]]                       # 블렌더 ±x ±y ±z → 게임 +x -x +y -y +z -z
    X, Y, Z = np.unique(g[:, 0]), np.unique(g[:, 1]), np.unique(g[:, 2]); q = q.reshape(len(Z), len(Y), len(X), 6, 3); B_ = wall(); hit = inside(g, B_).reshape(len(Z), len(Y), len(X)); own = q.copy(); m = q.mean((3, 4)); bad = (m < (.012 if not tag else .0004)) | hit; print('막힌 측정점', int(bad.sum()), '/', bad.size)
    for _ in range(4):
        b2 = bad.copy()
        for i in np.argwhere(bad):
            i = tuple(i); N_ = [n for n in np.ndindex(3, 3, 3) if n != (1, 1, 1)]; N_ = [tuple(int(a + b - 1) for a, b in zip(i, n)) for n in N_]; N_ = [n for n in N_ if all(0 <= a < b for a, b in zip(n, bad.shape)) and not bad[n]]
            if not hit[i]: N_ = [n for n in N_ if clear(B_, i, n, X, Y, Z)]                                                 # 그냥 어두운 자리(컨테이너 안)는 벽 너머의 밝은 값으로 메우지 않는다
            if N_: q[i] = np.mean([q[n] for n in N_], 0); b2[i] = False
        bad = b2
    q = np.where(bad[..., None, None] & ~hit[..., None, None], own, q); pr_ = dict(x=X.round(3).tolist(), y=Z.round(3).tolist(), z=(-Y).round(3).tolist(), d=put(q.astype(np.float32))); S_ = light.sunof(name, bool(tag)); f = f'{out}/map/{name}_{"night" if tag else "day"}.json'; json.dump(dict(lay=LAY, lmk=LMK, sq=1, sun=[S_.x, S_.z, -S_.y], light=J_l, probe=pr_, gz=base64.b64encode(gzip.compress(b''.join(A), 9)).decode()), open(f, 'w')); print(f, os.path.getsize(f) // 1024, 'KB')
def wall():
    from mathutils.bvhtree import BVHTree
    V, T = tris(arch, [i for i, n in enumerate(names) if n in NM]); return BVHTree.FromPolygons([tuple(v) for v in V], [list(map(int, t)) for t in T])
def clear(B, i, n, X, Y, Z):
    from mathutils import Vector
    a, b = (Vector((float(X[k[2]]), float(Y[k[1]]), float(Z[k[0]]))) for k in (i, n)); d = b - a; return B.ray_cast(a, d.normalized(), d.length)[0] is None
def inside(g, B):
    """기둥이나 짐 속에 파묻힌 측정점"""
    from mathutils import Vector
    r = np.zeros(len(g), bool)
    for i, p in enumerate(g): c, n, _, d = B.find_nearest(Vector(p)); r[i] = d < .05
    return r
# 걸을 수 있는 자리: 10cm 칸마다 가장 가까운 벽·물건까지의 거리와 그 자리의 높이
from scipy.ndimage import distance_transform_edt
x0_, x1_, y0_, y1_ = ZN[0][1:5]; st = .1; ox, oz = (x0_ - .5, y0_ - .5); gx, gz = (270, 470) if not BIG else (int((x1_ - x0_ + 1) / st), int((y1_ - y0_ + 1) / st)); body = np.zeros((gz, gx), bool); top = np.zeros((gz, gx)); gnd = np.zeros((gz, gx)); STEP = .24 if BIG else .1; rs = np.random.RandomState(2)
def stamp(V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; lo, hi = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2]), np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]); k = (hi > .012) & (lo < 1.9); a, b, c = a[k], b[k], c[k]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = np.clip(np.ceil(ar / .0012), 3, 60000).astype(int); i = np.repeat(np.arange(len(a)), n); u, v = rs.rand(2, len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; p = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]; p = p[(p[:, 2] > .012) & (p[:, 2] < 1.86)]; x, z = ((p[:, 0] - ox) / st).astype(int), ((p[:, 1] - oz) / st).astype(int); k = (x >= 0) & (x < gx) & (z >= 0) & (z < gz); x, z, h = x[k], z[k], p[k][:, 2]; low = h < STEP; np.maximum.at(gnd, (z[low], x[low]), h[low]); body[z[~low], x[~low]] = True; np.maximum.at(top, (z[~low], x[~low]), h[~low])
def tris(o, skip=()): me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; return V, np.array([list(t.vertices) for t in me.loop_triangles if t.material_index not in skip])
def flood(seed):
    """높낮이가 있는 맵: 시작 자리에서 걸어 갈 수 있는 곳을 물처럼 번져 찾는다. 칸마다 발 디딜 높이 하나"""
    dz = .05; nz = 146; occ = np.zeros((gz, gx, nz), bool); hi = np.zeros((gz, gx, nz), np.float32); z0 = -.2
    def fill(V, T):
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; k = (np.maximum(np.maximum(a[:, 0], b[:, 0]), c[:, 0]) > ox) & (np.minimum(np.minimum(a[:, 0], b[:, 0]), c[:, 0]) < ox + gx * st) & (np.maximum(np.maximum(a[:, 1], b[:, 1]), c[:, 1]) > oz) & (np.minimum(np.minimum(a[:, 1], b[:, 1]), c[:, 1]) < oz + gz * st); a, b, c = a[k], b[k], c[k]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = np.clip(np.ceil(ar / .0011), 3, 90000).astype(int); i = np.repeat(np.arange(len(a)), n); u, v = rs.rand(2, len(i)).astype(np.float32); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; p = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]; x, z, h = ((p[:, 0] - ox) / st).astype(int), ((p[:, 1] - oz) / st).astype(int), ((p[:, 2] - z0) / dz).astype(int); k = (p[:, 0] >= ox) & (p[:, 1] >= oz) & (x < gx) & (z < gz) & (h >= 0) & (h < nz); x, z, h, q = x[k], z[k], h[k], p[k][:, 2]; occ[z, x, h] = True; np.maximum.at(hi, (z, x, h), q)
    fill(*tris(arch, [i for i, n in enumerate(names) if n in (*NM, 'dark', 'strap')])); oa = occ.copy(); ha = hi.copy(); [fill(*tris(o)) for O in pr.values() for o in O]; cum = np.concatenate([np.zeros((gz, gx, 1), np.uint8), np.cumsum(occ, 2, dtype=np.uint8)], 2); last = np.maximum.accumulate(np.where(oa, np.arange(nz, dtype=np.int16), np.int16(-1)), 2); F = np.full((gz, gx), np.nan, np.float32); s = (int((seed[1] - oz) / st), int((seed[0] - ox) / st)); F[s] = 0; fr = (np.array([s[0]]), np.array([s[1]])); up = STEP
    while len(fr[0]):
        nr, nc = [], []
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            r, c = fr[0] + dr, fr[1] + dc; k = (r >= 5) & (r < gz - 5) & (c >= 5) & (c < gx - 5); r, c, h = r[k], c[k], F[fr][k]; k = np.isnan(F[r, c]); r, c, h = r[k], c[k], h[k]; j = np.clip(((h + up - z0) / dz).astype(int) - 1, 0, nz - 1); l = last[r, c, j]; ok = l >= 0; r, c, h, l = r[ok], c[ok], h[ok], l[ok]; t = ha[r, c, l]; e = np.minimum(l + 2 + int(1.76 / dz), nz); ok = (t > h - up) & (cum[r, c, e] - cum[r, c, np.minimum(l + 4, nz)] == 0); r, c, t = r[ok], c[ok], t[ok]; F[r, c] = t; nr.append(r); nc.append(c)
        a = np.unique(np.concatenate(nr).astype(np.int64) * gx + np.concatenate(nc)); fr = (a // gx, a % gx)
    seen = ~np.isnan(F); G = np.where(seen, F, 0); cliff = np.zeros_like(seen)
    for ax in (0, 1): d = np.abs(np.diff(G, axis=ax)) > STEP * 1.2; a = seen.take(range(1, seen.shape[ax]), ax) & seen.take(range(seen.shape[ax] - 1), ax) & d; q = np.zeros_like(seen); q[(slice(1, None), slice(None)) if ax == 0 else (slice(None), slice(1, None))] = a; cliff |= q
    body = ~seen | cliff; ix = distance_transform_edt(~seen, return_distances=False, return_indices=True); ref = G[ix[0], ix[1]]; last = np.maximum.accumulate(np.where(occ, np.arange(nz, dtype=np.int16), np.int16(-1)), 2); k = np.clip(((ref + 1.86 - z0) / dz).astype(int), 0, nz - 1); l = np.take_along_axis(last, k[..., None], 2)[..., 0]; H = np.where(l >= 0, np.take_along_axis(hi, np.maximum(l, 0)[..., None], 2)[..., 0], 0); H = np.where(body, np.maximum(H, ref), 0); w = seen.astype(np.float32); Gs = gaussian_filter(G * w, 1.6) / np.maximum(gaussian_filter(w, 1.6), 1e-3); Gs = np.where(gaussian_filter(w, 1.6) > .02, Gs, ref); return body, H, Gs, ref
FLO = None
if 'geo' in WHAT and 'flood' in sc:
    body, top, gnd, FLO = flood(json.loads(sc['flood'])); df = distance_transform_edt(~body) * st; TK, GK = json.loads(sc.get('navk', '[50, 60]')); nav = dict(w=gx, h=gz, st=st, x0=ox, z0=-oz, tk=TK, gk=GK, d=put(np.clip(df * 100, 0, 255).astype(np.uint8)), top=put(np.clip(top * TK, 0, 255).astype(np.uint8)), gnd=put(np.clip(gnd * GK + .5, 0, 255).astype(np.uint8))); print('걷는 자리', round(float((df > .32).mean()), 2), '옥상 칸', int(((df > .32) & (gnd > 2)).sum()), '낮은 곳', round(float(gnd[~body].min()), 2), flush=True); im = np.clip(np.dstack([df * 100, df * 100 * (gnd < 1), np.where(body, 0, 60 + gnd * 40)]), 0, 255).astype(np.uint8)[::-1]; Image.fromarray(im).resize((gx, gz), 0).save(f'{bk}/nav_{name}.png')
if 'geo' not in WHAT: [lights('_n' if t == 'night' else '') for t in WHAT]; [lightmap('_n' if t == 'night' else '') for t in WHAT]; sys.exit()
if FLO is None: stamp(*tris(arch, [i for i, n in enumerate(names) if n in NM])); [stamp(*tris(o)) for O in pr.values() for o in O]
if FLO is None: body[:, :5] = body[:, -5:] = True; body[:5] = body[-5:] = True; df = distance_transform_edt(~body) * st; gnd = gaussian_filter(gnd, 1.2) if BIG else gnd * 0; nav = dict(w=gx, h=gz, st=st, x0=ox, z0=-oz, d=put(np.clip(df * 100, 0, 255).astype(np.uint8)), top=put(np.clip(top * 100, 0, 255).astype(np.uint8)), gnd=put(np.clip(gnd * 200, 0, 255).astype(np.uint8))); print('걷는 자리', round(float((df > .32).mean()), 2)); Image.fromarray(np.clip(df * 100, 0, 255).astype(np.uint8)[::-1]).resize((gx * 3, gz * 3), 0).save(f'{bk}/nav_{name}.png')
# 칸마다 보이는 소품: 칸 안의 몇 자리에서 소품의 여러 점으로 선을 그어 건물에 막히는지 본다
def pvs(cs=4.):
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V, T = tris(arch, [i for i, n in enumerate(names) if n in NM]); B = BVHTree.FromPolygons([tuple(v) for v in V], [list(map(int, t)) for t in T]); L = [o for O in pr.values() for o in O]; nx, ny = int(np.ceil(gx * st / cs)), int(np.ceil(gz * st / cs)); R = np.zeros((ny * nx, len(L)), bool); rs = np.random.RandomState(3); Q = []
    for o in L: b = np.array(o.bound_box); lo, hi = b.min(0), b.max(0); u = lo + (hi - lo) * np.concatenate([[[.5, .5, .5], [.5, .5, .97], [.06, .06, .9], [.94, .06, .9], [.06, .94, .9], [.94, .94, .9]], rs.rand(5, 3)]); M = np.array(o.matrix_world); Q.append(u @ M[:3, :3].T + M[:3, 3])
    free = np.argwhere(df > .28); cell = lambda e: None; fy, fx = free[:, 0] * st + oz, free[:, 1] * st + ox
    for j in range(ny):
        for i in range(nx):
            k = np.nonzero((fx > ox + i * cs - .5) & (fx < ox + (i + 1) * cs + .5) & (fy > oz + j * cs - .5) & (fy < oz + (j + 1) * cs + .5))[0]
            if not len(k): continue
            P_ = [Vector((fx[q], fy[q], z + (0 if FLO is None else float(FLO[tuple(free[q])])))) for q in rs.choice(k, min(7, len(k)), False) for z in (1.66, 1.0)]
            for n, pts in enumerate(Q):
                for p in P_:
                    ok = False
                    for t in pts:
                        d = Vector(t) - p; l = d.length
                        if l < .3 or B.ray_cast(p, d / l, l - .12)[0] is None: ok = True; break
                    if ok: R[j * nx + i, n] = True; break
    print('칸마다 보이는 소품 평균', round(float(R[R.any(1)].sum(1).mean()), 1), '/', len(L)); more = {}
    if 'sect' in sc:                                                                               # 실내 맵: 칸마다 보이는 건물 구역. 옆 칸에서 보이는 것까지 넉넉히 담는다
        ns = len(json.loads(sc['sect'])); X = np.zeros((ny, nx, ns), bool); G_ = []; VV, TT = PA @ C, TA; ar = np.linalg.norm(np.cross(VV[TT[:, 1]] - VV[TT[:, 0]], VV[TT[:, 2]] - VV[TT[:, 0]]), axis=1)
        for k in range(ns): w = np.nonzero(sec == k)[0]; w = w if len(w) else [0]; t = rs.choice(w, 420, p=(ar[w] + .02) / (ar[w] + .02).sum()); u = rs.dirichlet((1, 1, 1), 420); G_.append((VV[TT[t]] * u[:, :, None]).sum(1))
        for j in range(ny):
            for i in range(nx):
                k = np.nonzero((fx > ox + i * cs - .3) & (fx < ox + (i + 1) * cs + .3) & (fy > oz + j * cs - .3) & (fy < oz + (j + 1) * cs + .3))[0]
                if not len(k): continue
                E_ = [Vector((fx[q], fy[q], z + float(FLO[tuple(free[q])]))) for q in rs.choice(k, min(9, len(k)), False) for z in (1.66, .9)]
                for n in range(ns):
                    for m, t in enumerate(G_[n]):
                        p = E_[m % len(E_)]; d = Vector(t) - p; l = d.length
                        if l < .4 or B.ray_cast(p, d / l, l - .05)[0] is None: X[j, i, n] = True; break
        Y_ = X.copy()
        for a, b in ((0, 1), (0, -1), (1, 1), (1, -1)): Y_ |= np.roll(X, b, a)
        G3 = R.reshape(ny, nx, -1); D3 = G3.copy()
        for a, b in ((0, 1), (0, -1), (1, 1), (1, -1)): D3 |= np.roll(G3, b, a)
        R = D3.reshape(ny * nx, -1); q = X.any(2); print('칸마다 보이는 구역 평균', round(float(Y_[q].sum(1).mean()), 1), '/', ns); more = dict(sd=put(np.packbits(Y_.reshape(ny * nx, ns), axis=1, bitorder='little').ravel()), sn=ns)
    return dict(cs=cs, nx=nx, ny=ny, n=len(L), d=put(np.packbits(R, axis=1, bitorder='little').ravel()), **more)
J_ = dict(lay=LAY, nav=nav, zones=ZN, lights=json.loads(sc['lights']), arch=A_, props=J)
if BIG: J_['pvs'] = pvs()
f = f'{out}/map/{name}.json'; json.dump(dict(**J_, gz=base64.b64encode(gzip.compress(b''.join(A), 9)).decode()), open(f, 'w')); print(f, os.path.getsize(f) // 1024, 'KB', '그림', sum(os.path.getsize(f) for f in glob.glob(f'{out}/stage/*')) // 1024, 'KB')
