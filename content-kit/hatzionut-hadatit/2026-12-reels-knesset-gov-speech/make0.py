"""Reel 0: the opening 'תודה על העבר' part (speech start -> 79.47, where reel 1 starts).
Same locked 9:16 crop as reels 1-5; the opening wide plenum shot (until the broadcast cut at 14.88) is cropped on the podium."""
import subprocess, numpy as np
from make import HERE, SRC, CW, CH, FPS, W0, track, frames, snap
T0, T1, CUT, WIDE_X = 6.3, snap(80), 14.88, 760
xs = track(CUT, T1); lo, hi = np.percentile(xs, [2, 98]); XS = float(np.clip((lo + hi) / 2, CW / 2, W0 - CW / 2))
out = f'{HERE}/smotrich-knesset-reel-0.mp4'; n = int(round((T1 - T0) * FPS))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-',
    '-ss', str(T0), '-t', str(T1 - T0), '-i', SRC, '-map', '0:v', '-map', '1:a',
    '-vf', 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,format=yuv420p', '-c:v', 'libx264', '-crf', '23', '-preset', 'medium',
    '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={T1 - T0 - 0.3:.2f}:d=0.3', '-c:a', 'aac', '-b:a', '192k',
    '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
for j, im in enumerate(frames(T0, T1)):
    if j >= n: break
    x = WIDE_X if T0 + j / FPS < CUT else XS
    x0 = int(round(x - CW / 2)); enc.stdin.write(np.ascontiguousarray(im[0:CH, x0:x0 + CW]).tobytes())
enc.stdin.close(); enc.wait(); print('reel 0', T0, T1, XS)
