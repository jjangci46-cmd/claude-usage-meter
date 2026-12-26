"""Poly Haven(CC0) 모형 여럿을 가볍게 줄이고 무늬를 한 판(2048)에 모은다. python models.py 받은폴더 받는폴더 → fit2_base.webp, fit2_nr.webp, fitmodels.npz(모형마다 점, 법선, 무늬 자리, 삼각형)"""
import sys, os, json, numpy as np; from PIL import Image; import meshoptimizer as mo
SRC, OUT = sys.argv[1:3]; S = 2048; PAD = 3
# 이름: (삼각형, 무늬 한 칸의 크기, 쇠 느낌)
T = dict(boombox=(1500, 256, 0), cassette_player=(700, 160, 0), drawer_cabinet=(1100, 320, 0), SchoolDesk_01=(1100, 256, 0), multi_cleaner_5_litre=(500, 160, 0), multi_cleaner_bottle=(500, 160, 0), WetFloorSign_01=(228, 192, 0), wooden_broom=(500, 160, 0), medical_box=(700, 200, 0), alarm_clock_01=(700, 128, .3), pipe_wrench=(600, 144, .6), crowbar_01=(300, 128, .6), sledgehammer_01=(400, 144, .2), Drill_01=(800, 200, 0), garden_gloves_01=(600, 160, 0), potted_plant_04=(2600, 256, 0), sofa_02=(1400, 384, 0), brass_pan_01=(500, 160, .8), wooden_bowl_01=(400, 128, 0), wooden_bowl_02=(400, 128, 0), carved_wooden_plate=(300, 160, 0), food_apple_01=(220, 96, 0), food_pomegranate_01=(300, 112, 0), food_lime_01=(200, 96, 0), sweet_potato=(200, 96, 0), Lantern_01=(1600, 192, .5), vintage_oil_lamp=(900, 144, .4), brass_goblets=(500, 112, .8), ceramic_vase_02=(500, 128, 0), ceramic_vase_03=(500, 128, 0), ceramic_vase_04=(500, 128, 0), brass_vase_01=(700, 144, .8), brass_vase_04=(500, 144, .8), folding_wooden_stool=(900, 192, 0), chinese_stool=(600, 192, 0), treasure_chest=(1800, 320, .1), trowel_01=(400, 128, .3), hatchet=(400, 144, .2), painted_wooden_nightstand=(470, 256, 0), wooden_bucket_02=(700, 192, 0), dirty_football=(400, 144, 0), electric_stove=(1500, 320, .1), vintage_cabinet_01=(1800, 256, 0), wooden_hammer_01=(400, 112, 0), brass_diya_lantern=(900, 144, .8))
CT = {5120: ('i1', 1), 5121: ('u1', 1), 5122: ('<i2', 2), 5123: ('<u2', 2), 5125: ('<u4', 4), 5126: ('<f4', 4)}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def load(n):
    d = f'{SRC}/{n}'; j = json.load(open(d + '/m.gltf')); bufs = [open(f'{d}/{b["uri"]}', 'rb').read() for b in j['buffers']]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t, z = CT[a['componentType']]; c = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', z * c); b = np.frombuffer(bufs[v['buffer']], np.uint8, count=st * (a['count'] - 1) + z * c, offset=o); q = np.lib.stride_tricks.as_strided(b, (a['count'], z * c), (st, 1)).copy(); return q.reshape(-1).view(t).reshape(a['count'], c)
    out = []
    def node(i, M):
        q = j['nodes'][i]; L = np.eye(4)
        if 'matrix' in q: L = np.array(q['matrix']).reshape(4, 4).T
        else:
            x, y, z, w = q.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); L[:3, :3] = R * np.array(q.get('scale', (1, 1, 1))); L[:3, 3] = q.get('translation', (0, 0, 0))
        M = M @ L
        if 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']: P = acc(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; N = acc(p['attributes']['NORMAL']) @ np.linalg.inv(M[:3, :3]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; out.append((p.get('material', 0), P, N, acc(p['attributes']['TEXCOORD_0']), acc(p['indices']).reshape(-1, 3).astype(np.uint32), q.get('name', '')))
        for c in q.get('children', []): node(c, M)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: node(r, np.eye(4))
    def im(t): return None if t is None else Image.open(f"{d}/textures/{os.path.basename(j['images'][j['textures'][t['index']]['source']]['uri'])}").convert('RGB')
    ms = [(im(m.get('pbrMetallicRoughness', {}).get('baseColorTexture')), im(m.get('normalTexture')), im(m.get('pbrMetallicRoughness', {}).get('metallicRoughnessTexture'))) for m in j['materials']]; return out, ms
