"""잉크 용: 쇠뱀의 몸을 먹물과 낱장으로 다시 입힌다. python wyrm.py 출력폴더"""
import sys, snake, forge
snake.C.update(top='#08080c', mid='#0c0c12', stripe='#2a2622', belly='#101016', horn='#d8ccb0', lamp='#ff2a2a', win='#ff3a2a'); sv = forge.save
forge.save = lambda p, *a: sv(p.replace('serpent', 'wyrm'), *a); snake.forge.save = forge.save; snake.build(sys.argv[1])
