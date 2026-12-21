# Points 2 and 3 widened ~10 s at each edge on full-sentence boundaries (Bezalel wanted what he said before/after).
# Point 3 part 2 now opens on the interviewer's question (888.8) so the answer 'כן, חד משמעית' has its context.
import subprocess, os
SRC = 'src/full.mp4'; OUT = 'out/points'
POINTS = {
  '2-murkavut-lo-bilbul-ext':   [(203.1, 264.7), (267.5, 288.7)],   # 'ויש לנו הזדמנות...' -> '...צריך להחליף אותו.'
  '3-gvulot-hamecha-golan-ext': [(691.8, 747.3), (888.5, 968.4)],   # 'ועוד דבר, יש לנו הזדמנות גדולה...' / question -> '...בתקופה הקרובה.'
}
os.makedirs(OUT, exist_ok=True)
for name, parts in POINTS.items():
    args, fc, n = [], '', len(parts)
    for i, (a, b) in enumerate(parts):
        d = b - a
        args += ['-ss', str(a), '-t', f'{d:.2f}', '-i', SRC]
        fc += f"[{i}:a]afade=t=in:d=0.05,afade=t=out:st={d-0.08:.2f}:d=0.08[a{i}];"
    fc += ''.join(f'[{i}:v][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[v][a]'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-threads', '2', *args, '-filter_complex', fc,
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'fast',
                    '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                    f'{OUT}/smotrich-naharia-point-{name}.mp4'], check=True)
    print(name, round(sum(b - a for a, b in parts), 1), 's', flush=True)
