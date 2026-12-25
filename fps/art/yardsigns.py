"""산업단지와 폐창고의 그림 세 장(회사 이름은 전부 지어냈다). python yardsigns.py 글꼴.ttf 찍은카드폴더 출력폴더
ysign: 간판, 표지, 포스터, 담 너머 건물의 겉   yfol: 오려 낸 풀, 나무, 철조망, 철탑   ydec: 바닥과 벽에 덧바르는 얼룩과 글자(비치는 그림)
나무와 풀은 cards.py 로 찍은 것. 이름: (왼쪽, 위, 폭, 높이) 픽셀"""
import sys, os, json, numpy as np; from math import sin, cos, pi, radians
SZ = dict(ysign=(2048, 2048), yfol=(2048, 2048), ydec=(2048, 1024))
R = dict(ysign=dict(name=(0, 0, 1280, 176), gate=(1280, 0, 768, 176), safe1=(0, 176, 640, 208), safe2=(640, 176, 640, 208), slogan=(1280, 176, 768, 104), fire=(1280, 280, 384, 104), auth=(1664, 280, 384, 104), d1=(0, 384, 256, 256), d2=(256, 384, 256, 256), d3=(512, 384, 256, 256), noent=(768, 384, 256, 256), volt=(1024, 384, 256, 256), fork=(1280, 384, 256, 256), helmet=(1536, 384, 256, 256), slow=(1792, 384, 256, 256),
    p1=(0, 640, 256, 368), p2=(256, 640, 256, 368), p3=(512, 640, 256, 368), board=(768, 640, 640, 368), hyd=(1408, 640, 192, 184), hazmat=(1600, 640, 448, 184), dock=(1408, 824, 320, 184), exit=(1728, 824, 320, 184), fa=(0, 1008, 1024, 260), fb=(1024, 1008, 1024, 260), fc=(0, 1268, 1024, 260), fd=(1024, 1268, 1024, 260), silo=(0, 1528, 512, 260), chim=(512, 1528, 128, 520), roof=(640, 1528, 384, 260), apt=(1024, 1528, 512, 520), tower=(1536, 1528, 512, 520), panel=(640, 1788, 384, 260), haz=(0, 1788, 512, 64), plate=(0, 1852, 256, 196), wb=(256, 1852, 256, 196)),
  yfol=dict(t1=(0, 0, 640, 1000), t2=(640, 0, 700, 740), t3=(1340, 0, 708, 574), hedge=(1340, 574, 708, 236), hedge2=(1340, 810, 708, 190), s1=(640, 740, 236, 260), s2=(876, 740, 236, 260), s3=(1112, 740, 228, 260), g1=(0, 1000, 1024, 200), g2=(1024, 1000, 1024, 200), k1=(0, 1200, 256, 256), k2=(256, 1200, 256, 256), k3=(512, 1200, 256, 256), k4=(768, 1200, 256, 256), k5=(1024, 1200, 256, 256), k6=(1280, 1200, 256, 256), k7=(1536, 1200, 256, 256), k8=(1792, 1200, 256, 256), barb=(0, 1456, 1024, 128), link=(1024, 1456, 512, 512), lat=(0, 1584, 1024, 192), jib=(0, 1776, 1024, 128), ivy=(1536, 1456, 512, 512), grate=(0, 1904, 512, 64)),
  ydec=dict(oil1=(0, 0, 256, 256), oil2=(256, 0, 256, 256), skid=(512, 0, 512, 128), skid2=(512, 128, 512, 128), leaf=(1024, 0, 512, 512), lit=(1536, 0, 512, 512), grav=(0, 256, 512, 256), patch=(512, 256, 512, 256), arrow=(0, 512, 256, 512), slow=(256, 512, 512, 512), park=(768, 512, 256, 256), bay=(768, 768, 256, 256), h1=(1024, 512, 512, 256), code1=(1536, 512, 512, 128), code2=(1536, 640, 512, 128), haz=(1536, 768, 512, 64), rust1=(1024, 768, 256, 256), rust2=(1280, 768, 256, 256), damp=(1536, 832, 512, 192)))
def uv(a, n, x0=0., x1=1., y0=0., y1=1.):
    """그림 속 자리 (왼쪽, 아래, 오른쪽, 위). x0.. 은 그 자리의 일부만 쓸 때"""
    W, H = SZ[a]; x, y, w, h = R[a][n]; p = .75; x += p; y += p; w -= 2 * p; h -= 2 * p; return ((x + w * x0) / W, 1 - (y + h * (1 - y0)) / H, (x + w * x1) / W, 1 - (y + h * (1 - y1)) / H)


