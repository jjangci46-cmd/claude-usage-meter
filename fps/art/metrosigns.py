"""지하철역의 안내판, 광고, 자판기 앞면을 한 장에 그린다(전부 지어낸 이름). python metrosigns.py 글꼴.ttf 출력.webp"""
import sys, numpy as np; from math import sin, cos, pi, radians
Z = 2048
# 이름: (왼쪽, 위, 폭, 높이) 픽셀
R = dict(name=(0, 0, 1024, 224), route=(1024, 0, 1024, 112), psd=(1024, 112, 1024, 56), psd2=(1024, 168, 1024, 56), exit1=(0, 224, 512, 128), exit2=(512, 224, 512, 128), dirp=(1024, 224, 768, 128), dirw=(0, 352, 768, 128), dirl=(768, 352, 768, 128), run=(1536, 352, 256, 96), runl=(1792, 352, 256, 96), man=(1792, 224, 128, 128), woman=(1920, 224, 128, 128), vend=(0, 480, 416, 832), vend2=(416, 480, 416, 832), tvm=(832, 480, 320, 640), p1=(1152, 480, 448, 640), p2=(1600, 480, 448, 640), p3=(0, 1312, 448, 640), p4=(448, 1312, 448, 640), p5=(896, 1312, 448, 640), w1=(1344, 1120, 704, 352), w2=(1344, 1472, 704, 352), hyd=(832, 1120, 192, 192), high=(1024, 1120, 192, 96), staff=(1024, 1216, 288, 96), office=(1344, 1824, 256, 80), machine=(1600, 1824, 256, 80), vent=(1344, 1904, 256, 80), info=(1600, 1904, 256, 80), okay=(1856, 1824, 96, 48), nope=(1952, 1824, 96, 48), clock=(1856, 1872, 176, 176), num=(1216, 1120, 128, 96), slip=(896, 1952, 448, 96), shop1=(0, 1952, 448, 96), shop2=(448, 1952, 448, 96), cctv=(1344, 1984, 512, 64))
UV = {k: (x / Z, 1 - (y + h) / Z, (x + w) / Z, 1 - y / Z) for k, (x, y, w, h) in R.items()}


