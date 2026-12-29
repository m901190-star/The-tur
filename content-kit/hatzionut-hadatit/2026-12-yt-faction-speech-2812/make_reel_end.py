"""Reel: end of the faction statement 28.12.2026, from 'אלימות היא כרסום יסודות הדמוקרטיה' (260.2) to 'תודה רבה' (end).
Same 9:16 crop as make_vertical.py; noise reduction + loudnorm only."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
A, B = 259.95, 326.7
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(A), '-to', str(B), '-i', HERE + '/src/speech.mp4',
  '-vf', 'crop=608:1080:576:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,setsar=1,format=yuv420p,fade=t=out:st=%.2f:d=0.4' % (B - A - 0.4),
  '-af', 'highpass=f=70,afftdn=nf=-28,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.05,afade=t=out:st=%.2f:d=0.4' % (B - A - 0.4), '-ar', '48000',
  '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
  HERE + '/out/reel-end-mayim-rabim.mp4'], check=True)
print('ok', B - A)
# raw 16:9: ffmpeg -ss 259.95 -t 66.75, audio cleanup only -> out/reel-end-mayim-rabim-raw.mp4
