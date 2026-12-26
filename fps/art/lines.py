"""이야기의 대사. KM=모형폴더 python lines.py 작업폴더 [이름 정규식]
js/script.js 의 표를 읽어 줄마다 영어 음성을 만들고 data/vo.mp3 + data/vo.json({이름: [시작 바이트, 길이 바이트, 초, 지문]}) 한 묶음으로 잇는다.
표가 바뀌면 다시 돌린다. 지문(말하는 이, 대사, 말투, 연기 지시를 줄인 값)이 같은 줄은 지금 있는 vo.mp3 에서 그대로 옮기고, 바뀐 줄만 새로 만든다.
말은 공개 음성 합성 모형 Kokoro-82M(Apache-2.0, github.com/thewh1teagle/kokoro-onnx 의 kokoro-v1.0.onnx)이다. 모형을 셋(길이, 음높이와 세기, 소리)으로 갈라 가운데에 끼어든다.
음색은 합성 목소리 둘셋을 섞고, 말의 가락은 다른 목소리에서 빌리고, 음높이 곡선과 세기와 쉼을 대사마다 직접 고친다. 그래서 고함도 모형이 그 높이로 직접 낸다. 실제 사람의 목소리가 아니다.
HEAR=음성 인식 도구 폴더(hear.py)를 주면 후보마다 받아 적어 보고 가장 또렷한 것을 고른다"""
import sys, os, re, json, hashlib, subprocess, numpy as np; from scipy.signal import butter, sosfilt, sosfiltfilt, resample, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = f'{HERE}/../data'; KM = os.environ.get('KM', 'km'); SR = 24000; VER, POST = 3, 3; EPS = 1e-9
# ── 사람. t 음색(목소리: 비율), p 가락을 빌릴 목소리들(후보), f 평소 음높이, y 고함 음높이, r 가락의 폭, q 몸집(1보다 작으면 크고 굵다), s 빠르기, g 목의 거칠기, a 숨소리, gb 영국 억양
WHO = {
    'mag': dict(t={'am_onyx': .5, 'am_fenrir': .5}, p=('am_fenrir', 'am_michael', 'am_puck', 'af_heart'), f=93, y=205, r=1.05, q=.92, s=1.02, g=.34, a=.10),
    'cra': dict(t={'af_heart': .6, 'af_sarah': .4}, p=('af_heart', 'af_sarah', 'af_bella', 'bf_emma'), f=178, y=318, r=1.0, q=1.0, s=1.02, g=0, a=.05),
    'kes': dict(t={'am_puck': .75, 'am_liam': .25}, p=('am_puck', 'am_fenrir', 'af_kore', 'am_michael'), f=126, y=236, r=1.3, q=1.02, s=1.08, g=.05, a=.03),
    'owl': dict(t={'bm_george': .65, 'bm_lewis': .35}, p=('bm_george', 'bm_fable', 'bf_emma', 'bm_lewis'), f=102, y=170, r=.92, q=.955, s=.92, g=.10, a=.10, gb=1),
    'kee': dict(t={'bm_lewis': .55, 'am_adam': .45}, p=('af_nicole', 'bm_lewis', 'bm_george'), f=70, y=110, r=.80, q=.845, s=.80, g=.22, a=.22),
    'yoo': dict(t={'bm_fable': .55, 'jm_kumo': .45}, p=('bm_fable', 'am_michael', 'af_heart', 'bf_emma'), f=121, y=228, r=1.1, q=.99, s=.95, g=.12, a=.20),
    'gos': dict(t={'am_adam': .5, 'am_michael': .5}, p=('am_michael', 'am_adam', 'am_fenrir'), f=106, y=196, r=1.15, q=.965, s=.97, g=.10, a=.04),
    'nav': dict(t={'am_echo': .5, 'am_michael': .5}, p=('am_eric', 'am_liam', 'am_fenrir'), f=146, y=252, r=1.0, q=1.07, s=1.16, g=0, a=.02),
}
CASUAL = {'mag', 'cra', 'kes', 'gos', 'nav'}                                                  # 이 사람들은 줄임말로 말한다(It is → It's). 부엉이, 등대지기, 박사는 또박또박
SAY = {'ɡˈæɹɐmdˌɑːl': 'ɡˌɑːɹɑːmdˈoʊl', 'ɡˈaɹamdˌɒl': 'ɡˌaɹamdˈɒl', 'hˈiːwʌn': 'hˈeɪwˌʌn', 'kˈɑːɹdən': 'kɑːɹdˈɑːn', 'kˈɑːdən': 'kɑːdˈɑːn'}   # 가람돌, 해원, 카르단
# ── 연기 지시. k 세기(0 속삭임 ~ .5 평소 ~ 1 온 힘을 다한 고함), s 빠르기, f 음높이, r 가락의 폭, z 쉼의 길이, say 실제로 읽을 글(*강조*), a 숨소리, ch 무전의 종류, rd 소리치지만 무전으로 듣는 줄(말하는 이가 멀리 있다)
ACT = {
    'c1_01': dict(s=.96, z=1.15), 'c1_02': dict(r=.85), 'c1_04': dict(r=1.15, say='Swallow, first one with us. Don\'t *overthink* it. Stay on my shoulder.'), 'c1_05': dict(k=.38, s=.94, z=1.2), 'c1_06': dict(s=1.1),
    'c1_07': dict(k=.34, s=1.02), 'c1_08': dict(k=.35), 'c1_09': dict(k=.62, s=1.0, r=1.2, say='Well, that was *loud*. Fine. Clean it up and move.'), 'c1_10': dict(k=.36, s=1.0), 'c1_11': dict(k=.38), 'c1_12': dict(k=.42), 'c1_13': dict(k=.5, r=1.35, say='A *wristwatch?* We chased *this,* for three *days?*'),
    'c1_15': dict(k=.86, z=.7, say='Wait. *Lights.* Lights *everywhere!*'), 'c1_16': dict(z=1.5, s=.92), 'c1_17': dict(k=.97, z=.9, say='It\'s a *trap!* Scatter!'), 'c1_18': dict(k=1, z=.85, r=1.25, say='Swallow! Swallow is *down!* *No!*'), 'c1_19': dict(k=.8, r=1.3, say='What did I just *see?* There are *two* of Swallow.'),
    'c1_20': dict(k=.92, s=1.08), 'c1_21': dict(k=.86, s=1.06), 'c1_22': dict(k=.64, s=1.1), 'c1_23': dict(k=1), 'c1_24': dict(k=.66, s=1.1), 'c1_25': dict(k=1, z=.7), 'c1_26': dict(k=.34, s=.88, z=1.7, r=.95), 'c1_27': dict(s=.94, z=1.3),
    'c2_03': dict(k=.36, s=.94, z=1.2), 'c2_05': dict(k=.34, s=.94, z=1.2), 'c2_06': dict(k=.35, z=1.2), 'c2_07': dict(k=.36), 'c2_09': dict(k=.42, z=1.3), 'c2_11': dict(k=.95, z=.7), 'c2_12': dict(k=.95), 'c2_13': dict(rd=1, k=1, s=1.05), 'c2_14': dict(k=.4, z=1.2), 'c2_16': dict(k=1, z=.65, s=1.08), 'c2_17': dict(k=.36, s=.88, z=1.6), 'c2_18': dict(k=.92, z=.7, s=1.06),
    'c3_01': dict(r=1.25, say='There\'s a *mortar* behind the inn. Ballast was *kind* enough to leave us the shells.'), 'c3_02': dict(k=.5, s=1.02), 'c3_05': dict(k=.64, r=1.25), 'c3_06': dict(k=.74, s=1.12), 'c3_07': dict(rd=1, k=.96, s=1.1, z=.7), 'c3_08': dict(rd=1, k=1, z=.8), 'c3_09': dict(k=.8), 'c3_10': dict(k=.40, s=.88, z=2.6, say='It\'s gone quiet. *Breathe.*'), 'c3_11': dict(k=.38, s=.94, z=1.3), 'c3_12': dict(ch='tape', s=.95, z=1.3), 'c3_13': dict(k=.45, s=.94, say='So whoever *wears* that watch, is the *one* thing they can\'t see.'),
    'c4_01': dict(z=1.1), 'c4_02': dict(k=.33), 'c4_03': dict(k=.34, s=.95, z=2.6), 'c4_04': dict(k=.5, z=1.5), 'c4_05': dict(k=.36), 'c4_06': dict(s=.92, z=1.6, r=.75), 'c4_07': dict(k=.36), 'c4_08': dict(k=.34), 'c4_09': dict(k=.95, s=1.1, z=.6), 'c4_10': dict(k=.42, s=.9, z=1.4, r=1.15), 'c4_11': dict(k=.38, s=.88, z=1.5, r=1.05), 'c4_12': dict(k=.92, z=.7),
    'c5_01': dict(z=1.05), 'c5_04': dict(s=.95, r=1.25, z=1.1), 'c5_06': dict(k=.9, s=1.0), 'c5_07': dict(k=.9, z=.6), 'c5_08': dict(rd=1, k=1), 'c5_10': dict(k=.92, z=.75), 'c5_12': dict(r=1.35, s=.95, say='Then *you\'re* buying. Goshawk, off station.'),
    'c6_04': dict(k=.4, r=1.15, z=1.3), 'c6_05': dict(k=.52, s=1.05), 'c6_06': dict(k=.34, s=.82, z=1.9), 'c6_07': dict(k=.30, s=.80, f=.92, r=.8), 'c6_08': dict(s=.88, z=1.7, r=.85), 'c6_09': dict(s=.88, z=1.8, r=.85), 'c6_10': dict(k=.98, z=.6), 'c6_11': dict(k=1, z=.7),
    'c7_01': dict(r=1.05, s=.98), 'c7_02': dict(k=.55, s=1.0, z=.9), 'c7_04': dict(k=.62), 'c7_05': dict(k=.95, say='Launcher on the *rooftop!* Drop him before he fires!'), 'c7_06': dict(k=.92, s=1.05), 'c7_07': dict(rd=1, k=1), 'c7_08': dict(k=.62), 'c7_09': dict(k=1, z=.65), 'c7_10': dict(k=1, z=.65, r=1.25), 'c7_11': dict(k=1, z=.6, r=1.2, ch='cut', say='Going *down!* Going *down*, go'),
    'c8_01': dict(k=.24, s=.86, z=1.8, ch='weak', a=.35), 'c8_02': dict(k=.28, s=.92, z=1.3, ch='weak', a=.3), 'c8_03': dict(say='No gun? Use the knife. No knife? Use the dark.', k=.27, s=.9, z=1.5, ch='weak', a=.3), 'c8_04': dict(s=.88, z=1.7, r=1.05), 'c8_05': dict(k=.30, s=.86, z=1.6, ch='weak', a=.3), 'c8_06': dict(say='Two... three... how many of you are coming?', k=.34, s=.90, z=1.2, ch='weak', a=.25), 'c8_07': dict(k=.27, s=.80, z=2.2, a=.25), 'c8_08': dict(r=1.35),
    'c9_01': dict(k=.45, z=1.2), 'c9_02': dict(z=1.2), 'c9_03': dict(k=.4, s=.92), 'c9_04': dict(r=1.3), 'c9_05': dict(k=1), 'c9_06': dict(k=.45, r=1.15), 'c9_07': dict(s=.88, z=1.6), 'c9_08': dict(k=.42, s=.90, r=.9), 'c9_09': dict(s=.86, z=1.7), 'c9_10': dict(rd=1, k=.97), 'c9_11': dict(k=.78, s=1.05, z=.8), 'c9_12': dict(k=.55, s=.92, z=1.5, r=1.2), 'c9_13': dict(rd=1, k=1, z=.65),
    'c9_14': dict(k=.34, s=.84, z=1.8), 'c9_15': dict(k=.30, s=.82, a=.2), 'c9_16': dict(k=.30, s=.82, z=2.2, r=.85), 'c9_17': dict(k=.36, s=.84, z=2.0, r=1.1, say='Come on, Swallow. No going back. This time.'),
}
# ── 표에 없는 짧은 외침: b_사람_번호
BARK = {
    'mag': (('Reloading!', .95), ('Contact left!', 1), ('Contact, right side!', 1), ('Contact front!', 1), ('Moving up!', .9), ('Swallow, on me.', .5), ('Good. Keep moving.', .45), ('Nice shot.', .45), ('Grenade! Get down!', 1), ('Covering you! Go!', .95)),
    'cra': (('Reloading!', .85), ('Contact left!', .9), ('Contact, right side!', .9), ('Contact front!', .9), ('Moving up.', .5), ('Nice shot.', .4), ('Got him.', .4), ('Watch your left!', .9)),
    'kes': (('Nice shooting!', .8), ('Taking fire! Taking fire!', .95), ('Hold on to something!', .9), ('Coming around!', .7)),
    'owl': (('Report.', .5), ('Keep moving.', .5), ('Time is short.', .5)),
    'kee': (('I see you.', .4), ('Go on. Run.', .4), ('There. There you are.', .4)),
    'yoo': (('Please, hurry!', .85), ('Behind you!', .95), ('I am all right.', .45)),
    'gos': (('Gunner, keep it up.', .5), ('Coming around again.', .5), ('Beautiful work.', .5), ('Watch the friendlies!', .85)),
    'nav': (('Reload complete.', .5), ('Rounds out.', .5), ('Good kill.', .5), ('Two more, moving north.', .55), ('Direct hit.', .5), ('That is a miss.', .5)),
}
CTX = {'mag': 'All right.', 'cra': 'Okay.', 'kes': 'All right.', 'owl': 'Very well.', 'kee': 'Yes.', 'yoo': 'Yes.', 'gos': 'All right.', 'nav': 'Okay.'}   # 너무 짧은 말은 앞에 한마디를 붙여 만든 뒤 잘라 낸다(짧으면 가락이 어색해지는 모형이다)


