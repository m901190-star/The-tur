"""After-Effects-style pass on src/v.mp4 (Smotrich reply video, 64.8 s). No subtitles.
- 0-5.4 s: torn paper sticker of the opposition's finance-minister pick (her own clip frame, bg removed) bottom-left.
- B&W clips (5.6-9.77, 13.83-22.57, 36.4-43.47): glitch-in on the cut, grain, scanlines, vignette.
- Back to Smotrich: zoom punch. Punch-ins at 22.8 / 43.3 / 59.0 / 62.3 (also hides the 60.27 jump cut).
- 'נתנו אותם ב-24/25/26' (28.1/29.4/30.7): year stickers with a red check pop in.
- SFX: whoosh on sticker/glitches, pop on year stickers, low under the voice. Voice untouched.
Output 1080x1920 out/finance-reply-fx.mp4"""
import os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/work'
FW, FH, FPS = 1080, 1920, 30; DUR = 64.7666
BW = [(5.6, 9.77), (13.83, 22.57), (36.4, 43.47)]
CUT_BW = [s for s, _ in BW]; CUT_COL = [e for _, e in BW]
PUNCH = [(22.85, 24.4, 1.10), (43.3, 46.2, 1.09), (59.0, 60.25, 1.10), (60.27, 62.25, 1.04), (62.28, 64.77, 1.14)]
YEARS = [(28.08, '2024'), (29.38, '2025'), (30.68, '2026')]; YEARS_OUT = 31.4
NIGHT, RED = (10, 26, 30), (200, 32, 40)
rng = np.random.default_rng(7)
def ease_out_back(x, s=1.9): x -= 1; return x * x * ((s + 1) * x + s) + 1
def ease_out(x): return 1 - (1 - x) ** 3
def clamp(x): return max(0.0, min(1.0, x))
# ---------- sticker ----------
def make_sticker():
    cut = Image.open(H + '/her_cut.png').convert('RGBA'); s = 560 / cut.width
    cut = cut.resize((560, int(cut.height * s)), Image.LANCZOS)
    pad = 40; cv = Image.new('RGBA', (cut.width + 2 * pad, cut.height + 2 * pad), (0, 0, 0, 0)); cv.paste(cut, (pad, pad), cut)
    a = cv.split()[3].point(lambda v: 255 if v > 90 else 0)
    border = a.filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255 if v > 120 else 0)
    # torn bottom edge
    w, h = cv.size; tear = Image.new('L', (w, h), 255); d = ImageDraw.Draw(tear)
    y0 = int(h * 0.80); pts = [(0, y0)]; x = 0
    while x < w: x += rng.integers(6, 16); pts.append((x, y0 + int(rng.normal(0, 9)) + int(18 * math.sin(x / 55))))
    pts += [(w, h), (0, h)]; d.polygon(pts, fill=0)
    border = ImageChops.multiply(border, tear)
    paper = Image.new('RGBA', (w, h), (250, 248, 242, 255)); paper.putalpha(border)
    photo = cv.copy(); photo.putalpha(ImageChops.multiply(a, tear))
    # fibres along the tear
    fib = Image.new('L', (w, h), 0); df = ImageDraw.Draw(fib)
    for (x1, y1), (x2, y2) in zip(pts[:-3], pts[1:-2]): df.line((x1, y1 - 3, x2, y2 - 3), fill=255, width=5)
    fib = ImageChops.multiply(fib.filter(ImageFilter.GaussianBlur(1)), border)
    st = Image.alpha_composite(paper, photo); white = Image.new('RGBA', (w, h), (255, 255, 255, 255)); white.putalpha(fib.point(lambda v: v * 0.8))
    st = Image.alpha_composite(st, white)
    # tape
    tape = Image.new('RGBA', (170, 52), (235, 228, 200, 170)); tape = tape.rotate(-14, expand=True, resample=Image.BICUBIC)
    top = border.getbbox()[1]; st.alpha_composite(tape, (w // 2 - 90, max(0, top - 22)))
    return st
STICKER = make_sticker()
def shadowed(img, off=(10, 14), blur=12, op=110):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(img.split()[3].point(lambda v: v * op // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); big = Image.new('RGBA', (img.width + 60, img.height + 60), (0, 0, 0, 0))
    big.alpha_composite(sh, (30 + off[0], 30 + off[1])); big.alpha_composite(img, (30, 30)); return big
STICKER_S = shadowed(STICKER)
def year_sticker(txt):
    f = ImageFont.truetype(H + '/../../fonts/Heebo-Black.ttf', 92); im = Image.new('RGBA', (330, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, 324, 144), 26, fill=(250, 248, 242, 255))
    d.text((128, 76), txt, font=f, fill=NIGHT, anchor='mm')
    d.ellipse((240, 40, 310, 110), fill=RED); d.line((258, 76, 271, 90, 294, 60), fill='white', width=10, joint='curve')
    return shadowed(im, (6, 8), 8, 120)
YS = {t: year_sticker(t) for _, t in YEARS}
# ---------- per-frame fx ----------
yy, xx = np.mgrid[0:FH, 0:FW]
VIG = (1 - 0.55 * (((xx - FW / 2) / (FW / 1.6)) ** 2 + ((yy - FH / 2) / (FH / 1.5)) ** 2)).clip(0.35, 1)[..., None].astype(np.float32)
SCAN = (1 - 0.06 * (yy % 4 < 2))[..., None].astype(np.float32)
def in_bw(t): return any(s <= t < e for s, e in BW)
def zoom(arr, z, cx=FW / 2, cy=FH * 0.42, dx=0, dy=0):
    if abs(z - 1) < 1e-3 and dx == 0 and dy == 0: return arr
    im = Image.fromarray(arr); w, h = FW / z, FH / z; x0 = cx - w / 2 + dx; y0 = cy - h / 2 + dy
    x0 = min(max(0, x0), FW - w); y0 = min(max(0, y0), FH - h)
    return np.asarray(im.transform((FW, FH), Image.EXTENT, (x0, y0, x0 + w, y0 + h), Image.BICUBIC))
def frame_fx(arr, t, n):
    z = 1.0; dx = dy = 0
    for c in CUT_COL:
        if c <= t < c + 0.35: z = max(z, 1.0 + 0.14 * (1 - ease_out((t - c) / 0.35)))
    for s, e, zz in PUNCH:
        if s <= t < e:
            k = ease_out(clamp((t - s) / 0.22)); z = max(z, 1 + (zz - 1) * k)
    if 62.3 <= t < 62.6: dx, dy = rng.normal(0, 7), rng.normal(0, 7)
    arr = zoom(arr, z, dx=dx, dy=dy)
    f = arr.astype(np.float32)
    if in_bw(t):
        f = f * VIG * SCAN + rng.normal(0, 9, (FH // 2, FW // 2, 1)).repeat(2, 0).repeat(2, 1)
    else:
        f = f + rng.normal(0, 3.5, (FH // 2, FW // 2, 1)).repeat(2, 0).repeat(2, 1)
    for c in CUT_BW + [0.0]:
        if c <= t < c + 0.27:
            k = 1 - (t - c) / 0.27; sh = int(26 * k)
            g = f.copy(); f[..., 0] = np.roll(g[..., 0], sh, 1); f[..., 2] = np.roll(g[..., 2], -sh, 1)
            for _ in range(int(6 * k) + 1):
                y = rng.integers(0, FH - 80); hgt = rng.integers(20, 90); f[y:y + hgt] = np.roll(f[y:y + hgt], int(rng.integers(-70, 70) * k), 1)
            if t - c < 0.05: f = f * 0.4 + 255 * 0.6
    img = Image.fromarray(f.clip(0, 255).astype(np.uint8)).convert('RGBA')
    # sticker 0.15-5.4
    if 0.15 <= t < 5.45:
        p = clamp((t - 0.15) / 0.45); sc = 0.15 + 0.85 * ease_out_back(p) if p < 1 else 1.0
        out = clamp((t - 5.1) / 0.3); sc *= (1 - 0.9 * ease_out(out))
        ang = -7 + 2.2 * math.sin(t * 2.1) + 25 * (1 - ease_out(p))
        s = STICKER_S.resize((max(1, int(STICKER_S.width * sc)), max(1, int(STICKER_S.height * sc))), Image.BICUBIC).rotate(ang, expand=True, resample=Image.BICUBIC)
        cx, cy = 330, 1580 + 6 * math.sin(t * 1.7) + 900 * ease_out(out) ** 2
        img.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
    # year stickers
    for i, (ts, txt) in enumerate(YEARS):
        if ts <= t < YEARS_OUT + 0.4:
            p = clamp((t - ts) / 0.3); sc = 0.2 + 0.8 * ease_out_back(p) if p < 1 else 1.0
            o = clamp((t - YEARS_OUT - i * 0.06) / 0.3); sc *= 1 - ease_out(o)
            if sc <= 0.02: continue
            s = YS[txt]; s = s.resize((max(1, int(s.width * sc)), max(1, int(s.height * sc))), Image.BICUBIC).rotate([-6, 4, -3][i], expand=True, resample=Image.BICUBIC)
            cx, cy = 790 + [0, -30, 10][i], 1250 + i * 185
            img.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))
    return np.asarray(img.convert('RGB'))
# ---------- render ----------
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', H + '/src/v.mp4', '-vf', f'scale={FW}:{FH}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{FW}x{FH}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', W + '/video.mp4'], stdin=subprocess.PIPE)
n = 0; sz = FW * FH * 3
while True:
    b = dec.stdout.read(sz)
    if len(b) < sz: break
    enc.stdin.write(frame_fx(np.frombuffer(b, np.uint8).reshape(FH, FW, 3), n / FPS, n).tobytes()); n += 1
enc.stdin.close(); enc.wait(); dec.wait()
# ---------- sfx ----------
SR = 48000; L = int((DUR + 1) * SR); fx = np.zeros(L, np.float32)
def whoosh(at, d=0.45, g=0.22):
    k = int(d * SR); x = rng.normal(0, 1, k).astype(np.float32); env = np.sin(np.linspace(0, np.pi, k)) ** 2
    y = np.convolve(x, np.ones(25) / 25, 'same') * env; i = int(at * SR); fx[i:i + k] += g * y[:L - i] / (np.abs(y).max() + 1e-6)
def pop(at, g=0.25):
    k = int(0.12 * SR); tt = np.arange(k) / SR; y = np.sin(2 * np.pi * (900 - 2500 * tt) * tt) * np.exp(-tt * 40)
    i = int(at * SR); fx[i:i + k] += g * y
whoosh(0.05); [whoosh(c - 0.15, 0.4, 0.18) for c in CUT_BW]; [whoosh(c - 0.1, 0.3, 0.12) for c in CUT_COL]; whoosh(5.05, 0.35, 0.14)
[pop(ts) for ts, _ in YEARS]; whoosh(YEARS_OUT - 0.05, 0.35, 0.14)
fx.tofile(W + '/sfx.f32')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', W + '/video.mp4', '-i', H + '/src/v.mp4', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', W + '/sfx.f32',
    '-filter_complex', '[1:a]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[v];[2:a]aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:64.77[s];[v][s]amix=inputs=2:normalize=0:duration=longest,alimiter=limit=0.89,atrim=0:64.77[a]',
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', H + '/out/finance-reply-fx.mp4'], check=True)
print('ok', n)