ITEM = []; MD = {}
for n, (tri, px, me) in T.items():
    out, ms = load(n); L = []; tot = sum(len(q[4]) for q in out); use = sorted(set(q[0] for q in out)); used = 0
    if n == 'brass_goblets': k = out[0][5]; out = [q for q in out if q[5] == k]; tot = sum(len(q[4]) for q in out); use = sorted(set(q[0] for q in out))
    if n == 'vintage_cabinet_01': out = [q for q in out if q[1][:, 0].mean() < 9e9]
    P0 = np.concatenate([q[1] for q in out]); c = (P0.min(0) + P0.max(0)) / 2; c[1] = P0[:, 1].min()
    for k, (mi, P, N, U, I, nm) in enumerate(out):
        P = (P - c).astype(np.float32); t = max(12, int(tri * len(I) / tot)); idx = I.reshape(-1).copy()
        if len(I) > t:
            dst = np.zeros_like(idx); m = mo.simplify(dst, idx, P.copy(order='C'), target_index_count=t * 3, target_error=.5); m = m if isinstance(m, int) else int(m); idx2 = dst[:m]
            if len(idx2) > t * 3 * 1.35: dst = np.zeros_like(idx); m = int(mo.simplify_sloppy(dst, idx, P.copy(order='C'), target_index_count=t * 3, target_error=.5)); idx2 = dst[:m] if m > 60 else idx2
            idx = idx2
        u, inv = np.unique(idx, return_inverse=True); L.append((mi, P[u], N[u], U[u] - np.floor(U[u].min(0) + 1e-3), inv.reshape(-1, 3))); used += len(idx) // 3
    MD[n] = (L, me); print(n, tot, '→', used, (P0.max(0) - P0.min(0)).round(2).tolist(), len(use), '재질', flush=True)
    for mi in use:
        b, nr, rm = ms[mi]; b = b or Image.new('RGB', (64, 64), (200, 200, 200)); p = max(48, px if mi == use[0] or len(use) < 3 else px // 2); ITEM.append((f'{n}:{mi}', b, nr, rm, p))
B = Image.new('RGB', (S, S), (90, 90, 90)); Q = Image.new('RGB', (S, S), (128, 128, 160)); SH = []; C = {}
for n, b, nr, rm, p in sorted(ITEM, key=lambda q: -q[4]):
    W = p + 2 * PAD; q = next((q for q in SH if q[1] >= W and q[2] + W <= S), None)
    if q is None: y = SH[-1][0] + SH[-1][1] if SH else 0; assert y + W <= S, ('자리가 없다', n, y); q = [y, W, 0]; SH.append(q)
    x, y = q[2], q[0]; q[2] += W; f = lambda i, d: np.pad(np.asarray(i.resize((p, p), Image.LANCZOS)) if i else np.full((p, p, 3), d, np.uint8), ((PAD, PAD), (PAD, PAD), (0, 0)), 'edge'); B.paste(Image.fromarray(f(b, 128)), (x, y)); a, r = f(nr, 128).copy(), f(rm, 180); a[..., 2] = r[..., 1] if rm else 150; Q.paste(Image.fromarray(a), (x, y)); C[n] = ((x + PAD) / S, (y + PAD) / S, p / S)
D = {}
for n, (L, me) in MD.items():
    P, N, U, I = [], [], [], []; o = 0
    for mi, p, nn, u, i in L: x, y, s = C[f'{n}:{mi}']; P.append(p); N.append(nn); U.append(np.array([x, y]) + np.clip(u, 0, 1) * s); I.append(i + o); o += len(p)
    D[n + '.P'], D[n + '.N'], D[n + '.U'], D[n + '.I'], D[n + '.m'] = np.concatenate(P), np.concatenate(N), np.concatenate(U).astype(np.float32), np.concatenate(I), np.array(me)
np.savez_compressed(OUT + '/fitmodels.npz', **D); B.save(OUT + '/fit2_base.webp', quality=84, method=6); B.save(OUT + '/fit2_base.png'); Q.resize((1024, 1024), Image.LANCZOS).save(OUT + '/fit2_nr.webp', quality=86, method=6); print('쓴 높이', SH[-1][0] + SH[-1][1], [os.path.getsize(f'{OUT}/{f}') for f in ('fit2_base.webp', 'fit2_nr.webp')], '점', sum(len(D[k]) for k in D if k.endswith('.P')))
