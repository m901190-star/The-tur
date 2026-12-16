"""Face track of Smotrich (5 fps) for the vertical crop. Output: track.json {t: cx_norm or null}"""
import subprocess, json, numpy as np, cv2, sys
SRC = 'src/rally.mov'; T0, T1 = float(sys.argv[1]), float(sys.argv[2]); FW, FH = 960, 540
det = cv2.FaceDetectorYN.create('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/yunet.onnx', '', (FW, FH), .6, .3, 5000)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(T0), '-t', str(T1 - T0), '-i', SRC, '-vf', f'fps=5,scale={FW}:{FH}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
out = {}; i = 0
while True:
    b = p.stdout.read(FW * FH * 3)
    if len(b) < FW * FH * 3: break
    img = np.frombuffer(b, np.uint8).reshape(FH, FW, 3); t = round(T0 + i / 5, 2); i += 1
    _, f = det.detect(img); best = None
    if f is not None:
        for x, y, w, h, *_ in f:
            cx, cy = (x + w / 2) / FW, (y + h / 2) / FH
            if .28 < cx < .85 and cy < .55 and w > 30 and (best is None or w > best[1]): best = (cx, w)
    out[t] = round(float(best[0]), 4) if best else None
json.dump(out, open(f'track_{int(T0)}_{int(T1)}.json', 'w'))
v = [x for x in out.values() if x is not None]; print(len(out), len(v), np.percentile(v, [5, 50, 95]) if v else '')
