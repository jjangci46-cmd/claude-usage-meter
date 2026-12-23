"""MakeHuman 자료(CC0, ara3d-data 패키지)를 읽는다. DATA는 그 패키지의 assets 폴더."""
import os, gzip, json, struct, numpy as np
DATA = os.environ.get('MH_DATA', 'assets')
TY = dict(Float32Array='<f4', Uint32Array='<u4', Uint16Array='<u2', Int16Array='<i2', Uint8Array='<u1', Int8Array='<i1', Int32Array='<i4', f32='<f4', u32='<u4', u16='<u2', i16='<i2', u8='<u1', i8='<i1', i32='<i4')


def pack(path):
    b = open(os.path.join(DATA, path), 'rb').read()
    if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
    n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = b[8 + n:]
    return h['meta'], {a['name']: np.frombuffer(o, TY[a['type']], a['length'], a['offset']).copy() for a in h['arrays']}


_b = _t = None


def base():
    global _b
    if _b is None: _b = pack('base.pack')
    return _b


def targets():
    global _t
    if _t is None:
        m, a = pack('targets.pack'); d = [(a[k + 'lo'].astype(np.uint16) | (a[k + 'hi'].astype(np.uint16) << 8)) for k in 'xyz']; _t = (m, a['idx'], d)
    return _t


def morph(mix):
    """mix: {목표 이름: 세기}. 정점 위치를 미터로 돌려준다. y가 위, 얼굴은 +z."""
    m, a = base(); P = a['positions'].reshape(-1, 3).astype(np.float64).copy(); tm, idx, d = targets()
    for k, w in mix.items():
        s, n, q = tm['targets'][k]; D = np.stack([np.cumsum(c[s:s + n].astype(np.int64)).astype(np.uint16).astype(np.int16) for c in d], 1) * q
        P[np.cumsum(idx[s:s + n].astype(np.int64))] += D * w
    return P * 0.1


def joints(P):
    """뼈마다 (머리, 꼬리) 위치"""
    m, _ = base(); J = {k: P[v].mean(0) for k, v in m['joints'].items()}
    return {b['name']: (J[b['head']], J[b['tail']], b['parent']) for b in m['bones']}


def weights():
    m, a = base(); return [b['name'] for b in m['bones']], a['wOff'], a['wBone'], a['wVal']


def faces():
    """몸 표면의 면 (도우미 면 제외)과 UV"""
    _, a = base(); return a['faceVerts'].reshape(-1, 4), a['faceUVs'].reshape(-1, 4), a['uvs'].reshape(-1, 2), a['regions']


def proxy(name, P):
    """옷·머리카락을 몸에 맞춘다"""
    m, a = pack(f'proxies/{name}.pack'); B = P * 10; r = a['refs'].reshape(-1, 3); w = a['weights'].reshape(-1, 3); o = a['offsets'].reshape(-1, 3).copy()
    for i, s in enumerate(m['scale']): o[:, i] *= abs(B[s[0]][i] - B[s[1]][i]) / s[2]
    V = ((B[r] * w[..., None]).sum(1) + o) * 0.1; fs = a['faceSizes']; at = np.concatenate([[0], np.cumsum(fs)])
    F = [a['faceVerts'][at[i]:at[i + 1]] for i in range(len(fs))] if len(fs) * 4 != len(a['faceVerts']) else a['faceVerts'].reshape(-1, 4)
    U = a['faceUVs'].reshape(-1, 4) if len(fs) * 4 == len(a['faceVerts']) else None
    return m, V, F, U, a['uvs'].reshape(-1, 2), r, w


def male(muscle=0.75, height=0.6, extra=None):
    t = {'macrodetails/caucasian-male-young': 1.0, 'macrodetails/universal-male-young-averagemuscle-averageweight': 1 - muscle, 'macrodetails/universal-male-young-maxmuscle-averageweight': muscle}
    for k, w in (('averagemuscle', 1 - muscle), ('maxmuscle', muscle)): t[f'macrodetails/height/male-young-{k}-averageweight-maxheight'] = w * height
    t.update(extra or {}); return morph(t)
