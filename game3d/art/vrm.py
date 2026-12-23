"""VRoid 공식 샘플(VRM)에서 머리를 떼어 온다. 정면을 +z로 돌리고, 표정 변형도 함께 읽는다."""
import json, struct, io, os, numpy as np
from PIL import Image
CT = {5120: '<i1', 5121: '<u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
DIR = os.environ.get('VRM_DIR', 'vrm')


class Vrm:
    def __init__(s, name):
        b = open(os.path.join(DIR, name + '.glb'), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; N = s.j['nodes']; par = {c: i for i, x in enumerate(N) for c in x.get('children', [])}; G = {}
        def world(i):
            if i in G: return G[i]
            x = N[i]; M = np.eye(4)
            if 'matrix' in x: M = np.array(x['matrix']).reshape(4, 4).T
            else:
                q = x.get('rotation', [0, 0, 0, 1]); a, b_, c, w = q; R = np.array([[1 - 2 * (b_ * b_ + c * c), 2 * (a * b_ - c * w), 2 * (a * c + b_ * w)], [2 * (a * b_ + c * w), 1 - 2 * (a * a + c * c), 2 * (b_ * c - a * w)], [2 * (a * c - b_ * w), 2 * (b_ * c + a * w), 1 - 2 * (a * a + b_ * b_)]]); M[:3, :3] = R * np.array(x.get('scale', [1, 1, 1])); M[:3, 3] = x.get('translation', [0, 0, 0])
            G[i] = world(par[i]) @ M if i in par else M; return G[i]
        s.G = [world(i) for i in range(len(N))]; s.names = [x.get('name', '') for x in N]; v = s.j['extensions'].get('VRM'); s.flip = v is not None
        H = {h['bone']: h['node'] for h in v['humanoid']['humanBones']} if v else {k: h['node'] for k, h in s.j['extensions']['VRMC_vrm']['humanoid']['humanBones'].items()}; s.H = {k: s.turn(s.G[i][:3, 3][None])[0] for k, i in H.items()}; s.hid = H
    def turn(s, v): return v * np.array([-1, 1, -1]) if s.flip else v
    def acc(s, i):
        a = s.j['accessors'][i]; k = NC[a['type']]; t = np.dtype(CT[a['componentType']]); out = np.zeros((a['count'], k), t)
        if 'bufferView' in a: v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', k * t.itemsize); out = np.stack([np.frombuffer(s.b, t, k, o + q * st) for q in range(a['count'])]) if st != k * t.itemsize else np.frombuffer(s.b, t, a['count'] * k, o).reshape(-1, k).copy()
        if 'sparse' in a: q = a['sparse']; vi, vv = s.j['bufferViews'][q['indices']['bufferView']], s.j['bufferViews'][q['values']['bufferView']]; ix = np.frombuffer(s.b, CT[q['indices']['componentType']], q['count'], vi.get('byteOffset', 0) + q['indices'].get('byteOffset', 0)); va = np.frombuffer(s.b, t, q['count'] * k, vv.get('byteOffset', 0) + q['values'].get('byteOffset', 0)).reshape(-1, k); out[ix] = va
        return out
    def image(s, mat):
        m = s.j['materials'][mat]; t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t is None: return None
        im = s.j['images'][s.j['textures'][t['index']]['source']]; v = s.j['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); return Image.open(io.BytesIO(s.b[o:o + v['byteLength']])).convert('RGBA')
    def prims(s):
        """(메시 이름, 재질 이름, 정점들...)"""
        for ni, nd in enumerate(s.j['nodes']):
            if 'mesh' not in nd: continue
            me = s.j['meshes'][nd['mesh']]; sk = s.j['skins'][nd['skin']]['joints'] if 'skin' in nd else None; tn = me.get('extras', {}).get('targetNames') or me['primitives'][0].get('extras', {}).get('targetNames') or []
            for p in me['primitives']:
                A = p['attributes']; d = dict(v=s.turn(s.acc(A['POSITION']).astype(float)), n=s.turn(s.acc(A['NORMAL']).astype(float)), uv=s.acc(A['TEXCOORD_0']).astype(float), f=s.acc(p['indices']).reshape(-1, 3).astype(int), j=s.acc(A['JOINTS_0']).astype(int), w=s.acc(A['WEIGHTS_0']).astype(float), sk=sk, mat=p['material'], morph={n: (s.turn, t['POSITION']) for n, t in zip(tn, p.get('targets', []))}); yield me.get('name', nd.get('name', '')), s.j['materials'][p['material']]['name'], d
