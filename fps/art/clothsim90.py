"""군복 윗옷과 바지: MakeHuman 몸의 면으로 옷본을 떠 천으로 흘러내리게 한다(직접 짠 풀이: 이음 길이, 몸, 천끼리, 조끼와 끈이 누르는 자리): 쉬는 자세에서 총을 든 자세로 옮기며 주름이 잡히게 하고, 그 자세의 점을 저장한다. python gsim.py 자세.json 저장.npz [프레임]"""
import sys, os, json, bpy, numpy as np; ART = '/home/user/claude-usage-meter/.claude/worktrees/agent-a4fabdb0d8d79ad72/fps/art'; sys.path.insert(0, ART)
import mh, rig; from rig import B
from soldier import gweights, NK
pj, out = sys.argv[1:3]; FR = int(sys.argv[3]) if len(sys.argv) > 3 else 60; LV = int(os.environ.get('LV', 2)); bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; SC.render.threads_mode = 'FIXED'; SC.render.threads = 2
P = mh.male(.62, .6); P[:, 1] -= P[:, 1].min(); K = 1.83 / 2.205; P *= K; r = rig.human(P, K * 1.02); J = r.J[:23]; PAR = rig.PAR[:23]; W = gweights(P); FB, _, _, reg = mh.faces()
q = json.load(open(pj)); Rq = np.array(q['R']); Pp = np.array(q['P']) - [q.get('ox', -20), 0, q.get('oz', -1.6)]
def qm(q): x, y, z, w = q / np.linalg.norm(q); return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
QC = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(pj)), 'pose_crouch.json')))['R']); MID = float(os.environ.get('MID', .55))
def slp(a, b, t):
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); b = b if a @ b >= 0 else -b; th = np.arccos(np.clip(a @ b, -1, 1)); s = np.sin(th); return a * (1 - t) + b * t if s < 1e-4 else (a * np.sin((1 - t) * th) + b * np.sin(t * th)) / s
def bones(t):
    """쉬는 자세 → 반쯤 앉은 자세 → 총 든 자세. 앉았다 일어나며 무릎과 가랑이에 주름이 남는다"""
    I_ = np.array([0, 0, 0, 1.]); R = []; qm_ = [slp(Rq[i], QC[i], MID if i < 3 or i > 12 else MID * .3) for i in range(23)]
    for i in range(23): R.append(qm(slp(I_, qm_[i], t / .5) if t < .5 else slp(qm_[i], Rq[i], (t - .5) / .5)))
    p = [J[0] + (Pp[0] - J[0]) * t]
    for i in range(1, 23): p.append(R[PAR[i]] @ (J[i] - J[PAR[i]]) + p[PAR[i]] if t < 1 else Pp[i])
    M = np.zeros((23, 3, 4)); M[:, :, :3] = R; M[:, :, 3] = np.array(p) - np.einsum('nij,nj->ni', np.array(R), J); return M
def bones0(t):
    """t: 0 쉬는 자세, 1 총 든 자세"""
    R = []
    for i in range(23): a = np.array([0, 0, 0, 1.]); b = Rq[i] / np.linalg.norm(Rq[i]); b = b if b[3] >= 0 else -b; th = np.arccos(np.clip(b[3], -1, 1)); s = np.sin(th); R.append(qm(b if t >= 1 or s < 1e-4 else (a * np.sin((1 - t) * th) + b * np.sin(t * th)) / s))
    p = [J[0] + (Pp[0] - J[0]) * t]
    for i in range(1, 23): p.append(R[PAR[i]] @ (J[i] - J[PAR[i]]) + p[PAR[i]] if t < 1 else Pp[i])
    M = np.zeros((23, 3, 4)); M[:, :, :3] = R; M[:, :, 3] = np.array(p) - np.einsum('nij,nj->ni', np.array(R), J); return M
