"""python backdrop.py 출력폴더 이름... : 게임 배경 그림을 그려 WebP로 저장한다. SCALE=0.5면 절반 크기로 빨리 그린다."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, stage
from PIL import Image, ImageEnhance, ImageFilter

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); q = int(os.environ.get('SAMPLES', 32)); k = float(os.environ.get('SCALE', 1))
    for n in sys.argv[2:]:
        t = time.time(); f, w, h = stage.JOBS[n]; f(); raw = f'{out}/{n}.raw.png'; far = n.endswith('_far'); kit.bpy.context.scene.render.image_settings.color_mode = 'RGB' if far else 'RGBA'
        kit.shoot(raw, q // 2 if far else q, round(w * k), round(h * k)); im = Image.open(raw)
        if n.endswith('_near'): im = im.filter(ImageFilter.GaussianBlur(1.6 * k))      # 카메라에 가까운 띠는 살짝 흐리게
        if n.endswith('_ground'):                                                       # 아래로 갈수록 어둡게
            px = im.split(); g = Image.linear_gradient('L').resize(im.size).point(lambda v: int(255 * max(0.12, 1 - max(0, v / 255 - 0.12) * 1.15))); from PIL import ImageChops; im = Image.merge('RGBA', [ImageChops.multiply(c, g) for c in px[:3]] + [px[3]])
        if far: im = ImageEnhance.Color(im).enhance(1.08)
        im.save(f'{out}/{n}.webp', quality=80, alpha_quality=85, method=6); print(n, f'{time.time() - t:.0f}초', os.path.getsize(f'{out}/{n}.webp') // 1024, 'KB', flush=True)
