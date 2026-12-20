# 4 נקודות מרכזיות מהראיון במקור ראשון נהריה — חיתוך גולמי 16x9, בלי עיבוד קול
import subprocess, os
SRC = 'src/full.mp4'
OUT = 'out/points'
POINTS = {
  '1-shutfut-lelo-tnai':      [(572.2, 598.6), (627.8, 691.5)],
  '2-murkavut-lo-bilbul':     [(219.2, 264.7), (267.5, 276.1)],
  '3-gvulot-hamecha-golan':   [(704.4, 740.6), (895.9, 956.9)],
  '4-haredim-hapeleg-hakitzoni': [(1693.2, 1736.8), (2009.5, 2028.0)],
}
os.makedirs(OUT, exist_ok=True)
for name, parts in POINTS.items():
    args, fc, n = [], '', len(parts)
    for i, (a, b) in enumerate(parts):
        d = b - a
        args += ['-ss', str(a), '-t', f'{d:.2f}', '-i', SRC]
        fc += f"[{i}:a]afade=t=in:d=0.04,afade=t=out:st={d-0.06:.2f}:d=0.06[a{i}];"
    fc += ''.join(f'[{i}:v][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', *args, '-filter_complex', fc,
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'fast',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                    f'{OUT}/smotrich-naharia-point-{name}.mp4'], check=True)
    print(name, round(sum(b - a for a, b in parts), 1), 's', flush=True)
