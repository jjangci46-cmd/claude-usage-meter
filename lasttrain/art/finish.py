"""마지막 손질: 글꼴에서 쓰는 글자만 남기고, 불러오기 막대를 위한 크기표를 만든다   (PLEX: IBM Plex Sans KR 폴더)"""
import os, glob, runpy
from fontTools import subset
H = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(H, '..')
text = ''.join(sorted(set(''.join(open(f, encoding='utf8').read() for f in glob.glob(G + '/js/*.js') + [G + '/index.html'])) | set(map(chr, range(32, 127))) | set('…“”‘’·—●○')))
os.makedirs(G + '/font', exist_ok=True)
for w in (400, 700):
    o = subset.Options(); o.flavor = 'woff2'; o.layout_features = ['*']; f = subset.load_font(f"{os.environ['PLEX']}/ibm-plex-sans-kr-korean-{w}-normal.woff2", o); s = subset.Subsetter(o); s.populate(text=text); s.subset(f); subset.save_font(f, f'{G}/font/px-{w}.woff2', o); print(w, os.path.getsize(f'{G}/font/px-{w}.woff2') // 1024, 'KB')
runpy.run_path(os.path.join(H, 'size.py'), run_name='__main__')
