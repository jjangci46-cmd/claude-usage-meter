"""구워 놓은 병사 다섯째: 중장병 헬멧. 눈처럼 보이던 둥근 경첩을 납작하고 어둡게 하고, 판 속에 묻혀 안 보이던 유리 창을 앞으로 꺼낸다. manfix4.py 다음에 한 번만 돌린다"""
import sys; sys.path.insert(0, '/home/user/claude-usage-meter/fps/art/after'); from mand import *
m = Man(); assert m.j.get('fix') == 4; KI = dict(helmet=5, metal=16, plastic=8, lens=9, plate=17)
for M_ in ('body', 'far', 'mini'):
    P = m.P(M_); mt = m.g(M_, 'm', 'u1')[:, 0].copy(); ao = m.g(M_, 'ao', 'u1')[:, 0].copy(); n = 0
    if not m.j[M_]['parts'].get('hhelm', [0, 0])[1]: continue
    for part in ('hhelm', 'visor'):
        T = m.part(M_, part)
        if not len(T): continue
        V, C, ct = comps(T, P)
        for c in np.unique(C):
            q = V[C == c]; p = P[q]; e = p.max(0) - p.min(0); ce = p.mean(0); k = mt[q][0]
            if part == 'hhelm' and k in (KI['metal'], KI['plastic']) and abs(ce[0]) > .1: s = np.sign(ce[0]); P[q, 0] = s * (.1235 + (abs(p[:, 0]) - abs(p[:, 0]).min()) * .42); P[q, 1] = ce[1] + (p[:, 1] - ce[1]) * .80; P[q, 2] = ce[2] + (p[:, 2] - ce[2]) * .80; mt[q] = KI['helmet'] if k == KI['metal'] else KI['plastic']; n += 1
            if part == 'visor' and k == KI['lens']: P[q, 2] += .0215; P[q, 1] = ce[1] + (p[:, 1] - ce[1]) * 1.12; n += 1
            if part == 'visor' and k == KI['plate'] and e[1] < .06: P[q, 2] += .0045; dy = p[:, 1] - 1.728; P[q, 1] = 1.728 + np.sign(dy) * (abs(dy) * .82 + .0135 * np.clip(abs(dy) / .004, 0, 1))  # 테를 벌려 창을 낸다
            if part == 'visor' and k == KI['plate']: ao[q] = np.maximum(ao[q], 196) # 볼트 둘레에 눌러 붙은 검은 얼룩을 걷는다
    m.setP(M_, P); o, c = m.j[M_]['ao'][:2]; m.b[o:o + c] = ao.astype('u1').tobytes(); o, c = m.j[M_]['m'][:2]; m.b[o:o + c] = mt.astype('u1').tobytes(); print(M_, '고친 덩이', n)
m.j['fix'] = 5; m.save()