def skin(V, G, M): A = np.einsum('vb,bij->vij', G, M); return np.einsum('vij,vj->vi', A[:, :, :3], V) + A[:, :, 3]
def nrm(V, F):
    N = np.zeros_like(V); f = np.asarray(F); fn = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]]); [np.add.at(N, f[:, k], fn) for k in range(f.shape[1])]; return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
# ── 옷본: 몸의 면을 떼어 근육의 굴곡을 펴고 넉넉하게 키운다
VB = P.copy(); hd = W[:, [B['head'], B['neck']]].sum(1); hand = W[:, B['handL']] + W[:, B['handR']]; foot = W[:, [B[x + c] for x in ('foot', 'toe') for c in 'LR']].sum(1); body = reg < 255
ANK = .125; armw = W[:, [B[x + c] for x in ('arm', 'fore', 'hand') for c in 'LR']].sum(1); c_ = VB[FB].mean(1); ok = body[FB].all(1) & (hand[FB].max(1) < .55) & (c_[:, 1] > ANK) & (c_[:, 1] < 1.625) & ((np.abs(c_[:, 0]) > .2) | (c_[:, 1] < 1.60))
legw = W[:, [B[x + c] for x in ('thigh', 'shin', 'foot') for c in 'LR']].sum(1); isarm = armw[FB].mean(1) > .5
Fs = FB[ok & (c_[:, 1] > .985)]; Fp = FB[ok & (c_[:, 1] < 1.075) & ~isarm]
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def smooth(V, F, it, keep=None, k=.5):
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); E = np.unique(np.sort(E, 1), axis=0); n = np.zeros(len(V)); np.add.at(n, E.ravel(), 1); V = V.copy()
    for _ in range(it): S = np.zeros_like(V); np.add.at(S, E[:, 0], V[E[:, 1]]); np.add.at(S, E[:, 1], V[E[:, 0]]); Q = V + (S / np.maximum(n, 1)[:, None] - V) * k; V = Q if keep is None else np.where(keep[:, None], V, Q)
    return V
def take(F): u, i = np.unique(F, return_inverse=True); return u, i.reshape(-1, 4)
us, Fs2 = take(Fs); up_, Fp2 = take(Fp); F = np.concatenate([Fs2, Fp2 + len(us)]); idx = np.concatenate([us, up_]); V = VB[idx]; G = W[idx]; ip = np.arange(len(idx)) >= len(us); print('옷본 점', len(V), '면', len(F), '윗옷', len(Fs2), '바지', len(Fp2))
E0 = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]); ue, ct = np.unique(np.sort(E0, 1), axis=0, return_counts=True); edge = np.zeros(len(V), bool); edge[ue[ct == 1].ravel()] = True
# 단 끝을 반듯하게: 바짓단, 허리, 윗옷 밑단은 수평으로, 소맷부리는 팔에 직각으로
b_ = edge & ip & (V[:, 1] < .4); V[b_, 1] = .130; b_ = edge & ip & (V[:, 1] > .8); V[b_, 1] = 1.072; b_ = edge & ~ip & (V[:, 1] < 1.03) & (np.abs(V[:, 0]) < .25); V[b_, 1] = .992
for c, sg in (('L', 1), ('R', -1)):
    je, jh = J[B['fore' + c]], J[B['hand' + c]]; d = (jh - je) / np.linalg.norm(jh - je); b_ = edge & ~ip & (V[:, 0] * sg > .3); t = (V[b_] - je) @ d; V[b_] += d * (np.median(t) - t)[:, None]