def table():
    """js/script.js 의 LINES 를 읽는다"""
    out = {}
    for m in re.finditer(r"^\s*(\w+): \[((?:'(?:\\.|[^'\\])*'|[^\]'])*)\]", open(f'{HERE}/../js/script.js', encoding='utf8').read().split('LINES')[1], re.M):
        q = re.findall(r"'((?:\\.|[^'\\])*)'|(-?\d+)", m[2]); v = [re.sub(r'\\(.)', r'\1', a) if not b else int(b) for a, b in q]; out[m[1]] = (v[0], v[2], v[3])
    for w, L in BARK.items():
        for i, (t, k) in enumerate(L): out[f'b_{w}_{i + 1}'] = (w, t, 2 if k > .8 and w in ('mag', 'cra', 'yoo') else 0 if w in ('mag', 'cra', 'yoo') else 1)
    return out


def spoken(w, t):
    if w not in CASUAL: return t
    for a, b in (('cannot', "can't"), ('will not', "won't"), ('do not', "don't"), ('did not', "didn't"), ('have not', "haven't"), ('is not', "isn't"), ('are not', "aren't")): t = re.sub(rf'\b{a}\b', b, t); t = re.sub(rf'\b{a.capitalize()}\b', b.capitalize(), t)
    for a, b in (('I am', "I'm"), ('You are', "You're"), ('We are', "We're"), ('They are', "They're"), ('It is', "It's"), ('That is', "That's"), ('There is', "There's"), ('I will', "I'll"), ('What is', "What's"), ('He is', "He's")):
        for x, y in ((a, b), (a[0].lower() + a[1:], b[0].lower() + b[1:])): t = re.sub(rf'(?<!of )\b{x}\b(?= \w)', y, t)
    return t


