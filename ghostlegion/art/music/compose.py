"""「막차의 주인」 새 곡 셋. python compose.py 출력폴더 [이름...]   (SYN: 합성기 폴더, SF2: 음색 파일)"""
import sys, os, json, importlib.util
H = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location('base', os.path.join(H, '../../../game3d/art/music/compose.py')); base = importlib.util.module_from_spec(sp); sp.loader.exec_module(base)
Song, mel, render = base.Song, base.mel, base.render
EP, VIB, PADW, PADS, SBASS, SAW, SBRASS, PLUCK, STR, VC, HORN, PNO = 4, 11, 89, 95, 38, 81, 62, 45, 48, 42, 60, 0


def rails(s, t, b0, b1, v=52, note=42):
    """바퀴가 이음매를 지나는 소리: 둘씩 붙은 짧은 박"""
    for b in range(b0, b1):
        for q in (0, .25, 2, 2.25): s.n(t, b * 4 + q, .1, note, v - (6 if q % 1 else 0))


def beat(s, k, b0, b1, kick='X.....X...X.....', sn='....X.......X...', hat='x.xxx.xxx.xxx.xx', v=1.0, fill=8):
    for b in range(b0, b1):
        last = (b + 1 - b0) % fill == 0
        for i in range(16):
            if kick[i] != '.': s.n(k, b * 4 + i / 4, .2, 36, 112 * v)
            if sn[i] != '.' and not (last and i > 11): s.n(k, b * 4 + i / 4, .2, 38, 104 * v); s.n(k, b * 4 + i / 4, .2, 39, 62 * v)
            if hat[i] != '.': s.n(k, b * 4 + i / 4, .1, 46 if i == 14 and b % 2 else 42, (66 if i % 4 == 0 else 50) * v)
        if last: [s.n(k, b * 4 + 3 + i / 4, .2, 38, (74 + i * 12) * v) for i in range(4)]
        if (b - b0) % 8 == 0: s.n(k, b * 4, 2, 49, 88 * v)


T1 = 'E5:1.5 D5:.5 C5:1 G4:1 A4:3 -:1 C5:1.5 B4:.5 A4:1 E4:1 G4:3 -:1 F4:1.5 G4:.5 A4:1 C5:1 B4:2 G4:1 D5:1 E5:3 D5:1 C5:3 -:1'
T2 = 'A5:1.5 G5:.5 E5:1 C5:1 D5:3 E5:1 F5:1.5 E5:.5 C5:1 A4:1 B4:3 -:1 C5:1.5 D5:.5 E5:1 A4:1 G5:2 F5:1 E5:1 D5:3 C5:1 B4:3 -:1'
CA, CB = 'Am F C G F G Am Am'.split(), 'F G Am Em F G Dm E'.split()


def title():
    s = Song('title', 84, 32, seed=31, rev=.42, size=3.8); C = CA + CB + CA + CB; ep = s.tr(EP, .95, -.12, .38); vb = s.tr(VIB, .62, .3, .55); pd = s.tr(PADW, .62, 0, .5); bs = s.tr(32, .8, .05, .15); vc = s.tr(VC, .62, .25, .35); rl = s.tr(25, .34, .2, .3, bank=120)
    s.pad(pd, C, 0, 55, 54, 4); s.ost(ep, C, 0, '0.2.4.3.', 52, 52, .5, 1.7, (0,)); s.melody(ep, mel(T1), 0, 78); s.melody(ep, mel(T2), 8, 82); s.melody(vb, mel(T1), 16, 72, 0); s.melody(vc, mel(T1), 16, 70, -1); s.melody(vb, mel(T2), 24, 74, 0); s.melody(vc, mel(T2), 24, 76, -1); s.bass(bs, C[8:], 8, 33, 66); rails(s, rl, 4, 32, 44); return s


