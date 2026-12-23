"""python render.py 출력폴더 장면... : 장면을 그려 WebP로 저장한다. 환경 변수 W(가로 크기), SAMPLES(품질), BLEND(.blend도 저장)."""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from PIL import Image, ImageEnhance



if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2:]; q = int(os.environ.get('SAMPLES', 40)); w = int(os.environ.get('W', 1920)); os.makedirs(out, exist_ok=True)
    for n in names:
        t = time.time(); m = importlib.import_module(n); m.build(); t1 = time.time(); raw = f'{out}/{n}.raw.png'; k = getattr(m, 'RATIO', 0.64)
        kit.shoot(raw, q, w, round(w * k), exposure=getattr(m, 'EXPOSURE', 0.0)); im = Image.open(raw).convert('RGB')
        ImageEnhance.Color(im).enhance(1.08).save(f'{out}/{n}.webp', quality=84, method=6); print(f'{n}: 만들기 {t1 - t:.0f}초, 그리기 {time.time() - t1:.0f}초', flush=True)
        if os.environ.get('BLEND'): kit.bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{n}.blend', compress=True)
