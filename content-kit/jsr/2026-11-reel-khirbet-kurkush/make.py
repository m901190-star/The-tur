"""JSR reel: Khirbet Kurkush + Elazar tomb vandalism. Built to the client's recorded narration (HE / EN) per the JSR spec:
full-screen visuals, blue title bar (bottom at 1480), JSR+ logo centred at y=1665 (w=390), blue caption box 40px above the bar.
Fonts: Almoni UltraBold isn't available here -> Heebo Black stand-in for Hebrew; Oswald Medium for English.
usage: python3 make.py he|en"""
import os, sys, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..'); S = HERE + '/src/'
LANG = sys.argv[1] if len(sys.argv) > 1 else 'he'
W, H, FPS = 1080, 1920, 30
BLUE, GOLD_D, GOLD_L, DARK, CREDIT = (47, 77, 114), (150, 114, 45), (204, 193, 139), (16, 26, 42), (214, 206, 170)
FONT = KIT + ('/fonts/Heebo-Black.ttf' if LANG == 'he' else '/fonts/Oswald-Medium.ttf')
def F(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
DIR = 'rtl' if LANG == 'he' else 'ltr'
def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def eio(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)

VO = (HERE + '/vo_moshe/vo_moshe_he.mp3') if LANG == 'he' else S + 'אודיו/קריינות אנגלית.mp3'   # HE: Moshe's cloned voice
WORDS = json.load(open(HERE + ('/words_he_moshe.json' if LANG == 'he' else '/words_en.json')))['words']
WORDS = [w for w in WORDS if w.get('type', 'word') == 'word']
# caption chunks: (first word idx, last word idx, text) — text spelled correctly by hand
if LANG == 'he':
    CH = [(0, 2, 'כתובות בערבית וזבל'), (3, 5, 'בתוך קברים יהודיים'), (6, 8, 'מימי בית שני'), (9, 11, 'זו חורבת כורכוש'), (12, 12, 'בשומרון'),
          (13, 15, 'אתר קבורה שחצבו'), (16, 17, 'משפחות יהודיות'), (18, 20, 'לפני אלפיים שנה'), (21, 23, 'יום קודם לכן'),
          (24, 26, 'ערבים מעוורתא השחיתו'), (27, 29, 'את קבר אלעזר'), (30, 32, 'בן אהרן הכהן'), (33, 34, 'בפעם השנייה'), (35, 36, 'בתוך חודש'),
          (37, 39, 'וריססו על הקירות'), (40, 40, '״חמאס״'), (41, 44, 'גם קבר שבעים הזקנים'), (45, 46, 'הסמוך הושחת'),
          (47, 49, 'זה ניסיון למחוק'), (50, 52, 'את ההיסטוריה היהודית'), (53, 54, 'בלתי נסבל')]
    TITLE = ['ניסיון למחוק היסטוריה']
    LOC = 'חורבת כורכוש, שומרון'; LOC2 = 'קבר אלעזר, עוורתא'; LOC3 = 'קבר שבעים הזקנים'
    VCRED = 'צילום: אלישע ירד'
else:
    CH = [(0, 3, 'ARABIC GRAFFITI AND TRASH'), (4, 6, 'INSIDE JEWISH TOMBS'), (7, 11, 'FROM THE SECOND TEMPLE PERIOD'),
          (12, 15, 'THIS IS KHIRBET KURKUSH'), (16, 17, 'IN SAMARIA'), (18, 20, 'A BURIAL SITE'), (21, 24, 'CARVED BY JEWISH FAMILIES'),
          (25, 28, '2,000 YEARS AGO'), (29, 31, 'ONE DAY EARLIER'), (32, 34, 'ARABS FROM AWARTA'), (35, 39, "VANDALIZED ELAZAR'S TOMB"),
          (40, 45, 'SON OF AARON THE HIGH PRIEST'), (46, 49, 'FOR THE SECOND TIME'), (50, 52, 'IN A MONTH'), (53, 54, 'SPRAYING “HAMAS”'),
          (55, 57, 'ON ITS WALLS'), (58, 60, 'THE NEARBY TOMB'), (61, 64, 'OF THE SEVENTY ELDERS'), (65, 67, 'WAS DEFACED TOO'),
          (68, 71, 'THIS IS AN ATTEMPT'), (72, 75, 'TO ERASE JEWISH HISTORY'), (76, 76, 'UNACCEPTABLE')]
    TITLE = ['AN ATTEMPT TO ERASE HISTORY']
    LOC = 'KHIRBET KURKUSH · SAMARIA'; LOC2 = "ELAZAR'S TOMB · AWARTA"; LOC3 = 'TOMB OF THE SEVENTY ELDERS'
    VCRED = 'VIDEO: ELISHA YERED'
CAPS = [(WORDS[a]['start'], WORDS[b]['end'], t) for a, b, t in CH]
def wt(i): return WORDS[i]['start']
# section starts from the narration
if LANG == 'he': T_SITE, T_ELAZ, T_HAMAS, T_70, T_END, VO_END = wt(9), wt(21), wt(40), wt(41), wt(47), WORDS[-1]['end']
else:
    idx = {w['text'].strip('.,'): k for k, w in reversed(list(enumerate(WORDS)))}
    T_SITE = WORDS[12]['start']; T_ELAZ = WORDS[29]['start']; T_HAMAS = WORDS[53]['start']
    T_70 = WORDS[58]['start']; T_END = WORDS[68]['start']; VO_END = WORDS[-1]['end']
LEAD = 0.5
TOTAL = LEAD + VO_END + 2.6

# ---------------- visuals ----------------
def photo(name):
    im = Image.open(S + 'תמונות/' + name).convert('RGB')
    return ImageEnhance.Contrast(im).enhance(1.06)
P1, P2, P3, P4 = [photo(f'חורבת כורכוש - חיתוך {k}.png') for k in (1, 2, 3, 4)]
PCOL = photo("חורבת כורכוש - קולאז'.jpg"); PHAM = photo('קבר אלעזר - חמאס.jpg'); PSIDE = photo('קבר אלעזר - צד.jpg'); P70 = photo('קבר שבעים הזקנים.jpg')
VID = S + 'סרטונים/קבר אלעזר - אלישע ירד.mp4'
def kb(img, w, h, p, z0=1.0, z1=1.1, fx=.5, fy=.5):
    z = z0 + (z1 - z0) * eio(p); iw, ih = img.size; ar = w / h
    cw = min(iw, ih * ar) / z; ch = cw / ar
    x0 = min(max(0, fx * iw - cw / 2), iw - cw); y0 = min(max(0, fy * ih - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
BLURCACHE = {}
def framed(img, p, z0=1.0, z1=1.12, fx=.5, fy=.5):
    """small/landscape photo: blurred full-bleed backdrop + sharp image across the width, slow push"""
    key = id(img)
    if key not in BLURCACHE:
        b = ImageOps.fit(img, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BICUBIC)
        BLURCACHE[key] = Image.blend(b, Image.new('RGB', (W, H), DARK), .45)
    im = BLURCACHE[key].copy()
    ph = kb(img, W, 1500, p, z0, z1, fx, fy)          # fill from the top edge down to the title bar (no band at the top)
    im.paste(ph, (0, 0)); return im
def full(img, p, z0=1.0, z1=1.1, fx=.5, fy=.5): return kb(img, W, H, p, z0, z1, fx, fy)
VCACHE = {}
def vid_frame(t):
    i = int(t * 30)
    if i not in VCACHE:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{i / 30:.3f}', '-i', VID, '-frames:v', '1', '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        VCACHE[i] = Image.frombytes('RGB', (W, H), b) if len(b) == W * H * 3 else VCACHE.get(i - 1)
    return VCACHE[i]
def T(x): return LEAD + x
SCENES = []   # (start, end, fn(local_t, dur) -> RGB image, location label, credit)
a0, a1 = 0, T((WORDS[3]['start'] + 0.0))
SCENES += [(0, a1, lambda t, d: framed(P1, t / d, 1.0, 1.15, .5, .6), None, None),
           (a1, T(T_SITE), lambda t, d: framed(P2, t / d, 1.05, 1.18, .45, .5), None, None)]
mid = T((T_SITE + T_ELAZ) / 2)
SCENES += [(T(T_SITE), mid, lambda t, d: framed(P3, t / d, 1.0, 1.12), LOC, None),
           (mid, T(T_ELAZ), lambda t, d: framed(P4, t / d, 1.0, 1.14, .5, .45), LOC, None)]
SCENES += [(T(T_ELAZ), T(T_HAMAS) - .1, lambda t, d: vid_frame(min(t, 16.3)), LOC2, VCRED),
           (T(T_HAMAS) - .1, T(T_70), lambda t, d: full(PHAM, t / d, 1.0, 1.1, .5, .35), LOC2, None)]
SCENES += [(T(T_70), T(T_END), lambda t, d: full(P70, t / d, 1.04, 1.14, .5, .4), LOC3, None)]
SCENES += [(T(T_END), TOTAL, lambda t, d: framed(PCOL, t / d, 1.0, 1.1), None, None)]

# ---------------- overlays (JSR spec) ----------------
LOGO = Image.open(S + ('לוגואים/logo_jsr_plus_white_he.png' if LANG == 'he' else 'לוגואים/logo_jsr_plus_white_en.png')).convert('RGBA')
LOGO = LOGO.crop(LOGO.getbbox()); LOGO = LOGO.resize((390, int(390 * LOGO.height / LOGO.width)), Image.LANCZOS)
halo = Image.new('RGBA', (LOGO.width + 120, LOGO.height + 120), (0, 0, 0, 0)); halo.paste((0, 0, 0, 255), (60, 60), LOGO.getchannel('A'))
halo = halo.filter(ImageFilter.GaussianBlur(22)); halo.putalpha(halo.getchannel('A').point(lambda v: int(v * .55)))
def title_bar():
    size = 74 if LANG == 'he' else 80
    f = F(size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    bb = d0.textbbox((0, 0), 'אבג' if LANG == 'he' else 'ABG', font=f, anchor='ls'); capH = bb[3] - bb[1]
    lines = TITLE; pad = int(.75 * capH * 1.4); lh = int(1.95 * capH)
    bh = pad * 2 + capH + lh * (len(lines) - 1)
    bar = Image.new('RGBA', (W, bh), BLUE + (255,)); d = ImageDraw.Draw(bar)
    for i, l in enumerate(lines): d.text((W // 2, pad + capH + i * lh), l, font=f, fill='white', anchor='ms', direction=DIR)
    return bar
BAR = title_bar(); BAR_Y = 1480 - BAR.height
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(BAR_Y - 200, H): sd.line((0, y, W, y), fill=DARK + (int(225 * min(1, max(0, (y - (BAR_Y - 200)) / 260))),))
def caption(text):
    size = 54 if LANG == 'he' else 44
    f = F(size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = d0.textlength(text, font=f, direction=DIR); bb = d0.textbbox((0, 0), text, font=f, anchor='ls', direction=DIR)
    th = bb[3] - bb[1]; px, py = 30, 20
    box = Image.new('RGBA', (int(tw + 2 * px), th + 2 * py), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((0, 0, box.width - 1, box.height - 1), 14, fill=BLUE + (240,))
    bd.text((box.width // 2, py - bb[1]), text, font=f, fill='white', anchor='ms', direction=DIR); return box
CAPIMG = [caption(t) for _, _, t in CAPS]
def tag(text, sub=None):
    f = F(40 if LANG == 'he' else 38); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = d0.textlength(text, font=f, direction=DIR); bb = d0.textbbox((0, 0), text, font=f, anchor='ls', direction=DIR); th = bb[3] - bb[1]
    box = Image.new('RGBA', (int(tw + 52), th + 34), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.polygon([(14, 0), (box.width, 0), (box.width - 14, box.height), (0, box.height)], fill=GOLD_L + (245,))   # gold 'roof' parallelogram
    bd.text((box.width // 2, 17 - bb[1]), text, font=f, fill=BLUE, anchor='ms', direction=DIR); return box
TAGS = {}
def cred(text):
    f = F(26 if LANG == 'he' else 24); l = Image.new('RGBA', (W, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
    x = W - 40 if LANG == 'he' else 40
    d.text((x, 30), text, font=f, fill=CREDIT + (230,), anchor='rm' if LANG == 'he' else 'lm', direction=DIR); return l

def frame(t):
    sc = [s for s in SCENES if s[0] <= t < s[1]] or [SCENES[-1]]
    s0, s1, fn, loc, cr = sc[0]
    im = fn(t - s0, s1 - s0).convert('RGBA')
    # crossfade into next scene (0.25s)
    nxt = [s for s in SCENES if s[0] == s1]
    if nxt and t > s1 - .25:
        n = nxt[0]; im = Image.blend(im, n[2](0, n[1] - n[0]).convert('RGBA'), eio((t - (s1 - .25)) / .25))
    im.alpha_composite(SHADE)
    if loc:
        if loc not in TAGS: TAGS[loc] = tag(loc)
        g = TAGS[loc].copy(); e = ease((t - s0) / .35); g.putalpha(g.getchannel('A').point(lambda v: int(v * e)))
        x = W - 50 - g.width if LANG == 'he' else 50
        im.alpha_composite(g, (x + int((1 - e) * (40 if LANG == 'he' else -40)), 110))
    if cr: im.alpha_composite(cred(cr), (0, BAR_Y - 230))
    im.alpha_composite(BAR, (0, BAR_Y))
    for (c0, c1, _), cimg in zip(CAPS, CAPIMG):
        c0, c1 = T(c0), T(c1) + .12
        if c0 - .05 <= t < c1:
            e = ease((t - c0 + .05) / .12); g = cimg.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e)))
            im.alpha_composite(g, ((W - g.width) // 2, BAR_Y - 40 - g.height + int((1 - e) * 14))); break
    im.alpha_composite(halo, ((W - halo.width) // 2, 1665 - halo.height // 2))
    im.alpha_composite(LOGO, ((W - LOGO.width) // 2, 1665 - LOGO.height // 2))
    if t < .3: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / .3)
    if t > TOTAL - .7: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - (TOTAL - .7)) / .7)
    return im.convert('RGB')

if os.environ.get('PREVIEW'):
    ts = [float(x) for x in os.environ['PREVIEW'].split(',')]
    ims = [frame(t).resize((360, 640)) for t in ts]; o = Image.new('RGB', (360 * len(ims), 640))
    for i, m in enumerate(ims): o.paste(m, (i * 360, 0))
    o.save(os.environ['PREVIEW_OUT']); print(CAPS[:4], round(TOTAL, 2)); raise SystemExit

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', HERE + f'/_v_{LANG}.mp4'], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
enc.stdin.close(); enc.wait()
# ---------------- audio ----------------
sr = 48000; N = int(TOTAL * sr); out = np.zeros((N, 2), np.float32)
def ld(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
v = ld(VO); v *= 10 ** ((-16 - 20 * np.log10(np.sqrt((v ** 2).mean()) + 1e-9)) / 20)
i0 = int(LEAD * sr); m = min(len(v), N - i0); out[i0:i0 + m] += v[:m]
mu = ld(S + 'אודיו/מוזיקה.wav'); mu = mu[:N] if len(mu) >= N else np.concatenate([mu, np.zeros((N - len(mu), 2), np.float32)])
mu *= 10 ** ((-16 - 20 * np.log10(np.sqrt((mu ** 2).mean()) + 1e-9)) / 20)
tt = np.arange(N) / sr; lvl = .30 * np.clip(tt / .6, 0, 1) * np.clip((TOTAL - tt) / 1.5, 0, 1)
lvl = np.where((tt > LEAD + VO_END + .2), np.maximum(lvl, .5 * np.clip((TOTAL - tt) / 1.5, 0, 1)), lvl)   # music rises at the end
out += mu * lvl[:, None]
out *= 10 ** ((-15 - 20 * np.log10(np.sqrt((out ** 2).mean()) + 1e-9)) / 20)
pk = np.abs(out); ov = pk > .9; out[ov] = np.sign(out[ov]) * (.9 + .09 * np.tanh((pk[ov] - .9) / .09))
out.tofile(HERE + f'/_a_{LANG}.raw')
final = HERE + f'/jsr-khirbet-kurkush-{LANG}.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + f'/_v_{LANG}.mp4', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', HERE + f'/_a_{LANG}.raw',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', final], check=True)
os.remove(HERE + f'/_v_{LANG}.mp4'); os.remove(HERE + f'/_a_{LANG}.raw'); print('done', LANG, round(TOTAL, 2))