Vs = smooth(V, F, 14, edge); N = nrm(Vs, F); G = smooth(np.where(G > 1e-3, G, 0), F, 3); G /= G.sum(1, keepdims=True); V = Vs
def axis(V, a, b): t = ((V - a) @ (b - a)) / ((b - a) @ (b - a)); return t, a + np.clip(t, -.3, 1.3)[:, None] * (b - a)
R0 = V + N * .006; S0 = V + N * .006; Z3 = np.array([0, 0, -.005]); tors = ~ip & (G[:, [B[x + c] for x in ('arm', 'fore', 'hand') for c in 'LR']].sum(1) < .5); Dp = np.zeros((len(V), 2))
for c, sg in (('L', 1), ('R', -1)):
    ja, je, jh = J[B['arm' + c]], J[B['fore' + c]], J[B['hand' + c]]; aw = G[:, B['arm' + c]] + G[:, B['fore' + c]] + G[:, B['hand' + c]]; arm = ~ip & (aw > .02) & (V[:, 0] * sg > 0); t1, c1 = axis(V, ja, je); t2, c2 = axis(V, je, jh); fw = ss(-.12, .12, t2) ; C = c1 * (1 - fw[:, None]) + c2 * fw[:, None]; L1, L2 = np.linalg.norm(je - ja), np.linalg.norm(jh - je); d1, d2 = (je - ja) / L1, (jh - je) / L2
    D_ = V - C; rad = np.linalg.norm(D_, axis=1); want = np.where(fw < .5, (.074 - .004 * np.clip(t1, 0, 1)), .068 - .018 * ss(.1, .95, t2)); k = np.maximum(1, want / np.maximum(rad, .02)); k = 1 + (k - 1) * ss(.12, .55, t1) * ss(.45, .95, aw); print(c, '소매 반지름', rad[arm & (t1 > .5)].mean().round(3), '넓힘', k[arm & (t1 > .4)].mean().round(2))
    R0[arm] = (C + (R0 - C) * (k * 1.04)[:, None])[arm]; S0[arm] = (C + (S0 - C) * (1 + (k - 1) * .85)[:, None])[arm]
    R0[arm] += (d1 * (np.clip(t1, 0, 1) * L1 * .14)[:, None] * (1 - fw)[:, None] + fw[:, None] * (d1 * L1 * .14 + d2 * (np.clip(t2, 0, 1.2) * L2 * .20)[:, None]))[arm]
    kk = ss(.70, .93, t2) * (aw > .5); d = S0 - c2; r_ = np.linalg.norm(d, axis=1); S0 = np.where((arm & (kk > 0))[:, None], c2 + d * (1 - kk + kk * .040 / np.maximum(r_, 1e-3))[:, None], S0)
    jt, jk, jf = J[B['thigh' + c]], J[B['shin' + c]], J[B['foot' + c]]; lg = ip & (V[:, 0] * sg > 0); yy = V[:, 1]; ca = jt + ((yy - jt[1]) / (jk[1] - jt[1]))[:, None] * (jk - jt); cb = jk + ((yy - jk[1]) / (jf[1] - jk[1]))[:, None] * (jf - jk); th = yy > jk[1]; C = np.where(th[:, None], ca, cb); D_ = (V - C) * [1, 0, 1]; rad = np.linalg.norm(D_, axis=1); want = np.interp(yy, [.12, .30, .55, .75, .90], [.086, .098, .103, .114, .110]); k = np.maximum(1, want / np.maximum(rad, .03)); k = 1 + (k - 1) * ss(.98, .80, yy); inn = ss(.0, .05, V[:, 0] * sg); k = 1 + (k - 1) * (.75 + .25 * inn)
    for X, f in ((R0, 1.05), (S0, .88)): X[lg] += (D_ * ((k - 1) * f)[:, None])[lg]
