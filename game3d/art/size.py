"""불러오기 막대를 위한 크기표"""
import os, json, glob
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../data'); S = {os.path.relpath(p, D): os.path.getsize(p) for p in sorted(glob.glob(D + '/**/*', recursive=True)) if os.path.isfile(p) and not p.endswith('size.json')}; json.dump(S, open(D + '/size.json', 'w')); print('합계', sum(S.values()) // 1024, 'KB')
