"""장마다 쓰는 인물과 적의 모형이 불러오는 목록(cast)에 다 들어 있는지 본다. python castcheck.py"""
import re, os
J = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../js/'); R = lambda f: open(J + f).read(); K = dict(re.findall(r"^  (\w+): \{ mesh: '(\w+)'", R('foes.js'), re.M)); K.update(elf='elf', wolf='wolf')
BOSS = dict(Serpent='serpent', Kallen='headless', Jeok='jeok', Burden='burden', Gubaek='gubaek', Scribe='scribe', Mangeun='mangeun', Silvaen='silvaen', Queen='silvaen', Kain='kain', Rhoden='rhoden', Maya='maya', Auguste='auguste', Saseo='saseo', First='first', Giant='sunken'); T = dict(re.findall(r"(\w+): \['(\w+)', [\d.]+, \d+", R('legion.js'))); bad = 0
for f in sorted(os.listdir(J), key=lambda q: (len(q), q)):
    if not re.fullmatch(r'c\d+\.js|gate\.js', f): continue
    s = R(f); C = set(re.findall(r"'(\w+)'", ' '.join(re.findall(r"cast: \[(.*?)\]", s, re.S)))) | {'dowun', 'dowun0'}; U = set()
    for k in re.findall(r"\['(\w+)', -?[\dm(]", s) + re.findall(r"(?:foe|phantom)\('(\w+)'", s) + (re.findall(r"'(\w+)'", re.search(r'const SET = \[(.*?)\];', s, re.S).group(1)) if 'const SET' in s else []): k in K and U.add(K[k])
    if re.search(r'\bsworns?\(', s): U.add('sworn')
    if re.search(r"\bdogs\(", s): U.add('wolf')
    for k in re.findall(r"(?:npc|join)\('(\w+)'", s): U.add(k)
    for k in re.findall(r"new (\w+)\(\[|new (\w+)\(c", s): [U.add(BOSS[q]) for q in k if q in BOSS]
    for k in re.findall(r"Ghost\(\{ k: '(\w+)'", s) + re.findall(r"\bghost\('(\w+)'", s): U.add(T.get(k, k))
    if "kind: 'wyrm'" in s: U.discard('serpent') if 'serpent' not in C else 0; U.add('wyrm')
    m = U - C; bad += len(m); print(f, '빠짐' if m else '좋다', ' '.join(sorted(m)))
print('빠진 것', bad)
