"""1인칭 장갑. 손의 살(MakeHuman, CC0) 위에 재단 선, 박음질, 마디 주름, 고무 덧댐을 '자리마다의 높이' 로 적고, 그 높이를 그림의 칸마다 직접 셈해 법선과 색 판을 만든다.
굽기를 거치지 않아 실밥 한 올(0.5mm)까지 또렷하다. 손가락이 꺾이는 마디에는 반만 도는 뼈를 하나씩 더해 마디가 꺼지지 않게 한다.
사진에서 본 특징: 손등은 결이 보이는 늘어나는 천에 힘줄을 따라 난 고무 줄, 마디 뒤를 가로지르는 이음선, 마디 위의 덧댐, 손가락 옆면의 이음선과 겹박음질, 마디의 가로 주름, 엄지와 검지 사이의 가죽 덧댐, 끝마디를 감싼 가죽, 손목의 찍찍이 띠와 오그라든 단.
python glove90.py data폴더 [크기]"""
import sys, os, json, gzip, base64, bpy, numpy as np; from math import radians, pi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hand import Hand, nz; from kit import obj, smooth, reset; from glove import dense, noise, sst
from PIL import Image; from scipy.ndimage import distance_transform_edt, gaussian_filter
g_ = lambda x, w: np.exp(-(x / w) ** 2)
box = lambda x, a, b, e: sst(x, a - e, a + e) * (1 - sst(x, b - e, b + e))


