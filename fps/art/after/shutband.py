"""덧창과 문짝의 가로 띠장, 빗장: 세로 판자 무늬가 그대로 얹혀 벽돌처럼 보이던 것을, 판자 한 장의 결이 길이를 따라가게 무늬 자리를 돌린다"""
import sys; from mvsign import *
m = M('village'); a = m.a; U = m.g('uv', '<u2').reshape(-1, 2).astype(np.int64); ul, uk = np.array(a['ul']), a['uk']; n = 0; used = {}
for i in m.I.tolist(): used[i] = used.get(i, 0) + 1
S0, S1 = .195, .295                                                                                  # 무늬 안에서 틈이 없는 판자 한 장 (m)
for mat in ('doorb', 'doorg'):
    for o, c in [(g[1], g[2]) for g in a['groups'] if g[0] == mat]:
        for t in range(o, o + c, 6):
            q = list(dict.fromkeys(m.I[t:t + 6].tolist()))
            if len(q) != 4: continue
            p = m.P[q]; D = p - p[0]; L = np.linalg.norm(D[:, None] - D[None], axis=-1); s = [i for i in range(1, 4)]; s.sort(key=lambda i: L[0, i]); e0, e1 = D[s[0]], D[s[1]]; l0, l1 = L[0, s[0]], L[0, s[1]]     # 짧은 변, 긴 변 (셋째는 대각선)
            if l0 < 1e-4 or l0 > .30 or l1 < .30 or l1 / l0 < 1.8 or abs(e1[1]) / l1 > .88 or abs(e0 @ e1) > .2 * l0 * l1: continue
            k = (int(abs(p[0]).sum() * 7) % 5) * 1.1; x = D @ e0 / l0; y = D @ e1 / l1; w = min(l0, S1 - S0); uv = np.stack([k + S0 + x / l0 * w, k + y], 1); U[q] = np.round((uv - ul) / uk * 65535); n += 1
o, l = a['uv']; bb = U.astype('<u2').tobytes(); m.b[o:o + len(bb)] = bb; print('돌린 판', n); m.save()
