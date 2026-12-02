"""RZ reels from Smotrich's speech at the right-wing rally opposite the Knesset (1.12.26).
Layout (1080x1920): teal title band (hook = his exact words) / 4:5 crop of the speech (follows his face) / name strip.
Captions = his words (Scribe timings, spelling fixed by hand). Voice: original track, static gain only, 30ms fades at cuts.
usage: python3 make_reel.py 1|2"""
import os, sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/rally.mov'
HAIM = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
W, H, FPS = 1080, 1920, 30
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
RED = (204, 34, 46)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
OFF = 235.0                                                   # words_235.json times are relative to 235s
WORDS = json.load(open(HERE + '/words_235.json'))
FIX = {'המוסכ--': None, 'התבחנה,': 'התבערה,', 'אמית.': 'אמת.', 'אליאסף': 'אליסף', 'מיהו': 'מי הם'}

REEL = sys.argv[1] if len(sys.argv) > 1 else '1'
if REEL == '1':
    SEGS = [(247.50, 284.85), (311.60, 328.10), (346.80, 399.90)]          # abs seconds
    HOOK = ['״תהיו שיקלי.', 'תהיו גיבורים.״']; HOOK_RED = 1
    OUT = HERE + '/rz-rally-reel1-tihyu-shikli.mp4'
else:
    SEGS = [(400.84, 450.90), (474.60, 494.80)]
    HOOK = ['אחיי החרדים:', '״הם לא אוהבים אתכם,', 'הם משתמשים בכם״']; HOOK_RED = 2
    OUT = HERE + '/rz-rally-reel2-haredim.mp4'

# ---------------- timeline mapping ----------------
TL = []; acc = 0.
for a, b in SEGS: TL.append((a, b, acc)); acc += b - a
TOTAL = acc
def out_t(src_t):
    for a, b, o in TL:
        if a <= src_t <= b: return o + src_t - a
    return None
# caption chunks: words inside the segments, grouped at punctuation / ~20 chars
ws = []
for w in WORDS:
    s, e = OFF + w['start'], OFF + w['end']; txt = w['text']
    if txt in FIX:
        txt = FIX[txt]
        if txt is None: continue
    os_, oe = out_t(s + .01), out_t(e - .01)
    if os_ is None or oe is None: continue
    ws.append((os_, oe, txt))
# phrases end at punctuation or a pause; long phrases are split into balanced chunks of <= ~20 chars
PH = []; cur = []
for k, (s, e, t) in enumerate(ws):
    cur.append((s, e, t)); gap = ws[k + 1][0] - e if k + 1 < len(ws) else 9
    if t[-1] in '.,?:' or gap > .45: PH.append(cur); cur = []