class Shape:
    """손 한 짝의 자리 셈. P 는 쉬는 자세의 살 위의 점(mm), W 는 뼈 무게"""
    def __init__(s, h):
        s.h = h; b = h.bones.index; s.w = b('wrist'); s.A = np.stack([h.d, h.k, h.n], 1); s.F = {}
        for f in range(1, 6):
            i = [b(f'finger{f}-{k}') for k in (1, 2, 3)]; J = [h.head[i[0]], h.head[i[1]], h.head[i[2]], h.tail[i[2]]]; v = [nz(J[k + 1] - J[k]) for k in range(3)]; bk = [-nz(np.cross(h.ax[i[k]], v[k])) for k in range(3)]; L = [np.linalg.norm(J[k + 1] - J[k]) for k in range(3)]; s.F[f] = dict(i=i, J=np.array(J), v=v, bk=bk, L=L, c=np.concatenate([[0], np.cumsum(L)]))
        s.web = h.head[b('finger1-2')] * .52 + h.head[b('finger2-1')] * .48
    def finger(s, f, P):
        """손가락을 따라 잰 길이 s, 둘레 각 a(0 이 등, ±pi 가 바닥), 축까지의 거리 r"""
        q = s.F[f]; best = np.full(len(P), 1e9); S = np.zeros(len(P))
        for k in range(3):
            t = np.clip((P - q['J'][k]) @ q['v'][k], -30 if k == 0 else 0, q['L'][k] + (14 if k == 2 else 0)); d = np.linalg.norm(P - q['J'][k] - np.outer(t, q['v'][k]), axis=1); m = d < best; best[m] = d[m]; S[m] = q['c'][k] + t[m]
        w1, w2 = sst(S, q['c'][1] - 7, q['c'][1] + 7)[:, None], sst(S, q['c'][2] - 7, q['c'][2] + 7)[:, None]; V = nz(np.array(q['v'][0]) * (1 - w1) + (np.array(q['v'][1]) * (1 - w2) + np.array(q['v'][2]) * w2) * w1); B = np.array(q['bk'][0]) * (1 - w1) + (np.array(q['bk'][1]) * (1 - w2) + np.array(q['bk'][2]) * w2) * w1; B = nz(B - V * (B * V).sum(1, keepdims=True)); E = np.cross(B, V)
        C = np.empty_like(P)
        for c in range(3): C[:, c] = np.interp(S, np.concatenate([[-30], q['c'], [q['c'][3] + 14]]), np.concatenate([[q['J'][0][c] - 30 * q['v'][0][c]], q['J'][:, c], [q['J'][3][c] + 14 * q['v'][2][c]]]))
        D = P - C; x, y = (D * B).sum(1), (D * E).sum(1); return S, np.arctan2(y, x), np.hypot(x, y)
    def field(s, P, N, W, fine=True):
        """높이(mm)와 재질. 재질 [가죽, 고무, 띠], 실밥, 골, 닳음"""
        h = s.h; n = len(P); Q = (P - h.head[s.w]) @ s.A; d, k, z = Q.T; pal = N @ h.n; T = np.full(n, 1.15); lea = np.zeros(n); rub = np.zeros(n); thr = np.zeros(n); cav = np.zeros(n); wear = np.zeros(n)
        fw = {f: W[:, s.F[f]['i']].sum(1) for f in range(1, 6)}; back = sst(-pal, .05, .40); fing = sum(fw[f] for f in (2, 3, 4, 5)); body = 1 - np.clip(fing + W[:, s.F[1]['i'][1]] + W[:, s.F[1]['i'][2]], 0, 1)
        def stitch(x, along, off, w=.30, pitch=3.0):
            """이음선에서 off 만큼 떨어진 박음질. 실은 살짝 솟고 구멍은 패인다"""
            nonlocal T, thr, cav
            u = np.abs(along / pitch % 1 - .5) * 2; a = np.exp(-((x - off) / w) ** 4) * (1 - sst(u, .62, .80)); hole = g_(x - off, .42) * sst(u, .84, .97); T = T + a * .24 - hole * .30 - g_(x - off, .85) * .13; thr = np.maximum(thr, a); cav = np.maximum(cav, hole * .9 + g_(x - off, .8) * .22)
        def seam(x, m=1., w=.42, up=.26):
            """두 조각이 맞닿은 골과 그 옆의 도톰한 시접"""
            nonlocal T, cav
            T = T + m * (up * (g_(x - 1.0, .8) + g_(x + 1.0, .8)) - .62 * g_(x, w)); cav = np.maximum(cav, m * g_(x, w * 1.1))
        # ── 손바닥은 가죽, 손등은 천
        ed = .10 + .10 * noise(P, .012, 1); lea = np.maximum(lea, sst(pal, ed - .05, ed + .05)) * 1.
        # ── 손가락
        for f in range(1, 6):
            S, a, r = s.finger(f, P); q = s.F[f]; c1, c2, c3 = q['c'][1:]; m = fw[f] if f > 1 else W[:, q['i'][1]] + W[:, q['i'][2]]; m = sst(m, .35, .75); aa = np.abs(a)
            if m.max() < 1e-3: continue
            s0 = c1 * .30 if f > 1 else c1 + 6; on = m * sst(S, s0 - 4, s0 + 4) if f > 1 else m * sst(S, s0 - 5, s0 + 3)
            tip0 = c2 + q['L'][2] * (.30 if f > 1 else .26); cap = sst(S + 1.8 * np.cos(a), tip0 - .25, tip0 + .25); A0 = 1.36
            l = np.maximum(sst(aa, A0 - .03, A0 + .03), cap); lea = lea * (1 - on) + l * on; x = (aa - A0) * r; below = 1 - sst(S, tip0 - 1.0, tip0 + .5)
            seam(x, on * below); keep = (T, thr, cav)
            T, thr, cav = T.copy(), thr.copy(), cav.copy(); stitch(x, S + (a > 0) * 1.3, 1.55); sel = on * below; T = keep[0] * (1 - sel) + T * sel; thr = keep[1] * (1 - sel) + thr * sel; cav = keep[2] * (1 - sel) + cav * sel
            xc = S + 1.8 * np.cos(a) - tip0; top = m * (1 - sst(aa, A0 + .1, A0 + .25)); keep = (T, thr, cav); T, thr, cav = T.copy(), thr.copy(), cav.copy(); T = T + .30 * sst(xc, -.35, .35); cav = np.maximum(cav, g_(xc + .25, .5) * .85); stitch(xc, a * r, 1.35); stitch(xc, a * r + 1.4, 3.0); T = keep[0] * (1 - top) + T * top; thr = keep[1] * (1 - top) + thr * top; cav = keep[2] * (1 - top) + cav * top
            # 마디: 등은 도톰한 가로 주름, 바닥은 접힌 골
            for j, (cj, amp) in enumerate(((c1, 1.), (c2, .85)) if f > 1 else ((c2, 1.),)):
                e = S - cj; wv = e + .5 * noise(P, .06, 2); up = g_(e, 6.8) * m * (1 - sst(aa, .95, 1.30)); pl = np.cos(wv * 2 * pi / 3.1); T = T + up * amp * (.34 * pl + .28); cav = np.maximum(cav, up * sst(-pl, .45, 1.) * .60)
                dn = m * sst(aa, 1.55, 2.0)
                for o, gv in ((-3.6, .5), (0, 1.), (3.4, .55)): y = e - o + 1.1 * noise(P, .05, 2) * (1 + abs(o) * .1); T = T - dn * gv * .75 * g_(y, .75) + dn * gv * .36 * (g_(y - 2.0, 1.2) + g_(y + 2.0, 1.2)); cav = np.maximum(cav, dn * gv * .85 * g_(y, .75))
            # 손가락 등의 고무 덧댐: 첫 마디와 가운데 마디
            for z0, z1, wd in (((c1 * .52, c1 - 8.0, .70), (c1 + 7.5, c2 - 7.0, .62)) if f > 1 else ((c1 + 11., c2 - 8.5, .62),)):
                if z1 - z0 < 5: continue
                md = (z0 + z1) / 2; hl = (z1 - z0) / 2; u = np.hypot(np.maximum(np.abs(S - md) - hl + 2.6, 0), np.maximum(aa * r - wd * r + 2.6, 0)) - 2.6; pl = (1 - sst(u, -.9, .25)) * m * (aa < 1.4); T = T + pl * 1.25; nb = max(2, int(round((z1 - z0) / 4.6))); gr = np.abs(((S - z0) / (z1 - z0) * nb) % 1 - .5) * (z1 - z0) / nb; T = T - pl * .75 * (1 - sst(gr, .35, 1.0)) * (np.abs((S - md) / hl) < .92); rub = np.maximum(rub, sst(pl, .25, .55)); cav = np.maximum(cav, m * g_(u - .45, .45) * .9 * (aa < 1.5) + pl * (1 - sst(gr, .2, .9)) * .55 * (np.abs((S - md) / hl) < .92)); wear = np.maximum(wear, pl * sst(gr, .8, 1.6))
            wear = np.maximum(wear, m * sst(S, c2 + 8, c2 + 20) * sst(aa, 1.6, 2.4) * .8); T = T + m * sst(S, c3 - 8, c3 + 4) * .35
        # ── 손등: 마디 뒤 이음선, 마디 보호대, 힘줄을 따라 난 고무 줄
        kn = np.array([(h.head[h.bones.index(f'finger{f}-1')] - h.head[s.w]) @ s.A for f in (5, 4, 3, 2)]); hb = back * (1 - sst(W[:, s.F[1]['i'][0]], .35, .75) * 1.); kd = np.interp(k, kn[:, 1], kn[:, 0], left=kn[0, 0] - 5, right=kn[3, 0] - 2); near = (k > -62) & (k < 48)
        xs = d - (kd - 21.5); mb = hb * near * (1 - sst(fing, .55, .9)); lea = np.where(near, lea * (1 - hb) + hb * np.maximum(sst(xs, -.2, .2) * (1 - sst(fing, .3, .7)), lea * 0), lea)
        keep = (T, thr, cav); T, thr, cav = T.copy(), thr.copy(), cav.copy(); seam(xs, 1.); stitch(xs, k, 1.7); stitch(xs, k + 1.5, -1.7); T = keep[0] * (1 - mb) + T * mb; thr = keep[1] * (1 - mb) + thr * mb; cav = keep[2] * (1 - mb) + cav * mb
        # 엄지 조각: 손목에서 물갈퀴까지 손등을 비스듬히 가르는 이음선. 엄지 쪽은 가죽
        xt = k - np.interp(d, [-6, 20, 45, 70, 100], [15, 23, 30.5, 36, 42]); mt = back * (1 - sst(fing, .15, .45)) * sst(d, -7, -4) * (1 - sst(W[:, s.F[1]['i'][1]] + W[:, s.F[1]['i'][2]], .25, .55)); lea = np.maximum(lea, mt * sst(xt, -.2, .2) * .96); mt = mt * g_(xt, 6.) ** .15 * (np.abs(xt) < 9)
        keep = (T, thr, cav); T, thr, cav = T.copy(), thr.copy(), cav.copy(); seam(xt, 1., up=.32); stitch(xt, d, 1.7); stitch(xt, d + 1.5, -1.7); T = keep[0] * (1 - mt) + T * mt; thr = keep[1] * (1 - mt) + thr * mt; cav = keep[2] * (1 - mt) + cav * mt
        dome = np.zeros(n); gp = np.zeros(n); lo = np.full(n, 9.)
        for i, f in enumerate((5, 4, 3, 2)):
            rx, ry = (10.2, 9.6) if f > 2 else (11.0, 10.6); rx, ry = (rx * .86, ry * .84) if f == 5 else (rx, ry); u = np.hypot((d - kn[i, 0] + 1.5) / rx, (k - kn[i, 1]) / ry); lo = np.minimum(lo, u); dome = np.maximum(dome, np.sqrt(np.clip(1 - (u * .82) ** 2, 0, 1)) * (1 - sst(u, .90, 1.02)))
        o2 = hb + (1 - hb) * 0; pl = (1 - sst(lo, .93, 1.02)) * o2; T = T + o2 * dome * 2.7 * (1 - .0) + pl * .35; ri = np.abs(lo - .60); T = T - pl * .55 * (1 - sst(ri, .035, .085)); rub = np.maximum(rub, sst(pl, .3, .6)); cav = np.maximum(cav, o2 * g_((lo - 1.045) * 10, .55) + pl * (1 - sst(ri, .03, .10)) * .6); wear = np.maximum(wear, pl * sst(.62 - lo, 0, .4))
        for i, f in enumerate((4, 3, 2)):                                                         # 힘줄 줄: 손목 쪽이 좁고 마디 쪽이 넓다
            e = kn[i + 1]; a0 = np.array([30.0, e[1] * .42 + 1.0]); a1 = np.array([np.interp(e[1], kn[:, 1], kn[:, 0]) - 27.0, e[1] * .97]); v = a1 - a0; l = np.hypot(*v); v /= l; p = np.stack([d, k], 1) - a0; t = p @ v; y = p @ np.array([-v[1], v[0]]); wd = 1.5 + 1.7 * np.clip(t / l, 0, 1) ** 2; u = np.where((t > 0) & (t < l), np.abs(y) - wd, np.hypot(np.where(t < 0, t, t - l), np.maximum(np.abs(y) - wd * .4, 0)) - wd * .7); pl = (1 - sst(u, -1.4, .3)) * hb; T = T + 1.5 * pl; rub = np.maximum(rub, sst(pl, .2, .5) * hb); cav = np.maximum(cav, hb * g_(u - .55, .45) * .9); wear = np.maximum(wear, sst(pl, .8, 1.) * .8)
        # ── 엄지와 검지 사이의 가죽 덧댐, 엄지 두덩과 손날의 솜 든 덧댐
        wq = (P - s.web) @ s.A; u = np.sqrt((wq[:, 0] / 27) ** 2 + (wq[:, 1] / 25) ** 2 + (wq[:, 2] / 30) ** 2) + .035 * noise(P, .03, 1); x = (u - 1) * 25.; reg = (1 - sst(fing, .25, .6)); inn = (1 - sst(x, -.3, .3)) * reg; lea = np.maximum(lea, inn); T = T + inn * .55; an = np.arctan2(wq[:, 2], wq[:, 0]) * 24; keep = (T, thr, cav); T, thr, cav = T.copy(), thr.copy(), cav.copy(); cav = np.maximum(cav, g_(x - .5, .5) * .9); stitch(-x, an, 1.5); stitch(-x, an + 1.4, 3.7); sel = reg; T = keep[0] * (1 - sel) + T * sel; thr = keep[1] * (1 - sel) + thr * sel; cav = keep[2] * (1 - sel) + cav * sel; wear = np.maximum(wear, inn * (1 - sst(x, -16, -4)) * .7)
        thr = thr * (1 - inn * sst(-x, 5.2, 6.0) * .0)
        fo = P @ np.stack([h.d * .50, h.k * 1.0, h.n * .6], 1); ww = noise(fo, .055, 2); cr = g_(np.abs(ww) - .05, .16) * g_(x + 25, 26) * reg; T = T - cr * .95 * inn; cav = np.maximum(cav, cr * inn * .50)
        pr = sst(pal, .35, .75) * body
        for c, rr in (((20, -24), (30, 15)), ((44, 22), (30, 16)), ((88, -18), (11, 36))):
            u = np.sqrt(((d - c[0]) / rr[0]) ** 2 + ((k - c[1]) / rr[1]) ** 2); x = (u - 1) * min(rr); q = 1 - sst(x, -3.4, .4); T = T + pr * q * 1.5; keep = (T, thr, cav); T, thr, cav = T.copy(), thr.copy(), cav.copy(); stitch(x, np.arctan2(k - c[1], d - c[0]) * (rr[0] + rr[1]) / 2, .8); T = keep[0] * (1 - pr) + T * pr; thr = keep[1] * (1 - pr) + thr * pr; cav = keep[2] * (1 - pr) + cav * pr; wear = np.maximum(wear, pr * q * .7)
        lf = noise(P @ np.stack([h.d * 1.5, h.k * .5, h.n * .8], 1), .045, 3); cr = g_(np.abs(lf) - .03, .15) * pr; T = T - cr * .5; cav = np.maximum(cav, cr * .4)
        # ── 손목: 띠, 찍찍이 끝, 오그라든 단
        st = -d; an = np.arctan2(k, -z); ar = an * 31.; band = box(st, 4., 28., .45) * 1.; T = T + band * 1.55; tab = band * box(ar, -34., 23., .5); T = T + tab * 1.35; stp = np.maximum(band, 0); lea = lea * (1 - stp); rub = rub * (1 - stp); cav = np.maximum(cav, g_(st - 3.0, .7) * .9 + g_(st - 29.0, .7) * .9 + band * (g_(ar + 34.9, .7) + g_(ar - 23.9, .7)) * box(st, 5, 27, .5))
        for lv, m in ((np.abs(st - 16) - 10.2, band * box(ar, -32.6, 21.6, .3)), (np.abs(ar + 5.5) - 26.4, band * box(st, 5.6, 26.4, .3))): keep = (T, thr, cav); T, thr, cav = T.copy(), thr.copy(), cav.copy(); stitch(lv, ar if m is not None and lv is not None and np.ptp(st) >= 0 and lv.std() == (np.abs(st - 16) - 10.2).std() else st, 0.); T = keep[0] * (1 - m) + T * m; thr = keep[1] * (1 - m) + thr * m; cav = keep[2] * (1 - m) + cav * m
        cf = sst(st, 29.2, 31.) * (1 - sst(st, 41.5, 43.)); ga = np.cos(ar * .78 + 3.2 * noise(P, .035, 2)); am = .55 + .45 * np.clip(noise(P, .05, 2), -1, 1); T = T + cf * (.50 * ga * am + .3) * (.7 + .3 * np.cos((st - 36) * .5)); cav = np.maximum(cav, cf * sst(-ga, .2, 1.) * .50 * am); hem = sst(st, 41.5, 42.6); T = T + hem * .9; cav = np.maximum(cav, g_(st - 41.4, .6) * .8); keep = (T, thr, cav); stitch(st, ar, 44.2)
        g0 = box(st, -9., 3.4, 2.) * 1.; ga = np.cos(ar * .60 + 3.4 * noise(P, .04, 2)); am = .5 + .5 * np.clip(noise(P, .055, 2), -1, 1); T = T + g0 * .60 * ga * am * (1 - rub); cav = np.maximum(cav, g0 * sst(-ga, .3, 1.) * .45 * am)
        # 손목이 꺾이며 지는 가로 주름: 손등과 엄지 뿌리를 가로지른다
        wn = noise(P @ np.stack([h.d * 1.7, h.k * .34, h.n * .34], 1), .062, 2); wz = np.exp(-((d - 17) / 19) ** 2) * (1 - stp) * body; T = T + wz * .75 * np.clip(wn, -1.3, 1.3); cav = np.maximum(cav, wz * sst(-wn, .35, 1.2) * .42)
        # ── 천과 가죽의 큰 구김
        soft = np.clip(1 - np.maximum(rub, stp), 0, 1); T = T + soft * (.24 * noise(P, .05, 2) + .13 * noise(P, .13, 2)); dg = noise(P @ np.stack([h.d * .45 + h.k * .30, h.k * 1.3 - h.d * .2, h.n * .6], 1), .05, 2); T = T + soft * hb * .22 * np.clip(dg, -1.3, 1.3)
        rub = rub * (1 - stp); lea = np.clip(lea, 0, 1) * (1 - rub) * (1 - stp)                       # 소매 속에 드는 끝은 가늘게 해 천을 뚫지 않게
        T = np.where(st > 31, np.minimum(T, 1.6), T) - 3.4 * sst(st, 32, 39); return T, np.stack([lea, rub, stp], 1), thr, np.clip(cav, 0, 1), np.clip(wear, 0, 1)