def bp(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x)
    return x
def shelf(x, pts):
    """주파수마다의 크기(dB)를 점으로 주는 이퀄라이저"""
    n = len(x) + 4096; h = np.fft.rfftfreq(n, 1 / SR); g = np.interp(np.log(np.maximum(h, 20)), np.log([p[0] for p in pts]), [p[1] for p in pts]); return np.fft.irfft(np.fft.rfft(x, n) * 10 ** (g / 20), n)[:len(x)]
env = lambda x, f=25: np.maximum(sosfiltfilt(butter(1, f, 'low', fs=SR, output='sos'), np.abs(x)), 1e-6)
def press(x, k, f=16):
    """소리의 크고 작음을 k 만큼 고르게 만든다. 말 사이의 빈 곳은 올리지 않는다"""
    e = env(x, f) / np.percentile(env(x, f), 96); return x * np.minimum(np.maximum(e, .03) ** -k, 3.2) * np.clip(e / .02, 0, 1)


class Say:
    """Kokoro 를 셋으로 갈라 쓴다: 길이 → 음높이와 세기 → 소리"""
    D, A, F, N = '/encoder/Round_output_0', '/encoder/MatMul_1_output_0', '/encoder/Reshape_output_0', '/encoder/Reshape_1_output_0'
    def __init__(s):
        import onnxruntime as ort; from kokoro_onnx import Kokoro; o = ort.SessionOptions(); o.intra_op_num_threads = 2; o.log_severity_level = 3; P = ('dur', 'pro', 'dec')
        if not all(os.path.exists(f'{KM}/k_{x}.onnx') for x in P):
            import onnx; from onnx.utils import extract_model as X; onnx.save(onnx.shape_inference.infer_shapes(onnx.load(f'{KM}/kokoro-v1.0.onnx')), f'{KM}/_.onnx')
            for x, i, j in (('dur', ['tokens', 'style', 'speed'], [s.D]), ('pro', ['tokens', 'style', s.D], [s.A, s.F, s.N]), ('dec', [s.A, s.F, s.N, 'style'], ['audio'])): X(f'{KM}/_.onnx', f'{KM}/k_{x}.onnx', i, j, check_model=False)
            os.remove(f'{KM}/_.onnx')
        s.m = {x: ort.InferenceSession(f'{KM}/k_{x}.onnx', o, providers=['CPUExecutionProvider']) for x in P}; s.k = Kokoro.from_session(s.m['dur'], f'{KM}/voices-v1.0.bin'); s.v = s.k.voices
    def ph(s, t, gb):
        t = s.k.tokenizer.phonemize(t, 'en-gb' if gb else 'en-us')
        for a, b in SAY.items(): t = t.replace(a, b)
        return t
    def plan(s, w, text, act, donor, ctx=None):
        """글 → 소리의 설계도(길이, 음높이, 세기). 빠르다"""
        C = WHO[w]; gb = C.get('gb'); k = act['k']; hot = re.findall(r'\*([^*]+)\*', text); P = s.ph(text.replace('*', ''), gb); pre = s.ph(ctx, gb) + ' ' if ctx else ''; full = pre + P; tk = s.k._tokenize(full); ch = [c for c in full if s.k.tokenizer.tokenize(c)]
        assert len(ch) == len(tk), (text, len(ch), len(tk)); n = len(tk); row = min(max(n, 34) - 1, 509); mix = sum(s.v[a] * b for a, b in C['t'].items())[row] / sum(C['t'].values()); sty = np.array(mix, np.float32).copy(); pro = s.v[donor][row]; own = mix[:, 128:].copy(); sty[:, 128:] = pro[:, 128:] * .75 + own * .25; T = np.array([[0, *tk, 0]], np.int64)
        d = s.m['dur'].run(None, {'tokens': T, 'style': sty, 'speed': np.array([C['s'] * act['s'] * C['q'] ** -1 * (1 + .06 * max(0, k - .6))], np.float32)})[0].reshape(-1); d = np.maximum(d, 1.); full_ = ' ' + ''.join(ch) + ' '
        # 강조할 말: 힘주는 모음을 늘이고 음높이와 세기를 올린다
        up = np.zeros(n + 2)
        for h in hot:
            for q in (x for x in re.split(r'[ ,.!?]+', h) if x):
                z = re.sub('[ˈˌ]', '', s.ph(q, gb)).strip(' .,!?'); fl = [(i, c) for i, c in enumerate(full_) if c not in 'ˈˌ']; j = ''.join(c for _, c in fl).find(z, sum(1 for c in full_[:len(pre) + 1] if c not in 'ˈˌ') if pre else 0)
                if j >= 0: up[fl[j][0]:fl[j + len(z) - 1][0] + 1] = 1
        V = 'aeiouæɑɐɔəɚɛɜɪʊʌɒAIOWYᵊ'
        for i, c in enumerate(full_):
            strong = c in V and 'ˈ' in full_[max(0, i - 1):i + 1]
            if up[i] and (strong or c == 'ː'): d[i] = np.ceil(d[i] * 1.35)
            tail = re.match(r'([^ .,!?]*)([!?. ]?)', full_[i + 1:]); last = not any(q in V for q in tail[1])                    # 낱말의 마지막 마디인가. 뒤에 마디가 더 있는 말(Scatter)을 늘이면 다른 말로 들린다
            if k > .7 and (strong or c == 'ː') and last: d[i] += 1 + (k > .9)
            if strong and last and tail[2] in ('!', '?', '.'): d[i] += 1 + (k > .8)                                # 문장 끝의 힘주는 모음은 길어진다
            if k > .7 and not strong and c in V and last and tail[2] == '!': d[i] += 1                              # 외침은 끝 마디를 끈다
        # 쉼: 문장부호와 뒤의 빈칸을 합쳐 정한다(25ms 단위)
        i = 0
        while i < n + 2:
            if full_[i] in '.,!?;:…—':
                j = i
                while j + 1 < n + 2 and full_[j + 1] in '.,!?;:… ': j += 1
                p = full_[i:j + 1]; want = 0 if j >= n + 1 else (.62 if '...' in p or '…' in p else .15 if p.strip() == ',' else .33) * act['z'] * (1.12 - .3 * k) / .025 * C['q']; m = d[i:j + 1].sum()
                if j < n + 1 and want: d[i:j + 1] = np.maximum(1, np.round(d[i:j + 1] * max(want, 2) / m))
                i = j
            i += 1
        d[-1] = max(d[-1], 5); dd = d.reshape(1, -1).astype(np.float32); A, f, e = s.m['pro'].run(None, {'tokens': T, 'style': sty, s.D: dd}); f, e = f[0].astype(float), e[0].astype(float); at = np.concatenate([[0], np.cumsum(d)]) * 2; v = f > 45
        base = (C['f'] * act['f'] * (1 + .10 * (k - .5)) if k <= .6 else C['f'] * (C['y'] / C['f']) ** ((k - .6) / .4)) / C['q']; g = np.log(np.maximum(f, 1) / np.exp(np.log(f[v]).mean())); wide = C['r'] * act['r'] * (1 + .22 * max(0, k - .5) * 2); sd = g[v].std() + EPS; wide *= np.clip(.215 / sd, .7, 1.7) ** .7; g = g * wide
        for i in np.nonzero(up)[0]: a, b = int(at[i]), int(at[i + 1]); g[a:b] += .10 + .05 * k; e[a:b] += .7
        g = np.where(v, g, 0); q = np.convolve(np.pad(g, 3, mode='edge'), np.hanning(7) / np.hanning(7).sum(), 'valid'); g = np.where(v, .5 * g + .5 * q, 0)
        lim = .62 if k < .7 else .50; g = np.clip(g, -.75, None); g = np.where(g > lim, lim + .4 * np.tanh((g - lim) / .4), g); r = np.random.RandomState(abs(hash_(text + donor)) % 2 ** 31); wob = np.convolve(r.normal(size=len(f) + 24), np.hanning(25) / 3.5, 'valid')[:len(f)] * .012; F = np.where(v, base * np.exp(g + wob + r.normal(size=len(f)) * (.004 + .012 * C['g'])), f)
        E = np.where(e > 0, e * (1 + .10 * max(0, k - .5) * 2) + 1.2 * max(0, k - .55), e) - 1.5 * np.clip(.40 - k, 0, .4) * (e > 0); cut = int(at[len(pre) + 1]) if pre else 0
        G = np.log2(np.maximum(F[cut:][v[cut:]], 1)) * 12 if v[cut:].any() else np.zeros(3); live = G.std(); rate = len([c for c in P if c in V]) / max(.3, (d[len(pre) + 1:].sum()) * .025 * C['q'] ** -1)
        want = 3.0 + 1.0 * max(0, k - .5) * 2 - 1.0 * (.5 - min(.5, k)) * 2; sc = -abs(live - want) * .8 - max(0, rate - 6.4) * .8
        return dict(A=A, F=F, E=E, S=sty, cut=cut, d=d, sc=sc, live=live, rate=rate, who=w, act=act, donor=donor)
    def dec(s, p, k=1.): return s.m['dec'].run(None, {s.A: p['A'], s.F: (p['F'] * k)[None].astype(np.float32), s.N: p['E'][None].astype(np.float32), 'style': p['S']})[0].astype(float)
    def voice(s, p):
        """설계도 → 맨 목소리. 고함과 목의 거칠기까지"""
        w = p['who']; C = WHO[w]; k = p['act']['k']; y = s.dec(p); F = np.interp(np.arange(len(y)) / 300, np.arange(len(p['F'])) + .5, np.where(p['F'] > 45, p['F'], 0)); vo = np.clip(sosfiltfilt(butter(1, 18, 'low', fs=SR, output='sos'), (F > 45).astype(float)), 0, 1)
        if w == 'kee': y = y + .55 * s.dec(p, .5)[:len(y)]                                             # 한 옥타브 아래의 목소리를 겹친다
        r = np.random.RandomState(len(y) % 9973); loud = np.clip(env(y, 14) / np.percentile(env(y, 14), 97), 0, 1.2); hi = max(0, (k - .6) / .4); rough = C['g'] * .8 + .30 * hi * (.8 if w == 'cra' else 1)
        ph = np.cumsum(F) / SR; am = 1 + rough * vo * loud ** 1.5 * (np.sin(np.pi * ph + 1.1 * np.sin(2 * np.pi * 3.1 * np.arange(len(y)) / SR)) * .75 + bp(r.normal(size=len(y)), 30, 90) * 1.6); y = y * am
        a = p['act'].get('a', C['a']) + .16 * max(0, .4 - k) / .16 * .5 + .10 * hi; nz = bp(r.normal(size=len(y)), 1200, 7500); fz = np.fft.rfft(np.pad(y, (0, 2048))); y = y + nz * env(y, 60) * a * .9
        if hi: y = shelf(y, ((60, -8 * hi), (250, -5 * hi), (600, 0), (1300, 6 * hi), (2800, 7 * hi), (4500, 4 * hi), (9000, 0))); y = press(y, .30 + .18 * hi); u = y / np.sqrt((y ** 2).mean() + EPS); y = np.tanh(u * (.34 + .22 * hi)) + .12 * hi * np.tanh(np.maximum(u, 0) ** 2 * .3)
        else: y = shelf(y, ((60, -3), (110, 0), (300, 0), (2500, 1.5), (5500, 1), (9000, 0))); y = press(y, .18)
        y = y[max(0, int(p['cut'] * 300) - 400):]; y = resample(y, int(len(y) / C['q'])) if C['q'] != 1 else y; y = bp(y, 65, None); e = env(y, 30); i = np.nonzero(e > .03 * e.max())[0]; a, b = max(0, i[0] - 700), min(len(y), i[-1] + 2200); y = y[a:b].copy(); y[:240] *= np.linspace(0, 1, 240); y[-1200:] *= np.linspace(1, 0, 1200) ** 1.5; return y
