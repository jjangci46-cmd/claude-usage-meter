"""소품과 재질 그림을 묶는다. python pak.py → data/pak/<묶음>.webp 와 data/pak.json (경로: [묶음, 시작, 길이]).
묶음은 '어느 맵들이 쓰나'로 나눈다(art/pakuse.json: 맵마다 실제로 읽은 그림). 그래서 맵을 켤 때 쓸 것만 받는다. 새 그림이 생기면 pakuse.json 을 고친다.
확장자가 webp 인 것은 첫 그림 뒤에 나머지를 이어 붙인 꼴이라서다. 아티팩트에 담을 수 있는 파일 수(512)를 넘지 않으려고 묶는다. 묶음이 없으면 게임은 낱개 webp 를 그대로 읽는다"""
import os, json, collections, shutil
A = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(A, '..', 'data'); U = json.load(open(f'{A}/pakuse.json')); W = collections.defaultdict(list); G = collections.defaultdict(list)
for m in sorted(U):
    for f in U[m]: W[f].append(m)
for f in sorted(W): G['_'.join(x[:2] for x in W[f])].append(f)
every = {f'{d}/{f}' for d in ('stage', 'tile') for f in os.listdir(f'{D}/{d}')}; print('안 묶인 것', sorted(every - set(W)))
for m in ('warehouse', 'yard', 'village', 'metro'):                                                       # 맵이 부르는 그림이 묶음에 빠지면 올린 판에서 그 맵이 안 열린다. 빠뜨리면 멈춘다
    use = {f'stage/{v}.webp' for p in json.load(open(f'{D}/map/{m}.json'))['props'].values() for t in p['mats'] for v in t[0].values() if v}; lost = sorted(use - set(U[m])); assert not lost, (m, '묶음에 빠진 그림', lost)
shutil.rmtree(f'{D}/pak', ignore_errors=True); os.makedirs(f'{D}/pak'); J = {}
for k, L in sorted(G.items()):
    part, b = 0, b''
    for i, f in enumerate(L):
        x = open(f'{D}/{f}', 'rb').read(); J[f] = [f'{k}{part}', len(b), len(x)]; b += x
        if len(b) > 6e6 or i == len(L) - 1: open(f'{D}/pak/{k}{part}.webp', 'wb').write(b); print(f'{k}{part}', len(b) // 1024, 'KB'); part += 1; b = b''
json.dump(J, open(f'{D}/pak.json', 'w'), separators=(',', ':')); print('그림', len(J), sum(v[2] for v in J.values()) // 1048576, 'MB')
