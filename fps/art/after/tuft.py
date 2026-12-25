"""창고 안쪽에 홀로 선 풀포기를 숨긴다: 해가 안 드는 바닥에서는 종이처럼 보인다. 벽을 따라 난 띠와 셔터 앞은 둔다"""
import sys; from mvsign import *
m = M('warehouse'); g = [g for g in m.a['groups'] if g[0] == 'yfol'][0]; n = 0
for t in range(g[1], g[1] + g[2], 6):
    q = np.unique(m.I[t:t + 6]); p = m.P[q]; e = np.ptp(p, axis=0); c = p.mean(0)
    if len(q) < 3 or max(e[0], e[2]) > 1 or (abs(c[0]) < 4.2 and c[2] < -45): continue
    m.I[t:t + 6] = m.I[t]; n += 1
o, l = m.a['ix']; bb = m.I.astype('<u4' if m.a.get('w', 4) == 4 else '<u2').tobytes(); m.b[o:o + len(bb)] = bb; print('숨긴 판', n); m.save()