hash_ = lambda t: int(hashlib.md5(t.encode()).hexdigest()[:8], 16)


# ── 무전. 말하는 이의 자리마다 바탕 잡음이 다르다
def hiss(n, r, lo, hi): return bp(r.normal(size=n), lo, hi)
def click(r, d=.05, up=1):
    """무전기를 누르고 떼는 소리: 딱 소리와 짧은 잡음"""
    n = int(d * SR); t = np.arange(n) / SR; x = hiss(n, r, 500, 3600) * np.exp(-t * (50 if up else 22)) * .8; c = np.sin(2 * np.pi * 1750 * t) * np.exp(-t * 420) + np.sin(2 * np.pi * 620 * t) * np.exp(-t * 260); return x + c * .9
def rotor(n, r, f=21.):
    """헬기 조종석: 날개가 도는 박자로 떨리는 잡음"""
    t = np.arange(n) / SR; b = (.5 + .5 * np.sin(2 * np.pi * f * t)) ** 3; return hiss(n, r, 330, 2600) * (.35 + b) + .22 * np.sin(2 * np.pi * 890 * t + 2 * np.sin(2 * np.pi * 5 * t))
def radio(y, w, k, ch, seed):
    r = np.random.RandomState(seed); y = y / np.sqrt((y[env(y) > .1 * env(y).max()] ** 2).mean()); lo, hi, drv, nz = {'owl': (240, 4200, .55, .020), 'kee': (190, 3000, .9, .060), 'gos': (300, 3700, .75, .030), 'nav': (320, 3700, .8, .030), 'kes': (340, 3500, .95, .050), 'yoo': (330, 3300, .8, .045)}.get(w, (330, 3400, .9, .045))
    if ch == 'tape':                                                                                    # 오래된 녹음기: 느려졌다 빨라지는 테이프, 쉭쉭거림
        t = np.arange(len(y)) / SR; pos = t + .0016 * np.sin(2 * np.pi * .9 * t) + .00022 * np.sin(2 * np.pi * 7.3 * t); y = np.interp(pos, t, y); y = np.tanh(bp(bp(y, 170, 5200), 170, 5200) * .5) * 1.5; z = hiss(len(y) + 14400, r, 900, 8000) * .035 + hiss(len(y) + 14400, r, 60, 300) * .03; z[4800:4800 + len(y)] += y; c = click(r, .07, 0) * .5; z[:len(c)] += c; z[-len(c):] += c * .8; z += .012 * np.sin(2 * np.pi * 100 * np.arange(len(z)) / SR); return z
    a, b = int(.085 * SR), int(.16 * SR); y = shelf(y, ((60, 0), (900, 0), (2000, 4), (3200, 7), (6000, 7))); x = np.concatenate([np.zeros(a), press(y, .30), np.zeros(b)]); x = bp(x, lo, hi, 4); x = np.tanh(x * drv * 1.3) / drv; x = x + .10 * bp(np.abs(x) ** 1.5 * np.sign(x), 1500, hi); n = len(x); bed = hiss(n, r, 400, 3400)
    if w == 'kes': bed = bed * .35 + rotor(n, r) * 1.2
    if w in ('gos', 'nav'): t = np.arange(n) / SR; bed = bed * .4 + hiss(n, r, 200, 900) * .8 + .5 * np.sin(2 * np.pi * 398 * t) + .3 * np.sin(2 * np.pi * 597 * t + .3 * np.sin(2 * np.pi * 1.3 * t))
    if w == 'kee':                                                                                     # 남의 무전에 끼어든 목소리: 쇳소리 섞인 겹침과 빈방의 꼬리
        t = np.arange(n) / SR; x = x + .22 * bp(x * np.sin(2 * np.pi * 71 * t), 200, 2800); h = r.normal(size=int(1.1 * SR)) * np.exp(-np.arange(int(1.1 * SR)) / SR * 5.5); h /= np.sqrt((h ** 2).sum()); x = np.concatenate([x, np.zeros(int(.7 * SR))]); n = len(x); x = x + .22 * bp(fftconvolve(x, h)[:n], 200, 2200); bed = hiss(n, r, 200, 3000) * (.7 + .5 * np.sin(2 * np.pi * .8 * np.arange(n) / SR))
    if ch in ('weak', 'cut'):
        s = bp(r.normal(size=n), None, 7); s = s / s.std(); q = np.clip(1.15 + .55 * s, .12, 1.) if ch == 'weak' else np.clip(1.2 + .4 * s, .35, 1.); nz *= 3.0 if ch == 'weak' else 2.2; x = x * q; bed = bed * (1.6 - .9 * q); m = r.rand(n) < 9 / SR; bed = bed + fftconvolve(m * r.normal(size=n) * 14, np.exp(-np.arange(400) / 60))[:n]
    x = x + bed * nz * 2.2
    if ch == 'cut':                                                                                    # 말이 끊기고 지직거림만 남았다가 사라진다
        m = n - b - int(.10 * SR); t = np.arange(int(.9 * SR)) / SR; z = hiss(len(t), r, 300, 3600) * np.exp(-t * 3.2) * 1.5 * (.6 + .4 * np.sign(np.sin(2 * np.pi * 27 * t + 3 * np.sin(2 * np.pi * 4 * t)))); x = np.concatenate([x[:m], z]); n = len(x)
    f = int(.012 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); c = click(r) * (.8 if w != 'owl' else .4); x[:len(c)] += c
    if ch != 'cut': c = click(r, .12, 0) * (.75 if w != 'owl' else .35); i = n - len(c) - 60 if w != 'kee' else 0; i and x.__setitem__(slice(i, i + len(c)), x[i:i + len(c)] * .3 + c)
    return x


