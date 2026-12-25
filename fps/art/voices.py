"""병사들의 고함. python voices.py 날소리폴더 받는폴더 [이름 정규식]
말은 공개 음성 합성 모형 Kokoro-82M(Apache-2.0, github.com/thewh1teagle/kokoro-onnx 배포본)으로 만들고, 목소리는 합성 목소리 둘을 섞은 것이라 실제 사람의 것이 아니다.
WORLD 분석기(pyworld)로 음높이를 올리고 벌려 고함으로 바꾼 뒤 거칠게, 눌러 담는다. KM = 모형 폴더"""
import sys, os, re, subprocess, numpy as np; from scipy.signal import butter, sosfilt, sosfiltfilt; import pyworld as W
RAW, OUT = sys.argv[1:3]; PAT = sys.argv[3] if len(sys.argv) > 3 else ''; os.makedirs(RAW, exist_ok=True); os.makedirs(OUT, exist_ok=True); SR = 24000; KM = os.environ.get('KM', 'km')
# 사람: 섞는 합성 목소리, 비율, 고함의 음높이(Hz), 목 길이(1보다 크면 가늘다)
WHO = {'a': ('am_onyx', 'am_fenrir', .6, 172, .97), 'b': ('am_adam', 'am_eric', .5, 196, 1.03), 'c': ('am_michael', 'am_liam', .55, 184, 1.0), 'm': ('am_echo', 'bm_lewis', .55, 150, 1.0), 'n': ('am_puck', 'bm_george', .5, 162, .98)}
# 이름: (말, 세기 0 낮은 목소리 ~ 1 고함)
FOE = {'see': (('Contact! Contact front!', 1), ('There he is!', 1), ('Enemy spotted!', 1), ('Over there! Open fire!', 1)), 'hear': (('What was that?', .25), ('Did you hear that?', .25)), 'srch': (('Check it out.', .35), ('Search the area!', .6)), 'lost': (('I lost him.', .5), ('Must be nothing.', .15)), 'down': (('Man down! Man down!', 1), ('We lost one!', .9)), 'rel': (('Reloading!', 1), ('Changing mag!', .9)), 'nade': (('Frag out!', 1), ('Throwing grenade!', 1)), 'gren': (('Grenade! Move!', 1), ('Grenade! Get down!', 1)), 'flnk': (("I'm going around!", .8), ('Flanking!', .9)), 'push': (('Move up! Move up!', 1), ('Push him!', 1)), 'sup': (("I'm pinned down!", 1), ('Taking fire!', 1)), 'blnd': (("I can't see!", 1), ('My eyes!', 1))}
MATE = {'mkill': (('Target down.', .4), ('Got him.', .4), ("He's down.", .45)), 'msee': (('Contact!', .85), ('I see them!', .7), ('Enemy spotted!', .8)), 'mhit': (("I'm hit!", .95), ('Cover me!', .95)), 'mok': (('Copy that.', .3), ('Moving.', .4), ('On it.', .35)), 'mback': (("I'm back.", .35), ('Good to go.', .35)), 'mrel': (('Reloading!', .7),), 'mgren': (('Grenade!', 1),)}
GRUNT = {'pain': (('ˈɑːɡ!', 1, .30), ('ˈʌŋ!', .9, .26), ('ˈaʊ!', 1, .32), ('hˈʌɡ!', .9, .24)), 'die': (('ˈɑːːɹɡ!', 1, .75), ('ˈʌːːh!', .8, .62), ('hˈɑːːh!', .8, .7))}
def bp(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x)
    return x
env = lambda x, f=25: np.maximum(sosfiltfilt(butter(1, f, 'low', fs=SR, output='sos'), np.abs(x)), 1e-5)
K = None
def say(name, text, w, ph=False):
    f = f'{RAW}/{name}.npy'
    if os.path.exists(f): return np.load(f)
    global K
    if K is None: from kokoro_onnx import Kokoro; K = Kokoro(f'{KM}/kokoro-v1.0.int8.onnx', f'{KM}/voices-v1.0.bin')
    a, b, m, _, _ = WHO[w]; v = K.get_voice_style(a) * m + K.get_voice_style(b) * (1 - m); x, _ = K.create(text, voice=v, speed=1.0 if ph else 1.18, lang='en-us', is_phonemes=ph); x = np.asarray(x, float).ravel(); np.save(f, x); return x
