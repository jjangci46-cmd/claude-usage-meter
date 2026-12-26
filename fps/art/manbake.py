"""천 풀이 결과를 게임용 옷과 그림으로 굽는다. 사복 풀이(cloth_civ.npz)가 있으면 그 모양도 cloth_civ.pkl 로. WD=작업폴더 python manbake.py 천.npz → WD 의 cloth.pkl(옷 세 벌), c0.png(법선+그늘), c1.png(밝기+거칠기+물감), cloth_sim.npz"""
import sys, os, time, shutil, pickle; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mancloth import *; from PIL import Image
if __name__ == '__main__':
    W = os.environ.get('WD', '.'); bpy.ops.wm.read_factory_settings(use_empty=True); t0 = time.time(); f = sys.argv[1]
    if os.path.abspath(f) != os.path.abspath(f'{W}/cloth_sim.npz'): shutil.copy(f, f'{W}/cloth_sim.npz')
    d = dict(np.load(f)); d['ip0'] = d['ip'][:len(d['V0'])]; u, pid = panels(d); L, a, b = bake(d, u, pid); Image.fromarray(a).save(f'{W}/c0.png'); Image.fromarray(b).save(f'{W}/c1.png'); pickle.dump(L, open(f'{W}/cloth.pkl', 'wb')); 
    if os.path.exists(f'{W}/cloth_civ.npz'): d = dict(np.load(f'{W}/cloth_civ.npz')); pickle.dump(bake(d, u, pid, 4600, 3600, geo=True), open(f'{W}/cloth_civ.pkl', 'wb')); print('사복')
    print(round(time.time() - t0), '초')
