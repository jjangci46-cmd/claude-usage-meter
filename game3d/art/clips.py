"""python clips.py 출력.json : 모든 동작을 한 묶음으로 저장한다. ADV는 가져온 동작 JSON."""
import sys, os, rig, moves, people, forge


def build():
    r, *_ = people.body(); src = rig.Source(os.environ['ADV']); C = {**moves.hero(r, src), **moves.foe(r)}; arr, meta = {}, {}
    for n, (c, info) in C.items(): q, h, _ = rig.pack_clip(c); arr['q_' + n] = q.reshape(len(q), -1); arr['h_' + n] = h; meta[n] = info
    return r, arr, meta


if __name__ == '__main__':
    r, arr, meta = build(); print(len(meta), '동작', forge.save(sys.argv[1], dict(clips=meta, rest=[[round(float(x), 5) for x in p] for p in r.J]), arr) // 1024, 'KB')
