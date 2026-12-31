"""Equalizer bars (mirrored, centre-out) from the audio, 30 fps raw RGBA to stdout. usage: bars.py ss t"""
import sys, subprocess, numpy as np
SS, T = float(sys.argv[1]), float(sys.argv[2]); FPS, SR = 30, 16000
BW, BH, N, GAP = 1400, 180, 48, 10
a = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(SS), '-t', str(T), '-i', 'src/audio.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(a, np.float32); hop = SR // FPS; nf = len(x) // hop
win = np.hanning(1024).astype(np.float32); xp = np.pad(x, (512, 512 + 1024))
edges = np.geomspace(220, 3200, N // 2 + 1); fr = np.fft.rfftfreq(1024, 1 / SR)
idx = [(np.searchsorted(fr, edges[i]), max(np.searchsorted(fr, edges[i]) + 1, np.searchsorted(fr, edges[i + 1]))) for i in range(N // 2)]
L = np.zeros((nf, N // 2), np.float32)
for f in range(nf):
    s = np.abs(np.fft.rfft(xp[f * hop: f * hop + 1024] * win))
    L[f] = [s[a:b].mean() for a, b in idx]
L = np.log1p(L * 4); lo = np.percentile(L, 25, axis=0); ref = np.percentile(L, 99, axis=0) + 1e-6; L = np.clip((L - lo) / (ref - lo), 0, 1) ** 1.3
sm = np.zeros(N // 2, np.float32); col = np.array([111, 180, 189, 255], np.uint8)
bw = (BW - GAP * (N - 1)) / N; out = sys.stdout.buffer
for f in range(nf):
    sm = np.maximum(L[f], sm * 0.82)
    v = np.concatenate([sm[::-1], sm])   # mirrored: low freqs in the centre
    img = np.zeros((BH, BW, 4), np.uint8)
    for i in range(N):
        h = max(6, int(v[i] * BH)); x0 = int(i * (bw + GAP)); y0 = (BH - h) // 2
        img[y0:y0 + h, x0:int(x0 + bw)] = col
    out.write(img.tobytes())
