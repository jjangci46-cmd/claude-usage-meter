"""python render.py 출력폴더 장면... : 블렌더로 그린 뒤 게임 해상도의 도트 그림으로 줄인다."""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from PIL import Image, ImageFilter, ImageEnhance

BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]


def pixelate(src, dst, w=500, h=320, colors=56, spread=13):
    im = Image.open(src).convert('RGB').resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(0.8, 70, 0))
    im = ImageEnhance.Color(im).enhance(1.12); pal = im.quantize(colors, Image.MEDIANCUT, kmeans=3)
    px = im.load()
    for y in range(h):
        for x in range(w): d = (BAYER[(y % 4) * 4 + x % 4] / 15 - 0.5) * spread; px[x, y] = tuple(max(0, min(255, int(c + d))) for c in px[x, y])
    im.quantize(palette=pal, dither=Image.Dither.NONE).save(dst, optimize=True)


if __name__ == '__main__':
    out, names = sys.argv[1], sys.argv[2:]; q = int(os.environ.get('SAMPLES', 48)); os.makedirs(out, exist_ok=True)
    for n in names:
        t = time.time(); m = importlib.import_module(n); m.build(); t1 = time.time(); raw = f'{out}/{n}.raw.png'
        kit.shoot(raw, q, exposure=getattr(m, 'EXPOSURE', 0.0)); pixelate(raw, f'{out}/{n}.png'); print(f'{n}: 만들기 {t1 - t:.0f}초, 그리기 {time.time() - t1:.0f}초', flush=True)
        if os.environ.get('BLEND'): kit.bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{n}.blend', compress=True)