R0[tors] = (R0[tors] - Z3) * [1.07, 1.015, 1.09] + Z3; S0[tors] = (S0[tors] - Z3) * [1.035, 1, 1.05] + Z3
cr = np.exp(-(V[:, 0] / .050) ** 2) * ss(1.00, .92, V[:, 1]) * ss(.70, .82, V[:, 1]) * ip; R0[:, 1] -= .062 * cr; S0[:, 1] -= .050 * cr; print('가랑이', V[ip & (np.abs(V[:, 0]) < .01)][:, 1].min().round(3)); HEM = .172; yb = ip & (V[:, 1] < .56); y = V[:, 1]; t = np.clip((.56 - y) / (.56 - V[ip][:, 1].min()), 0, 1); S0[yb, 1] = (.56 - t * (.56 - HEM))[yb]; lw = ip & (V[:, 1] < .95); R0[lw, 1] = (np.where(yb, .56 - t * (.56 - HEM) * 1.05, V[:, 1]) - .034 * np.clip((.95 - V[:, 1]) / .39, 0, 1))[lw]
for c, sg in (('L', 1), ('R', -1)): jk, jf = J[B['shin' + c]], J[B['foot' + c]]; m_ = yb & (V[:, 0] * sg > 0); a = jk + ((S0[:, 1] - jk[1]) / (jf[1] - jk[1]))[:, None] * (jf - jk); d = (S0 - a) * [1, 0, 1]; r_ = np.linalg.norm(d, axis=1); kk = ss(HEM + .055, HEM + .004, S0[:, 1]); S0[m_] = (a + d * (1 - kk + kk * .0595 / np.maximum(r_, 1e-3))[:, None])[m_]
pin = np.zeros(len(V)); pin[~ip & (V[:, 1] > 1.565) & (np.abs(V[:, 0]) < .12)] = 1; pin[ip & (S0[:, 1] < HEM + .010)] = 1; pin[ip & (V[:, 1] > 1.03)] = 1
wb = ~ip & (V[:, 1] < 1.14); k = np.exp(-(np.maximum(V[:, 1] - 1.0, 0) / .035) ** 2)[:, None]; S0[wb] = (S0 * (1 - k) + (VB[idx] + N * .009) * k)[wb]; pin[~ip & (V[:, 1] < 1.012)] = 1
for c, sg in (('L', 1), ('R', -1)): t2, _ = axis(V, J[B['fore' + c]], J[B['hand' + c]]); pin[~ip & (t2 > .90) & (G[:, B['fore' + c]] + G[:, B['hand' + c]] > .6) & (V[:, 0] * sg > 0)] = 1
U = None; uv = None; root = ip.astype(int)
def obj(n, V, F):
    me = bpy.data.meshes.new(n); me.from_pydata(V.tolist(), [], [list(map(int, f)) for f in F]); o = bpy.data.objects.new(n, me); SC.collection.objects.link(o); return o
