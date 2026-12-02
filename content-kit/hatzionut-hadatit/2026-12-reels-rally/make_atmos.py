"""RZ atmosphere reel from the right-wing rally (1.12.26): crowd shots cut on the beat (115 bpm, 4 beats each),
licensed music bed (Splice, from the kit), opening title 'באנו חושך לגרש', ending on Smotrich's own line
'לא יקום ולא יהיה' with his raw voice (music ducked under it)."""
import os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/rally.mov'
HAIM = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
MUS = os.path.abspath(HERE + '/../2026-11-reel-bnei-akiva-visit/music/bed_115.wav')
W, H, FPS = 1080, 1920, 30
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
BEAT = 60 / 115; D = 4 * BEAT
# client: no Ben Gvir visuals -> the broadcast's close crowd shots are out; wide broadcast shots + client's own footage/photos
U = HERE + '/src/user/'
CROWD = [('b', 17.2, .5), ('v', 'v2519.mov', .3), ('i', 'p2531.jpg', (1050, 0, 816), (1110, 140, 660)), ('v', 'v2567.mov', .2),
         ('v', 'v1.mov', 21.0), ('b', 450.0, .55), ('v', 'v2520.mov', .4), ('i', 'p2510.jpg', (500, 0, 816), (560, 160, 660)),
         ('v', 'v2519.mov', 4.6), ('v', 'v2566.mov', .3), ('i', 'p2509.jpg', (560, 0, 816), (640, 140, 660)), ('b', 99.9, .62)]
LINE = (237.15, 241.0)                                     # 'לא יקום ולא יהיה' (Scribe: 237.38-239.04) + the crowd after it
SHOTS = list(CROWD) + [('line',)]
T_LINE = len(CROWD) * D; TAIL = 1.4; TOTAL = T_LINE + (LINE[1] - LINE[0]) + TAIL
TR = {float(k): v for k, v in json.load(open(HERE + '/track_230_500.json')).items()}; KEYS = np.array(sorted(TR))
def face_cx(t):
    v = [TR[k] for k in KEYS[np.abs(KEYS - t) <= .8] if TR[k] is not None]; return float(np.median(v)) if v else .5

