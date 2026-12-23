"""python clips.py 출력.json : 모든 동작을 한 묶음으로 저장한다. 사람 모양 인물은 모두 같은 몸(VRoid)을 쓰므로 한 벌이면 된다.
ADV: 가져온 동작 JSON(Quaternius, CC0) / CMU: 사람 동작 녹화(CMU Mocap, dm_control 판)"""
import sys, os, rig, moves, moves2, anime, forge, mocap
DROP = {'atk1_', 'roll_'}


def build():
    src = rig.Source(os.environ['ADV']); arr, meta = {}, {}; r = anime.load('c', 1.80)[0]; C = {**moves.hero(r, src), **moves.foe(r), **mocap.walks(r), **moves2.hero(r), **moves2.foe(r)}
    for n, (c, info) in C.items(): q, g, _ = rig.pack_clip(c); arr['q_' + n] = q.reshape(len(q), -1); arr['h_' + n] = g; meta[n] = info
    return arr, meta


if __name__ == '__main__':
    arr, meta = build(); print(len(meta), '동작', forge.save(sys.argv[1], dict(clips=meta), arr) // 1024, 'KB')
