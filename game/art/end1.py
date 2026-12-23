"""결말 2 용이 태양이 된 날: 금빛 날개가 해를 감싼다"""
from beasts import *


def build():
    reset(88)
    sky([(0, '#fff2c0'), (0.1, '#ffd284'), (0.26, '#f5a860'), (0.5, '#b8708a'), (1, '#4a4a8a')], sun=(0.03, 1, 0.36), glow='#fff0a8', glow_k=1.0, disc=7.0, disc_col='#fffbe6', ring='#fff0b0', ring_k=2.8, cloud=0.55, cloud_col='#e09a7a', cloud_scale=2.0)
    fog('#eeb888', 40, 900, glow='#fff0b8', low=(18, 0.5), curve=0.8)
    grass = mat('grass', '#8a9a54', 0.95, two='#e8e6d8', scale=0.12, bump=0.3); mt = mat('mt', '#8a6478', 0.95, snow=('#fff4e4', 0.75)); skin = mat('skin', '#e8a83c', 0.3, 0.9, var=0.25, scale=0.5, bump=0.2); s2 = mat('spine', '#fff0c0', 0.3, 0.6); web = mat('web', '#ffb83c', emit=1.15); eye = mat('eye', '#fff0c0', emit=4); tooth = mat('tooth', '#d8b888', 0.6)
    H = lambda x, y: 1.0 * fbm(x, y, 0.03, 4) + 9 * fbm(x, y, 0.008, 4, 6) * min(1, max(0, y - 20) / 80) - 0.0024 * max(0, y - 14) ** 1.5
    land('ground', H, grass, (-500, 500), (-6, 760), 2, 1.012); land('mount', lambda x, y: -60 + 280 * max(0, fbm(x, y, 0.003, 6, 7) + 0.25), mt, (-1500, 1500), (700, 1900), 16, 1.0)
    D = dragon(skin, s2, web, eye, tooth, neck=[(0, 0, 0), (0.6, 0.3, 1.6), (0.8, 1.0, 3.2), (1.2, 1.4, 4.8), (2.2, 1.1, 5.9), (3.4, 0.4, 6.0)], tail=[(0, 0, 0), (-0.4, 0.2, -2.0), (-0.6, 0.9, -4.0), (-0.6, 2.2, -5.8), (-0.6, 4.2, -6.4), (-0.6, 6.0, -5.4), (-0.6, 6.6, -3.6), (-0.6, 5.8, -2.2)], wing=((-0.3, 1.0, 0.7), (-0.9, 4.8, 2.6), (0.4, 8.6, 6.4), [(0.6, 9.6, 16.8), (-0.2, 15.0, 12.6), (-0.8, 16.0, 5.4), (-1.2, 11.0, -1.8)], (-1.0, 1.0, -2.0)))
    put(D, (4, 185, 60), -pi / 2, 4.6)
    man = mat('man', '#4a4048', 0.6, 0.3); steel = mat('steel', '#c8c0b8', 0.3, 1.0); cape = mat('cape', '#d8242c', 0.8)
    put(bake('hero', soldier(man, steel, spear=False, cape=cape)), (-0.4, 13.5, H(-0.4, 13.5) - 0.05), pi / 2, 1.0)
    sunlamp('#fff0b8', 4.6, 3, (0.03, 1, 0.45)); sunlamp('#c0a8e0', 1.4, 25, (-0.4, -1, 0.8)); lamp('#ffe0a0', 9e5, (0, 110, 50), 14)
    camera((0, 0, 1.9), (0, 100, 31), 25)
