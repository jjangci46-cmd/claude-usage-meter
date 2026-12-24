"""전술 장갑과 소매. python glove.py 총.blend 출력폴더 → 낮은 모형(게임용)과 높은 모형(굽기용), 뼈대와 자세"""
import bpy, sys, os, json, numpy as np; from math import radians, pi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import *; from kit import obj, smooth, reset; from scipy.ndimage import map_coordinates, gaussian_filter
R0 = np.random.RandomState(12); NZ = gaussian_filter(R0.rand(48, 48, 48), .9, mode='wrap'); NZ = (NZ - NZ.mean()) / NZ.std(); sst = lambda x, a, b: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def noise(p, f, o=3): return sum(map_coordinates(NZ, ((p + i * 17.3) * f * 2 ** i).T % 48, order=1, mode='grid-wrap') * .5 ** i for i in range(o))


def dense(h, lev):
    """살을 곱게 나누고 뼈 무게도 같이 옮긴다"""
    o = obj('d', h.V, [tuple(f) for f in h.F], 'x'); assert len(o.data.vertices) == len(h.V); V0 = np.empty(len(h.V) * 3, np.float32); o.data.vertices.foreach_get('co', V0); assert np.abs(V0.reshape(-1, 3) - h.V).max() < .01
    for i, b in enumerate(h.bones): g = o.vertex_groups.new(name=b); [g.add([int(j)], float(h.W[j, i]), 'REPLACE') for j in np.nonzero(h.W[:, i] > 1e-4)[0]]
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = lev; m.boundary_smooth = 'PRESERVE_CORNERS'; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); N = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', N); W = np.zeros((n, len(h.bones)))
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    F = np.empty(len(me.polygons) * 4, np.int32); me.polygons.foreach_get('vertices', F); bpy.data.objects.remove(o, do_unlink=True); return V.reshape(-1, 3).astype(float), N.reshape(-1, 3).astype(float), W / W.sum(1, keepdims=True), F.reshape(-1, 4)


def fields(h, V, N, W):
    """자리마다 두께와 재질. 재질 0 그물천 1 가죽 2 고무 3 조임띠"""
    b = h.bones.index; top = np.argmax(W, 1); n = len(V); T = np.full(n, 1.0); K = np.zeros((n, 4)); pal = N @ h.n; lea = sst(pal, .02, .22); seam = np.full(n, 9.); bump = np.zeros(n)
    for f in range(1, 6):
        for k in (1, 2, 3):
            i = b(f'finger{f}-{k}'); v = nz(h.tail[i] - h.head[i]); L = np.linalg.norm(h.tail[i] - h.head[i]); m = top == i; p = V[m] - h.head[i]; t = p @ v / L; q = p - np.outer(p @ v, v); back = -nz(np.cross(h.ax[i], v)); side = np.cross(back, v); ph = np.arctan2(q @ side, q @ back); r = np.linalg.norm(q, axis=1); a = np.abs(ph)
            le = sst(a, 1.38, 1.50); le = np.maximum(le, sst(t, .70, .80)) if k == 3 else le; w0 = sst(t, -.1, .25) if k == 1 and f > 1 else 1.; lea[m] = lea[m] * (1 - w0) + le * w0; seam[m] = np.minimum(seam[m], np.where(w0 > .5, np.abs(a - 1.44) * r, 9.)); s = p @ v
            if f > 1 or k > 1: bump[m] += -.42 * np.exp(-(s / 5.5) ** 2) * (np.cos(s * 2.15 + noise(V[m], .05, 2) * .8) * .5 + .5) * (1 if k > 1 else .3)
            if k < 3 and (f > 1 or k == 2):
                z0, z1, wd = (.34, .84, .78) if k == 1 else (.26, .74, .74); u = np.maximum(np.maximum(z0 - t, t - z1) * L, (a - wd) * r); pl = 1 - sst(u, -1.1, .15); T[m] += pl * 1.55; gr = np.abs(((t - z0) / (z1 - z0) * 3) % 1 - .5); T[m] -= pl * .7 * (1 - sst(gr, .05, .12)); K[m, 2] = np.maximum(K[m, 2], sst(pl, .15, .5))
    # 손등의 마디 보호대
    kn = np.array([h.head[b(f'finger{f}-1')] for f in (2, 3, 4, 5)]); back = sst(-pal, .25, .55); A, B = kn[:-1], kn[1:]; best = np.full(n, 1e9); along = np.zeros(n)
    for i in range(3): e = B[i] - A[i]; q = V - A[i]; q = q - np.outer(q @ h.n, h.n); e = e - h.n * (e @ h.n); t = np.clip(q @ e / (e @ e), -.35 if i == 0 else 0, 1.35 if i == 2 else 1); d = np.linalg.norm(q - np.outer(t, e), axis=1); m = d < best; best[m] = d[m]; along[m] = i + t[m]
    g = (1 - sst(best, 9.0, 11.2)) * back; T += g * (2.3 + 1.5 * np.cos(along * 2 * pi) * (1 - sst(best, 2, 9))); T -= g * 1.1 * (1 - sst(np.abs((along + .5) % 1 - .5) * 20, .0, .0 + 1.1)) * 0; ch = np.abs(best - 6.6); T -= g * .8 * (1 - sst(ch, .35, .9)); K[:, 2] = np.maximum(K[:, 2], sst(g, .15, .5))
    # 손목 조임띠와 단
    w = b('wrist'); fa = nz(h.head[0] - h.head[w]); s = (V - h.head[w]) @ fa; st = sst(s, 3, 5) * (1 - sst(s, 27, 29)); T += st * 1.7; K[:, 3] = st * (sst(s, 3.4, 4.6) * (1 - sst(s, 27.4, 28.6))); T += (sst(s, 40, 42) * (1 - sst(s, 46, 48))) * 1.1; an = np.arctan2((V - h.head[w]) @ h.k, (V - h.head[w]) @ -h.n); T += st * 1.5 * sst(an, -.9, -.86) * (1 - sst(an, .62, .66)) * sst(s, 5.6, 6.4) * (1 - sst(s, 24.6, 25.4))
    pinch = np.linalg.norm(V - (h.head[b('finger1-2')] * .5 + h.head[b('finger2-1')] * .5), axis=1); fold = noise(V @ np.stack([h.d * .35, h.k * 1.6, h.n], 1), .10, 2); bump += -.55 * np.exp(-(pinch / 26) ** 2) * sst(np.abs(np.abs(fold) - .2), .22, .0)
    fold = noise(V @ np.stack([h.d * 1.7, h.k * .5, h.n], 1), .055, 3); bump += -.50 * sst(pal, .2, .5) * sst(np.abs(fold), .16, .0) * (s < 0); wr = noise(V @ np.stack([h.d * 1.9, h.k * .35, h.n * .35], 1), .075, 3); bump += .45 * np.clip(wr, -1.4, 1.4) * np.exp(-((s + 8) / 20) ** 2) * (1 - st); bump += .10 * noise(V, .16, 3)
    K[:, 2] *= 1 - K[:, 3]; soft = 1 - np.maximum(K[:, 2], K[:, 3]); seam = np.where(soft > .5, seam, 9.); T += soft * (bump + .55 * np.exp(-(seam / .75) ** 2) - .35 * np.exp(-((seam - 1.6) / .5) ** 2)); K[:, 1] = lea * soft; K[:, 0] = soft - K[:, 1]; return T, K, np.exp(-(seam / .9) ** 2) * soft