# 잘게 나누기: 점, 무게, uv 를 함께
import bmesh
def subdiv(V, F, A, lv, smooth=True):
    """Catmull-Clark. A: 점마다의 값(n, k) 을 함께 나른다"""
    n = A.shape[1] if A is not None else 0; F = [tuple(map(int, f)) for f in F]
    for _ in range(lv):
        nV = len(V); X = np.concatenate([V, A], 1) if n else V; f = np.array(F); fc = X[f].mean(1); E = {}; ef = []; ed = []
        for i, q_ in enumerate(F):
            for a, b in zip(q_, q_[1:] + q_[:1]):
                k = (a, b) if a < b else (b, a)
                if k not in E: E[k] = len(ed); ed.append(k); ef.append([])
                ef[E[k]].append(i)
        ed = np.array(ed); mid = X[ed].mean(1); bd = np.array([len(x) == 1 for x in ef]); ep = mid.copy(); g2 = np.array([x if len(x) > 1 else [x[0], x[0]] for x in [y_[:2] for y_ in ef]]); inn = (mid * 2 + fc[g2[:, 0]] + fc[g2[:, 1]]) / 4; ep[~bd] = inn[~bd]
        val = np.zeros(nV); np.add.at(val, ed[:, 0], 1); np.add.at(val, ed[:, 1], 1); sF = np.zeros((nV, X.shape[1])); cF = np.zeros(nV); [(np.add.at(sF, f[:, k], fc), np.add.at(cF, f[:, k], 1)) for k in range(4)]; sE = np.zeros_like(sF); np.add.at(sE, ed[:, 0], mid); np.add.at(sE, ed[:, 1], mid); bV = np.zeros(nV, bool); bV[ed[bd].ravel()] = True
        vp = (sF / np.maximum(cF, 1)[:, None] + 2 * sE / np.maximum(val, 1)[:, None] + (val - 3)[:, None] * X) / np.maximum(val, 1)[:, None]; sB = np.zeros_like(sF); cB = np.zeros(nV); eb = ed[bd]; np.add.at(sB, eb[:, 0], X[eb[:, 1]]); np.add.at(sB, eb[:, 1], X[eb[:, 0]]); np.add.at(cB, eb.ravel(), 1); vb = X * .75 + sB / np.maximum(cB, 1)[:, None] * .25; vp[bV] = vb[bV]; vp[val == 0] = X[val == 0]
        nE = len(ed); X = np.concatenate([vp, ep, fc]); nf = []
        for i, q_ in enumerate(F):
            e = [nV + E[(a, b) if a < b else (b, a)] for a, b in zip(q_, q_[1:] + q_[:1])]; nf += [(q_[k], e[k], nV + nE + i, e[k - 1]) for k in range(4)]
        F = nf; V = X[:, :3]; A = X[:, 3:] if n else None
    return V, np.array(F), A