def shout(x, w, k, grunt=0, seed=0):
    """k 1 이면 온 힘을 다한 고함: 음높이가 오르고 벌어지며, 목이 조여 중고음이 서고, 갈라진다"""
    r = np.random.RandomState(seed); e = env(x, 40); i = np.nonzero(e > .04 * e.max())[0]; x = x[max(0, i[0] - 240):i[-1] + 900]; f, t = W.harvest(x, SR, f0_floor=60, f0_ceil=420); sp = W.cheaptrick(x, f, t, SR); ap = W.d4c(x, f, t, SR); v = f > 0; m = np.exp(np.log(f[v]).mean()) if v.any() else 120.; tone = WHO[w][3]; g = m + (tone * r.uniform(.96, 1.05) - m) * k; F = np.where(v, g * (np.maximum(f, 1) / m) ** (1 + .35 * k), 0)
    if grunt:                                                                                      # 신음: 원래 소리의 앞에서 뒤로 훑으며, 음높이가 튀어 올랐다 꺾여 떨어지고, 목이 닫히며 숨이 샌다
        n = int(grunt * r.uniform(.9, 1.15) / .005); u = np.linspace(0, 1, n); j = np.nonzero(v)[0]; a, b = (j[0], j[-1]) if len(j) > 4 else (len(f) // 4, len(f) * 3 // 4); ix = np.clip(a + (b - a) * (.12 + .88 * u ** .85), 0, len(f) - 1).astype(int); sp, ap = sp[ix].copy(), ap[ix].copy(); wob = np.cumsum(r.normal(size=n)) * .012; wob -= np.linspace(0, wob[-1], n)
        F = tone * (.92 + .62 * np.exp(-((u - .13) / .16) ** 2) + .10 * (1 - u) - .34 * u ** 1.6 + wob) * (1 + .03 * r.normal(size=n)); q = np.linspace(0, 1, sp.shape[1])[None]; ap = np.clip(ap ** .6 + (.05 + .75 * u[:, None] ** 2.2) * (.25 + .75 * q), 0, 1); am = np.clip(u / .035, 0, 1) * np.where(u < .2, 1, (1 - (u - .2) / .8) ** 1.25) * (1 + .22 * np.sin(2 * np.pi * r.uniform(6, 10) * u * grunt + r.rand() * 6)); g_ = np.linspace(0, SR / 2, sp.shape[1]); sp = np.stack([np.interp(g_ / (1.09 - .17 * c), g_, w_) for c, w_ in zip(u, sp)]) * am[:, None] ** 2 * 10 ** (-(.2 + 1.1 * u[:, None]) * q)
    h = np.linspace(0, SR / 2, sp.shape[1]); vt = WHO[w][4] * (1 + .05 * k); sp = np.stack([np.interp(h / vt, h, s) for s in sp]); tilt = 10 ** ((k * 11 * np.clip((h - 700) / 1900, 0, 1) - 5 * np.clip((h - 5200) / 5000, 0, 1) - k * 5 * np.exp(-(h / 260) ** 2)) / 10); ap = np.clip(ap + .10 * k * np.clip(h / 6000, 0, 1), 0, 1); F = F * (1 + .008 * k * r.normal(size=len(F))); y = W.synthesize(F.astype(np.float64), np.ascontiguousarray(np.maximum(sp * tilt, 1e-14)), np.ascontiguousarray(ap), SR, 5.)
    p = np.cumsum(np.interp(np.arange(len(y)) / (SR * .005), np.arange(len(F)), F)) / SR; y = y * (1 + .30 * k * np.sin(np.pi * p + .4 * np.sin(2 * np.pi * 7 * np.arange(len(y)) / SR)) * np.clip(env(y, 12) / env(y, 12).max() * 1.6 - .4, 0, 1)); y = bp(y, 150 if not grunt else 110, 9000); y /= np.abs(y).max() + 1e-9; e = env(y, 18); y = y * np.minimum((e / e.max()) ** -(.28 + .14 * k), 4); y = np.tanh(y / np.sqrt((y ** 2).mean()) * (.30 + .10 * k)); q = int(.012 * SR); y[-q * 3:] *= np.linspace(1, 0, q * 3); y[:q // 3] *= np.linspace(0, 1, q // 3); return y / np.abs(y).max() * .92
def comm(y): return np.tanh(bp(bp(y, 420, 3300, 3) * 2.2 + np.random.RandomState(1).normal(size=len(y)) * .012, 350, 3600)) * .9                       # 무전기 너머의 아군
if __name__ == '__main__':
    L = [(f'v{w}_{k}{i}', w, t, s, 0) for w in 'abc' for k, q in FOE.items() for i, (t, s) in enumerate(q)] + [(f'v{w}_{k}{i}', w, t, s, g) for w in 'abc' for k, q in GRUNT.items() for i, (t, s, g) in enumerate(q)] + [(f'v{w}_{k}{i}', w, t, s, 0) for w in 'mn' for k, q in MATE.items() for i, (t, s) in enumerate(q)] + [(f'v{w}_pain{i}', w, t, s, g) for w in 'mn' for i, (t, s, g) in enumerate(GRUNT['pain'][:2])]
    n = 0
    for name, w, t, s, g in L:
        if PAT and not re.match(PAT, name): continue
        y = shout(say(name, t, w, bool(g)), w, s, g, len(name) * 7 + ord(name[-1]) + ord(w)); y = comm(y) if w in 'mn' else y; assert np.isfinite(y).all() and np.abs(y).max() > .3, name; subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '48k', f'{OUT}/{name}.mp3'], input=(np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes(), check=True); n += 1
    print(n, '마디', sum(os.path.getsize(f'{OUT}/{f}') for f in os.listdir(OUT)) // 1024, 'KB')
