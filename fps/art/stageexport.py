"""무대 → 웹. python stageexport.py stage.blend 구운폴더 받은소품폴더 재질폴더 data폴더 [모형만]"""
import bpy, sys, os, json, gzip, base64, glob, numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import light
path, bk, md, tx, out = sys.argv[1:6]; bpy.ops.wm.open_mainfile(filepath=path); os.makedirs(f'{out}/stage', exist_ok=True); A = []; off = 0; C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); LMK = 10.                 # 빛 지도의 가장 밝은 값
def put(a):
    global off
    b = a.tobytes(); pad = (4 - len(b) % 4) % 4; A.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]
enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16); srgb = lambda a: np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
def tomap(a): return srgb(np.clip(a / LMK, 0, 1))
def mesh(me, uv2=None, split=True):
    me.calc_loop_triangles(); n = len(me.loops); li = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', li); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3); g = lambda i: (lambda q: (me.uv_layers[i].data.foreach_get('uv', q), q.reshape(-1, 2))[1])(np.empty(n * 2, np.float32)); uv = g(0); u2 = g(uv2) if uv2 else np.zeros((n, 2), np.float32); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi)
    key = np.concatenate([li[:, None], np.round(nr, 2), np.round(uv, 5), np.round(u2, 6)], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); return co[li[ix]] @ C.T, nr[ix] @ C.T, uv[ix], u2[ix], inv.reshape(-1)[tri], mi, li[ix]
def pack(P, N, U, U2, I, extra={}):
    lo, k = P.min(0), float((P.max(0) - P.min(0)).max()); ul, uk = U.min(0), float((U.max(0) - U.min(0)).max() or 1); r = dict(v=len(P), lo=lo.round(5).tolist(), k=k, ul=ul.round(5).tolist(), uk=uk, w=2 if len(P) < 65536 else 4, p=put(np.round((P - lo) / k * 65535).astype(np.uint16)), n=put(enc(N)), uv=put(np.round((U - ul) / uk * 65535).astype(np.uint16)), ix=put(I.astype(np.uint16 if len(P) < 65536 else np.uint32)), **extra)
    if U2 is not None: r['u2'] = put(np.round(U2 * 65535).astype(np.uint16))
    return r
arch = [o for o in bpy.data.objects if o.name in ('arch', 'GEO-arch')][0]; P, N, U, U2, I, mi, _ = mesh(arch.data, 1); T = I.reshape(-1, 3); od = np.argsort(mi, kind='stable'); T = T[od]; mi = mi[od]; names = [m.name[4:] for m in arch.data.materials]; U2 = np.stack([U2[:, 0], 1 - U2[:, 1]], 1); gr = []
for i, n in enumerate(names):
    w = np.nonzero(mi == i)[0]
    if len(w): gr.append([n, int(w[0] * 3), int(len(w) * 3)])