def metro():
    s = Song('metro', 104, 32, seed=32, rev=.34, size=2.8); C = 'Dm Dm Bb A Dm Dm Gm A'.split() * 4; pd = s.tr(PADS, .66, -.1, .5); bs = s.tr(SBASS, .82, 0, .08); pl = s.tr(PLUCK, .60, .3, .35); vb = s.tr(VIB, .55, -.35, .55); rl = s.tr(25, .42, .15, .3, bank=120)
    s.pad(pd, C, 0, 50, 56, 3); s.ost(bs, C, 0, '0..0..0.0..0..0.', 26, 74, .25, .55, (0, 6)); s.ost(pl, C, 0, '0...2.....3.....', 57, 48, .25, .6, ()); s.melody(vb, mel('-:4 A4:1 -:1 F4:1 D4:1 -:4 C#4:2 E4:2 -:4 D5:1 -:1 C5:1 A4:1 Bb4:3 G4:1 A4:4'), 8, 64); s.melody(vb, mel('D5:3 A4:1 F4:4 D4:3 F4:1 E4:4 A4:3 D5:1 F5:4 G4:2 Bb4:2 A4:4'), 24, 68); rails(s, rl, 0, 32, 54)
    s.layer = 1; k = s.tr(25, .95, 0, .12, bank=120); b2 = s.tr(SBASS, .9, 0, .08, tune=0); ld = s.tr(SAW, .44, -.2, .3); st = s.tr(STR, .74, .3, .25); br = s.tr(SBRASS, .55, .1, .25)
    beat(s, k, 0, 32); s.ost(b2, C, 0, '0.0.0.0.0.0.2.3.', 38, 80, .25, .5, (0, 4, 8)); s.ost(st, C, 0, '2.2.3.2.4.2.3.2.', 50, 74, .25, .5, (0, 8)); s.melody(ld, mel('D5:1.5 E5:.5 F5:2 E5:1 D5:1 A4:2 Bb4:1.5 C5:.5 D5:2 C#5:4 D5:1.5 E5:.5 F5:2 A5:2 G5:1 F5:1 G5:1.5 F5:.5 E5:1 D5:1 E5:4'), 8, 82); s.melody(ld, mel('A5:1.5 G5:.5 F5:2 E5:1 F5:1 D5:2 D5:1.5 C5:.5 Bb4:2 A4:4 D5:1.5 E5:.5 F5:2 A5:2 D6:2 Bb5:1.5 A5:.5 G5:2 A5:4'), 24, 88)
    for b in range(0, 32, 8): s.hit(br, b, 'X.....X.....X...', 50, 92); s.hit(br, b + 2, 'X.....X.....X...', 46, 92); s.hit(br, b + 3, 'X...X...X.X.X.X.', 45, 96)
    return s


def street():
    s = Song('street', 132, 40, seed=33, rev=.28, size=2.6); A = 'Am F C G Am F Dm E'.split(); B = 'F G Em Am F G E E'.split(); C = A + A + B + A + B; pd = s.tr(PADW, .55, 0, .4); bs = s.tr(SBASS, .88, 0, .08); pl = s.tr(PLUCK, .52, .35, .3); ep = s.tr(EP, .62, -.3, .35); k0 = s.tr(25, .60, 0, .15, bank=120)
    s.pad(pd, C, 0, 55, 54, 4); s.ost(bs, C, 0, '0.00..0.0.00..2.', 33, 80, .25, .5, (0, 6)); s.ost(pl, C, 0, '0.2.3.2.4.2.3.2.', 57, 50, .25, .6, (0,)); s.melody(ep, mel(T1), 8, 74, 0); s.melody(ep, mel(T2), 16, 78, 0); beat(s, k0, 0, 40, 'X.......X.......', '................', 'x...x...x...x...', .72, 99)
    s.layer = 1; k = s.tr(16, 1.0, 0, .12, bank=120); ld = s.tr(SAW, .46, -.15, .28); st = s.tr(STR, .85, .3, .22); br = s.tr(SBRASS, .66, .05, .25); hn = s.tr(HORN, .85, -.3, .28)
    beat(s, k, 0, 40, 'X..X..X.X..X..X.', '....X.......X...', 'x.x.x.x.x.x.x.x.'); s.ost(st, C, 0, '24.24.2324.24.54', 53, 78, .25, .5, (0, 3, 6, 10)); M = mel(T1.replace(' -:1', ' E5:1', 1)); s.melody(ld, M, 8, 90); s.melody(hn, M, 8, 84, -1); s.melody(ld, mel(T2), 16, 94); s.melody(st, mel(T2), 16, 82, -1); s.melody(hn, mel(T1), 24, 92, -1); s.melody(ld, mel(T1), 24, 92); s.melody(ld, mel(T2), 32, 98); s.melody(hn, mel(T2), 32, 92, -1)
    for b in range(0, 40, 4): s.hit(br, b, 'X..X..X.........', 57 if b % 8 == 0 else 57, 98); s.hit(br, b + 3, 'X...X...X.X.X.X.', 55 if b % 8 == 0 else 52, 98)
    return s


SONGS = dict(title=title, metro=metro, street=street)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); L = json.load(open(os.path.join(H, '../../../game3d/data/music/len.json'))); L.update({n: round(f().len, 5) for n, f in SONGS.items()}); json.dump(L, open(out + '/len.json', 'w')); [render(SONGS[n](), out) for n in (sys.argv[2:] or SONGS)]
