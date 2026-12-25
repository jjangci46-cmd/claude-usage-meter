"""덮개 씌운 차 몇 대를 숨기고 그 자리에 트럭, 지게차, 픽업(js/rigs.js)을 놓는다. 맵을 다시 만들면 다시 돌린다"""
import json, math
F = '/home/user/claude-usage-meter/fps/data/map/%s.json'
SET = {'yard': {6: ('forklift', None, .45), 3: ('truck', '#15325a', .50), 1: ('truck', '#b9b8ae', .65), 7: ('forklift', None, .6)}, 'village': {1: ('pickup', '#a59a78', .85), 5: ('pickup', '#4d6a6e', .95), 3: ('pickup', '#b0aa9a', .75)}}
for n, S in SET.items():
    j = json.load(open(F % n)); A = j['props']['covered_car']['at']; P = j.setdefault('parts', {}); R = []
    for i, (k, c, w) in S.items(): m = A[i * 16:i * 16 + 16]; R.append([round(m[12], 3), round(m[14], 3), round(math.atan2(m[8], m[10]), 4), k, c, w])
    P['rigs'] = R; P['hide'] = {**P.get('hide', {}), 'covered_car': list(S)}; json.dump(j, open(F % n, 'w'), separators=(',', ':')); print(n, R)