def sleeve(h, rings=130, seg=120, L=235, squash=.86, bend=6., stiff=30., twist=.35):
    """소매: 팔뚝 위에 씌운 천 통을 손목 쪽으로 밀어 접히게 한다"""
    w = h.bones.index('wrist'); fa = nz(h.head[0] - h.head[w]); o = h.head[w] + fa * 33; k = nz(h.k - fa * (h.k @ fa)); n = np.cross(fa, k); rad = lambda s: (np.interp(s, [0, 30, 120, 235], [33.5, 36, 44, 51]), np.interp(s, [0, 30, 120, 235], [28.5, 32, 41, 48])); sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = 60; V, F = [], []
    for i in range(rings):
        s = i / (rings - 1) * L / squash; a, b_ = rad(s * squash)
        for j in range(seg): t = 2 * pi * j / seg; V.append((np.cos(t) * (a + 3.2), np.sin(t) * (b_ + 3.2), s))
    F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings - 1) for j in range(seg)]; V = np.array(V); V[:, :2] *= 1 + (.05 * noise(V * [1, 1, .6], .014, 2) + .008 * noise(V, .06, 2))[:, None]; sl = obj('sl', V * .01, F, 'x'); IN = [(np.cos(2 * pi * j / 48) * rad(s)[0] * .01, np.sin(2 * pi * j / 48) * rad(s)[1] * .01, s * .01) for s in np.linspace(-12, L + 90, 40) for j in range(48)]; ar = obj('ar', IN, [(i * 48 + j, i * 48 + (j + 1) % 48, (i + 1) * 48 + (j + 1) % 48, (i + 1) * 48 + j) for i in range(39) for j in range(48)], 'x'); c = ar.modifiers.new('c', 'COLLISION'); ar.collision.thickness_outer = .008; ar.collision.cloth_friction = 12
    Z = V[:, 2]; g = sl.vertex_groups.new(name='pin'); [g.add([int(i)], 1., 'REPLACE') for i in np.nonzero((Z < 9) | (Z > L / squash - 6))[0]]; sk = sl.shape_key_add(name='a'); sk = sl.shape_key_add(name='b')
    for i in np.nonzero(Z > L / squash - 6)[0]: co = sk.data[int(i)].co; co.z -= (L / squash - L) * .01; cx, cy = co.x, co.y; ct, st_ = np.cos(twist), np.sin(twist); co.x, co.y = cx * ct - cy * st_, cx * st_ + cy * ct
    sk.value = 0; sk.keyframe_insert('value', frame=1); sk.value = 1; sk.keyframe_insert('value', frame=42); q = sl.modifiers.new('cloth', 'CLOTH'); s_ = q.settings; s_.quality = 7; s_.mass = .25; s_.tension_stiffness = s_.compression_stiffness = stiff; s_.shear_stiffness = 8; s_.bending_stiffness = bend; s_.vertex_group_mass = 'pin'; s_.effector_weights.gravity = .15; q.collision_settings.use_self_collision = True; q.collision_settings.self_distance_min = .008; q.collision_settings.distance_min = .008; q.point_cache.frame_end = 60
    for f in range(1, 58): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = sl.evaluated_get(dg).to_mesh(); P = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3).astype(float) * 100; M = np.stack([k, n, fa], 1); return P @ M.T + o, np.array(F)


