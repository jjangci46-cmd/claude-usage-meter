"""총을 쥔 두 손(줄이지 않은 그물)을 쉬는 자세의 팔 끝에 놓아 저장한다. 손 자세는 soldier.py 와 똑같다. python manhand.py 총_uv.blend 저장.npz"""
import sys, os, numpy as np; from math import radians
sys.path.insert(0, os.environ.get('ART', os.path.dirname(os.path.abspath(__file__)))); import bpy, mh, rig, hand; from rig import B, nz; from soldier import NK
gun, out = sys.argv[1:3]; K = 1.83 / 2.205; P = mh.male(.62, .6); P[:, 1] -= P[:, 1].min(); P *= K; r = rig.human(P, K * 1.02); hit = hand.gun_distance(gun)
def cradle():
    hand.S = K * 1000; hit = lambda P: (P[:, 1] ** 4 + P[:, 2] ** 4) ** .25 - 27.; h = hand.Hand('L'); H = np.array([-300., 0, -29]); m = np.isin(np.argmax(h.W, 1), [h.bones.index(b) for b in ('metacarpal1', 'metacarpal2', 'metacarpal3', 'metacarpal4')]); f = lambda t: (h.place(H + [-26, 60, -62 + t], (.42, -.88, .20), (-.12, .20, .97), (-.80, .36, -.48)), hit(h.skin()[m]).min())[1]; t = next((t for t in np.arange(-50, 70, 1.5) if f(t) < 1.5), 0); f(t - 1.5); h.close(hit, (2, 3, 4, 5), 1.6, lim=((1.45, 1.15, .75),) * 5); [h.ang.__setitem__((h.bones.index(f'finger{a}-{b}'), 0), max(h.ang[h.bones.index(f'finger{a}-{b}'), 0], v)) for a in range(2, 6) for b, v in ((2, .20), (3, .80))]; h.reach(1, H + [14, 31, 16], (.75, -.05, .55), hit, x0=(.1, .1, .2, 0.), hi=(.8, .8, .8, .6), k=8.); return h
o = {}
for c, h in (('R', hand.right(hit)), ('L', cradle())):
    if c == 'R': h.ang[h.bones.index('finger2-1')] = (radians(10), 0, 0); hand.fire(h, hit)
    w = h.bones.index('wrist'); X = h.fk(); R0, T0 = X[w]; V = (h.skin() - T0) @ R0; own = h.W[:, 1:].sum(1); J = r.J[B['hand' + c]]; V = (V - h.head[w]) / hand.S * K + J; V0 = (h.V - h.head[w]) / hand.S * K + J; g = np.zeros((len(V), NK)); g[:, B['hand' + c]] = own; g[:, B['fore' + c]] = 1 - own; o.update({'V' + c: V, 'F' + c: h.F, 'W' + c: g, 'O' + c: V0, 'A' + c: h.W, 'd' + c: h.d, 'k' + c: h.k, 'n' + c: h.n, 'H' + c: (h.head - h.head[w]) / hand.S * K + J, 'T' + c: (h.tail - h.head[w]) / hand.S * K + J}); bones = h.bones; print(c, len(V), len(h.F))
np.savez(out, bones=np.array(bones), **o)