A_ = pack(P, N, U, U2, T.ravel(), dict(groups=gr)); print('건물', A_['v'], '점', len(T), '삼각형')
if len(sys.argv) < 7:
    a, b = np.load(f'{bk}/lm_ind.npy'), np.load(f'{bk}/lm_dir.npy'); w = (a[..., 3] > .5).astype(float); s = a[..., :3] + b[..., :3]
    # 네모 안에서만 살짝 문질러 알갱이를 없앤다
    sm = np.stack([gaussian_filter(np.minimum(s[..., i], 30) * w, .8) for i in range(3)], -1) / np.maximum(gaussian_filter(w, .8), 1e-3)[..., None]; s = np.where(w[..., None] > 0, sm, s)[::-1]; e = tomap(s) * 255 + np.random.RandomState(1).rand(*s.shape[:2], 1) - .5; Image.fromarray(np.clip(e + .5, 0, 255).astype(np.uint8)).save(f'{out}/stage/light.webp', quality=93, method=5); print('빛 지도', os.path.getsize(f'{out}/stage/light.webp') // 1024, 'KB', '최대', s.max().round(2))
pi, pd = np.load(f'{bk}/props_ind.npz'), np.load(f'{bk}/props_dir.npz'); pr = {}; rows = []
for o in sorted([o for o in bpy.data.objects if o.name[0] == 'P' and o.name[1:4].isdigit()], key=lambda o: o.name): pr.setdefault(o.name[5:].split('.')[0], []).append(o)
J, col, ofs = {}, [], 0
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
    U = np.stack([U[:, 0], 1 - U[:, 1]], 1); M = [np.array((C4 := np.block([[C, np.zeros((3, 1))], [np.zeros((1, 3)), np.ones((1, 1))]])) @ np.array(o.matrix_world) @ np.linalg.inv(C4)).round(5).T.ravel().tolist() for o in O]; bs = [(pi[o.name] + pd[o.name])[li] for o in O]; J[n] = pack(P, N, U, None, T.ravel(), dict(mats=ms, at=sum(M, []), lo_=P.min(0).round(4).tolist(), hi_=P.max(0).round(4).tolist(), row=ofs)); col += bs; ofs += len(P) * len(O); print(n, len(O), '개', len(P), '점')
W = 1024; c = np.concatenate(col); h = -(-len(c) // W); c = np.concatenate([c, np.zeros((W * h - len(c), 3))]); e = np.clip(tomap(c) * 255 + .5, 0, 255).astype(np.uint8); J_l = dict(w=W, h=h, d=put(np.concatenate([e, np.full((len(e), 1), 255, np.uint8)], 1)))
a = np.load(f'{bk}/probe_ind.npz'); q = a['a'] + np.load(f'{bk}/probe_dir.npz')['a']; g = a['g']; q = q[:, [0, 1, 4, 5, 3, 2]]                       # 블렌더 ±x ±y ±z → 게임 +x -x +y -y +z -z
X, Y, Z = np.unique(g[:, 0]), np.unique(g[:, 1]), np.unique(g[:, 2]); q = q.reshape(len(Z), len(Y), len(X), 6, 3); m = q.mean((3, 4)); bad = m < .012
for _ in range(3):
    for i in np.argwhere(bad): s = tuple(slice(max(0, v - 1), v + 2) for v in i); ok = ~bad[s]; q[tuple(i)] = q[s][ok].mean(0) if ok.any() else q[tuple(i)]; bad[tuple(i)] = not ok.any()
pr_ = dict(x=X.round(3).tolist(), y=Z.round(3).tolist(), z=(-Y).round(3).tolist(), d=put(q.astype(np.float32)))
# 걸을 수 있는 자리: 10cm 칸마다 가장 가까운 벽·물건까지의 거리와 그 자리의 높이
from scipy.ndimage import distance_transform_edt
gx, gz, st = 270, 470, .1; body = np.zeros((gz, gx), bool); top = np.zeros((gz, gx)); rs = np.random.RandomState(2)
def stamp(V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; lo, hi = np.minimum(np.minimum(a[:, 2], b[:, 2]), c[:, 2]), np.maximum(np.maximum(a[:, 2], b[:, 2]), c[:, 2]); k = (hi > .1) & (lo < 1.9); a, b, c = a[k], b[k], c[k]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = np.clip(np.ceil(ar / .0012), 3, 60000).astype(int); i = np.repeat(np.arange(len(a)), n); u, v = rs.rand(2, len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; p = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]; p = p[(p[:, 2] > .1) & (p[:, 2] < 1.9)]; x, z = ((p[:, 0] + 13.5) / st).astype(int), ((p[:, 1] + .5) / st).astype(int); k = (x >= 0) & (x < gx) & (z >= 0) & (z < gz); body[z[k], x[k]] = True; np.maximum.at(top, (z[k], x[k]), p[k][:, 2])
def tris(o, skip=()): me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); M = np.array(o.matrix_world); V = V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; return V, np.array([list(t.vertices) for t in me.loop_triangles if t.material_index not in skip])
stamp(*tris(arch, [i for i, n in enumerate(names) if n in ('glass', 'skyglass')])); [stamp(*tris(o)) for O in pr.values() for o in O]
body[:, :5] = body[:, -5:] = True; body[:5] = body[-5:] = True; df = distance_transform_edt(~body) * st; nav = dict(w=gx, h=gz, st=st, x0=-13.5, z0=.5, d=put(np.clip(df * 100, 0, 255).astype(np.uint8)), top=put(np.clip(top * 100, 0, 255).astype(np.uint8))); print('걷는 자리', round(float((df > .32).mean()), 2)); Image.fromarray(np.clip(df * 100, 0, 255).astype(np.uint8)[::-1]).resize((gx * 3, gz * 3), 0).save(f'{bk}/nav.png')
S_ = light.SUN; json.dump(dict(nav=nav, about='폐창고. 소품은 Poly Haven(CC0) 스캔 모형', lmk=LMK, sun=[S_.x, S_.z, -S_.y], sunE=light.SUN_E, lights=json.loads(bpy.context.scene['lights']), arch=A_, props=J, light=J_l, probe=pr_, gz=base64.b64encode(gzip.compress(b''.join(A), 9)).decode()), open(f'{out}/stage.json', 'w')); print('stage.json', os.path.getsize(f'{out}/stage.json') // 1024, 'KB', '그림', sum(os.path.getsize(f) for f in glob.glob(f'{out}/stage/*')) // 1024, 'KB')