def draw(font, out):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    I = Image.new('RGB', (Z, Z), (40, 42, 44)); rs = np.random.RandomState(4); F = lambda s: ImageFont.truetype(font, int(s))
    def at(n): x, y, w, h = R[n]; im = Image.new('RGB', (w, h)); return im, ImageDraw.Draw(im), w, h
    def put(n, im): I.paste(im, R[n][:2])
    def t(d, x, y, s, size, c=(20, 22, 24), a='mm'): d.text((x, y), s, font=F(size), fill=c, anchor=a)
    def arrow(d, x, y, r, a, c, w=None):
        """둥근 끝의 화살표"""
        w = w or r * .28; u, v = cos(radians(a)), -sin(radians(a)); d.line([(x - u * r, y - v * r), (x + u * r * .8, y + v * r * .8)], fill=c, width=int(w))
        for e in (-1, 1): q = radians(a + e * 138); d.line([(x + u * r, y + v * r), (x + u * r + cos(q) * r * .95, y + v * r - sin(q) * r * .95)], fill=c, width=int(w))
    def person(d, x, y, s, c, skirt=False):
        d.ellipse([x - .10 * s, y - .50 * s, x + .10 * s, y - .30 * s], fill=c)
        if skirt: d.polygon([(x - .10 * s, y - .27 * s), (x + .10 * s, y - .27 * s), (x + .22 * s, y + .16 * s), (x - .22 * s, y + .16 * s)], fill=c); d.rectangle([x - .09 * s, y + .14 * s, x - .02 * s, y + .48 * s], fill=c); d.rectangle([x + .02 * s, y + .14 * s, x + .09 * s, y + .48 * s], fill=c); [d.line([(x + e * .12 * s, y - .24 * s), (x + e * .23 * s, y + .06 * s)], fill=c, width=int(.055 * s)) for e in (-1, 1)]
        else: d.rounded_rectangle([x - .15 * s, y - .27 * s, x + .15 * s, y + .10 * s], int(.05 * s), fill=c); d.rectangle([x - .12 * s, y, x - .015 * s, y + .48 * s], fill=c); d.rectangle([x + .015 * s, y, x + .12 * s, y + .48 * s], fill=c); [d.rounded_rectangle([x + e * .19 * s - .035 * s, y - .26 * s, x + e * .19 * s + .035 * s, y + .12 * s], int(.03 * s), fill=c) for e in (-1, 1)]
    def runner(d, x, y, s, c, f=1):
        """피난 안내의 달리는 사람과 문"""
        L = lambda P, w: d.line([(x + f * a * s, y + b * s) for a, b in P], fill=c, width=int(w * s), joint='curve'); d.ellipse([x + f * .10 * s - .075 * s, y - .47 * s, x + f * .10 * s + .075 * s, y - .32 * s], fill=c); L([(.06, -.28), (-.04, .04)], .15); L([(.05, -.26), (.24, -.12), (.34, -.20)], .055); L([(.02, -.25), (-.17, -.20), (-.24, -.02)], .055); L([(-.03, .02), (.16, .14), (.14, .42), (.22, .43)], .075); L([(-.05, .03), (-.12, .22), (-.34, .30)], .075)
    INK, LINE = (28, 32, 38), (38, 122, 118)                                                          # 노선 빛깔은 지어낸 청록
    # 역 이름판
    im, d, w, h = at('name'); d.rectangle([0, 0, w, h], fill=(236, 238, 234)); d.rectangle([0, h - 62, w, h - 34], fill=LINE); d.ellipse([w / 2 - 40, h - 88, w / 2 + 40, h - 8], fill=(236, 238, 234), outline=LINE, width=9); t(d, w / 2, h - 48, '417', 30, INK); t(d, w / 2, 62, '새벽', 92, INK); t(d, w / 2, 122, 'Saebyeok', 28, (70, 76, 82)); t(d, 110, h - 98, '노을', 36, INK); t(d, 110, h - 20, 'Noeul', 20, (70, 76, 82)); t(d, w - 110, h - 98, '안개', 36, INK); t(d, w - 110, h - 20, 'Angae', 20, (70, 76, 82)); arrow(d, w - 40, h - 98, 17, 0, INK); put('name', im)
    # 전동차 안 노선도
    im, d, w, h = at('route'); d.rectangle([0, 0, w, h], fill=(232, 234, 230)); d.line([(40, 58), (w - 40, 58)], fill=LINE, width=9); L = '돌산 물안골 솔밭 배나루 큰우물 노을 새벽 안개 느티 은하 모랫말 버들 갈대 종점'.split()
    for i, n in enumerate(L): x = 40 + (w - 80) * i / (len(L) - 1); d.ellipse([x - 9, 49, x + 9, 67], fill=(250, 250, 250), outline=INK if n != '새벽' else (200, 60, 30), width=4); t(d, x, 30 if i % 2 else 86, n, 19 if n != '새벽' else 24, INK if n != '새벽' else (200, 60, 30))
    put('route', im)
    im, d, w, h = at('psd'); d.rectangle([0, 0, w, h], fill=(208, 211, 208)); t(d, 90, 28, '2-3', 34, INK); d.rectangle([180, 8, 420, 48], fill=(214, 168, 24)); t(d, 300, 28, '발빠짐 주의', 28, INK); t(d, 640, 28, '문에 기대지 마십시오', 28, INK); d.rectangle([860, 8, 1010, 48], fill=(176, 40, 30)); t(d, 935, 28, '비상 개폐', 26, (245, 245, 240)); put('psd', im)
    im, d, w, h = at('psd2'); d.rectangle([0, 0, w, h], fill=(18, 20, 24)); t(d, 512, 28, '운행 중단  ·  열차가 들어오지 않습니다', 30, (214, 96, 24)); put('psd2', im)
    for k, n in (('exit1', '1'), ('exit2', '2')): im, d, w, h = at(k); d.rectangle([0, 0, w, h], fill=(30, 33, 38)); d.ellipse([22, 14, 122, 114], fill=(238, 190, 28)); t(d, 72, 63, n, 76, INK); t(d, 160, 46, '나가는 곳', 50, (240, 240, 236), 'lm'); t(d, 160, 96, 'Exit', 28, (190, 194, 196), 'lm'); arrow(d, 456, 62, 30, 90, (238, 190, 28)); put(k, im)
    im, d, w, h = at('dirp'); d.rectangle([0, 0, w, h], fill=(30, 33, 38)); arrow(d, 66, 62, 34, -90, (240, 240, 236)); t(d, 128, 46, '타는 곳', 52, (240, 240, 236), 'lm'); t(d, 128, 98, 'Platform', 28, (190, 194, 196), 'lm'); d.rectangle([420, 26, 432, 102], fill=LINE); t(d, 460, 46, '안개 · 종점 방면', 36, (240, 240, 236), 'lm'); t(d, 460, 94, 'for Angae', 26, (190, 194, 196), 'lm'); put('dirp', im)
    im, d, w, h = at('dirw'); d.rectangle([0, 0, w, h], fill=(30, 33, 38)); person(d, 60, 64, 92, (240, 240, 236)); person(d, 112, 64, 92, (240, 240, 236), True); t(d, 170, 46, '화장실', 50, (240, 240, 236), 'lm'); t(d, 170, 98, 'Toilets', 28, (190, 194, 196), 'lm'); d.rounded_rectangle([400, 26, 470, 100], 6, outline=(240, 240, 236), width=6); d.line([(435, 26), (435, 100)], fill=(240, 240, 236), width=5); t(d, 490, 46, '물품 보관함', 38, (240, 240, 236), 'lm'); t(d, 490, 96, 'Lockers', 26, (190, 194, 196), 'lm'); arrow(d, 726, 64, 28, 0, (238, 190, 28)); put('dirw', im)
    im, d, w, h = at('dirl'); d.rectangle([0, 0, w, h], fill=(30, 33, 38)); arrow(d, 60, 64, 32, 180, (238, 190, 28)); t(d, 120, 46, '역무실', 48, (240, 240, 236), 'lm'); t(d, 120, 98, 'Station Office', 27, (190, 194, 196), 'lm'); d.ellipse([400, 18, 492, 110], fill=(238, 190, 28)); t(d, 446, 63, '1', 70, INK); t(d, 512, 46, '나가는 곳', 44, (240, 240, 236), 'lm'); t(d, 512, 96, 'Exit', 26, (190, 194, 196), 'lm'); put('dirl', im)
    for k, f in (('run', 1), ('runl', -1)): im, d, w, h = at(k); d.rectangle([0, 0, w, h], fill=(10, 96, 52)); c = (226, 244, 226); x = w / 2 - f * 34; d.rectangle([x - 22 + f * 38 - 24, 10, x - 22 + f * 38 + 68, h - 10], fill=c); runner(d, x - f * 6, 48, 84, (10, 96, 52) if False else (6, 70, 38), f); arrow(d, w / 2 + f * 84, 48, 26, 0 if f > 0 else 180, c); put(k, im)
    for k, s, c in (('man', False, (34, 74, 128)), ('woman', True, (152, 40, 48))): im, d, w, h = at(k); d.rectangle([0, 0, w, h], fill=c); person(d, 64, 64, 106, (240, 240, 236), s); put(k, im)
    # 자판기: 병과 캔은 빛깔 띠만 있다
    PAL = [(176, 40, 32), (32, 84, 150), (210, 150, 30), (40, 118, 66), (120, 60, 130), (214, 214, 206), (60, 44, 34), (226, 110, 40), (90, 160, 180), (150, 170, 60)]
    for k, bg, sd in (('vend', (206, 210, 212), 1), ('vend2', (150, 34, 30), 2)):
        im, d, w, h = at(k); q = np.random.RandomState(sd); d.rectangle([0, 0, w, h], fill=bg); d.rounded_rectangle([18, 74, w - 18, 520], 10, fill=(236, 240, 240)); t(d, w / 2, 40, '시원한 음료' if sd == 1 else '따뜻한 커피', 44, (30, 34, 40) if sd == 1 else (244, 238, 226))
        for r_ in range(3):
            y = 210 + r_ * 148; d.rectangle([22, y, w - 22, y + 30], fill=(196, 200, 202))
            for c_ in range(7):
                x = 48 + c_ * 53; c = PAL[q.randint(10)]; c2 = PAL[q.randint(10)]; tall = q.rand() < .6
                if tall: d.rounded_rectangle([x - 17, y - 108, x + 17, y - 1], 9, fill=c); d.rectangle([x - 7, y - 124, x + 7, y - 106], fill=c2); d.rectangle([x - 17, y - 76, x + 17, y - 36], fill=(238, 238, 232)); d.rectangle([x - 17, y - 62, x + 17, y - 52], fill=c2)
                else: d.rounded_rectangle([x - 17, y - 78, x + 17, y - 1], 6, fill=c); d.rectangle([x - 17, y - 52, x + 17, y - 26], fill=c2); d.rectangle([x - 14, y - 80, x + 14, y - 76], fill=(200, 202, 204))
                d.line([(x - 10, y - 100 if tall else y - 70), (x - 10, y - 8)], fill=tuple(min(255, v + 60) for v in c), width=3); off = q.rand() < .3; d.rounded_rectangle([x - 14, y + 6, x + 14, y + 22], 4, fill=(190, 46, 30) if off else (60, 120, 200))
        d.rounded_rectangle([w - 116, 548, w - 28, 700], 8, fill=(60, 64, 68)); d.rectangle([w - 104, 562, w - 40, 592], fill=(20, 26, 20)); t(d, w - 72, 577, '1,000', 22, (120, 220, 90)); d.rectangle([w - 100, 612, w - 44, 620], fill=(10, 10, 10)); d.ellipse([w - 60, 640, w - 40, 660], fill=(150, 152, 154)); d.rounded_rectangle([40, 700, w - 40, 800], 8, fill=(26, 28, 30)); d.rounded_rectangle([54, 712, w - 54, 770], 6, fill=(54, 58, 62)); put(k, im)
    # 표 사는 기계
    im, d, w, h = at('tvm'); d.rectangle([0, 0, w, h], fill=(172, 178, 180)); d.rectangle([0, 0, w, 58], fill=LINE); t(d, w / 2, 30, '교통카드 · 표', 34, (244, 246, 242)); d.rounded_rectangle([26, 80, w - 26, 300], 8, fill=(16, 34, 58)); t(d, w / 2, 116, '점검 중입니다', 30, (226, 232, 236)); [d.rounded_rectangle([44 + (i % 3) * 82, 150 + i // 3 * 66, 114 + (i % 3) * 82, 202 + i // 3 * 66], 6, fill=((40, 110, 140), (60, 70, 100))[i % 2]) for i in range(6)]
    d.rounded_rectangle([34, 326, 150, 440], 8, fill=(48, 52, 56)); d.ellipse([58, 350, 126, 418], outline=(90, 190, 200), width=6); d.rounded_rectangle([176, 330, 288, 372], 6, fill=(20, 22, 24)); d.rectangle([190, 347, 274, 354], fill=(120, 124, 128)); d.rounded_rectangle([176, 392, 288, 436], 6, fill=(20, 22, 24)); d.rounded_rectangle([60, 486, w - 60, 580], 10, fill=(30, 32, 34)); d.rounded_rectangle([74, 498, w - 74, 552], 8, fill=(70, 74, 78)); put('tvm', im)
    # 광고: 풍경 띠와 글씨만으로 된 지어낸 포스터
    def poster(k, bands, title, sub, ink=(244, 242, 234), sun=None, extra=None):
        im, d, w, h = at(k); y = np.linspace(0, 1, h)[:, None, None]; a, b = np.array(bands[0]), np.array(bands[1]); A = np.repeat(a * (1 - y) + b * y, w, 1); q = np.random.RandomState(len(title) * 7 + w); X = np.arange(w) / w
        for i, c in enumerate(bands[2:]): f = h * (.52 + .13 * i) - h * .10 * (np.sin(X * (3 + i * 2) + q.rand() * 6) * .5 + np.sin(X * (9 + 3 * i) + q.rand() * 6) * .25 + np.sin(X * (23 + 5 * i) + q.rand() * 6) * .08); A = np.where(np.arange(h)[:, None, None] > f[None, :, None], np.array(c)[None, None], A)
        im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); sun and d.ellipse([sun[0] - sun[2], sun[1] - sun[2], sun[0] + sun[2], sun[1] + sun[2]], fill=sun[3]); extra and extra(d, w, h); t(d, w * .08, h * .12, title, h * .085, ink, 'lm'); t(d, w * .08, h * .205, sub, h * .036, ink, 'lm'); put(k, im)
    poster('p1', [(34, 66, 104), (196, 170, 150), (110, 128, 146), (66, 86, 104), (32, 48, 62)], '눈 내린 산으로', '첫차 타고 떠나는 겨울 여행', sun=(320, 230, 44, (250, 236, 214)))
    def notes(d, w, h):
        for i in range(5): d.line([(0, h * .42 + i * 26), (w, h * .36 + i * 26)], fill=(236, 220, 190), width=3)
        for i, (x, y) in enumerate(((70, 300), (140, 270), (220, 322), (300, 262), (370, 300))): d.ellipse([x - 16, y - 12, x + 16, y + 12], fill=(236, 200, 90)); d.line([(x + 14, y), (x + 14, y - 76)], fill=(236, 200, 90), width=6)
        t(d, w * .5, h * .88, '12. 24 ~ 12. 31  새벽역 대합실', 26, (236, 226, 206))
    poster('p2', [(66, 18, 34), (24, 10, 22), (90, 26, 40)], '새벽 음악제', '열두 번째 겨울', extra=notes)
    def books(d, w, h):
        q = np.random.RandomState(3); x = 30
        while x < w - 40: b = q.randint(18, 42); c = PAL[q.randint(10)]; d.rectangle([x, h * .82 - q.randint(150, 260), x + b, h * .82], fill=c); d.rectangle([x + 3, h * .82 - 100, x + b - 3, h * .82 - 88], fill=(230, 226, 214)); x += b + 3
        d.rectangle([20, h * .82, w - 20, h * .84], fill=(96, 70, 48)); t(d, w / 2, h * .92, '걸어서 삼 분, 시립 도서관', 28, (52, 48, 42))
    poster('p3', [(232, 224, 204), (214, 202, 176)], '책 빌리는 역', '밤 열 시까지 엽니다', (52, 48, 42), extra=books)
    def tooth(d, w, h): d.rounded_rectangle([w * .28, h * .36, w * .72, h * .62], 60, fill=(248, 250, 250)); d.rounded_rectangle([w * .30, h * .54, w * .45, h * .78], 30, fill=(248, 250, 250)); d.rounded_rectangle([w * .55, h * .54, w * .70, h * .78], 30, fill=(248, 250, 250)); d.arc([w * .38, h * .42, w * .62, h * .56], 20, 160, fill=(60, 130, 160), width=6)
    poster('p4', [(120, 190, 206), (190, 224, 228)], '웃는 날 치과', '2번 나가는 곳 앞', (24, 66, 88), extra=tooth)
    def rails(d, w, h): d.rectangle([w * .1, h * .34, w * .9, h * .74], fill=(246, 244, 236)); person(d, w * .32, h * .53, 170, (40, 60, 90)); person(d, w * .62, h * .55, 130, (170, 60, 50), True); d.line([(w * .14, h * .46), (w * .86, h * .62)], fill=(120, 124, 128), width=9); t(d, w / 2, h * .86, '손잡이를 꼭 잡으세요', 34, (244, 242, 234))
    poster('p5', [(30, 96, 92), (22, 70, 72)], '천천히, 안전하게', '새벽역 안전 약속', extra=rails)
    poster('w1', [(238, 150, 70), (250, 214, 150), (190, 110, 80), (120, 70, 74), (58, 40, 56)], '바다 쪽으로 난 창', '모랫말역에서 십 분, 해넘이 산책길', (66, 30, 40), sun=(500, 150, 40, (255, 246, 222)))
    def blank(d, w, h): d.rectangle([24, 24, w - 24, h - 24], outline=(120, 124, 128), width=4); t(d, w / 2, h * .52, '광고 자리 비어 있음', 48, (110, 114, 118))
    poster('w2', [(214, 216, 212), (204, 206, 202)], ' ', ' ', extra=blank)
    im, d, w, h = at('hyd'); d.rectangle([0, 0, w, h], fill=(150, 24, 20)); t(d, w / 2, 74, '소화전', 54, (244, 238, 230)); t(d, w / 2, 130, 'FIRE HYDRANT', 21, (244, 238, 230)); put('hyd', im)
    im, d, w, h = at('high'); d.rectangle([0, 0, w, h], fill=(222, 178, 30)); d.polygon([(40, 14), (8, 80), (72, 80)], fill=INK); d.line([(44, 30), (34, 52), (46, 52), (36, 72)], fill=(222, 178, 30), width=5); t(d, 130, 34, '고압', 34, INK); t(d, 130, 70, '위험', 30, INK); put('high', im)
    im, d, w, h = at('staff'); d.rectangle([0, 0, w, h], fill=(232, 232, 226)); d.rectangle([0, 0, 14, h], fill=(170, 34, 28)); t(d, w / 2 + 6, 34, '관계자 외 출입 금지', 27, (150, 26, 22)); t(d, w / 2 + 6, 70, 'STAFF ONLY', 23, INK); put('staff', im)
    for k, s in (('office', '역무실'), ('machine', '기계실'), ('vent', '공조실'), ('info', '안내')): im, d, w, h = at(k); d.rectangle([0, 0, w, h], fill=(30, 33, 38)); t(d, w / 2, 40, s, 48, (240, 240, 236)); put(k, im)
    im, d, w, h = at('okay'); d.rectangle([0, 0, w, h], fill=(6, 14, 8)); arrow(d, 48, 24, 16, 90, (70, 240, 110)); put('okay', im); im, d, w, h = at('nope'); d.rectangle([0, 0, w, h], fill=(16, 6, 6)); [d.line([(34, 10 if e > 0 else 38), (62, 38 if e > 0 else 10)], fill=(255, 60, 40), width=7) for e in (-1, 1)]; put('nope', im)
    im, d, w, h = at('clock'); d.rectangle([0, 0, w, h], fill=(30, 33, 38)); d.ellipse([6, 6, 170, 170], fill=(238, 238, 232), outline=(60, 64, 68), width=6)
    for i in range(12): a = i * pi / 6; d.line([(88 + sin(a) * 68, 88 - cos(a) * 68), (88 + sin(a) * (54 if i % 3 else 48), 88 - cos(a) * (54 if i % 3 else 48))], fill=INK, width=6)
    for a, l, q in ((radians(4.62 * 30), 42, 8), (radians(37 * 6), 62, 6)): d.line([(88, 88), (88 + sin(a) * l, 88 - cos(a) * l)], fill=INK, width=q)
    put('clock', im); im, d, w, h = at('num'); d.rectangle([0, 0, w, h], fill=(222, 178, 30)); t(d, w / 2, 48, '진입 금지', 26, INK); put('num', im)
    im, d, w, h = at('slip'); d.rectangle([0, 0, w, h], fill=(222, 178, 30)); t(d, w / 2, 48, '공사 중  ·  들어가지 마시오', 34, INK); [d.polygon([(x, 0), (x + 14, 0), (x - 2, 12), (x - 16, 12)], fill=INK) for x in range(0, w + 20, 30)]; [d.polygon([(x, h - 12), (x + 14, h - 12), (x - 2, h), (x - 16, h)], fill=INK) for x in range(0, w + 20, 30)]; put('slip', im)
    im, d, w, h = at('shop1'); d.rectangle([0, 0, w, h], fill=(38, 78, 60)); t(d, w / 2, 50, '모퉁이 빵집', 54, (244, 236, 210)); put('shop1', im); im, d, w, h = at('shop2'); d.rectangle([0, 0, w, h], fill=(206, 200, 184)); t(d, w / 2, 50, '휴대폰 · 수선 · 열쇠', 42, (56, 44, 40)); put('shop2', im)
    im, d, w, h = at('cctv')                                                                          # 감시 화면 여덟
    for i in range(8): g = np.random.RandomState(i).rand(16, 16) * 30 + 20; g = Image.fromarray(g.astype(np.uint8)).resize((62, 60), Image.BICUBIC); q = ImageDraw.Draw(g); q.polygon([(0, 60), (22, 26), (40, 26), (62, 60)], fill=76); q.rectangle([22, 18, 40, 26], fill=96); q.text((3, 2), f'CAM {i + 1}', fill=200); im.paste(Image.merge('RGB', [g.point(lambda v: int(v * .8)), g, g.point(lambda v: int(v * .92))]), (i * 64 + 1, 2))
    put('cctv', im)
    a = np.asarray(I).astype(float); g = np.asarray(Image.fromarray((np.random.RandomState(2).rand(256, 256) * 255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))).astype(float) / 255; a *= (.95 + .1 * g)[..., None]; Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(out, quality=88, method=5)


if __name__ == '__main__': draw(*sys.argv[1:3])
