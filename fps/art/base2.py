# 효과음 도구: 저장소의 art/sounds.py 에 있는 도구(진짜 총 녹음, 방 울림, 두껍게 하기)를 그대로 불러 쓴다
import os,sys
S='/tmp/claude-0/s/027124233555/scratchpad'; os.environ.update(FXSRC=S+'/snd43/npm/game-sound-effects-0.2.5/package/public/sounds',MXSRC=S+'/snd43/npm/sfx-0.7.0/package/sounds',VOX='')
WT='/home/user/claude-usage-meter/.claude/worktrees/agent-a1310e8a69b74c525/fps'; _a=sys.argv; sys.argv=['x',S+'/aud90/fxtmp']; __file__=WT+'/art/sounds.py'
exec(compile(open(__file__).read().split("if __name__ == '__main__':")[0],__file__,'exec')); sys.argv=_a
