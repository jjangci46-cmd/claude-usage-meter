# 헬기 추락 잔해: 헬기 모형을 찌그러뜨리고 꼬리를 부러뜨려 땅에 눕힌다. 한 덩어리이고 움직이지 않는다
import heli as h; from heli import *
rng = np.random.default_rng(8)
def n3(p, f, s=0): # 부드러운 울퉁불퉁
    q = p * f + s; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); r = np.zeros(len(p))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1): k = (i[:, 0] + dx) * 73856093 ^ (i[:, 1] + dy) * 19349663 ^ (i[:, 2] + dz) * 83492791; v = ((k * 2654435761) % 1000003) / 1000003 * 2 - 1; r += v * np.where(dx, t[:, 0], 1 - t[:, 0]) * np.where(dy, t[:, 1], 1 - t[:, 1]) * np.where(dz, t[:, 2], 1 - t[:, 2])
    return r
def bend(p): # 찌그러뜨림: 코가 밀려 들어가고 지붕이 주저앉는다
    v = p['v'].copy(); z = v[:, 2]; k = np.clip((z - 2.9) / 2, 0, 1); v[:, 2] = np.where(z > 2.9, 2.9 + (z - 2.9) * .62, z); v[:, 1] += k * .28 * n3(v, 1.3, 3) + k * .10; v[:, 0] += k * .22 * n3(v, 1.6, 9)
    s = np.exp(-((v[:, 2] - 1.1) / 1.5) ** 2) * np.clip((v[:, 1] - 1.3) / 1.4, 0, 1); v[:, 1] -= s * (.42 + .16 * n3(v, 1.1, 5)); v[:, 0] += s * .22; m = np.clip((2.0 - v[:, 1]) / 1.4, 0, 1); v[:, 1] += m * .10 * n3(v, 2.1, 7); v += np.stack([n3(v, 3.4, 20 + i) for i in range(3)], 1) * .028; return {**p, 'v': v}
def redo(P, deg=42): # 자리가 바뀌었으니 법선을 다시 낸다
    q = join(P); v, t = q['v'], q['t']; keep = dict(c=q['c'], m=q['m']); key, ix, inv = np.unique(np.round(v * 4000).astype(np.int64), axis=0, return_index=True, return_inverse=True); V, N, T, S = smooth(v, t, deg); return dict(v=V, n=N, t=T, c=q['c'][S], m=q['m'][S], uv=np.zeros((len(V), 2)))