def helpers(h, V, W):
    """꺾이는 마디마다 반만 도는 뼈. 무게를 그 뼈에 나눠 준다"""
    S = Shape(h); X = []; G = []; W = W.copy()
    for f in range(1, 6):
        q = S.F[f]; s, a, r = S.finger(f, V)
        for k in ((0, 1, 2) if f > 1 else (1, 2)):
            i = q['i'][k]; p = h.par[i]; rad = [12.0, 9.6, 8.0][k] * (1.12 if f < 4 and f > 1 else .92 if f == 5 else 1.0); m = W[:, i] + W[:, p] + (W[:, q['i'][k + 1]] if k < 2 else 0); g = g_(s - q['c'][k], rad * .78) * .92 * sst(m, .3, .8) if k else g_(s, rad * .8) * .7 * sst(W[:, i] + W[:, p], .4, .85) * sst(W[:, i], .02, .2); X.append(dict(a=p, b=i, o=nz(q['bk'][max(k - 1, 0)] + q['bk'][k]).tolist(), r=rad)); G.append(g)
    G = np.stack(G, 1); G = G / np.maximum(1, G.sum(1, keepdims=True)); return X, np.concatenate([W * (1 - G.sum(1, keepdims=True)), G], 1)


def raster(uv, tri, S):
    """그림의 칸마다 어느 삼각형의 어디인가"""
    I = np.full((S, S), -1, np.int32); B = np.zeros((S, S, 2), np.float32); T = uv[tri] * [S, S] - .5
    for t, (a, b, c) in enumerate(T):
        x0, y0 = np.ceil(np.minimum(np.minimum(a, b), c) - .6).astype(int); x1, y1 = np.floor(np.maximum(np.maximum(a, b), c) + .6).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S - 1), min(y1, S - 1); D = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if x1 < x0 or y1 < y0 or abs(D) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); u = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / D; v = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / D; m = (u > -.02) & (v > -.02) & (u + v < 1.02)
        if m.any(): I[Y[m], X[m]] = t; B[Y[m], X[m], 0] = u[m]; B[Y[m], X[m], 1] = v[m]
    return I, B


C = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float); enc = lambda v: np.clip(np.round(v * 32767), -32767, 32767).astype(np.int16)


def build(out, S=2048):
    from cloth90 import Caster
    h = Hand('L'); reset(); V, N, W, F = dense(h, 2); sh = Shape(h); w = sh.w; fa = nz(h.head[0] - h.head[w]); s = (V - h.head[w]) @ fa; ok = (s < 50)[F].all(1); u, ix = np.unique(F[ok], return_inverse=True); V, N, W, F = V[u], N[u], W[u], ix.reshape(-1, 4); T, *_ = sh.field(V, N, W); X, WX = helpers(h, V, W); print('낮은 모형', len(V), len(F), '두께', T.min().round(2), T.max().round(2), '뼈', WX.shape[1], flush=True)
    lo = obj('low', V, [tuple(f) for f in F], 'low');                    # 펼치는 것은 주름 없는 살에서 한다. 주름째 펼치면 조각이 잘게 부서진다
    assert len(lo.data.vertices) == len(V); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo; smooth(lo, 180); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.quads_convert_to_tris(); bpy.ops.uv.smart_project(angle_limit=radians(74), island_margin=.002); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True, margin=.003); bpy.ops.object.mode_set(mode='OBJECT'); lo.data.vertices.foreach_set('co', (V + N * T[:, None]).astype(np.float32).ravel()); lo.data.update()
    me = lo.data; me.calc_loop_triangles(); me.calc_tangents(); n = len(me.loops); g = lambda k, m, c=me.loops, t=np.float32: (lambda q: (c.foreach_get(k, q), q.reshape(-1, m) if m > 1 else q)[1])(np.empty(n * m, t)); li = g('vertex_index', 1, t=np.int32); uv = g('uv', 2, me.uv_layers[0].data); nr = g('vector', 3, me.corner_normals); tg = g('tangent', 3); sg = g('bitangent_sign', 1); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('loops', tri); tri = tri.reshape(-1, 3)
    I, B = raster(uv, tri, S); ys, xs = np.nonzero(I >= 0); t = tri[I[ys, xs]]; b = B[ys, xs]; bc = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1); L = lambda a: (a[t] * bc[..., None]).sum(1); print('칸', len(ys), round(len(ys) / S / S, 2), flush=True)
    hi, _, hw, hf = dense(h, 3); hs = (hi - h.head[w]) @ fa; hn = _; HT = np.minimum(sh.field(hi, hn, hw)[0], 1.6); cast = Caster(((hi + hn * HT[:, None]) * .001).astype(np.float32), hf)
    nrm = np.zeros((S, S, 3), np.float32); nrm[..., 2] = 1; det = np.full((S, S), .5, np.float32); K = np.zeros((S, S, 3), np.float32); A = np.ones((S, S, 3), np.float32); e = .07
    for a in range(0, len(ys), 150000):
        c = slice(a, a + 150000); tt = t[c]; bb = bc[c][..., None]; ip = lambda q: (q[tt] * bb).sum(1); p0 = ip(V[li]); n0 = nz(ip(N[li])); ww = ip(W[li]); nl = nz(ip(nr)); tl = ip(tg); tl = nz(tl - nl * (tl * nl).sum(1, keepdims=True)); bl = np.cross(nl, tl) * sg[tt[:, 0]][:, None]
        t0 = nz(np.cross(n0, np.where(np.abs(n0[:, :1]) < .8, [[1., 0, 0]], [[0, 1., 0]]))); b0 = np.cross(n0, t0); f0, k0, th, cv, we = sh.field(p0, n0, ww); G = []
        for q in (t0, b0): G.append((sh.field(p0 + q * e, n0, ww)[0] - sh.field(p0 - q * e, n0, ww)[0]) / (2 * e))
        G = [np.clip(x, -2.2, 2.2) for x in G]; hn_ = nz(n0 - t0 * G[0][:, None] - b0 * G[1][:, None]); y, x = ys[c], xs[c]; m = np.stack([(hn_ * tl).sum(1), (hn_ * bl).sum(1), np.maximum((hn_ * nl).sum(1), .12)], 1); nrm[y, x] = nz(m); det[y, x] = np.where(th > .5, .5 + .5 * th, .5 - .5 * np.maximum(cv, 0)); K[y, x] = k0; ao = np.zeros(len(p0)); sub = (y % 2 == 0) & (x % 2 == 0); ao[sub] = cast.ao((p0 + n0 * (np.maximum(f0, 1.4)[:, None] + .9))[sub] * .001, n0[sub], R=.018, n=28, eps=.0004, pw=.7); A[y, x] = np.stack([ao, 1 - cv * .8, we], 1); print(a, flush=True)
    fill = lambda m, *Q: (lambda i: [q[i[0], i[1]] for q in Q])(distance_transform_edt(m, return_distances=False, return_indices=True)); a2, = fill((I < 0)[::2, ::2], A[::2, ::2, 0]); nrm, det, K, A = fill(I < 0, nrm, det, K, A)          # 조각 바깥은 가장 가까운 칸으로 채운다
    half = lambda q: q.reshape(S // 2, 2, S // 2, 2, -1).mean((1, 3)); A = half(A); A[..., 0] = gaussian_filter(a2, .8); K = half(K); print('트임', A[..., 0].mean().round(3), '실밥', (det > .7).mean().round(4))
    os.makedirs(f'{out}/glove', exist_ok=True); sv = lambda q, nm, qu: (Image.fromarray((np.clip(q[::-1], 0, 1) * 255 + .5).astype(np.uint8)).save(f'{out}/glove/{nm}.webp', quality=qu, method=6), print(nm, q.shape, os.path.getsize(f'{out}/glove/{nm}.webp') // 1024, 'KB'))
    sv(np.dstack([nrm[..., 0] * .5 + .5, nrm[..., 1] * .5 + .5, det]), 'normal', 93); sv(K, 'mask', 90); sv(A, 'ao', 88); export(out, h, X, WX, li, uv, nr, tg, sg, co, tri)


def export(out, h, X, WX, li, uv, nr, tg, sg, co, tri):
    old = json.load(open(f'{out}/glove.json')); raw = gzip.decompress(base64.b64decode(old['gz'])); buf = []; off = 0
    def put(a):
        nonlocal off
        b = a.tobytes(); pad = (4 - len(b) % 4) % 4; buf.append(b + b'\0' * pad); o = off; off += len(b) + pad; return [o, int(a.size)]
    key = np.concatenate([li[:, None], np.round(uv, 5), np.round(sg[:, None])], 1); u, ix, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = li[ix]; P = co[v] @ C.T * .001; l, k = P.min(0), float((P.max(0) - P.min(0)).max()); wt = WX[v]; b = np.argsort(-wt, 1)[:, :4]; bw = np.take_along_axis(wt, b, 1); bw /= bw.sum(1, keepdims=True); q = inv.reshape(-1)[tri.ravel()]
    r = dict(v=len(u), i=len(q), lo=l.round(6).tolist(), k=k, us=[1., 1.], w=2 if len(u) < 65536 else 4, p=put(np.round((P - l) / k * 65535).astype(np.uint16)), n=put(enc(nr[ix] @ C.T)), t=put(np.concatenate([enc(tg[ix] @ C.T), enc(sg[ix][:, None])], 1)), uv=put(np.round(np.clip(uv[ix] * [1, -1] + [0, 1], 0, 1) * 65535).astype(np.uint16)), b=put(b.astype(np.uint8)), bw=put(np.round(bw * 255).astype(np.uint8)), ix=put(q.astype(np.uint16 if len(u) < 65536 else np.uint32)))
    s = dict(old['mesh']['sleeve']); TY = dict(p=2, n=2, t=2, uv=2, b=1, bw=1, ao=1, ix=s['w'])                       # 소매는 있던 것을 그대로 옮긴다
    for q_ in TY:
        if q_ in s: o, m = s[q_]; s[q_] = put(np.frombuffer(raw[o:o + m * TY[q_]], np.uint8 if TY[q_] == 1 else np.uint16 if TY[q_] == 2 else np.uint32))
    old['mesh'] = dict(glove=r, sleeve=s); old['pal'] = (C @ h.n).round(5).tolist(); old['ex'] = [dict(a=x['a'], b=x['b'], o=(C @ np.array(x['o'])).round(5).tolist(), r=round(x['r'] * .001, 5)) for x in X]; old['gz'] = base64.b64encode(gzip.compress(b''.join(buf), 9)).decode(); json.dump(old, open(f'{out}/glove.json', 'w')); print('장갑', r['v'], '점', r['i'] // 3, '삼각형', os.path.getsize(f'{out}/glove.json') // 1024, 'KB')


if __name__ == '__main__': build(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2048)
