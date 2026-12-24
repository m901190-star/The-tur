"""Bezalel Smotrich (personal accounts): atmosphere reel from the Asara BeTevet prayer gathering at the Kotel, 20.12.
Opens on the Torah lifting (3878), then the Wall, shofar, rabbis, crowd. Visuals + natural sound only: no music (user adds it),
no text, no party logo."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/'; WK = HERE + '/work/seg/'; OUT = HERE + '/out/'
os.makedirs(WK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
SEG = [(3878, 0.0, 4.4),   # Torah lifting
       (3875, 0.0, 4.6),   # the Wall, wide
       (3894, 1.0, 5.6),   # shofar blast
       (3892, 0.3, 3.6),
       (3877, 0.3, 4.3),
       (3897, 1.5, 5.3),
       (3893, 0.0, 3.6),   # shofar
       (3882, 2.0, 5.6),
       (3909, 0.5, 5.0),   # pan along the Wall
       (3903, 3.0, 6.8),
       (3901, 3.0, 6.8),   # shofar raised over the rabbis
       (3896, 0.0, 3.0),
       (3915, 0.5, 4.5),
       (3899, 0.0, 5.0),   # wide pan
       (3905, 7.5, 13.0)]  # dusk at the Wall
def run(c): r = subprocess.run(c, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); assert r.returncode == 0, r.stderr[-1500:]
def aac(f):
    s = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index,codec_name', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout.split()
    return [int(x.split(',')[0]) for x in s if x.endswith('aac')][0]
parts = []; TOT = 0
for i, (n, a, b) in enumerate(SEG):
    f = SRC + f'IMG_{n}.MOV'; d = b - a; p = WK + f'{i:02d}.mp4'; parts.append(p); TOT += d
    run(['ffmpeg', '-y', '-ss', str(a), '-t', str(d), '-i', f, '-filter_complex',
         f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,eq=contrast=1.06:saturation=1.08[v];'
         f'[0:{aac(f)}]aresample=48000,aformat=channel_layouts=stereo,highpass=f=70,loudnorm=I=-18:TP=-2,afade=t=in:d=0.12,afade=t=out:st={d - 0.15:.2f}:d=0.15[a]',
         '-map', '[v]', '-map', '[a]', '-t', str(d), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', p])
    print(i, n, round(d, 1))
open(HERE + '/work/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', HERE + '/work/list.txt', '-filter_complex',
     f'[0:v]fade=t=out:st={TOT - 0.8:.2f}:d=0.8[v];[0:a]afade=t=out:st={TOT - 1.2:.2f}:d=1.2,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]',
     '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M',
     '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT + 'smotrich-kotel-asara-betevet-no-music.mp4'])
print('done', round(TOT, 1))

# music version: chorus of 'שערי שמיים פתח' (user's file, work/music/song.m4a) on top; prayers very low, shofar blasts a bit higher
SONG, M0 = HERE + '/work/music/song.m4a', 198.3        # the last big chorus: 'שערי שמיים פתח' sung at 199.2
SHOFAR = {3894, 3893, 3901}
g, t = [], 0.0
for n, a, b in SEG:
    g.append((t, t + b - a, 0.55 if n in SHOFAR else 0.12)); t += b - a
gain = '+'.join(f"between(t,{x:.2f},{y:.2f})*{v}" for x, y, v in g)
run(['ffmpeg', '-y', '-i', OUT + 'smotrich-kotel-asara-betevet-no-music.mp4', '-ss', str(M0), '-t', f'{TOT:.2f}', '-i', SONG, '-filter_complex',
     f"[0:a]volume='{gain}':eval=frame[amb];[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2,"
     f"afade=t=in:d=0.4,afade=t=out:st={TOT - 2.5:.2f}:d=2.5[mus];"
     '[mus][amb]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]',
     '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
     OUT + 'smotrich-kotel-asara-betevet-music.mp4'])
print('music done')
