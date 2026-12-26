"""산업단지 공장의 두 셔터 옆에 똑같이 적힌 「A 1」 가운데 뒤쪽 것을 지운다 (되풀이해도 된다)"""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mvsign import M
m = M('yard'); n = 0
for q in m.quads('ydec'):
    p = m.P[q]
    if np.abs(p.mean(0) - np.array((-15.79, 2.2, -51.6))).max() < .1 and abs(np.ptp(p[:, 2]) - 2.6) < .05: m.P[q] = p.mean(0) - [.4, 0, 0]; n += 1
print('지운 글씨', n)
if n: m.save()
