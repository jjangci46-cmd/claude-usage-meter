"""사람을 새 옷과 장비로 갈아 끼운다. python manbuild.py 밑바탕man.json data폴더 : 밑바탕의 뼈대, 동작, 손 자리, 안 바꾸는 부품은 그대로 쓴다"""
import sys, os, json, gzip, pickle, base64, time, bpy, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.environ.get('ART', HERE))
from mancloth import *; import rig; from rig import B; from PIL import Image; from soldier import M as KIND, NK
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.threads_mode = 'FIXED'; bpy.context.scene.render.threads = 2; T0 = time.time(); src, out = sys.argv[1:3]; WD = os.environ.get('WD', '.'); j = json.load(open(src)); BIN = gzip.decompress(base64.b64decode(j['gz'])); j.pop('aoL', None); j.pop('aoB', None)
CIV = pickle.load(open(f'{WD}/cloth_civ.pkl', 'rb'))[0]
def opened(c):
    """윤 박사의 겉옷은 앞이 열려 있다: 앞섶의 천을 걷어 낸다. 셔츠 앞판, 깃 띠, 앞자락이 그 자리를 메운다. 허리 아래는 자락이 대신한다"""
    HJ = {b: np.array(j['J']).reshape(-1, 3)[i] for i, b in enumerate(j['bones'])}; V = c['V']; p = V[c['F']].mean(1); sh = c['K'][c['F'][:, 0]] == 0; y = p[:, 1]; YH, xi, xo = openx(CIV['V'], CIV['K']); xi, xo = np.interp(y, YH, xi), np.interp(y, YH, xo); cut = np.where(y > 1.545, .050, xi + (xo - xi) * np.where(y > 1.115, .60, .0) + .003)          # 허리 아래는 앞섶만 걷는다. 걸을 때 앞자락과 치맛단 사이가 벌어져도 속이 비지 않게
    arm = np.zeros(len(p), bool)
    for k in 'LR':                                                                                 # 구겨진 소매 끝은 새 소맷부리 속으로 오므려 넣고 그 너머는 걷는다
        h, e = HJ['hand' + k], HJ['fore' + k]; ax = (h - e) / np.linalg.norm(h - e); on = (V[:, 0] * h[0] > 0) & (np.abs(V[:, 0]) > .3) & (c['K'] == 0); q = V - h; s_ = q @ ax; r_ = q - s_[:, None] * ax; t = ss(-.092, -.072, s_) * on; V -= r_ * (t * np.clip(1 - .036 / np.maximum(np.linalg.norm(r_, axis=1), 1e-6), 0, 1))[:, None]; arm |= (np.abs(p[:, 0]) > .3) & (p[:, 0] * h[0] > 0) & (((V[c['F']] - h) @ ax).min(1) > -.060)
    return c['F'][~(sh & (arm | (((p[:, 2] > .02) & (np.abs(p[:, 0]) < cut)) | (y < 1.030))))]


def arr(m, k, t, w=1): o, n = j[m][k][:2]; return np.frombuffer(BIN[o:o + n * np.dtype(t).itemsize], t).reshape(-1, w).copy()
class Mesh:
    """부품 이름마다 조각을 모은다. 조각: V N F U W(점, 23) K(종류) X lay(그림 장) """
    def __init__(s): s.P = {}
    def add(s, part, V, N, F, U, W, K, X=None, lay=0):
        n = len(V); K = np.full(n, KIND[K]) if isinstance(K, str) else np.asarray(K); s.P.setdefault(part, []).append(dict(V=np.asarray(V, float), N=np.asarray(N, float), F=np.asarray(F, int), U=np.asarray(U, float), W=np.asarray(W, float), K=K, X=np.zeros(n) if X is None else X, L=np.full(n, lay)))
