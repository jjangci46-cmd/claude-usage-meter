"""크기표: solo/data 와 그대로 쓰는 game3d/data 를 합친다. 실제로 쓰는 파일 목록은 use.txt"""
import os, json, glob
H = os.path.dirname(os.path.abspath(__file__)); D = [os.path.join(H, '../../game3d/data'), os.path.join(H, '../data')]; S = {}
for d in D:
    for p in sorted(glob.glob(d + '/**/*', recursive=True)):
        if os.path.isfile(p) and not p.endswith('size.json'): S[os.path.relpath(p, d)] = os.path.getsize(p)
json.dump(S, open(D[1] + '/size.json', 'w')); print('합계', sum(S.values()) // 1024, 'KB')