def draw(font, cards, out):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter; from scipy.ndimage import gaussian_filter, zoom
    rs = np.random.RandomState(11); F = lambda s: ImageFont.truetype(font, int(s)); Im = {k: Image.new('RGBA' if k != 'ysign' else 'RGB', SZ[k], (0, 0, 0, 0) if k != 'ysign' else (120, 122, 120)) for k in SZ}
    def noise(w, h, s, q=rs, sy=None): a = gaussian_filter(q.rand(h, w), (sy or s, s), mode='wrap'); a -= a.min(); return a / a.max()
    def fbm(w, h, s, q=rs): a = noise(w, h, s, q) * .55 + noise(w, h, s / 2.3, q) * .28 + noise(w, h, max(.8, s / 5), q) * .17; a -= a.min(); return a / a.max()
    def cell(a, n): x, y, w, h = R[a][n]; m = 'RGB' if a == 'ysign' else 'RGBA'; im = Image.new(m, (w, h), (0, 0, 0) if m == 'RGB' else (0, 0, 0, 0)); return im, ImageDraw.Draw(im), w, h
    def put(a, n, im): Im[a].paste(im, R[a][n][:2])
    def t(d, x, y, s, size, c=(20, 22, 24), a='mm', st=0, sf=None): d.text((x, y), s, font=F(size), fill=c, anchor=a, stroke_width=st, stroke_fill=sf)
    def worn(im, k=.5, seed=1, rust=.0):
        """바랜 칠: 때, 흘러내린 자국, 벗겨진 자리"""
        q = np.random.RandomState(seed); a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; d = fbm(w, h, 40, q)[..., None]; s = noise(w, h, 3, q, 60)[..., None]; a = a * (1 - k * .28 * d) * (1 - k * .34 * np.clip((s - .52) * 4, 0, 1)); g = a.mean(-1, keepdims=True); a = a * (1 - .22 * k) + (g * .8 + 40) * .22 * k
        if rust: r = np.clip((fbm(w, h, 14, q) - (1 - rust * .34)) * 14, 0, 1)[..., None]; e = np.clip((fbm(w, h, 14, np.random.RandomState(seed)) - .5) * 2, 0, 1)[..., None]; a = a * (1 - r) + np.array([104, 58, 34]) * (.6 + .5 * e) * r
        return Image.fromarray(np.clip(a + q.rand(h, w, 1) * 6 - 3, 0, 255).astype(np.uint8))
    def mark(d, x, y, r, c1, c2): d.ellipse([x - r, y - r, x + r, y + r], fill=c1); d.polygon([(x - r * .62, y + r * .45), (x, y - r * .66), (x + r * .62, y + r * .45)], fill=c2); d.rectangle([x - r * .62, y + r * .10, x + r * .62, y + r * .24], fill=c1)
    WH, BK, BL, RD, GR, YE = (232, 232, 224), (26, 28, 32), (24, 62, 118), (178, 34, 28), (14, 112, 62), (236, 186, 24); S = 'ysign'
    # ── 간판과 표지 ──
    im, d, w, h = cell(S, 'name'); d.rectangle([0, 0, w, h], fill=(222, 222, 212)); mark(d, 104, h / 2, 62, BL, WH); t(d, 196, h / 2 - 14, '가람돌중공업', 108, BL, 'lm'); t(d, 206, h - 30, 'GARAMDOL HEAVY INDUSTRY', 30, (70, 76, 86), 'lm'); t(d, w - 40, h / 2, '제2공장', 66, (80, 84, 92), 'rm'); put(S, 'name', worn(im, .9, 2, .5))
    im, d, w, h = cell(S, 'gate'); d.rectangle([0, 0, w, h], fill=(58, 62, 66)); d.rectangle([8, 8, w - 8, h - 8], outline=(150, 152, 150), width=3); mark(d, 88, h / 2, 48, (206, 206, 198), (58, 62, 66)); t(d, 160, h / 2 - 16, '가람돌중공업', 68, (224, 224, 214), 'lm'); t(d, 164, h / 2 + 46, '제2공장  ·  방문하신 분은 경비실로', 28, (184, 186, 180), 'lm'); put(S, 'gate', worn(im, .7, 3, .25))
    im, d, w, h = cell(S, 'safe1'); d.rectangle([0, 0, w, h], fill=(236, 236, 228)); t(d, 146, h / 2 - 4, '안전', 118, GR); t(d, w - 146, h / 2 - 4, '제일', 118, GR); c = w / 2; d.rectangle([c - 20, 34, c + 20, h - 34], fill=GR); d.rectangle([c - 70, h / 2 - 20, c + 70, h / 2 + 20], fill=GR); d.rectangle([0, 0, w, 14], fill=GR); d.rectangle([0, h - 14, w, h], fill=GR); put(S, 'safe1', worn(im, .9, 4, .5))
    im, d, w, h = cell(S, 'safe2'); d.rectangle([0, 0, w, h], fill=(18, 92, 60)); t(d, w / 2, 78, '오늘도 무사히', 86, WH); t(d, w / 2, 160, '작업 전 5분, 안전 점검', 40, (240, 210, 90)); put(S, 'safe2', worn(im, .9, 5, .45))
    im, d, w, h = cell(S, 'slogan'); d.rectangle([0, 0, w, h], fill=(214, 208, 186)); [t(d, 80 + i * 152, h / 2 - 2, s, 56, (30, 70, 130) if i % 2 == 0 else (170, 40, 30)) for i, s in enumerate(('정리', '정돈', '청소', '청결', '습관'))]; put(S, 'slogan', worn(im, 1., 6, .3))
    im, d, w, h = cell(S, 'fire'); d.rectangle([0, 0, w, h], fill=(238, 236, 226)); d.rectangle([6, 6, w - 6, h - 6], outline=RD, width=6); t(d, w / 2, h / 2 - 2, '화기엄금', 74, RD); put(S, 'fire', worn(im, .8, 7, .4))
    im, d, w, h = cell(S, 'auth'); d.rectangle([0, 0, w, h], fill=YE); t(d, w / 2, h / 2 - 2, '관계자 외 출입금지', 42, BK); d.rectangle([5, 5, w - 5, h - 5], outline=BK, width=4); put(S, 'auth', worn(im, .8, 8, .3))
    for i, n in enumerate(('d1', 'd2', 'd3')): im, d, w, h = cell(S, n); d.rectangle([0, 0, w, h], fill=(28, 58, 98)); d.rectangle([10, 10, w - 10, h - 10], outline=WH, width=5); t(d, w / 2, h / 2 - 26, str(i + 1), 168, WH); t(d, w / 2, h - 46, ('제관동', '사무동', '정비동')[i], 42, (240, 214, 110)); put(S, n, worn(im, .8, 9 + i, .4))
    im, d, w, h = cell(S, 'noent'); d.rectangle([0, 0, w, h], fill=WH); d.ellipse([48, 14, 208, 174], fill=RD); d.rectangle([68, 80, 188, 108], fill=WH); t(d, w / 2, 214, '출입금지', 48, RD); put(S, 'noent', worn(im, .8, 13, .4))
    def tri(n, s, f, seed): im, d, w, h = cell(S, n); d.rectangle([0, 0, w, h], fill=WH); d.polygon([(128, 12), (232, 184), (24, 184)], fill=BK); d.polygon([(128, 34), (214, 174), (42, 174)], fill=YE); f(d); t(d, w / 2, 220, s, 42, BK); put(S, n, worn(im, .8, seed, .4))
    tri('volt', '고압주의', lambda d: d.polygon([(136, 62), (104, 122), (126, 122), (112, 164), (156, 104), (132, 104), (148, 62)], fill=BK), 14)
    def fk(d): d.rectangle([96, 116, 146, 146], fill=BK); d.rectangle([100, 86, 130, 118], outline=BK, width=6); d.rectangle([150, 78, 157, 158], fill=BK); d.rectangle([157, 150, 184, 157], fill=BK); [d.ellipse([x - 12, 142, x + 12, 166], fill=BK) for x in (104, 138)]
    tri('fork', '지게차 주의', fk, 15)
    im, d, w, h = cell(S, 'helmet'); d.rectangle([0, 0, w, h], fill=WH); d.ellipse([48, 14, 208, 174], fill=(20, 78, 150)); d.pieslice([82, 48, 174, 140], 180, 360, fill=WH); d.rectangle([72, 94, 184, 106], fill=WH); d.ellipse([100, 84, 156, 150], fill=WH); d.rectangle([94, 84, 162, 106], fill=WH); t(d, w / 2, 216, '안전모 착용', 40, (20, 60, 120)); put(S, 'helmet', worn(im, .8, 16, .4))
    im, d, w, h = cell(S, 'slow'); d.rectangle([0, 0, w, h], fill=WH); d.ellipse([44, 10, 212, 178], fill=RD); d.ellipse([64, 30, 192, 158], fill=WH); t(d, w / 2, 92, '10', 92, BK); t(d, w / 2, 218, '사내 서행', 42, BK); put(S, 'slow', worn(im, .8, 17, .4))
    im, d, w, h = cell(S, 'hyd'); d.rectangle([0, 0, w, h], fill=(170, 26, 22)); t(d, w / 2, 66, '소화전', 54, WH); t(d, w / 2, 126, 'FIRE', 34, WH); d.rectangle([8, 8, w - 8, h - 8], outline=WH, width=4); put(S, 'hyd', worn(im, .7, 18, .5))
    im, d, w, h = cell(S, 'hazmat'); d.rectangle([0, 0, w, h], fill=(238, 236, 226)); d.rectangle([0, 0, w, 62], fill=RD); t(d, w / 2, 32, '위험물 저장소', 48, WH); t(d, 26, 92, '제4류 경유   화기엄금', 32, BK, 'lm'); t(d, 26, 136, '관리책임자  확인 후 출입', 30, BK, 'lm'); put(S, 'hazmat', worn(im, .8, 19, .45))
    im, d, w, h = cell(S, 'dock'); d.rectangle([0, 0, w, h], fill=(28, 58, 98)); t(d, w / 2, 70, '하역장', 80, WH); t(d, w / 2, 144, '적재 높이 1.8m 이하', 30, (240, 214, 110)); put(S, 'dock', worn(im, .8, 20, .4))
    im, d, w, h = cell(S, 'exit'); d.rectangle([0, 0, w, h], fill=(12, 100, 56)); t(d, w / 2 + 40, h / 2 - 2, '비상구', 78, (228, 246, 230)); d.polygon([(20, h / 2), (64, h / 2 - 36), (64, h / 2 + 36)], fill=(228, 246, 230)); put(S, 'exit', worn(im, .5, 21))
    # 포스터 셋: 바랜 종이
    im, d, w, h = cell(S, 'p1'); d.rectangle([0, 0, w, h], fill=(232, 206, 74)); t(d, w / 2, 48, '추락 주의', 52, (150, 26, 22)); d.line([(30, 250), (150, 250), (150, 330), (226, 330)], fill=BK, width=10); d.ellipse([172, 118, 204, 150], fill=BK); d.line([(180, 152), (158, 210)], fill=BK, width=22); d.line([(158, 210), (190, 244)], fill=BK, width=12); d.line([(160, 206), (134, 236)], fill=BK, width=12); d.line([(178, 160), (214, 176)], fill=BK, width=9); d.line([(176, 160), (142, 146)], fill=BK, width=9); t(d, w / 2, 352, '안전대를 꼭 매자', 24, BK); put(S, 'p1', worn(im, 1.2, 22))
    im, d, w, h = cell(S, 'p2'); d.rectangle([0, 0, w, h], fill=(214, 210, 196)); d.rectangle([0, 0, w, 74], fill=(34, 80, 132)); t(d, w / 2, 38, '사원 모집', 48, WH); [t(d, 24, 110 + i * 38, s, 26, BK, 'lm') for i, s in enumerate(('용접, 제관, 도장', '경력 3년 이상', '기숙사, 세 끼 제공', '주야 맞교대', '문의는 경비실로'))]; d.rectangle([24, 306, w - 24, 350], outline=(150, 40, 30), width=4); t(d, w / 2, 328, '수시 채용', 30, (150, 40, 30)); put(S, 'p2', worn(im, 1.3, 23))
    im, d, w, h = cell(S, 'p3'); d.rectangle([0, 0, w, h], fill=(30, 96, 74)); d.ellipse([56, 92, 200, 236], fill=(232, 228, 210)); t(d, w / 2, 162, '무재해', 46, (30, 96, 74)); t(d, w / 2, 46, '목표 1000일', 42, (240, 214, 110)); t(d, w / 2, 276, '오늘', 34, WH); d.rectangle([64, 298, w - 64, 346], fill=(20, 24, 24)); t(d, w / 2, 322, '0 3 7', 40, (226, 70, 40)); put(S, 'p3', worn(im, 1., 24))
    im, d, w, h = cell(S, 'board'); d.rectangle([0, 0, w, h], fill=(96, 74, 50)); d.rectangle([14, 14, w - 14, h - 14], fill=(44, 82, 62)); t(d, w / 2, 48, '알 림', 44, (228, 224, 206)); q = np.random.RandomState(5)
    for i in range(11): pw, ph = q.randint(70, 118), q.randint(84, 138); x, y = 36 + (i % 6) * 98 + q.randint(-8, 8), 82 + i // 6 * 138 + q.randint(-8, 10); c = [(226, 224, 212), (214, 206, 176), (196, 210, 214), (228, 214, 214)][q.randint(4)]; d.rectangle([x, y, x + pw, min(h - 24, y + ph)], fill=c); d.rectangle([x + 8, y + 10, x + pw - 8, y + 20], fill=(80, 84, 90)); [d.line([(x + 8, y + 32 + k * 9), (x + pw - 8 - q.randint(0, 30), y + 32 + k * 9)], fill=(140, 142, 144), width=3) for k in range(int((min(h - 24, y + ph) - y - 40) / 9))]
    put(S, 'board', worn(im, .8, 25))
    # 기계의 조작판, 위험 띠, 이름판, 작업 게시판
    im, d, w, h = cell(S, 'panel'); d.rectangle([0, 0, w, h], fill=(150, 156, 150)); d.rectangle([20, 18, 230, 124], fill=(18, 26, 24)); t(d, 125, 46, '정지', 34, (226, 90, 40)); [d.rectangle([34 + i * 38, 74, 62 + i * 38, 108], fill=(60, 120, 90)) for i in range(5)]; q = np.random.RandomState(6)
    for i in range(12): x, y = 48 + (i % 6) * 58, 164 + i // 6 * 56; d.ellipse([x - 19, y - 19, x + 19, y + 19], fill=(60, 62, 64)); d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=[(170, 36, 28), (28, 120, 60), (206, 164, 30), (190, 192, 190), (24, 26, 28)][q.randint(5)])
    d.ellipse([274, 30, 350, 106], fill=(226, 186, 26)); d.ellipse([288, 44, 336, 92], fill=(176, 30, 24)); t(d, 312, 126, '비상 정지', 20, BK); put(S, 'panel', worn(im, .8, 26, .3))
    im, d, w, h = cell(S, 'haz'); d.rectangle([0, 0, w, h], fill=YE); [d.polygon([(x, h), (x + 32, h), (x + 32 + h, 0), (x + h, 0)], fill=BK) for x in range(-128, w + 64, 64)]; put(S, 'haz', worn(im, 1., 27, .6))
    im, d, w, h = cell(S, 'plate'); d.rectangle([0, 0, w, h], fill=(176, 178, 172)); d.rectangle([8, 8, w - 8, h - 8], outline=(60, 62, 64), width=3); t(d, w / 2, 40, '유압 프레스', 34, BK); [t(d, 24, 80 + i * 30, s, 22, BK, 'lm') for i, s in enumerate(('형식  GD-160', '능력  160톤', '제조  가람돌'))]; put(S, 'plate', worn(im, .7, 28, .4))
    im, d, w, h = cell(S, 'wb'); d.rectangle([0, 0, w, h], fill=(222, 226, 226)); d.rectangle([0, 0, w, h], outline=(120, 124, 126), width=6); t(d, w / 2, 30, '작업 현황', 26, (30, 60, 120)); [d.line([(14, 52 + i * 24), (w - 14, 52 + i * 24)], fill=(120, 126, 130), width=2) for i in range(6)]; [d.line([(x, 52), (x, 172)], fill=(120, 126, 130), width=2) for x in (70, 150)]; q = np.random.RandomState(8); [t(d, x, 64 + i * 24, s, 17, (40, 50, 70) if q.rand() < .7 else (180, 40, 36)) for i in range(5) for x, s in ((42, '%d호' % (i + 1)), (110, ('절단', '용접', '도장', '검사', '출하')[i]), (200, ('완료', '진행', '대기')[q.randint(3)]))]; put(S, 'wb', worn(im, .5, 29))
    # ── 담 너머 건물의 겉: 멀리서만 본다 ──
    def facade(n, base, rib, seed, win=None, door=0, band=None, brick=False, wc=(52, 62, 70)):
        im, d, w, h = cell(S, n); q = np.random.RandomState(seed); a = np.ones((h, w, 3), np.float32) * np.array(base, np.float32)
        if rib: a *= (1 + .10 * np.sign(np.sin(np.arange(w) * 2 * pi / rib)))[None, :, None]
        if brick: a *= (1 - .16 * ((np.arange(h) % 7) < 1))[:, None, None]; a *= (.92 + .16 * q.rand(h // 7 + 1, w // 16 + 1)).repeat(7, 0).repeat(16, 1)[:h, :w, None]
        a[h - 34:] *= .72; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
        if band: d.rectangle([0, band[0], w, band[1]], fill=band[2])
        for x, y, ww, hh, nx in (win or []):
            d.rectangle([x - 3, y - 3, x + ww + 3, y + hh + 3], fill=(86, 88, 86))
            for i in range(nx): c = .55 + .75 * q.rand(); d.rectangle([x + ww * i / nx + 1, y, x + ww * (i + 1) / nx - 1, y + hh], fill=tuple(int(min(255, v * c)) for v in wc)); q.rand() < .5 and d.rectangle([x + ww * i / nx + 1, y, x + ww * (i + 1) / nx - 1, y + hh * .4], fill=tuple(int(min(255, v * c * 1.9 + 30)) for v in wc))
            d.line([(x, y + hh / 2), (x + ww, y + hh / 2)], fill=(86, 88, 86), width=2)
        for i in range(door): x = 120 + i * (w - 240) / max(1, door - 1 or 1) - 46; d.rectangle([x, h - 130, x + 92, h], fill=(62, 74, 84)); [d.line([(x, h - 130 + k * 10), (x + 92, h - 130 + k * 10)], fill=(48, 58, 66), width=2) for k in range(13)]
        put(S, n, worn(im, 1.1, seed, .55 if rib else .2))
    facade('fa', (138, 146, 148), 9, 31, [(60 + i * 150, 62, 104, 44, 5) for i in range(6)], 3); facade('fb', (128, 78, 62), 0, 32, [(40 + i * 124, 46 + j * 88, 74, 48, 3) for i in range(8) for j in range(2)], 0, None, True); facade('fc', (166, 160, 146), 0, 33, [(30, 40 + j * 76, w_, 34, 24) for j in range(3) for w_ in (960,)], 0, (0, 14, (120, 116, 106))); facade('fd', (74, 104, 128), 11, 34, [(80 + i * 220, 44, 130, 30, 6) for i in range(4)], 2, (12, 30, (206, 206, 198)))
    im, d, w, h = cell(S, 'silo'); x = np.arange(w) / w; a = np.ones((h, w, 3)) * np.array([172, 174, 168]) * (.95 + .08 * np.sign(np.sin(np.arange(w) * .5)))[None, :, None]; a *= (1 - .18 * ((np.arange(h) % 43) < 2))[:, None, None]; put(S, 'silo', worn(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 1.2, 35, .8))
    im, d, w, h = cell(S, 'chim'); d.rectangle([0, 0, w, h], fill=(176, 170, 158)); [d.rectangle([0, y, w, y + 46], fill=(166, 52, 40) if i % 2 == 0 else (214, 210, 200)) for i, y in enumerate(range(0, 276, 46))]; put(S, 'chim', worn(im, 1.2, 36, .3))
    im, d, w, h = cell(S, 'roof'); d.rectangle([0, 0, w, h], fill=(122, 126, 126)); [d.line([(x, 0), (x, h)], fill=(104, 108, 108), width=3) for x in range(0, w, 14)]; put(S, 'roof', worn(im, 1.2, 37, .7))
    # 먼 고층 건물: 층 띠, 창틀, 베란다 그늘, 유리에 비친 하늘과 구름. 네모 격자만 있으면 멀리서 회색 모자이크로 보인다
    def big(n, f): w, h = R[S][n][2:]; q = np.random.RandomState(len(n) * 13); a = f(w * 3, h * 3, q); put(S, n, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS))
    def apt(w, h, q):
        a = np.ones((h, w, 3), np.float32) * np.array([200, 196, 187]) * (.94 + .10 * fbm(w, h, 160, q)[..., None]); top = 96; n, m = 20, 4; fh = (h - top) / n; uw = w / m
        for k in range(m):
            x0 = int(k * uw); a[:, x0:x0 + 10] *= .72; a[:, x0 + int(uw * .5) - 4:x0 + int(uw * .5) + 4] *= .86
            for j in range(n):
                y0 = int(top + j * fh); a[y0:y0 + 5] *= .90
                for u, v, bal in ((.06, .46, True), (.54, .72, False), (.78, .94, False)):
                    x1, x2 = int(x0 + u * uw), int(x0 + v * uw); y1, y2 = y0 + int(fh * .18), y0 + int(fh * (.94 if bal else .74)); g = .55 + .75 * q.rand() ** 2; H = max(1, y2 - y1); t_ = np.linspace(0, 1, H)[:, None, None]; c = np.array([70, 82, 94]) * g * (.62 + .75 * t_)
                    if q.rand() < .30: c = c * .45 + np.array([176, 170, 156]) * .55 * (.8 + .2 * t_)  # 커튼
                    a[y1:y2, x1:x2] = c; k_ = max(2, (x2 - x1) // (34 if bal else 30)); xs = np.linspace(x1, x2, (4 if bal else 2) + 1).astype(int); 
                    for x in xs: a[y1:y2, max(0, x - 2):x + 2] = (214, 214, 208)
                    a[y1:y1 + 3, x1:x2] *= .5; a[y2 - 3:y2, x1:x2] = (206, 204, 196)
                    if bal: yb = y0 + int(fh * .62); a[yb:y2, x1:x2] = np.array([186, 183, 175]) * (.92 + .10 * q.rand()); a[yb:yb + 4, x1:x2] = (226, 224, 216); a[y2:y2 + 4, x1:x2] *= .7
                    elif q.rand() < .35: x = int(q.uniform(x1, max(x1 + 1, x2 - 26))); a[y2 + 2:y2 + 20, x:x + 26] = (168, 168, 164); a[y2 + 20:y2 + 24, x:x + 26] *= .6  # 실외기
        a[:top] = np.array([122, 136, 146]) * (.94 + .1 * fbm(w, top, 60, q)[..., None]); a[top - 8:top] *= .7; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); ImageDraw.Draw(im).text((190, top / 2 - 4), '102', font=F(74), fill=(232, 232, 226), anchor='mm'); im = np.asarray(im).astype(np.float32)
        st = noise(w, h, 7, q, 220); return im * (1 - .16 * np.clip((st - .55) * 5, 0, 1))[..., None]
    def tower(w, h, q):
        n, m = 22, 16; top = 40; Y = np.linspace(0, 1, h)[:, None]; sky = np.array([158, 178, 196])[None, None] * (1.10 - .52 * Y)[..., None]; cl = np.clip((noise(w, h, 150, q, 70) * .7 + noise(w, h, 46, q, 26) * .3 - .46) * 4, 0, 1) * np.clip(1.15 - Y * 1.1, 0, 1); a = (sky * (1 - .55 * cl[..., None]) + 226 * .55 * cl[..., None]) * .62  # 비친 하늘
        ho = np.full(w, .80); x = 0
        while x < w: b = q.randint(90, 260); ho[x:x + b] = q.uniform(.60, .90); x += b
        a *= np.where(Y > ho[None], .58, 1.)[..., None]; fh, uw = (h - top) / n, w / m  # 아래쪽에는 맞은편 건물들이 비친다
        for j in range(n):
            y0 = int(top + j * fh)
            for i in range(m):
                x0, x1 = int(i * uw), int((i + 1) * uw); r = q.rand(); a[y0:int(y0 + fh), x0:x1] *= q.uniform(.90, 1.08)
                if r < .10: a[y0:int(y0 + fh * .6), x0:x1] = a[y0:int(y0 + fh * .6), x0:x1] * .5 + np.array([176, 172, 160]) * .36  # 내려온 블라인드
                elif r < .14: a[y0:int(y0 + fh * .3), x0:x1] += np.array([46, 40, 26])
            a[int(y0 + fh * .74):int(y0 + fh)] *= np.array([.60, .63, .66]); a[y0:y0 + 4] = a[y0:y0 + 4] * .4 + np.array([150, 158, 164]) * .5
        for i in range(m + 1): x = int(min(w - 5, i * uw)); k = 7 if i % 4 == 0 else 3; a[:, max(0, x - k):x + k] = np.array([132, 140, 146]) * (.80 if i % 4 else 1.05); a[:, x + k:x + k + 4] *= .7
        a[:top] = (118, 124, 128); a[top - 6:top] *= .6; a[:, :12] = (124, 130, 134); a[:, -12:] = (104, 110, 114); st = noise(w, h, 9, q, 200); return a * (1 - .10 * np.clip((st - .55) * 5, 0, 1))[..., None]
    big('apt', apt); big('tower', tower)
    # ── 오려 낸 그림 ──
    A = 'yfol'
    def card(n):
        a = np.asarray(Image.open(f'{cards}/{n}.png').convert('RGBA')).astype(np.float32); k = np.clip((a[..., :3].max(-1) - 14) / 10, 0, 1); a[..., 3] *= k; return Image.fromarray(a.astype(np.uint8))
    def grade(im, sat=1., gain=1., warm=0.): a = np.asarray(im).astype(np.float32); g = a[..., :3] @ np.array([.3, .6, .1]); a[..., :3] = np.clip((g[..., None] + (a[..., :3] - g[..., None]) * sat) * gain * np.array([1 + warm, 1, 1 - warm]), 0, 255); return Image.fromarray(a.astype(np.uint8))
    def green(im):
        """마른 떨기나무를 푸르게: 밝기만 남기고 잎빛을 입힌다"""
        a = np.asarray(im).astype(np.float32); g = a[..., :3] @ np.array([.3, .6, .1]) / 105.; c = np.array([66, 84, 38]) * g[..., None]; a[..., :3] = np.clip(a[..., :3] * .22 + c * .86, 0, 255); return Image.fromarray(a.astype(np.uint8))
    def fit(n, im, foot=True): x, y, w, h = R[A][n]; b = im.getbbox(); im = im.crop(b); k = min((w - 4) / im.width, (h - 3) / im.height); im = im.resize((max(1, int(im.width * k)), max(1, int(im.height * k))), Image.LANCZOS); c = Image.new('RGBA', (w, h)); c.paste(im, ((w - im.width) // 2, h - im.height if foot else (h - im.height) // 2), im); put(A, n, c)
    for n, f in (('t1', 'tree_small_02_0'), ('t2', 'island_tree_01_0'), ('t3', 'island_tree_02_0')): fit(n, grade(card(f), .62, 1.25, .04))
    sh = [green(card(f'shrub_02_{i}')) for i in range(4)]; [fit(f's{i + 1}', sh[i]) for i in range(3)]
    def row(n, L, k0, k1, cnt, seed, sat=.8, gain=1.2):
        """풀포기를 겹쳐 심은 띠. 왼쪽 끝과 오른쪽 끝이 이어진다"""
        x, y, w, h = R[A][n]; c = Image.new('RGBA', (w * 2, h)); q = np.random.RandomState(seed)
        for i in range(cnt):
            im = L[q.randint(len(L))]; b = im.getbbox(); im = im.crop(b); k = h * q.uniform(k0, k1) / im.height; im = im.resize((max(2, int(im.width * k)), max(2, int(im.height * k))), Image.LANCZOS); im = im.transpose(Image.FLIP_LEFT_RIGHT) if q.rand() < .5 else im; im = grade(im, sat * q.uniform(.6, 1.1), gain * q.uniform(.7, 1.1), q.uniform(0, .16)); px = q.randint(0, w); py = h - int(im.height * .97)
            for o in (-w, 0, w): c.alpha_composite(im, (px + o, py)) if 0 <= px + o < w * 2 - im.width else None
        a = np.asarray(c); put(A, n, Image.fromarray(a[:, w // 2: w // 2 + w]))
    G1 = [card(f'grass_medium_01_{i}') for i in range(9)]; G2 = [card(f'grass_medium_02_{i}') for i in range(3)]; DD = [card(f'dandelion_01_{i}') for i in range(2)]; NT = [card(f'nettle_plant_{i}') for i in range(2)]
    row('g1', G1 + G2 + DD[:1], .28, .86, 60, 41); row('g2', G1[3:] + G2, .18, .62, 70, 42); row('hedge', sh, .55, 1.0, 74, 43, .95, 1.0); row('hedge2', sh + NT, .4, .95, 90, 44, .9, .95)
    for i, (L, k) in enumerate((([G1[3], G1[6], G1[0]], .9), ([G2[2], G2[1], G1[4]], .9), ([G1[7], G1[8], DD[0]], .7), ([NT[0], NT[1], G2[0]], .9), ([sh[1], G1[5]], .9), ([G2[0], G2[1], G1[2]], .95), ([DD[1], G1[6]], .6), ([sh[3], G2[1]], .9))):
        x, y, w, h = R[A][f'k{i + 1}']; c = Image.new('RGBA', (w, h)); q = np.random.RandomState(60 + i)
        for j in range(5): im = L[j % len(L)]; im = im.crop(im.getbbox()); s = min(h * k * q.uniform(.55, 1.) / im.height, w * .8 / im.width); im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.LANCZOS); im = im.transpose(Image.FLIP_LEFT_RIGHT) if q.rand() < .5 else im; c.alpha_composite(grade(im, q.uniform(.5, .9), q.uniform(.9, 1.3), q.uniform(0, .14)), (int((w - im.width) * q.uniform(.1, .9)), h - im.height))
        put(A, f'k{i + 1}', c)
    # 담쟁이: 잎을 가득 붙인 덩이. 가장자리로 갈수록 성기다
    x, y, w, h = R[A]['ivy']; c = Image.new('RGBA', (w, h)); q = np.random.RandomState(70); lf = grade(NT[0].crop(NT[0].getbbox()), .8, 1.1, .02)
    for i in range(420): px, py = q.normal(w * .5, w * .2), h - abs(q.normal(0, h * .40)); s = q.uniform(.10, .22); im = lf.resize((int(lf.width * s * w / lf.width * .6), int(lf.height * s * w / lf.width * .6)), Image.LANCZOS).rotate(q.uniform(0, 360), expand=True); im = grade(im, q.uniform(.5, 1.), q.uniform(.45, 1.2), q.uniform(0, .1)); px, py = int(px), int(py); 0 <= px < w - im.width and 0 <= py < h - im.height and c.alpha_composite(im, (px, py))
    put(A, 'ivy', c)
    def lines(n, f, k=4): x, y, w, h = R[A][n]; im = Image.new('RGBA', (w * k, h * k)); f(ImageDraw.Draw(im), w * k, h * k, k); put(A, n, im.resize((w, h), Image.LANCZOS))
    ST = (120, 122, 122, 255)
    def barb(d, w, h, k):
        for i in range(9): c = (i + .5) * w / 9; [d.ellipse([c + o - h * .62, h * .06, c + o + h * .62, h * .94], outline=(150 - j * 24, 152 - j * 24, 152 - j * 24, 255), width=int(3.4 * k)) for j, o in enumerate((-h * .22, h * .18))]
        q = np.random.RandomState(3)
        for i in range(120): a = q.uniform(0, 6.28); c = (q.randint(9) + .5) * w / 9 + (-h * .22 if q.rand() < .5 else h * .18); x, y = c + cos(a) * h * .62, h * .5 + sin(a) * h * .44; d.line([(x - 4 * k, y - 3 * k), (x + 4 * k, y + 3 * k)], fill=(170, 172, 172, 255), width=int(2.6 * k)); d.line([(x - 4 * k, y + 3 * k), (x + 4 * k, y - 3 * k)], fill=(140, 142, 142, 255), width=int(2.6 * k))
        d.line([(0, h * .52), (w, h * .52)], fill=(120, 122, 122, 255), width=int(3 * k))
    lines('barb', barb)
    def link(d, w, h, k):
        for i in range(-16, 32): x = i * w / 16; d.line([(x, 0), (x + h, h)], fill=(146, 150, 150, 255), width=int(1.7 * k)); d.line([(x + h, 0), (x, h)], fill=(128, 132, 132, 255), width=int(1.7 * k))
    lines('link', link)
    def lat(n, cells, th, c):
        def f(d, w, h, k):
            [d.line([(0, y), (w, y)], fill=c, width=int(th * 1.5 * k)) for y in (th * k, h - th * k)]
            for i in range(cells): a, b = i * w / cells, (i + 1) * w / cells; d.line([(a, 0), (a, h)], fill=c, width=int(th * k)); d.line([(a, h), (b, 0)], fill=c, width=int(th * .8 * k)); d.line([(a, 0), (b, h)], fill=c, width=int(th * .8 * k))
        lines(n, f)
    lat('lat', 6, 11, ST); lat('jib', 12, 11, (196, 150, 40, 255))
    lines('grate', lambda d, w, h, k: (d.rectangle([0, 0, w, h], fill=(16, 16, 16, 255)), [d.rectangle([x * k, 4 * k, (x + 7) * k, h - 4 * k], fill=(92, 92, 90, 255)) for x in range(2, 512, 13)], [d.rectangle([0, y0, w, y1], fill=(104, 104, 102, 255)) for y0, y1 in ((0, 6 * k), (h - 6 * k, h))]))
    # ── 덧바르는 얼룩 ──
    B = 'ydec'
    def rgba(n, col, al): x, y, w, h = R[B][n]; a = np.zeros((h, w, 4), np.float32); a[..., :3] = col; gx, gy = np.arange(w)[None] + .5, np.arange(h)[:, None] + .5; e = np.minimum(np.minimum(gx, w - gx), np.minimum(gy, h - gy)); a[..., 3] = np.clip(al, 0, 1) * np.clip((e - 1) / 6, 0, 1) * 255; put(B, n, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    def rad(w, h): Y, X = np.mgrid[0:h, 0:w]; return np.hypot((X - w / 2) / (w / 2), (Y - h / 2) / (h / 2))
    for i, n in enumerate(('oil1', 'oil2')): w, h = R[B][n][2:]; q = np.random.RandomState(80 + i); f = fbm(w, h, 26, q); r = rad(w, h) + (f - .5) * 1.1; sp = np.clip((noise(w, h, 3, q) - .78) * 9, 0, 1) * np.clip(1.25 - rad(w, h), 0, 1); rgba(n, np.array([18, 16, 14]) + (f[..., None] * 16), np.clip((.72 - r) * 3.2, 0, 1) * (.62 + .3 * f) + sp * .6)
    for i, n in enumerate(('skid', 'skid2')):
        w, h = R[B][n][2:]; q = np.random.RandomState(84 + i); Y, X = np.mgrid[0:h, 0:w]; al = 0
        for c in (.27, .73): v = (Y / h - c - (.10 * np.sin(X / w * 2.6 + i * 2) if i else 0)) * h; al = al + np.clip((13 - np.abs(v)) / 3, 0, 1) * (.75 + .25 * np.sin(v * .9))
        rgba(n, (20, 20, 21), al * np.clip(np.sin(X / w * pi) * 1.7, 0, 1) * (.35 + .4 * noise(w, h, 9, q)))
    def scatter(n, f, cnt, seed): w, h = R[B][n][2:]; im = Image.new('RGBA', (w * 2, h * 2)); q = np.random.RandomState(seed); [f(im, q, w * 2, h * 2) for _ in range(cnt)]; put(B, n, im.resize((w, h), Image.LANCZOS))
    def leaf(im, q, w, h):
        s = q.uniform(9, 24); k = Image.new('RGBA', (64, 64)); d = ImageDraw.Draw(k); c = [(124, 84, 38), (150, 108, 46), (96, 66, 36), (110, 100, 50), (76, 54, 34)][q.randint(5)]; d.ellipse([18, 6, 46, 56], fill=(*c, 255)); d.line([(32, 4), (32, 62)], fill=tuple(int(v * .6) for v in c) + (255,), width=3); k = k.resize((int(s * 1.6), int(s * 1.6)), Image.LANCZOS).rotate(q.uniform(0, 360), expand=True); r = abs(q.normal(0, .36)); a = q.uniform(0, 6.28); x, y = int(w * (.5 + r * .5 * cos(a))), int(h * (.5 + r * .5 * sin(a))); 0 <= x < w - k.width and 0 <= y < h - k.height and im.alpha_composite(k, (x, y))
    scatter('leaf', leaf, 520, 90)
    def junk(im, q, w, h):
        k = Image.new('RGBA', (120, 120)); d = ImageDraw.Draw(k); m = q.rand()
        if m < .42: c = q.randint(112, 172); x = q.randint(26, 48); d.polygon([(60 - x, 60 - 34 + q.randint(-8, 8)), (60 + x, 60 - 30 + q.randint(-8, 8)), (60 + x - 6, 60 + 32), (60 - x + q.randint(0, 12), 60 + 36)], fill=(c, c - 6, c - 22, 255)); [d.line([(60 - x + 10, 44 + i * 8), (60 + x - 14, 44 + i * 8)], fill=(74, 72, 68, 255), width=2) for i in range(4) if q.rand() < .7]
        elif m < .62: c = [(104, 46, 40), (50, 70, 92), (118, 118, 112), (58, 78, 60)][q.randint(4)]; d.rounded_rectangle([44, 24, 76, 92], 10, fill=(*c, 255)); d.rectangle([44, 34, 50, 84], fill=tuple(min(255, v + 34) for v in c) + (255,))
        elif m < .85: d.rounded_rectangle([54, 40, 62, 74], 3, fill=(214, 206, 190, 255)); d.rectangle([54, 40, 62, 52], fill=(186, 128, 66, 255))
        else: d.polygon([(30, 40), (88, 34), (96, 70), (60, 92), (26, 78)], fill=(148, 118, 78, 255)); d.line([(30, 40), (96, 70)], fill=(120, 94, 62, 255), width=3)
        s = q.uniform(.45, .8); k = k.resize((int(120 * s), int(120 * s)), Image.LANCZOS).rotate(q.uniform(0, 360), expand=True); x, y = q.randint(6, w - k.width - 6), q.randint(6, h - k.height - 6); im.alpha_composite(k, (x, y))
    scatter('lit', junk, 34, 91)
    def peb(im, q, w, h): s = q.uniform(2, 9) ** 1.; r = abs(q.normal(0, .42)); a = q.uniform(0, 6.28); x, y = w * (.5 + r * .5 * cos(a)), h * (.5 + r * .5 * sin(a)); c = q.randint(96, 176); d = ImageDraw.Draw(im); 8 < x < w - 12 and 8 < y < h - 12 and (d.ellipse([x + 1, y + 2, x + s + 2, y + s * .8 + 3], fill=(24, 22, 20, 150)), d.ellipse([x, y, x + s, y + s * .8], fill=(c, c - 5, c - 14, 255)))
    scatter('grav', peb, 1500, 92)
    w, h = R[B]['patch'][2:]; q = np.random.RandomState(93); Y, X = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)) + (fbm(w, h, 18, q) - .5) * 12; rgba('patch', np.array([60, 60, 61]) * (.72 + .5 * noise(w, h, 1.4, q)[..., None]) * (1 - .45 * np.clip(1 - np.abs(e - 11) / 7, 0, 1))[..., None], np.clip((e - 10) / 3, 0, 1) * .60 + np.clip(1 - np.abs(e - 11) / 7, 0, 1) * .4)
    def paint(n, f, wear=.5, seed=1, c=(214, 212, 200)):
        w, h = R[B][n][2:]; m = Image.new('L', (w * 2, h * 2)); f(ImageDraw.Draw(m), w * 2, h * 2); m = np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255; q = np.random.RandomState(seed); g = fbm(w, h, 12, q) * .5 + noise(w, h, 1.6, q) * .5; rgba(n, np.array(c) * (.78 + .3 * fbm(w, h, 20, q)[..., None]), m * np.clip((g - wear * .62) * 7, 0, 1) * .92)
    paint('arrow', lambda d, w, h: (d.rectangle([w * .42, h * .36, w * .58, h * .96], fill=255), d.polygon([(w * .5, h * .04), (w * .86, h * .38), (w * .14, h * .38)], fill=255)), .55, 1)
    paint('slow', lambda d, w, h: [d.text((w / 2, h * y), s, font=F(h * .46), fill=255, anchor='mm') for s, y in (('서', .24), ('행', .74))], .55, 2)
    paint('park', lambda d, w, h: d.text((w / 2, h / 2), 'P', font=F(h * .9), fill=255, anchor='mm'), .5, 3); paint('bay', lambda d, w, h: d.text((w / 2, h / 2), '07', font=F(h * .72), fill=255, anchor='mm'), .5, 4, (222, 176, 40)); paint('h1', lambda d, w, h: d.text((w / 2, h / 2 - 8), 'A 1', font=F(h * .92), fill=255, anchor='mm'), .42, 5, (226, 226, 216))
    paint('code1', lambda d, w, h: (d.text((w * .03, h * .3), 'GRDU 204815 7', font=F(h * .46), fill=255, anchor='lm'), d.text((w * .03, h * .76), '22G1   MAX. GROSS 30,480 KG', font=F(h * .24), fill=255, anchor='lm')), .25, 6, (228, 228, 222)); paint('code2', lambda d, w, h: (d.text((w * .03, h * .3), 'KSLU 731090 2', font=F(h * .46), fill=255, anchor='lm'), d.text((w * .03, h * .76), '22G1   TARE 2,230 KG', font=F(h * .24), fill=255, anchor='lm')), .25, 7, (228, 228, 222))
    paint('haz', lambda d, w, h: [d.polygon([(x, h), (x + 44, h), (x + 44 + h, 0), (x + h, 0)], fill=255) for x in range(-128, w + 88, 88)], .5, 8, (216, 170, 34))
    for i, n in enumerate(('rust1', 'rust2')): w, h = R[B][n][2:]; q = np.random.RandomState(95 + i); s = noise(w, h, 5, q, 90) * .6 + noise(w, h, 26, q, 60) * .4; Y = np.arange(h)[:, None] / h; top = noise(w, 1, 9, q)[0]; rgba(n, np.array([88, 60, 42]) * (.7 + .6 * fbm(w, h, 9, q)[..., None]), np.clip((s - .36) * 2.0, 0, 1) * np.clip((.35 + .75 * top[None] - Y) * 1.5, 0, 1) * np.clip(np.sin(np.arange(w) / w * pi)[None] * 2.4, 0, 1) * .72)
    w, h = R[B]['damp'][2:]; q = np.random.RandomState(97); Y = 1 - np.arange(h)[:, None] / h; a = noise(w, h, 30, q) * .7 + noise(w, h, 8, q) * .3; al = np.clip((a * 1.15 - Y * .95) * 3.2, 0, 1) * (.45 + .25 * noise(w, h, 5, q)); x_, y_, _, _ = R[B]['damp']; c = np.zeros((h, w, 4), np.float32); c[..., :3] = np.array([44, 42, 32]) * (.7 + .5 * fbm(w, h, 12, q)[..., None]); c[..., 3] = al * np.clip(np.sin(np.arange(w) / w * pi)[None] * 5, 0, 1) * 255; put(B, 'damp', Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)))
    # 투명한 자리의 빛깔을 둘레 색으로 메워 가장자리에 검은 테가 안 생기게 한다
    def bleed(im):
        a = np.asarray(im).astype(np.float32); m = a[..., 3:] / 255; c = a[..., :3] * m; acc = np.zeros_like(c); wt = np.zeros_like(m); k = 1.
        for s in (1.5, 5, 16, 50): b = np.stack([gaussian_filter(c[..., i], s) for i in range(3)], -1); w_ = gaussian_filter(m[..., 0], s)[..., None]; q_ = np.clip(1 - wt, 0, 1) * np.clip(w_ * 60, 0, 1); acc += b / np.maximum(w_, 1e-4) * q_; wt += q_
        a[..., :3] = np.where(m > .02, a[..., :3], acc / np.maximum(wt, 1e-3)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    for k, im in Im.items(): im = bleed(im) if k != 'ysign' else im; im.save(f'{out}/{k}_base.webp', quality=88, method=5, **({} if k == 'ysign' else dict(alpha_quality=92, exact=True))); Image.new('RGB', (8, 8), (128, 128, 255)).save(f'{out}/{k}_normal.webp', lossless=True); Image.new('RGB', (8, 8), (255, 255, 0)).save(f'{out}/{k}_orm.webp', lossless=True); print(k, os.path.getsize(f'{out}/{k}_base.webp') // 1024, 'KB')
if __name__ == '__main__': draw(*sys.argv[1:4])
