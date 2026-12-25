"""컨테이너 아래위 틀에서 검게 뜨던 틈을 덮을 자리를 적는다(js/parts.js 의 crails). cdoor.py 다음에 돌린다"""
import json; from math import cos, sin, radians
F = '/home/user/claude-usage-meter/fps/data/map/%s.json'; C = ('contain', 'containr', 'containg', 'containw')
Y = [(14, 44, 0, 0), (17.2, 44.4, 0, 0), (17.2, 44.4, 0, 1), (24.5, 42.4, 90, 0), (31.5, 42.4, 90, 0), (31.4, 42.6, 90, 1), (38.6, 45.5, 0, 0), (14, 53, 0, 0), (22, 49.6, 0, 0), (22, 49.6, 0, 1), (25.2, 50.4, 0, 0), (32.5, 50, 90, 0), (39, 54.4, 0, 0), (39, 54.4, 0, 1), (31, 56.4, 90, 0), (20, 58, 90, 0), (-22, 86.8, 0, 0)]
j = json.load(open(F % 'yard')); L = [[x, round(2.6 * z, 3), -y, r, int(x * 7 + y * 3 + z * 5) % 4] for x, y, r, z in Y]
for ax, ay, ar in ((-1.9, 16.4, 94), (22.4, 64.7, 2)):
    x, y = ax + .55 * cos(radians(ar)), ay + .55 * sin(radians(ar)); q = min(j['parts']['cdoor'], key=lambda d: (d[0] - x) ** 2 + (d[2] + y) ** 2); L.append([round(x, 3), round(q[1] - 1.285, 3), round(-y, 3), 90 + ar, q[7]])
j['parts']['crail'] = L; json.dump(j, open(F % 'yard', 'w'), separators=(',', ':')); print(L[-2:])
j = json.load(open(F % 'warehouse')); j['parts']['crail'] = [[-9.6, 0, -35.2, 0, 0], [8.2, 0, -34.0, 90, 0]]; json.dump(j, open(F % 'warehouse', 'w'), separators=(',', ':'))
