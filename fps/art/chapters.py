"""처음 화면의 장 그림 한 줄(data/chapters.jpg)을 만든다: chapters.py 그림1.png ... 그림9.png
그림은 게임 화면을 찍은 것이고, 이름 뒤에 @가운데x,가운데y,폭비율 을 붙이면 그 자리를 잘라 쓴다 (0~1)"""
import sys
from PIL import Image, ImageEnhance
W, H = 320, 288
out = Image.new('RGB', (W * 9, H))
for i, a in enumerate(sys.argv[1:10]):
    f, _, c = a.partition('@'); cx, cy, k = [float(v) for v in c.split(',')] if c else (.5, .5, .62)
    im = Image.open(f).convert('RGB'); w = im.width * k; h = w * H / W; x = min(max(cx * im.width - w / 2, 0), im.width - w); y = min(max(cy * im.height - h / 2, 0), im.height - h)
    im = im.crop((int(x), int(y), int(x + w), int(y + h))).resize((W, H), Image.LANCZOS); out.paste(ImageEnhance.Contrast(im).enhance(1.05), (i * W, 0))
out.save(__file__.rsplit('/art/', 1)[0] + '/data/chapters.jpg', quality=84, optimize=True, progressive=True)
