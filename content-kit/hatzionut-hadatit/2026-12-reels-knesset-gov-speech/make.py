"""5 clean vertical reels from the Knesset speech (Eisenkot-Abbas government swearing-in).
Face-following 9:16 crop above the Knesset-channel lower third; original audio, loudness normalized only.
Cut points snapped to the quietest moment within +-1.5 s of the requested time (no transcription)."""
import os, subprocess, numpy as np, cv2, sys
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/speech.mp4'
W0, H0, FPS = 1280, 720, 25
CH = 720; CW = 405  # client: zoom all the way out - full frame height (Knesset-channel lower third included; client fixes it)
DUR = 559.48
REELS = [(80, 194), (194, 240), (240, 406), (406, 480), (480, None)]

def audio(t0, t1, sr=8000):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', SRC, '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'], capture_output=True).stdout
    return np.frombuffer(a, np.int16).astype(np.float32)

def snap(t):
    a = audio(t - 1.5, t + 1.5); win = 800  # 0.1 s
    rms = [np.sqrt(np.mean(a[i:i + win] ** 2)) for i in range(0, len(a) - win, 160)]
    i = int(np.argmin(rms)); return round(t - 1.5 + (i * 160 + win / 2) / 8000, 2)

def frames(t0, t1, fps=None, scale=None):
    vf = []
    if fps: vf.append(f'fps={fps}')
    w, h = W0, H0
    if scale: vf.append(f'scale={scale[0]}:{scale[1]}'); w, h = scale
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(t1 - t0), '-i', SRC] + (['-vf', ','.join(vf)] if vf else []) + ['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE); n = w * h * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3)

def track(t0, t1):
    """speaker x = centroid of the dark hair against the light stone wall (half-res, rows 15-110, right of the flag)."""
    xs = []; last = 580.
    for im in frames(t0, t1, fps=5, scale=(640, 360)):
        hsv = cv2.cvtColor(im[15:110, 200:640], cv2.COLOR_BGR2HSV)
        m = ((hsv[:, :, 2] < 95) & ~((hsv[:, :, 0] > 95) & (hsv[:, :, 0] < 135) & (hsv[:, :, 1] > 60))).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        n, lab, st, cen = cv2.connectedComponentsWithStats(m)
        if n > 1:
            k = 1 + int(np.argmax(st[1:, 4]))
            if st[k, 4] > 150: last = (200 + cen[k][0]) * 2
        xs.append(last)
    xs = np.array(xs); k = np.exp(-np.linspace(-3, 3, 31) ** 2 / 2); k /= k.sum()  # ~1.2 s sigma
    sm = np.convolve(np.pad(xs, 15, mode='edge'), k, 'valid')
    return np.clip(sm, CW / 2, W0 - CW / 2)

def static_shots(x, tol=85, hold=int(0.4 * FPS), min_len=2 * FPS):
    """client: no camera movement. Locked-off framing; a hard cut to a new locked framing only when the head
    stays more than `tol` px off-centre for `hold` frames (and the current shot is at least `min_len` long)."""
    out = np.empty_like(x); n = len(x); c = float(np.median(x[:2 * FPS])); start = 0; off = 0
    for j in range(n):
        off = off + 1 if abs(x[j] - c) > tol else 0
        if off >= hold and j - start >= min_len:
            k = j - hold + 1; c = float(np.median(x[k:k + 2 * FPS])); out[k:j + 1] = c; start = k; off = 0
        out[j] = c
    return np.clip(out, CW / 2, W0 - CW / 2)

def make(i, t0, t1):
    out = f'{HERE}/smotrich-knesset-reel-{i}.mp4'; xs = track(t0, t1)
    n = int(round((t1 - t0) * FPS)); lo, hi = np.percentile(xs, [2, 98]); xi = np.full(n, float(np.clip((lo + hi) / 2, CW / 2, W0 - CW / 2)))  # one locked frame per reel
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{CW}x{CH}', '-r', str(FPS), '-i', '-',
        '-ss', str(t0), '-t', str(t1 - t0), '-i', SRC, '-map', '0:v', '-map', '1:a',
        '-vf', 'scale=1080:1920:flags=lanczos,unsharp=5:5:0.45,format=yuv420p', '-c:v', 'libx264', '-crf', '23', '-preset', 'medium',
        '-af', f'loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.15,afade=t=out:st={t1 - t0 - 0.3:.2f}:d=0.3', '-c:a', 'aac', '-b:a', '192k',
        '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    for j, im in enumerate(frames(t0, t1)):
        if j >= n: break
        x0 = int(round(xi[j] - CW / 2)); enc.stdin.write(np.ascontiguousarray(im[0:CH, x0:x0 + CW]).tobytes())
    enc.stdin.close(); enc.wait(); print(i, t0, t1, out, flush=True)

if __name__ == '__main__':
    cuts = sorted({snap(t) for r in REELS for t in r if t})
    sm = {t: s for t in [80, 194, 240, 406, 480] for s in [snap(t)]}
    only = [int(a) for a in sys.argv[1:]] or range(1, 6)
    for i, (a, b) in enumerate(REELS, 1):
        if i in only: make(i, sm[a], sm[b] if b else 558.3)  # reel 5 ends before the last broadcast cut (to the chair) at 558.36