def old(m):
    V = arr(m, 'p', '<u2', 3) / 65535 * j[m]['k'] + np.array(j[m]['lo']); N = arr(m, 'n', '<i2', 3) / 32767; U = arr(m, 'uv', '<u2', 2) / 65535; X = arr(m, 'x', 'u1')[:, 0] / 255; b, w = arr(m, 'b', 'u1', 4), arr(m, 'bw', 'u1', 4) / 255; K = arr(m, 'm', 'u1')[:, 0]; I = arr(m, 'ix', '<u4' if j[m]['w'] == 4 else '<u2')[:, 0].astype(int); W = np.zeros((len(V), NK)); [np.add.at(W, (np.arange(len(V)), b[:, c].astype(int)), w[:, c]) for c in range(4)]; M_ = Mesh()
    for p, (a, n) in j[m]['parts'].items():
        t = I[a:a + n].reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        if len(t): q, i = np.unique(t, return_inverse=True); M_.add(p, V[q], N[q], i.reshape(-1, 3), U[q], W[q], K[q], X[q])
        else: M_.P[p] = []
    return M_
if __name__ == '__main__': sys.modules['manbuild'] = sys.modules['__main__']


MC = np.load(f'{WD}/cloth_civ.npz')['M']


def ao_all(ms, looks, M, casts=(('body', 40), ('far', 24), ('mini', 24))):
    """차림마다 실제로 걸친 것만으로, 총 든 자세와 쉬는 자세 둘에서 가림을 잰다. 돌려주는 것: 밑바탕 가림과 차림마다의 차이"""
    res = {}; 
    for m, nr in casts:
        V, N, W, parts, F = ms[m]; Pv, Pn = pose(V, W, M), posen(N, W, M); acc = {}
        for lk, Ls in looks.items():
            for vi, L in enumerate(Ls):
                T = np.concatenate([F[parts[p][0]:parts[p][0] + parts[p][1]] for p in L if p in parts and parts[p][1]]); have = np.unique(T); a = np.zeros(len(have))
                for v, n, k in ((Pv, Pn, .55), (V, N, .45)): a += k * Caster(v, T).ao(v[have], n[have], R=.35, n=nr)
                if 'ypan' in L:                                                                    # 사복: 앞자락 가장자리가 제 밑의 천을 까맣게 만들지 않게 빼고 잰다. 자세도 팔을 늘어뜨린 것으로
                    Pc, Pm = pose(V, W, MC), posen(N, W, MC); a[:] = 0; un = np.concatenate([F[parts[p][0]:parts[p][0] + parts[p][1]] for p in L if p in parts and parts[p][1] and p not in ('ypan', 'yjack', 'badge')]); low = np.isin(have, un)
                    for v, n, k in ((Pc, Pm, .6), (V, N, .4)): a += k * np.where(low, Caster(v, un).ao(v[have], n[have], R=.35, n=nr), Caster(v, T).ao(v[have], n[have], R=.35, n=nr))
                acc[lk, vi] = (have, a)
        lo = np.full(len(V), 9.); 
        for h, a in acc.values(): lo[h] = np.minimum(lo[h], a)
        if m == 'mini': c_ = np.zeros(len(V)); lo[:] = 0; [(np.add.at(lo, h, a), np.add.at(c_, h, 1)) for h, a in acc.values()]; lo = np.where(c_ > 0, lo / np.maximum(c_, 1), .8); acc = {}
        lo[lo > 2] = .8; res[m] = (lo, {k: (h, a - lo[h]) for k, (h, a) in acc.items()})
    return res
