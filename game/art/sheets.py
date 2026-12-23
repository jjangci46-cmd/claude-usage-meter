"""python sheets.py 출력폴더 이름... : 부품판(투명 배경)을 그려 WebP로 저장한다."""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, puppets, things
from PIL import Image

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); spp = int(os.environ.get('SAMPLES', 24)); px = int(os.environ.get('PX', 12))
    for n in sys.argv[2:]:
        t = time.time(); raw = f'{out}/{n}.raw.png'
        if n == 'arms': puppets.arms(); w, h = 72 * px, 128 * px
        elif n in things.JOBS: f, w, h, k = things.JOBS[n]; f(); k *= px / 12; w, h = round(w * k), round(h * k)
        elif n in puppets.BEASTS: puppets.beast(n); c = 44 if n == 'stag' else 24; w, h = 4 * c * px, 2 * c * px
        else: puppets.human(puppets.LOOKS[n]); w, h = 96 * px, 48 * px
        kit.bpy.context.scene.render.image_settings.color_mode = 'RGBA'; kit.shoot(raw, spp, w, h)
        im = Image.open(raw)
        if n == 'faces': c = w // 4; q = Image.new('RGBA', (w, c * 3)); [q.paste(im.crop((0, r * 2 * c, w, (r * 2 + 1) * c)), (0, r * c)) for r in range(3)]; im = q; im.paste((0, 0, 0, 0), (round(c * 0.7), 2 * c, c, round(c * 2.44)))  # 옆 칸 용의 뿔이 총 칸에 걸치는 부분
        im.save(f'{out}/{n}.webp', quality=88, method=6); print(n, f'{time.time() - t:.0f}초', flush=True)