def even(y, k=.5):
    """말끝으로 갈수록 작아지는 것을 절반쯤 펴 준다(천천히 따라가는 손잡이). 싸움 소리 속에서 뒷말이 묻히지 않게"""
    q = y + .6 * bp(y, 1700); f = env(q, 20); a = f > .10 * np.percentile(f, 97); w = np.hanning(int(.5 * SR)); num, den = fftconvolve(q ** 2 * a, w, 'same'), fftconvolve(a.astype(float), w, 'same'); e = np.sqrt(np.maximum(num, 1e-12) / np.maximum(den, 1.)); e = np.where(den > .02 * w.sum(), e, np.sqrt((q[a] ** 2).mean())); g = np.clip((e / np.sqrt((q[a] ** 2).mean())) ** -k, .6, 2.0); return y * np.clip(fftconvolve(g, w / w.sum(), 'same'), .5, 2.)
def level(y, db):
    """사람 귀에 가까운 가중으로 말하는 동안의 크기를 맞추고, 튀는 봉우리는 부드럽게 눌러 0.93 을 넘지 않게"""
    k = y + .6 * bp(y, 1700); a = env(k, 8) > .12 * env(k, 8).max(); y = y / np.sqrt((k[a] ** 2).mean() + EPS) * 10 ** (db / 20); s = np.sign(y); u = np.abs(y); return s * np.where(u < .6, u, .6 + .33 * np.tanh((u - .6) / .33))