def text_layer(lines, sizes, y, cols=None, box=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, (l, s) in enumerate(zip(lines, sizes)):
        f = F(s)
        while d.textlength(l, font=f, direction='rtl') > W - 120: f = F(f.size - 3)
        if box:
            bb = d.textbbox((W // 2, y), l, font=f, anchor='ma', direction='rtl'); d.rectangle((bb[0] - 28, bb[1] - 18, bb[2] + 28, bb[3] + 22), fill=box)
        d.text((W // 2 + 4, y + 6), l, font=f, fill=(0, 0, 0, 170), anchor='ma', direction='rtl')
        d.text((W // 2, y), l, font=f, fill=(cols[i] if cols else 'white'), anchor='ma', direction='rtl'); y += int(f.size * 1.12)
    return im
TITLE = text_layer(['באנו חושך', 'לגרש'], [170, 170], 640)
SUB = text_layer(['הפגנת הימין מול הכנסת'], [56], 1020, [PALE])
LINE_TXT = text_layer(['״לא יקום', 'ולא יהיה״'], [150, 150], 1180, box=DEEP + (235,))
NAME = text_layer(['בצלאל סמוטריץ׳'], [52], 1590, [PALE])
END = text_layer(['באנו חושך', 'לגרש'], [170, 170], 1150)
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(H): sd.line((0, y, W, y), fill=(0, 0, 0, int(120 * (abs(y - H * .45) / (H * .55)) ** 1.6)))
def fade(layer, k):
    g = layer.copy(); g.putalpha(g.getchannel('A').point(lambda q: int(q * k))); return g

def frames(a, b):
    sf, n = int(round(a * FPS)), int(round((b - a) * FPS))
    pre = max(0, sf - 60)                                   # coarse seek 2s early, then frame-exact trim (avoids duplicated first frames)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{pre / FPS:.4f}', '-i', SRC, '-vf', f'trim=start_frame={sf - pre}:end_frame={sf - pre + n},setpts=PTS-STARTPTS', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    last = None
    for k in range(n):
        buf = p.stdout.read(1920 * 1080 * 3)
        if len(buf) == 1920 * 1080 * 3: last = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
        yield (sf + k) / FPS, last
    p.stdout.close(); p.wait()
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', HERE + '/_va.mp4'], stdin=subprocess.PIPE)
PREV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]
i = 0; last_im = None
def vframes(fn, a, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-i', U + fn, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); last = None
    for k in range(n):
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: last = Image.frombytes('RGB', (W, H), buf)
        yield last
    p.stdout.close(); p.wait()
IMGS = {}
def shot_frames(sh):
    """full-frame RGB images for one shot"""
    if sh[0] == 'line':
        for st, fr in frames(*LINE):
            c = face_cx(st); cw = 608; x0 = min(max(c * 1920 - cw / 2, 0), 1920 - cw)
            yield Image.fromarray(fr).crop((int(x0), 0, int(x0 + cw), 1080)).resize((W, H), Image.LANCZOS)
        return
    n = int(round(D * FPS))
    if sh[0] == 'b':
        for k, (st, fr) in enumerate(frames(sh[1], sh[1] + D)):
            z = 1.0 + .06 * k / n; cw, ch = 608 / z, 1080 / z; x0 = min(max(sh[2] * 1920 - cw / 2, 0), 1920 - cw); y0 = (1080 - ch) / 2
            yield Image.fromarray(fr).crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.LANCZOS)
    elif sh[0] == 'v':
        for k, im in enumerate(vframes(sh[1], sh[2], n)):
            z = 1.0 + .05 * k / n; cw, ch = W / z, H / z
            yield im.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.LANCZOS)
    else:
        if sh[1] not in IMGS: IMGS[sh[1]] = Image.open(U + sh[1]).convert('RGB')
        for k in range(n):
            e = (k / n) ** 1 ; x, y, w = [sh[2][j] + (sh[3][j] - sh[2][j]) * e for j in range(3)]
            yield IMGS[sh[1]].crop((int(x), int(y), int(x + w), int(y + w * 16 / 9))).resize((W, H), Image.LANCZOS)
for sh in SHOTS:
    for fimg in shot_frames(sh):
        t = i / FPS; i += 1
        if PREV and not any(abs(t - q) < .02 for q in PREV): continue
        im = fimg.convert('RGBA')
        im.alpha_composite(SHADE); base = im.copy()
        if t < 3.2:
            k = ease((t - .15) / .4) * (1 - ease((t - 2.8) / .4)); im.alpha_composite(fade(TITLE, k)); im.alpha_composite(fade(SUB, k))
        if T_LINE + .15 <= t:
            k = ease((t - T_LINE - .15) / .25); im.alpha_composite(fade(LINE_TXT, k)); im.alpha_composite(fade(NAME, k))
        last_im = base; enc.stdin.write(im.convert('RGB').tobytes()) if not PREV else im.convert('RGB').resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{t:.1f}.jpg')
# tail: last frame darkens into the slogan
for k in range(int(TAIL * FPS)):
    t = i / FPS; i += 1
    if PREV: continue
    e = ease(k / (TAIL * FPS * .5))
    im = Image.blend(last_im, Image.new('RGBA', (W, H), NIGHT + (255,)), .75 * e); im.alpha_composite(fade(END, e))
    enc.stdin.write(im.convert('RGB').tobytes())
enc.stdin.close(); enc.wait()
if PREV: raise SystemExit
sr = 48000; N = int(TOTAL * sr)
def ld(p, a=None, d=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', f'{a:.3f}', '-t', f'{d:.3f}'] if a is not None else []) + ['-i', p, '-vn', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
mu = ld(MUS); mu = np.concatenate([mu] * (N // len(mu) + 1))[:N]
mu *= 10 ** ((-17 - 20 * np.log10(np.sqrt((mu ** 2).mean()) + 1e-9)) / 20)
tt = np.arange(N) / sr
env = np.clip(tt / .3, 0, 1) * np.where(tt < T_LINE - .1, 1., np.where(tt < T_LINE + (LINE[1] - LINE[0]), .22, .22 + .78 * np.clip((tt - T_LINE - (LINE[1] - LINE[0])) / .4, 0, 1)))
env *= np.clip((TOTAL - tt) / 1.0, 0, 1)
out = mu * env[:, None]
v = ld(SRC, *LINE[:1], LINE[1] - LINE[0]); n = int(.03 * sr); r = np.linspace(0, 1, n)[:, None]; v[:n] *= r; v[-n:] *= r[::-1]
v *= 10 ** ((-15 - 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)) / 20)          # static gain only
i0 = int(T_LINE * sr); out[i0:i0 + len(v)] += v[:N - i0]
pk = np.abs(out).max(); out *= min(1, .89 / pk)
out.astype(np.float32).tofile(HERE + '/_aa.raw')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + '/_va.mp4', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', HERE + '/_aa.raw',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', HERE + '/rz-rally-atmosphere.mp4'], check=True)
os.remove(HERE + '/_va.mp4'); os.remove(HERE + '/_aa.raw'); print('done', round(TOTAL, 1))
