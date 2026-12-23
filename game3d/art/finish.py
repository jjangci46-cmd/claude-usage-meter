"""마지막 손질: 글꼴에서 쓰는 글자만 남기고, 불러오기 막대를 위한 크기표를 만든다"""
import os, json, glob
from fontTools import subset
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); D = os.path.join(G, 'data'); SRC = os.path.join(G, '../game/font')
text = ''.join(sorted(set(''.join(open(f, encoding='utf8').read() for f in glob.glob(G + '/js/*.js') + [G + '/index.html'])) | set(map(chr, range(32, 127))) | set('…“”‘’·—')))
os.makedirs(G + '/font', exist_ok=True)
for w in (400, 700):
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']; f = subset.load_font(f'{SRC}/gowun-batang-korean-{w}-normal.woff2', o); s = subset.Subsetter(o); s.populate(text=text); s.subset(f); subset.save_font(f, f'{G}/font/gb-{w}.woff2', o); print(w, os.path.getsize(f'{G}/font/gb-{w}.woff2') // 1024, 'KB')
S = {os.path.basename(p): os.path.getsize(p) for p in sorted(glob.glob(D + '/*')) if not p.endswith('size.json')}; json.dump(S, open(D + '/size.json', 'w')); print('합계', sum(S.values()) // 1024, 'KB', S)