def write(ms, looks, M, out, tex):
    """man.json 과 그림을 쓴다"""
    A = []; off = [0]
    def put(a): b = a.tobytes(); pad = (4 - len(b) % 4) % 4; A.append(b + b'\0' * pad); o = off[0]; off[0] += len(b) + pad; return [o, int(a.size)]
    enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16); keep = {}; P = {}
    for m, me in ms.items():
        V = []; N = []; U = []; W = []; K = []; X = []; L = []; F = []; parts = {}; n = 0; f = 0
        for p in ORDER + [q for q in me.P if q not in ORDER]:
            s = f
            for q in me.P.get(p, []): V.append(q['V']); N.append(q['N']); U.append(q['U']); W.append(q['W']); K.append(q['K']); X.append(q['X']); L.append(q['L']); F.append(q['F'] + n); n += len(q['V']); f += len(q['F'])
            parts[p] = (s, f - s)
        V, N, U, W, K, X, L, F = (np.concatenate(q) for q in (V, N, U, W, K, X, L, F)); W = top4(W); N = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9); P[m] = [V, N, W, parts, F, U, K, X, L]
    ao = ao_all({m: P[m][:5] for m in P}, looks, M); print('가림', round(time.time() - T0), '초'); J = {}
    for m, (V, N, W, parts, F, U, K, X, L) in P.items():
        a = ao[m][0]; b = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, b, 1); w = np.round(w * 255); w[:, 0] += 255 - w.sum(1); lo = V.min(0); k = float((V.max(0) - lo).max()); w4 = len(V) > 65535
        J[m] = dict(v=len(V), lo=lo.round(5).tolist(), k=k, p=put(np.round((V - lo) / k * 65535).astype(np.uint16)), n=put(enc(N)), uv=put(np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16)), ix=put(F.astype(np.uint32 if w4 else np.uint16).ravel()), w=4 if w4 else 2, parts={p: [int(s) * 3, int(c) * 3] for p, (s, c) in parts.items()}, x=put(np.round(np.clip(X, 0, 1) * 255).astype(np.uint8)), b=put(b.astype(np.uint8)), bw=put(w.astype(np.uint8)), m=put(K.astype(np.uint8)), l=put(L.astype(np.uint8)), ao=put(np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)))
    clips = {}
    for n, c in j['clips'].items(): clips[n] = {**c, 'q': put(np.frombuffer(BIN[c['q'][0]:c['q'][0] + c['q'][1] * 2], '<i2')), 'h': put(np.frombuffer(BIN[c['h'][0]:c['h'][0] + c['h'][1] * 4], '<f4'))}
    aoL = {lk: [{} for _ in Ls] for lk, Ls in looks.items()}
    for m, (lo, D) in ao.items():
        base = np.round(np.clip(lo, 0, 1) * 255)
        for (lk, vi), (h, d) in D.items(): q = np.zeros(len(lo), np.uint8); q[h] = np.clip(np.round(np.clip(lo[h] + d, 0, 1) * 255) - base[h], 0, 255).astype(np.uint8); aoL[lk][vi][m] = put(q)
    o = {k: v for k, v in j.items() if k not in ('body', 'far', 'mini', 'looks', 'clips', 'gz', 'aoL')}; o.update(J, looks=looks, clips=clips, aoL=aoL, fix=90, gz=base64.b64encode(gzip.compress(b''.join(A), 9)).decode()); json.dump(o, open(f'{out}/man.json', 'w'), separators=(',', ':')); print('man.json', os.path.getsize(f'{out}/man.json') // 1024, 'KB', '몸', {m: J[m]['v'] for m in J})
    for m in P: print(m, {k: [sum(P[m][3].get(n, (0, 0))[1] for n in l) for l in L] for k, L in looks.items()})
    for n, im in tex.items(): Image.fromarray(im).save(f'{out}/man/{n}.webp', quality=95 if n.endswith('n') else 92, method=4); print(n, os.path.getsize(f'{out}/man/{n}.webp') // 1024, 'KB')
ORDER = ['base']
def bykind(L):
    """종류가 섞인 조각을 가른다(줄일 때 종류가 번지면 엉뚱한 색이 나온다)"""
    o = []
    for q in L:
        kd = q['K'][q['F'][:, 0]]; ks = np.unique(kd)
        if len(ks) == 1: o.append(q); continue
        for c in ks: u, i = np.unique(q['F'][kd == c], return_inverse=True); r = {k: v[u] for k, v in q.items() if k != 'F'}; r['F'] = i.reshape(-1, 3); r['K'] = np.full(len(u), c); o.append(r)
    return o
def lods(me, k_far, k_mini, drop=.02, drop2=.055):
    """한 조각씩 줄여 먼 몸 둘을 만든다"""
    o = []
    for k, dr in ((k_far, drop), (k_mini, drop2)):
        m = Mesh()
        for p, L in me.P.items():
            for q in bykind(L):
                e = np.linalg.norm(np.ptp(q['V'], axis=0)); 
                if e < dr: continue
                r = max(k, 10 / len(q['F'])); 
                if r < 1 and len(q['F']) > 12:
                    v, t, uv = decim_uv(q['V'], q['F'], q['U'][q['F']], r); 
                    if not len(t): continue
                    t, uvv, sc = split(t, uv); v = v[sc]; i = cKDTree(q['V']).query(v)[1]; n = nrm(v, t); key = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].reshape(-1); nn = np.stack([np.bincount(key, n[:, c]) for c in range(3)], 1)[key]; m.add(p, v, nn, t, uvv, q['W'][i], q['K'][i], q['X'][i], q['L'][0])
                else: m.add(p, q['V'], q['N'], q['F'], q['U'], q['W'], q['K'], q['X'], q['L'][0])
        o.append(m)
    return o


SLIM = dict(yhair=.62, shoes=.55, bare=.9, ydick=.8, yjack=.85, khair=1., faceA=.46, faceB=.41, faceC=.50, chair=.55, slit=.55, beard=.31, boots=.9, glove=.92, bala=.55, scarf=.55, gait=.60, helm=.70, ears=.55, phone=.62, pc=.74, mags=.70, magf=.80, rig=.72, holster=.65, beltp=.66, knee=.70, radio=.75, cargo=.74, belt=1., gup=.8, cap=.7, pack=.85, rpack=.8, coat=.85, cape=.8, hood=.8, htorso=.68, pauld=.55, fguard=.55, thighp=.6, shinp=.7, hhelm=.65, visor=.65, gas=.62, mask=.7, nvg=.6, shells=.5, collar=.8, fvis=.8, spec=.8, gogg=.8)
def slim(me):
    """가까운 몸의 부품을 눈에 안 띄게 줄인다. 옷과 군화, 장갑은 그대로"""
    for p, k in SLIM.items():
        if p in me.P: me.P[p] = bykind(me.P[p])
        for q in me.P.get(p, []):
            kd = q['K'][q['F'][:, 0]]
            if len(q['F']) < 60 or kd[0] == KIND['ghil']: continue
            v, t, uv = decim_uv(q['V'], q['F'], q['U'][q['F']], k); t, uvv, sc = split(t, uv); v = v[sc]; i = cKDTree(q['V']).query(v)[1]; n = nrm(v, t); key = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].reshape(-1); nn = np.stack([np.bincount(key, n[:, c]) for c in range(3)], 1)[key]; nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-9; o = q['N'][i]; nn = np.where((nn * o).sum(1, keepdims=True) > .6, nn, o); q.update(V=v, F=t, U=uvv, N=nn, W=q['W'][i], K=q['K'][i], X=q['X'][i], L=q['L'][i])
