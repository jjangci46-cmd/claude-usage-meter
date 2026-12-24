"""구운 숫자 → 그림 파일. python pack.py 구운폴더 출력폴더 [품질]"""
import sys, os, numpy as np; from PIL import Image
src, out = sys.argv[1:3]; q = int(sys.argv[3]) if len(sys.argv) > 3 else 88; os.makedirs(out, exist_ok=True); r = np.random.RandomState(1)
for k in 'AB':
    for w in ('base', 'orm', 'normal'):
        p = f'{src}/{k}_{w}.npy'
        if not os.path.exists(p): print('없다', p); continue
        a = np.load(p).astype(np.float32); a = np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055) if w == 'base' else a; d = (r.rand(*a.shape[:2], 1) - .5) if w != 'normal' else 0; Image.fromarray((np.clip(a, 0, 1) * 255 + d + .5).clip(0, 255).astype(np.uint8)).save(f'{out}/{k}_{w}.webp', quality=q + (5 if w == 'normal' else 0), method=5); print(k, w, a.shape[0], os.path.getsize(f'{out}/{k}_{w}.webp') // 1024, 'KB')
