"""Vertical (9:16) full faction statement 28.12.2026 for Reels: static crop around the podium, noise reduction + loudnorm only."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
X0 = 576   # face ranges x 680-1020 in the source; 608-px crop centred at 880
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', HERE + '/src/speech.mp4',
  '-vf', f'crop=608:1080:{X0}:0,scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,setsar=1,format=yuv420p',
  '-af', 'highpass=f=70,afftdn=nf=-28,loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000',
  '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
  HERE + '/out/faction-statement-28-12-vertical.mp4'], check=True)
print('ok')