if cur: PH.append(cur)
CH = []
for ph in PH:
    L = len(' '.join(x[2] for x in ph)); n = max(1, -(-L // 21)); target = L / n; cur = []
    for k, x in enumerate(ph):
        cur.append(x); rest = len(ph) - k - 1
        if len(CH) < 10**6 and len(' '.join(y[2] for y in cur)) >= target * .85 and rest > 0 and len(' '.join(y[2] for y in ph[k + 1:])) >= 5:
            CH.append((cur[0][0], cur[-1][1], ' '.join(y[2] for y in cur))); cur = []
    if cur: CH.append((cur[0][0], cur[-1][1], ' '.join(y[2] for y in cur)))
CH = [(s, max(e, s + .5), t.rstrip(',')) for s, e, t in CH]

# ---------------- crop track ----------------
TR = {}
for fn in os.listdir(HERE):
    if fn.startswith('track_') and fn.endswith('.json'): TR.update({float(k): v for k, v in json.load(open(HERE + '/' + fn)).items()})
KEYS = np.array(sorted(TR))
def face_cx(t):
    near = KEYS[np.abs(KEYS - t) <= .8]; v = [TR[k] for k in near if TR[k] is not None]
    return float(np.median(v)) if v else None
VX, VY, VW, VH = 0, 380, 1080, 1350                           # video window (4:5)
CW, CHh = 864, 1080                                            # source crop (4:5 at full height)

# ---------------- static layers ----------------
def band():
    im = Image.new('RGBA', (W, H), NIGHT + (255,)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, VY), fill=DEEP); d.rectangle((0, VY - 8, W, VY), fill=LT)
    y = 70; sizes = [92] * len(HOOK)
    while True:
        f = F(sizes[0])
        if all(d.textlength(l, font=f, direction='rtl') < W - 110 for l in HOOK) and len(HOOK) * f.size * 1.05 < VY - 110: break
        sizes = [s - 3 for s in sizes]
    f = F(sizes[0]); lh = int(f.size * 1.06); y = (VY - 8 - lh * len(HOOK)) // 2 + 6
    for i, l in enumerate(HOOK):
        if i == HOOK_RED:
            bb = d.textbbox((W // 2, y), l, font=f, anchor='ma', direction='rtl')
            d.polygon([(bb[0] - 18, bb[1] - 6), (bb[2] + 16, bb[1] - 12), (bb[2] + 20, bb[3] + 10), (bb[0] - 12, bb[3] + 14)], fill=RED)
        d.text((W // 2 + 3, y + 4), l, font=f, fill=(0, 0, 0, 160), anchor='ma', direction='rtl')
        d.text((W // 2, y), l, font=f, fill='white', anchor='ma', direction='rtl'); y += lh
    # bottom strip
    y0 = VY + VH; d.rectangle((0, y0, W, H), fill=NIGHT); d.rectangle((0, y0, W, y0 + 6), fill=TEAL)
    d.text((W - 60, y0 + 50), 'בצלאל סמוטריץ׳', font=F(52), fill='white', anchor='ra', direction='rtl')
    d.text((W - 60, y0 + 118), 'בהפגנת הימין מול הכנסת', font=F(38), fill=PALE, anchor='ra', direction='rtl')
    return im
BAND = band()
WIN = Image.new('L', (W, H), 0); ImageDraw.Draw(WIN).rectangle((VX, VY, VX + VW - 1, VY + VH - 1), fill=255)
SHADE = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(VH - 420, VH): sd.line((0, y, VW, y), fill=(0, 0, 0, int(170 * ((y - (VH - 420)) / 420) ** 1.4)))
def cap_img(text):
    f = F(70); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    while d0.textlength(text, font=f, direction='rtl') > W - 120: f = F(f.size - 2)
    tw = d0.textlength(text, font=f, direction='rtl'); bb = d0.textbbox((0, 0), text, font=f, anchor='ls', direction='rtl'); th = bb[3] - bb[1]
    im = Image.new('RGBA', (int(tw + 64), th + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=DEEP + (235,))
    d.text((im.width // 2, 22 - bb[1]), text, font=f, fill='white', anchor='ms', direction='rtl'); return im
CAPS = [(s, e, cap_img(t)) for s, e, t in CH]

# ---------------- video replacements (audio stays): crowd shots with non-RZ imagery -> clean crowd shots ----------------
# 327.17-328.10 big screen with a portrait; 368.5-384.6 yellow flag with a face (client: no Ben Gvir visuals)
VREPL = [(327.17, 328.10, [(203.50, .93)]), (368.50, 384.60, [(241.20, 5.6), (449.80, 6.8), (291.90, 3.7)])]   # (alt start, alt duration)
def video_pieces(a, b):
    """split [a,b) into (vid_start, dur, fixed_cx or None) pieces, swapping the replaced ranges for clean crowd shots"""
    out, t = [], a
    for ra, rb, alts in VREPL:
        if rb <= t or ra >= b: continue
        if ra > t: out.append((t, ra - t, None))
        s0, e0 = max(ra, t), min(rb, b); lo = 0.
        for aa, dd in alts:
            x0, x1 = max(lo, s0 - ra), min(lo + dd, e0 - ra)
            if x1 > x0: out.append((aa + x0 - lo, x1 - x0, .5))
            lo += dd
        t = e0
    if t < b: out.append((t, b - t, None))
    return out
# ---------------- render ----------------
def seg_frames(a, b):
    sf, n = int(round(a * FPS)), int(round((b - a) * FPS)); pre = max(0, sf - 60)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{pre / FPS:.4f}', '-i', SRC, '-vf', f'trim=start_frame={sf - pre}:end_frame={sf - pre + n},setpts=PTS-STARTPTS', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for k in range(n):
        buf = p.stdout.read(1920 * 1080 * 3)
        if len(buf) < 1920 * 1080 * 3: break
        yield (sf + k) / FPS, np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
    p.stdout.close(); p.wait()
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '21', '-preset', 'medium', '-pix_fmt', 'yuv420p', HERE + f'/_v{REEL}.mp4'], stdin=subprocess.PIPE)
cx_s = None; i = 0
PREVIEW = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]
for a, b, o in TL:
  for va, vd, fcx in video_pieces(a, b):
    for st, fr in seg_frames(va, va + vd):
        t = i / FPS; i += 1
        if PREVIEW and not any(abs(t - p) < .02 for p in PREVIEW): continue
        c = fcx if fcx is not None else face_cx(st); c = .5 if c is None else c
        cx_s = c if cx_s is None or abs(c - cx_s) > .07 else cx_s + (c - cx_s) * .12   # follow gently, jump on cuts
        x0 = int(min(max(cx_s * 1920 - CW / 2, 0), 1920 - CW))
        v = Image.fromarray(fr[:, x0:x0 + CW]).resize((VW, VH), Image.LANCZOS).convert('RGBA'); v.alpha_composite(SHADE)
        im = BAND.copy(); im.paste(v, (VX, VY))
        for s, e, ci in CAPS:
            if s - .04 <= t < e + .1:
                g = ci.copy(); k = ease((t - s + .04) / .12); g.putalpha(g.getchannel('A').point(lambda q: int(q * k)))
                im.alpha_composite(g, ((W - g.width) // 2, VY + VH - 210 - g.height // 2 + int((1 - k) * 12))); break
        if t < .25: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / .25)
        if PREVIEW: im.convert('RGB').resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{t:.1f}.jpg'); continue
        enc.stdin.write(im.convert('RGB').tobytes())
enc.stdin.close(); enc.wait()
if PREVIEW: print('chunks', len(CH), [c[2] for c in CH][:12], round(TOTAL, 1)); raise SystemExit
# ---------------- audio: original track, static gain, short fades at the joins ----------------
sr = 48000
def ld(a, b):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', SRC, '-vn', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'],
                                        capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
parts = []
for a, b, o in TL:
    x = ld(a, b); n = int(.03 * sr); r = np.linspace(0, 1, n)[:, None]; x[:n] *= r; x[-n:] *= r[::-1]; parts.append(x)
au = np.concatenate(parts); au = au[:int(TOTAL * sr)]
pk = np.abs(au).max(); au *= min(10 ** ((-16 - 20 * np.log10(np.sqrt((au ** 2).mean()) + 1e-9)) / 20), .89 / pk)   # one static gain, no compression
au.astype(np.float32).tofile(HERE + f'/_a{REEL}.raw')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + f'/_v{REEL}.mp4', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', HERE + f'/_a{REEL}.raw',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT], check=True)
os.remove(HERE + f'/_v{REEL}.mp4'); os.remove(HERE + f'/_a{REEL}.raw'); print('done', OUT, round(TOTAL, 1), len(CH))