def direct(name, w, text, kind):
    a = dict(k={0: .45, 1: .5, 2: .95}[kind], s=1., f=1., r=1., z=1.); m = re.match(r'b_(\w+)_(\d+)$', name)
    if m: a['k'] = BARK[m[1]][int(m[2]) - 1][1]; a['z'] = .8
    a.update(ACT.get(name, {})); a['say'] = a.get('say') or spoken(w, text); return a


def make(S, name, w, text, kind, hear=None):
    a = direct(name, w, text, kind); t = a['say']; short = len(re.findall(r'\w+', t)) < 5; L = []
    for d in WHO[w]['p']:
        for c in ((None, CTX[w]) if short else (None,)):
            p = S.plan(w, t, a, d, c); p['sc'] += .3 * (c is not None); L.append(p)
    L.sort(key=lambda p: -p['sc']); best = None; plain = t.replace('*', '').split(', go')[0] if a.get('ch') == 'cut' else t.replace('*', '')
    for p in L[:4 if hear else 1]:
        y = S.voice(p); e = 0.
        if hear: h = hear.hear(finish(name, w, text, kind, y), SR); e = hear.wer(plain, h); p['heard'] = h
        q = p['sc'] - 6 * e
        if best is None or q > best[0]: best = (q, y, p, e)
        if e == 0 and hear: break
    _, y, p, e = best; return y, dict(wer=round(float(e), 2), heard=p.get('heard', ''), live=round(float(p['live']), 2), rate=round(float(p['rate']), 1), donor=p['donor'], say=plain)