def save(out, side, gun):
    hit = gun_distance(gun); h = right(hit) if side == 'R' else left(hit); PO = {}; keep = h.ang.copy()
    def pose(n): PO[n] = [[np.round(R, 5).tolist(), np.round(T, 3).tolist()] for R, T in h.fk()]
    if side == 'R':
        h.ang[h.bones.index('finger2-1')] = (radians(10), 0, 0); fire(h, hit); pose('fire'); a = h.ang.copy(); h.reach(2, (-496.5, 6, -56.5), (.45, .89, .0), hit, gap=.6); pose('hold')
    else:
        pose('hold'); h.ang[:] = 0
        # 탄창을 잡는 자세: 뒤에서 앞으로 감싸 쥔다
        h.place((-452, 44, -196), (.42, -.10, .90), (.05, -1., -.10), (-.62, .36, -.70)); h.close(hit, (2, 3, 4, 5), 1.5); h.reach(1, (-468, 6, -128), (.1, -.3, .95), hit, x0=(.1, .2, .2, 0.), hi=(.8, .8, .8, .6), k=5.); pose('mag'); h.ang[:] = 0
        for f in range(2, 6): h.ang[h.bones.index(f'finger{f}-1'), 0] = .22; h.ang[h.bones.index(f'finger{f}-2'), 0] = .30
        h.place((-430, 120, -170), (.62, -.45, .64), (-.25, -.9, -.35), (-.62, .40, -.66)); pose('open')
        # 노리쇠 멈치를 손바닥으로 친다
        h.place((-556, 82, -58), (.80, -.50, .33), (-.35, -.93, -.05), (-.70, .45, -.55)); [h.ang.__setitem__((h.bones.index(f'finger{f}-{k}'), 0), v) for f in range(2, 6) for k, v in ((1, .15), (2, .25), (3, .1))]; pose('slap')
    reset(); D = {}
    for lev, nm in ((2, 'low'), (4, 'high')):
        V, N, W, F = dense(h, lev); T, K, se = fields(h, V, N, W); w = h.bones.index('wrist'); fa = nz(h.head[0] - h.head[w]); s = (V - h.head[w]) @ fa; ok = (s < 50)[F].all(1); u, ix = np.unique(F[ok], return_inverse=True); D[nm] = dict(V=(V + N * T[:, None])[u], W=W[u], F=ix.reshape(-1, 4), K=K[u], S=se[u]); print(side, nm, len(u), ok.sum())
    P, SF = sleeve(h); print('소매', len(P)); np.savez(f'{out}/glove_{side}.npz', **{f'{a}_{b}': v for a, q in D.items() for b, v in q.items()}, SV=P, SF=SF, head=h.head, tail=h.tail, par=np.array(h.par), d=h.d, k=h.k, n=h.n); json.dump(dict(bones=h.bones, par=h.par, head=h.head.round(3).tolist(), pose=PO), open(f'{out}/glove_{side}.json', 'w'))


if __name__ == '__main__':
    if sys.argv[1] == 'sleeve':                                                                # 소매만: python glove.py sleeve 출력.npz 세로줄 가로줄 눌림 뻣뻣함 비틀림
        a = sys.argv; reset(); P, SF = sleeve(Hand('L'), int(a[3]), int(a[4]), squash=float(a[5]), bend=float(a[6]), twist=float(a[7])); np.savez(a[2], SV=P, SF=SF, seg=int(a[4]))
    else: save(sys.argv[2], sys.argv[3], sys.argv[1])