if __name__ == '__main__':
    import pickle; cl = pickle.load(open(f'{WD}/cloth.pkl', 'rb')); M = np.load(f'{WD}/cloth_sim.npz')['M']; b0, f0, m0 = (old(m) for m in ('body', 'far', 'mini')); looks = j['looks']; ms = dict(body=b0, far=f0, mini=m0)
    for me, c in zip((b0, f0, m0), cl):                                                                # 윗옷과 바지만 새것으로
        keep = []
        for q in me.P['base'] + me.P['hip']:
            f = q['F'][~np.isin(q['K'][q['F'][:, 0]], (0, 1, 2, 4))]; f = f[q['V'][f][..., 1].min(1) > 1.505]                       # 속옷은 목둘레만 남긴다
            if len(f): u, i = np.unique(f, return_inverse=True); keep.append({k: (v[u] if k != 'F' else i.reshape(-1, 3)) for k, v in q.items()})
        me.P['base'] = keep; me.P['hip'] = []; me.add('base', c['V'], c['N'], c['F'], c['U'], c['W'], c['K'], None, 1); me.P['base'] = me.P['base'][::-1]
    for me, c in zip((b0, f0, m0), pickle.load(open(f'{WD}/cloth_civ.pkl', 'rb'))): me.add('ybase', c['V'], c['N'], opened(c), c['U'], c['W'], c['K'], None, 1)
    # 얼굴 살의 아래 끝을 목 속으로 늘인다(목 뒤의 톱니를 없앤다)
    for me in ms.values():
        for p in ('faceA', 'faceB'):
            for q in me.P.get(p, []):
                F = q['F'][q['K'][q['F'][:, 0]] == KIND['skin']]
                if not len(F): continue
                e = {}
                for t in F.tolist():
                    for a, b in zip(t, t[1:] + t[:1]): e[(a, b)] = 1
                key = np.unique(np.round(q['V'], 4), axis=0, return_inverse=True)[1].reshape(-1); ks = {(key[a], key[b]) for a, b in e}; bd = [(a, b) for a, b in e if (key[b], key[a]) not in ks and max(q['V'][a][1], q['V'][b][1]) < 1.672]
                if not bd: continue
                par = {}; fd = lambda x: x if par.setdefault(x, x) == x else fd(par[x])
                for a, b in bd: par[fd(key[a])] = fd(key[b])
                grp = {}; [grp.setdefault(fd(key[a]), []).append((a, b)) for a, b in bd]; bd = [e_ for g_ in grp.values() if np.ptp(q['V'][[a for a, _ in g_]][:, 0]) > .085 for e_ in g_]           # 목 둘레만(입술과 콧구멍은 뺀다)
                if not bd: continue
                bd = np.array(bd); n = len(q['V']); u, i = np.unique(bd, return_inverse=True); i = i.reshape(-1, 2); add = {k: v[u].copy() for k, v in q.items() if k != 'F'}; fz = ss(-.2, .7, (add['V'][:, 2] - .045) / .08); add['V'][:, 1] -= .070 - .035 * fz; add['V'][:, 0] *= .92; add['V'][:, 2] = .040 + (add['V'][:, 2] - .040) * (.94 - .26 * fz)
                for k in add: q[k] = np.concatenate([q[k], add[k]])
                q['F'] = np.concatenate([q['F'], np.stack([bd[:, 1], bd[:, 0], n + i[:, 0]], 1), np.stack([bd[:, 1], n + i[:, 0], n + i[:, 1]], 1)])
        for q in me.P.get('beard', []):                                                              # 수염은 세 겹이면 넉넉하다
            q['F'] = q['F'][np.abs(q['X'][q['F'][:, 0]] - .75) > .05]
    tex = dict(cloth_n=np.asarray(Image.open(f'{WD}/c0.png')), cloth_c=np.asarray(Image.open(f'{WD}/c1.png')))
    if os.path.exists(f'{WD}/gear.pkl'): import mangear; G = pickle.load(open(f'{WD}/gear.pkl', 'rb')); mangear.dress(ms, looks, G); tex.update(gear_n=np.asarray(Image.open(f'{WD}/g0.png')), gear_c=np.asarray(Image.open(f'{WD}/g1.png')))
    else: z = np.full((2048, 2048, 3), 128, np.uint8); tex.update(gear_n=z, gear_c=z)
    MORE = ['stand', 'armp', 'boots', 'glove']; looks.update({k: [L + [p for p in MORE if p not in L] for L in Ls] for k, Ls in looks.items() if k not in ('yoon', 'keeper')})
    looks['yoon'] = [['ybase', 'faceA', 'yhair', 'glasses', 'ydick', 'ypan', 'yjack', 'badge', 'ybelt', 'shoes', 'bare']]; looks['keeper'] = [['base', 'boots', 'glove', 'faceB', 'khair', 'kcol', 'coat', 'pc', 'belt', 'holster', 'kdev', 'armp']]
    looks['mate1'] = [[{'faceA': 'faceB'}.get(p, p) for p in L] + ['beard'] * ('beard' not in L) for L in looks['mate1']]; looks['mate2'] = [[p for p in L if p not in ('faceB', 'faceA', 'beard', 'spec', 'pack')] + ['faceC', 'chair'] for L in looks['mate2']]          # 까치: 수염 난 고참 남자. 두루미: 여자 저격수
    looks['vip'] = [L + ['cbelt'] for L in looks['vip'] if 'cbelt' not in L] or looks['vip']; slim(b0); write(ms, looks, M, out, tex); print(round(time.time() - T0), '초')