def split(q, f): s = f(q['v'][q['t']].mean(1)); return {**q, 't': q['t'][s]}, {**q, 't': q['t'][~s]}
def trim(q): u, i = np.unique(q['t'], return_inverse=True); return {**{k: q[k][u] for k in ('v', 'n', 'c', 'm', 'uv')}, 't': i.reshape(-1, 3)}
def build():
    c = Craft(); h.hull(c); h.outside(c); n0 = len(c.P['cabin']); h.cabin(c); H = [p for p in c.P['hull'] if len(p['t']) > 60]; I = c.P['cabin'][:n0] + [p for p in c.P['cabin'][n0:] if len(p['t']) >= 250 or (len(p['t']) == 44 and np.ptp(p['v'], 0).max() > 1.3)]
    for p in H + I: p['m'] = p['m'].copy(); p['m'][p['m'][:, 2] == SKIN, 2] = PAINT; p['m'][p['m'][:, 2] == GLOW, 2] = RUB
    q = redo([bend(p) for p in H + I]); jag = lambda s: lambda m: m[:, 2] > -4.35 + s * .55 * n3(m, 2.2, 4) + s * .25 * n3(m, 6.5, 6); near, far_ = split(q, lambda m: np.abs(m[:, 2] + 4.35) < 1.0); q = join([dice(near, .17), far_]); fr, tl = split(q, jag(1)); hole = lambda m: ~((n3(m, 1.35, 15) > .46) & (m[:, 1] > 1.2)); fr, _ = split(fr, hole); fr, tl = trim(fr), trim(tl)
    F = Matrix.Translation((0, -.52, 0)) @ Matrix.Rotation(-.30, 4, 'Z') @ Matrix.Rotation(.075, 4, 'X'); P = [xf(fr, np.array(F))]
    A = Vector((0, 1.9, -5.0)); B = Matrix.Translation((1.5, .62, -6.2)) @ Matrix.Rotation(-.55, 4, 'Y') @ Matrix.Rotation(1.18, 4, 'Z') @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Translation(-A); P.append(xf(tl, np.array(B)))
    # 돌개 머리와 부러진 날개
    r = Craft(); h.rotor(r); h.blade(r); R = F @ Matrix.Translation((.20, 3.52, .05)) @ Matrix.Rotation(.16, 4, 'Z') @ Matrix.Rotation(.30, 4, 'Y'); P += [xf([p for p in r.P['rotor'] if len(p['t']) > 100], np.array(R))]; b0 = dice(r.P['blade'][0], .5)
    for i, (L, dr) in enumerate(((3.1, .10), (6.6, .055), (1.9, .02), (4.6, .085))):
        b, _ = split(b0, lambda m: m[:, 0] < L + .25 * n3(m, 7, i)); v = b['v'].copy(); x = np.clip(v[:, 0] - 1, 0, 9); v[:, 1] -= dr * x ** 2 * (1 - .035 * x); v[:, 2] += .03 * x * math.sin(i * 2); Mx = R @ Matrix.Rotation(math.pi / 2 * i, 4, 'Y'); w = np.array(Mx); g = trim({**b, 'v': v}); g = xf(g, w); g['v'][:, 1] = np.maximum(g['v'][:, 1], .03 + .02 * n3(g['v'], 3, 2)); P.append(redo([g], 50))
    # 흩어진 조각: 날개 토막, 떨어진 문짝, 찌그러진 판
    for i, (x0, x1, px, pz, a) in enumerate(((3.6, 6.4, -5.4, 2.6, .5), (5.2, 8.2, 4.8, 3.4, 2.3), (6.0, 8.2, -3.8, -4.6, 1.2))): b, _ = split(b0, lambda m: (m[:, 0] > x0 + .2 * n3(m, 8, i)) & (m[:, 0] < x1)); b = trim(b); b['v'] = b['v'] - ((x0 + x1) / 2, 0, 0); P.append(xf(b, np.array(Matrix.Translation((px, .07, pz)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Rotation(.12, 4, 'X') @ Matrix.Rotation(.03, 4, 'Z'))))
    for i in range(26):
        a = rng.uniform(0, TAU); d = rng.uniform(2.2, 6.0); s = rng.uniform(.10, .55); g = grid(lambda u, v: (s * (u - .5) * 1.6, 0, s * (v - .5)), 4, 3, P0); v = g['v']; v += np.stack([n3(v, 5, i * 3 + k) for k in range(3)], 1) * s * .22; o = piece(v, g['t'], P0, 50); both_ = [o, {**o, 'v': o['v'] - o['n'] * .006, 'n': -o['n'], 't': o['t'][:, ::-1]}]; P.append(xf(both_, np.array(Matrix.Translation((d * math.cos(a) * .8, s * .10 + .02, d * math.sin(a) - .5)) @ Matrix.Rotation(rng.uniform(0, TAU), 4, 'Y') @ Matrix.Rotation(rng.uniform(-.35, .35), 4, 'X'))))
    P.append(both(rod((2.4, .05, -1.0), (3.1, .09, -.4), .03, ST))[0]); o = Craft(); q = trim(join(flat(P))); q['v'][:, 1] = np.maximum(q['v'][:, 1], -.28); o.put('wreck', q); g = 14; o.put('gnd', piece([(-g, 0, -g), (g, 0, -g), (g, 0, g), (-g, 0, g)], [(0, 2, 1), (0, 3, 2)], mat('#6a6050'))); o.at('fire0', .5, 2.0, .4); o.at('fire1', -.3, 1.2, 2.4); o.at('smoke', .6, 2.6, -1.2); o.at('fire2', 1.2, .8, -5.6); return o
if __name__ == '__main__':
    c = build(); print(c.tris(), flush=True); c.light({'wreck': ['wreck', 'gnd'], 'gnd': ['gnd']}, rays=int(os.environ.get('R', 40)), L=dict(wreck=1.6, gnd=99)); del c.J['gnd']; c.lod(dict(wreck=.24)); c.save(sys.argv[1])