def finish(name, w, text, kind, y):
    """맨 목소리 → 무전, 고르기, 크기 맞추기"""
    a = direct(name, w, text, kind); y = even(y); x = radio(y, w, a['k'], a.get('ch'), hash_(name) % 99991) if kind == 1 or a.get('ch') or (kind == 2 and (w in ('kes', 'gos', 'nav') or a.get('rd'))) else y
    return level(x, {0: -17.5, 1: -17., 2: -15.}[kind] + (-2.5 if a['k'] < .32 else 0))


if __name__ == '__main__':
    out = sys.argv[1]; pat = sys.argv[2] if len(sys.argv) > 2 else None; os.makedirs(out, exist_ok=True); T = table(); fj, fm = f'{DATA}/vo.json', f'{DATA}/vo.mp3'; J0 = json.load(open(fj)) if os.path.exists(fj) else {}; B0 = open(fm, 'rb').read() if J0 else b''; S = None; H = None; J, B, new, log = {}, b'', 0, {}
    if os.environ.get('HEAR'): sys.path.insert(0, os.environ['HEAR']); import hear as H
    flog = f'{out}/log.json'; log = json.load(open(flog)) if os.path.exists(flog) else {}
    for name, (w, text, kind) in sorted(T.items()):
        a = direct(name, w, text, kind); raw = hashlib.md5(json.dumps([VER, w, a, kind, WHO[w]], sort_keys=True).encode()).hexdigest()[:6]; key = hashlib.md5(f'{raw}{POST}'.encode()).hexdigest()[:6]; f, fy = f'{out}/{name}.{key}.mp3', f'{out}/{name}.{raw}.npy'; o = J0.get(name); redo = pat and re.match(pat, name)
        if os.path.exists(f) and not redo: b = open(f, 'rb').read(); sec = log[f'{name}.{raw}']['len']
        elif o and len(o) > 3 and o[3] == key and not redo: b, sec = B0[o[0]:o[0] + o[1]], o[2]
        else:
            if os.path.exists(fy) and not redo: y = np.load(fy).astype(float); info = log[f'{name}.{raw}']
            else: S = S or Say(); y, info = make(S, name, w, text, kind, H); np.save(fy, y.astype(np.float32)); info.update(who=w, kind=kind)
            x = finish(name, w, text, kind, y); sec = info['len'] = round(len(x) / SR, 2); assert np.isfinite(x).all() and np.abs(x).max() > .1, name
            p = subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 's16le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '64k' if kind != 1 else '48k', f], input=(np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); assert p.returncode == 0; b = open(f, 'rb').read(); log[f'{name}.{raw}'] = info; json.dump(log, open(flog, 'w'), ensure_ascii=False, indent=0); new += 1; print(name, w, info, flush=True)
        J[name] = [len(B), len(b), sec, key]; B += b
    open(fm, 'wb').write(B); json.dump(J, open(fj, 'w'), separators=(',', ':')); print(new, '줄 새로,', len(J), '줄 묶음,', len(B) // 1024, 'KB,', round(sum(v[2] for v in J.values()), 1), '초')