if __name__ == '__main__':
    A = np.concatenate([S0, G, pin[:, None], ip[:, None].astype(float), V[:, 1:2], V[:, 0:1], V[:, 2:3]], 1); V2, F2, A2 = subdiv(R0, F, A, LV); S2, G2, pin2 = A2[:, :3], np.maximum(A2[:, 3:26], 0), A2[:, 26]; G2 /= G2.sum(1, keepdims=True); print('천 점', len(V2), '면', len(F2))
    # 뼈 무게를 부드럽게: 팔꿈치와 무릎에서 꺾이지 않게
    STEP = 1
    from scipy.spatial import cKDTree; import time; t0 = time.time(); n = len(V2); X = V2.copy(); Fq = F2
    # 이음: 결 방향(뼈대), 비스듬한 방향, 한 칸 건너
    def edges(a): a = np.sort(a, 1); a = a[a[:, 0] != a[:, 1]]; return np.unique(a, axis=0)
    ES = edges(np.concatenate([Fq[:, [0, 1]], Fq[:, [1, 2]], Fq[:, [2, 3]], Fq[:, [3, 0]]])); ED = edges(np.concatenate([Fq[:, [0, 2]], Fq[:, [1, 3]]]))
    from collections import defaultdict; ef = defaultdict(list)
    q0, q1, q2, q3 = Fq.T; own = np.concatenate([np.stack([q0, q1, q2, q3], 1), np.stack([q1, q2, q3, q0], 1), np.stack([q2, q3, q0, q1], 1), np.stack([q3, q0, q1, q2], 1)]); key = np.sort(own[:, :2], 1); flip = own[:, 0] > own[:, 1]; o_ = np.lexsort((key[:, 1], key[:, 0])); ks, os_, fs = key[o_], own[o_], flip[o_]; same = (ks[1:] == ks[:-1]).all(1); i_ = np.nonzero(same)[0]; A_, B_ = os_[i_], os_[i_ + 1]
    EB = edges(np.concatenate([np.stack([A_[:, 2], np.where(fs[i_] == fs[i_ + 1], B_[:, 2], B_[:, 3])], 1), np.stack([A_[:, 3], np.where(fs[i_] == fs[i_ + 1], B_[:, 3], B_[:, 2])], 1)]))
    ln = lambda E, V: np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); k = ln(EB, V2) > 1e-4; EB = EB[k]
    def color(E):
        """같은 점을 나누지 않는 묶음으로"""
        c = np.full(len(E), -1); left = np.arange(len(E)); k = 0; rs = np.random.RandomState(1)
        while len(left):
            pr = rs.permutation(len(left)).astype(float); best = np.full(n, np.inf); e = E[left]; np.minimum.at(best, e[:, 0], pr); np.minimum.at(best, e[:, 1], pr); w = (best[e[:, 0]] == pr) & (best[e[:, 1]] == pr); sel = left[w]; used = np.zeros(n, bool); used[E[sel].ravel()] = True; left = left[~w]
            for _ in range(5):
                e = E[left]; f_ = ~used[e[:, 0]] & ~used[e[:, 1]]; cand = left[f_]
                if not len(cand): break
                pr = rs.permutation(len(cand)).astype(float); best = np.full(n, np.inf); e = E[cand]; np.minimum.at(best, e[:, 0], pr); np.minimum.at(best, e[:, 1], pr); w = (best[e[:, 0]] == pr) & (best[e[:, 1]] == pr); s2 = cand[w]; used[E[s2].ravel()] = True; sel = np.concatenate([sel, s2]); left = np.setdiff1d(left, s2, assume_unique=True)
            c[sel] = k; k += 1
        return [np.nonzero(c == i)[0] for i in range(k)]
    grp = [(E, ln(E, V2), color(E), ks_, kc_) for E, ks_, kc_ in ((ES, 1., .75), (ED, .22, .10), (EB, .0, float(os.environ.get('KB', .10))))]; print('이음', [len(g[0]) for g in grp], '묶음', [len(g[2]) for g in grp], round(time.time() - t0), '초', flush=True)
    inv = np.where(pin2 > .5, 0., 1.)
    # 몸: 점을 촘촘히 뿌려 두고 가장 가까운 점의 법선으로 민다
    fb = FB[(reg[FB] < 255).all(1)]; bc = np.concatenate([np.arange(len(P)).repeat(1)[:0], ]); Bv = P + nrm(P, fb) * .001; wts = [(1, 0, 0, 0), (.25,) * 4, (.5, .5, 0, 0), (0, .5, .5, 0), (.625, .125, .125, .125), (.125, .625, .125, .125), (.125, .125, .625, .125), (.125, .125, .125, .625)]
    hdm = (W[:, B['head']] < .5); fbk = fb[hdm[fb].all(1)]
    def bodypts(M):
        V_ = skin(Bv, W, M); N_ = nrm(V_, fb); return np.concatenate([np.einsum('k,fkj->fj', np.array(w), V_[fbk]) for w in wts]), np.concatenate([np.einsum('k,fkj->fj', np.array(w), N_[fbk]) for w in wts])
    # 바깥에서 누르는 것: 조끼 밑, 무릎 보호대 끈, 허리띠
    armw2 = G2[:, [B[x + c] for x in ('arm', 'fore', 'hand') for c in 'LR']].sum(1); ps = V2[:, 1] * 0; isp = np.zeros(n, bool); isp[:] = A2[:, 27] > .5; y0 = A2[:, 28]; ax0 = np.abs(A2[:, 29]); dmax = np.where(isp, .042, .030); FRIC = float(os.environ.get('FRIC', .75)); t_ = ~isp & (armw2 < .30) & (ax0 < .17); dmax[t_] = .024; dmax[t_ & (y0 > 1.13) & (y0 < 1.47) & (ax0 < .150)] = .0125
    kn = J[B['shinL']][1]; dmax[isp & (np.abs(y0 - (kn + .070)) < .013)] = .012; dmax[isp & (np.abs(y0 - (kn - .075)) < .013)] = .012; dmax[isp & (y0 > .955)] = .009
    hemv = isp & (y0 < .4); pinV = S2; xp = X.copy(); SUB = int(os.environ.get('SUB', 6)); IT = int(os.environ.get('IT', 4)); MOVE = int(FR * .7); h = 1 / 60 / SUB * 2.; TH = .0035; g = np.array([0, -9.8, 0.]) * float(os.environ.get('GRAV', .5)); bp0 = None; rs = np.random.RandomState(4); X += rs.normal(size=X.shape) * .0004; near = None
    Fr = np.zeros(n)
    for f in range(FR):
        for s_ in range(SUB):
            t = min(1., (f + (s_ + 1) / SUB) / MOVE); M = bones(t); BP, BN = bodypts(M); tree = cKDTree(BP); tgt = skin(V2 + (S2 - V2) * np.where(hemv[:, None], np.array([ss(0, .35, t), ss(.35, .95, t), ss(0, .35, t)], float), float(ss(0, .7, t))), G2, M); damp = .985 if f < MOVE else .93
            v = (X - xp) * damp; vm = np.linalg.norm(v, axis=1, keepdims=True); v *= np.minimum(1, .012 / np.maximum(vm, 1e-9)); xp = X.copy(); X = X + (v + g * h * h) * inv[:, None]; pi_ = inv == 0; X[pi_] = tgt[pi_]
            for it in range(IT):
                for E, L0, cs, ks_, kc_ in grp:
                    for c in cs:
                        a, b = E[c, 0], E[c, 1]; d = X[b] - X[a]; L = np.sqrt((d * d).sum(1)) + 1e-9; w = inv[a] + inv[b]; k = np.where(L > L0[c], ks_, kc_); q = (k * (L - L0[c]) / L / np.maximum(w, 1e-9) * (w > 0))[:, None] * d; X[a] += q * inv[a][:, None]; X[b] -= q * inv[b][:, None]
                if it % 2 == 1 or it == IT - 1:
                    _, i = tree.query(X, workers=2); r = X - BP[i]; d = (r * BN[i]).sum(1); m = (d < TH) & (inv > 0) & ((r * r).sum(1) < .0036); X[m] += (BN[i[m]] * (TH - d[m])[:, None]); fr_ = X[m] - xp[m]; fr_ -= BN[i[m]] * (fr_ * BN[i[m]]).sum(1)[:, None]
                    if bp0 is not None: fr_ = fr_ - (BP[i[m]] - bp0[i[m]])
                    X[m] -= fr_ * FRIC; m = (d > dmax) & (inv > 0) & (f > 3); X[m] -= BN[i[m]] * ((d[m] - dmax[m]) * .6)[:, None]
            # 천끼리: 옷본에서 먼데 가까이 온 점을 떼어 놓는다
            if s_ % 3 == 2 and f > 4:
                D = .0062; pr = cKDTree(X).query_pairs(D, output_type='ndarray'); pr = pr[np.linalg.norm(V2[pr[:, 0]] - V2[pr[:, 1]], axis=1) > .022] if len(pr) else pr
                if len(pr): d = X[pr[:, 1]] - X[pr[:, 0]]; L = np.linalg.norm(d, axis=1) + 1e-9; q = d / L[:, None] * ((D - L) * .5)[:, None]; cn = np.zeros(n); np.add.at(cn, pr.ravel(), 1); mv = np.zeros_like(X); np.add.at(mv, pr[:, 0], -q); np.add.at(mv, pr[:, 1], q); X += mv / np.maximum(cn, 1)[:, None] * inv[:, None]
            bp0 = BP
        if (f + 1) % 5 == 0 or f == FR - 1: print(f + 1, round(time.time() - t0), '초', X.min(0).round(2), X.max(0).round(2), '빠르기', np.median(np.linalg.norm(X - xp, axis=1)).round(5), flush=True); np.savez(out, X=X, F=F2, G=G2, pin=pin2, ip=isp, S=S2, R=V2, M=M, V0=V, F0=F, R0=R0, J=J, G0=G, idx=idx, B0=A2[:, 28:31], uvw=A2[:, 27:])
