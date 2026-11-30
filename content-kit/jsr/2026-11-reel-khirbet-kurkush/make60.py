"""JSR reel, 60s HISTORY version (fact-checked script v2). Temp narration = Moshe's cloned voice (vo60/s1..s6),
to be replaced by his own recording. Same JSR spec as make.py (title bar bottom 1480, JSR+ logo y=1665, caption box above bar).
History layer: pre-vandalism Commons photos of Kurkush (2015/2018), Tomb of the Kings 1898, David Roberts' siege painting,
and an animated timeline (Second Temple -> 1983 survey -> 1991 excavation -> 2026 vandalism)."""
import os, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..'); S = HERE + '/src/'; HS = S + 'history/'
W, H, FPS = 1080, 1920, 30
BLUE, GOLD_D, GOLD_L, DARK, CREDIT = (47, 77, 114), (150, 114, 45), (204, 193, 139), (16, 26, 42), (214, 206, 170)
FONT = KIT + '/fonts/Heebo-Black.ttf'
def F(s): return ImageFont.truetype(FONT, s, layout_engine=ImageFont.Layout.RAQM)
def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def eio(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)

# ---------------- narration timing ----------------
SEG = [HERE + f'/vo60/s{k}.mp3' for k in range(1, 7)]
WJ = json.load(open(HERE + '/vo60/words60.json'))
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
LEAD, GAP = 0.5, 0.55
OFF = []; o = LEAD
for p in SEG: OFF.append(o); o += dur(p) + GAP
VO_END = OFF[-1] + dur(SEG[-1]); TOTAL = VO_END + 2.8
def w(s, i, k='s'): return OFF[s] + WJ[s][i][1 if k == 's' else 2]      # absolute start/end of word i in segment s
# captions: (segment, first word, last word, text)
CH = [(0, 0, 2, 'לפני אלפיים שנה'), (0, 3, 5, 'משפחות יהודיות חצבו'), (0, 6, 8, 'כאן את קבריהן'), (0, 9, 10, 'השבוע, מישהו'), (0, 11, 13, 'החליט למחוק אותן'),
      (1, 0, 1, 'חורבת כורכוש'), (1, 2, 4, 'בדרום־מערב השומרון'), (1, 5, 9, 'מערות קבורה מימי בית שני'), (1, 10, 12, 'עם חזיתות מעוטרות'), (1, 13, 15, 'כמו בקברי ירושלים'),
      (1, 16, 18, 'לפי רוב החוקרים'), (1, 19, 20, 'כאן נקברו'), (1, 21, 23, 'משפחות יהודיות אמידות'), (1, 24, 27, 'יש אף מי שמשער'), (1, 28, 31, 'שאת הקברים חצבו אומנים'),
      (1, 32, 33, 'שברחו מירושלים'), (1, 34, 36, 'בזמן המצור הרומי'),
      (2, 0, 6, 'המקום נסקר ב־1983'), (2, 7, 12, 'נחפר ב־1991'), (2, 13, 15, 'ומהווה עדות חיה'), (2, 16, 18, 'לנוכחות יהודית בשומרון'),
      (3, 0, 0, 'ועכשיו?'), (3, 1, 5, 'כתובות בערבית על הקירות'), (3, 6, 9, 'וזבל שהושלך לתוך הקברים'), (3, 10, 12, 'זו לא שובבות'), (3, 13, 16, 'זה ניסיון מכוון למחוק'),
      (3, 17, 22, 'את העבר היהודי של הארץ הזאת'),
      (4, 0, 2, 'ולא רק כאן'), (4, 3, 7, 'קבר אלעזר בן אהרן הכהן'), (4, 8, 9, 'בעוורתא הוצת'), (4, 10, 12, 'ועל אתרים קדושים'), (4, 13, 15, 'רוססו כתובות ״חמאס״'),
      (5, 0, 2, 'מי שמצית קברים'), (5, 3, 5, 'ומרסס סמלי טרור'), (5, 6, 8, 'על אתרים קדושים'), (5, 9, 12, 'לא נלחם על אדמה'), (5, 13, 15, 'הוא נלחם בהיסטוריה'),
      (5, 16, 18, 'ואת ההיסטוריה הזאת'), (5, 19, 20, 'לא ימחקו')]
CAPS = [(w(s, a), w(s, b, 'e'), t) for s, a, b, t in CH]

# ---------------- images ----------------
def photo(p, c=1.06, g=False):
    im = Image.open(p).convert('RGB'); return ImageEnhance.Contrast(im).enhance(c)
P1, P2, P3, P4 = [photo(S + f'תמונות/חורבת כורכוש - חיתוך {k}.png') for k in (1, 2, 3, 4)]
PCOL = photo(S + "תמונות/חורבת כורכוש - קולאז'.jpg"); PHAM = photo(S + 'תמונות/קבר אלעזר - חמאס.jpg'); P70 = photo(S + 'תמונות/קבר שבעים הזקנים.jpg')
K_SITE, K_51, K_56, K_66 = photo(HS + 'h01.jpg'), photo(HS + 'h02.jpg'), photo(HS + 'h03.jpg'), photo(HS + 'h04.jpg')
KINGS = photo(HS + 'h08.jpg', 1.1); SIEGE = photo(HS + 'h09.jpg')
VID = S + 'סרטונים/קבר אלעזר - אלישע ירד.mp4'
def warm(img, k=.35):   # archival warmth for the 'two thousand years ago' opening
    a = np.asarray(img, np.float32); g = a.mean(2, keepdims=True); sep = np.concatenate([g * 1.07, g * .95, g * .78], 2)
    return Image.fromarray(np.clip(a * (1 - k) + sep * k, 0, 255).astype(np.uint8))
K_66W = warm(K_66)
def kb(img, w_, h_, p, z0=1.0, z1=1.1, fx=.5, fy=.5):
    z = z0 + (z1 - z0) * eio(p); iw, ih = img.size; ar = w_ / h_
    cw = min(iw, ih * ar) / z; ch = cw / ar
    x0 = min(max(0, fx * iw - cw / 2), iw - cw); y0 = min(max(0, fy * ih - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w_, h_), Image.LANCZOS)
BLURCACHE = {}
def framed(img, p, z0=1.0, z1=1.12, fx=.5, fy=.5):
    key = id(img)
    if key not in BLURCACHE:
        b = ImageOps.fit(img, (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BICUBIC)
        BLURCACHE[key] = Image.blend(b, Image.new('RGB', (W, H), DARK), .45)
    im = BLURCACHE[key].copy(); im.paste(kb(img, W, 1500, p, z0, z1, fx, fy), (0, 0)); return im
def full(img, p, z0=1.0, z1=1.1, fx=.5, fy=.5): return kb(img, W, H, p, z0, z1, fx, fy)
VCACHE = {}
def vid_frame(t):
    i = int(t * 30)
    if i not in VCACHE:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{i / 30:.3f}', '-i', VID, '-frames:v', '1', '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        VCACHE[i] = Image.frombytes('RGB', (W, H), b) if len(b) == W * H * 3 else VCACHE.get(i - 1)
    return VCACHE[i]

# ---------------- small graphic parts ----------------
def tag(text, fg=BLUE, bg=GOLD_L, size=40):
    f = F(size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = d0.textlength(text, font=f, direction='rtl'); bb = d0.textbbox((0, 0), text, font=f, anchor='ls', direction='rtl'); th = bb[3] - bb[1]
    box = Image.new('RGBA', (int(tw + 52), th + 34), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.polygon([(14, 0), (box.width, 0), (box.width - 14, box.height), (0, box.height)], fill=bg + (245,))
    bd.text((box.width // 2, 17 - bb[1]), text, font=f, fill=fg, anchor='ms', direction='rtl'); return box
TAGC = {}
def put_tag(im, text, t, x_right=W - 50, y=110, **kw):
    k = (text, tuple(sorted(kw.items())))
    if k not in TAGC: TAGC[k] = tag(text, **kw)
    g = TAGC[k].copy(); e = ease(t / .35); g.putalpha(g.getchannel('A').point(lambda v: int(v * e)))
    im.alpha_composite(g, (x_right - g.width + int((1 - e) * 40), y))
CREDC = {}
def put_cred(im, text, y):
    if text not in CREDC:
        l = Image.new('RGBA', (W, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(l)
        d.text((W - 40 + 2, 27), text, font=F(24), fill=(0, 0, 0, 200), anchor='rm', direction='rtl')
        d.text((W - 40, 25), text, font=F(24), fill=CREDIT + (235,), anchor='rm', direction='rtl'); CREDC[text] = l
    im.alpha_composite(CREDC[text], (0, y))

def split_compare(t, d):
    """Kurkush facade (top) vs. Tomb of the Kings, Jerusalem (bottom) — 'facades like the tombs of Jerusalem'"""
    im = Image.new('RGBA', (W, H), DARK + (255,)); p = t / d
    top = kb(K_66, W, 735, p, 1.02, 1.12, .5, .45); bot = kb(KINGS, W, 735, p, 1.0, 1.1, .5, .45)
    e = ease(t / .5)
    im.paste(top, (int(-(1 - e) * W * .15), 0)); im.paste(bot.convert('RGB'), (int((1 - e) * W * .15), 745))
    d_ = ImageDraw.Draw(im); d_.rectangle((0, 735, W, 745), fill=GOLD_L)
    put_tag(im, 'חורבת כורכוש, שומרון', t, y=60); put_tag(im, 'קברי המלכים, ירושלים', t - .25, y=790)
    put_cred(im, 'צילום: Bukvoed, CC BY 4.0', 670); put_cred(im, 'American Colony, 1898, נחלת הכלל', 1185)
    return im

YEARS = [('המאה ה־1', 'בית שני', None), ('1983', 'סקר ארכיאולוגי', (2, 1)), ('1991', 'חפירה', (2, 7)), ('2026', 'השחתה', (3, 0))]
def timeline(t_abs):
    """vertical timeline over the darkened site photo; each year appears on its narration word"""
    t0 = OFF[2] - .3
    base = framed(K_SITE, min(1, (t_abs - t0) / 9), 1.05, 1.15).convert('RGBA')
    base = Image.blend(base, Image.new('RGBA', (W, H), DARK + (255,)), .7)
    d = ImageDraw.Draw(base)
    X = W - 150; Y0, STEP = 320, 240
    appear = [t0 + .1] + [w(*a) - .1 for _, _, a in YEARS[1:] if a]
    for k, ((yr, lab, _), ta) in enumerate(zip(YEARS, appear)):
        e = ease((t_abs - ta) / .45)
        if e <= 0: continue
        y = Y0 + k * STEP
        if k > 0:   # line grows from the previous node
            d.line((X, Y0 + (k - 1) * STEP + 34, X, Y0 + (k - 1) * STEP + 34 + int((STEP - 68) * e)), fill=GOLD_L + (255,), width=6)
        red = (k == 3)
        col = (205, 70, 60) if red else GOLD_L
        r = int(26 * e); d.ellipse((X - r, y - r, X + r, y + r), fill=col + (255,)); d.ellipse((X - r + 9, y - r + 9, X + r - 9, y + r - 9), fill=DARK + (255,)) if r > 10 else None
        a = int(255 * e)
        d.text((X - 70 + int((1 - e) * 30), y - 8), yr, font=F(120), fill=(255, 255, 255, a), anchor='rs', direction='rtl')
        d.text((X - 70 + int((1 - e) * 30), y + 62), lab, font=F(54), fill=col + (a,), anchor='rs', direction='rtl')
    put_tag(base, 'חורבת כורכוש: ציר זמן', t_abs - t0, y=110)
    put_cred(base, 'צילום: Ameen Rammal, CC BY-SA 4.0', 178)
    return base

# ---------------- scene list (absolute times) ----------------
SC = []   # (t0, t1, fn(local_t, dur) -> RGBA, tag, credit)
def add(t0, t1, fn, tg=None, cr=None): SC.append((t0, t1, fn, tg, cr))
add(0, w(0, 9) - .05, lambda t, d: framed(K_66W, t / d, 1.0, 1.12, .5, .45), None, 'צילום: Bukvoed, CC BY 4.0')      # 2,000 years ago — the tomb as it was
add(w(0, 9) - .05, OFF[1], lambda t, d: framed(P1, t / d, 1.05, 1.18, .5, .6))                                         # 'this week' — vandalised
add(OFF[1], w(1, 5), lambda t, d: framed(K_SITE, t / d, 1.0, 1.12), 'חורבת כורכוש, דרום־מערב השומרון', 'צילום: Ameen Rammal, CC BY-SA 4.0')
add(w(1, 5), w(1, 10), lambda t, d: framed(K_56, t / d, 1.0, 1.14, .62, .5), 'תקופת בית שני', 'צילום: Bukvoed, CC BY 4.0')
add(w(1, 10), w(1, 16), lambda t, d: split_compare(t, d))
add(w(1, 16), w(1, 24), lambda t, d: framed(K_51, t / d, 1.0, 1.12, .62, .45), None, 'צילום: Bukvoed, CC BY 4.0')
add(w(1, 24), OFF[2] - .3, lambda t, d: framed(SIEGE, t / d, 1.0, 1.25, .55, .45), 'השערה: המצור על ירושלים, 70 לספירה', 'דייוויד רוברטס, 1850, נחלת הכלל')
add(OFF[2] - .3, w(3, 0, 'e') + .15, lambda t, d: timeline(OFF[2] - .3 + t))
add(w(3, 0, 'e') + .15, w(3, 6), lambda t, d: framed(P3, t / d, 1.0, 1.12), 'חורבת כורכוש, השבוע')
add(w(3, 6), w(3, 13), lambda t, d: framed(P4, t / d, 1.0, 1.14, .5, .45), 'חורבת כורכוש, השבוע')
add(w(3, 13), OFF[4], lambda t, d: framed(PCOL, t / d, 1.0, 1.1))
add(OFF[4], w(4, 13) - .1, lambda t, d: vid_frame(min(t, 16.3)), 'קבר אלעזר, עוורתא', 'צילום: אלישע ירד')
add(w(4, 13) - .1, OFF[5], lambda t, d: full(PHAM, t / d, 1.0, 1.1, .5, .35), 'קבר אלעזר, עוורתא')
add(OFF[5], w(5, 13), lambda t, d: full(P70, t / d, 1.04, 1.14, .5, .4), 'קבר שבעים הזקנים')
add(w(5, 13), TOTAL, lambda t, d: framed(K_66W, t / d, 1.0, 1.16, .5, .45), None, 'צילום: Bukvoed, CC BY 4.0')     # back to the tomb as it was: 'they will not erase it'

# ---------------- JSR overlays ----------------
LOGO = Image.open(S + 'לוגואים/logo_jsr_plus_white_he.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((390, int(390 * LOGO.height / LOGO.width)), Image.LANCZOS)
halo = Image.new('RGBA', (LOGO.width + 120, LOGO.height + 120), (0, 0, 0, 0)); halo.paste((0, 0, 0, 255), (60, 60), LOGO.getchannel('A'))
halo = halo.filter(ImageFilter.GaussianBlur(22)); halo.putalpha(halo.getchannel('A').point(lambda v: int(v * .55)))
def title_bar():
    f = F(74); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); bb = d0.textbbox((0, 0), 'אבג', font=f, anchor='ls'); capH = bb[3] - bb[1]
    pad = int(.75 * capH * 1.4); bh = pad * 2 + capH
    bar = Image.new('RGBA', (W, bh), BLUE + (255,)); ImageDraw.Draw(bar).text((W // 2, pad + capH), 'ניסיון למחוק היסטוריה', font=f, fill='white', anchor='ms', direction='rtl')
    return bar
BAR = title_bar(); BAR_Y = 1480 - BAR.height
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(BAR_Y - 200, H): sd.line((0, y, W, y), fill=DARK + (int(225 * min(1, max(0, (y - (BAR_Y - 200)) / 260))),))
TOPSHADE = Image.new('RGBA', (W, 300), (0, 0, 0, 0)); td = ImageDraw.Draw(TOPSHADE)
for y in range(300): td.line((0, y, W, y), fill=(0, 0, 0, int(110 * (1 - y / 300))))
def caption(text):
    f = F(54); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = d0.textlength(text, font=f, direction='rtl'); bb = d0.textbbox((0, 0), text, font=f, anchor='ls', direction='rtl'); th = bb[3] - bb[1]
    box = Image.new('RGBA', (int(tw + 60), th + 40), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
    bd.rounded_rectangle((0, 0, box.width - 1, box.height - 1), 14, fill=BLUE + (240,))
    bd.text((box.width // 2, 20 - bb[1]), text, font=f, fill='white', anchor='ms', direction='rtl'); return box
CAPIMG = [caption(t) for _, _, t in CAPS]

def scene_at(t): return [s for s in SC if s[0] <= t < s[1]] or [SC[-1]]
def render_scene(s, t):
    im = s[2](t - s[0], s[1] - s[0]).convert('RGBA')
    return im
def frame(t):
    s = scene_at(t)[0]; im = render_scene(s, t)
    nxt = [n for n in SC if abs(n[0] - s[1]) < 1e-6]
    if nxt and t > s[1] - .22: im = Image.blend(im, render_scene(nxt[0], nxt[0][0]), eio((t - (s[1] - .22)) / .22))
    im.alpha_composite(TOPSHADE); im.alpha_composite(SHADE)
    if s[3]: put_tag(im, s[3], t - s[0])
    if s[4]: put_cred(im, s[4], BAR_Y - 230)
    im.alpha_composite(BAR, (0, BAR_Y))
    for (c0, c1, _), cimg in zip(CAPS, CAPIMG):
        if c0 - .05 <= t < c1 + .12:
            e = ease((t - c0 + .05) / .12); g = cimg.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e)))
            im.alpha_composite(g, ((W - g.width) // 2, BAR_Y - 40 - g.height + int((1 - e) * 14))); break
    im.alpha_composite(halo, ((W - halo.width) // 2, 1665 - halo.height // 2)); im.alpha_composite(LOGO, ((W - LOGO.width) // 2, 1665 - LOGO.height // 2))
    if t < .3: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / .3)
    if t > TOTAL - .8: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - (TOTAL - .8)) / .8)
    return im.convert('RGB')

if os.environ.get('PREVIEW'):
    ts = [float(x) for x in os.environ['PREVIEW'].split(',')]
    ims = [frame(t).resize((360, 640)) for t in ts]; o_ = Image.new('RGB', (360 * len(ims), 640))
    for i, m in enumerate(ims): o_.paste(m, (i * 360, 0))
    o_.save(os.environ['PREVIEW_OUT']); print([round(x, 2) for x in OFF], round(TOTAL, 2)); raise SystemExit

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', HERE + '/_v60.mp4'], stdin=subprocess.PIPE)
for i in range(int(TOTAL * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
enc.stdin.close(); enc.wait()
# ---------------- audio ----------------
sr = 48000; N = int(TOTAL * sr); out = np.zeros((N, 2), np.float32)
def ld(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
def rms_to(x, db): return x * 10 ** ((db - 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)) / 20)
vo = np.zeros((N, 2), np.float32)
for p, o_ in zip(SEG, OFF):
    v = ld(p); i0 = int(o_ * sr); m = min(len(v), N - i0); vo[i0:i0 + m] += v[:m]
vo = rms_to(vo, -17)
mu = ld(S + 'אודיו/מוזיקה.wav'); L = len(mu); XF = int(3 * sr)
loop = np.concatenate([mu[:L - XF], mu[L - XF:] * np.linspace(1, 0, XF)[:, None] + mu[:XF] * np.linspace(0, 1, XF)[:, None], mu[XF:]])   # one crossfaded loop
loop = loop[:N] if len(loop) >= N else np.concatenate([loop, np.zeros((N - len(loop), 2), np.float32)])
loop = rms_to(loop, -16)
tt = np.arange(N) / sr; lvl = .30 * np.clip(tt / .6, 0, 1) * np.clip((TOTAL - tt) / 1.5, 0, 1)
lvl = np.where(tt > VO_END + .2, np.maximum(lvl, .5 * np.clip((TOTAL - tt) / 1.5, 0, 1)), lvl)
out = vo + loop * lvl[:, None]
out = rms_to(out, -15); pk = np.abs(out); ov = pk > .9; out[ov] = np.sign(out[ov]) * (.9 + .09 * np.tanh((pk[ov] - .9) / .09))
out.astype(np.float32).tofile(HERE + '/_a60.raw')
final = HERE + '/jsr-khirbet-kurkush-60s-he.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + '/_v60.mp4', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', HERE + '/_a60.raw',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', final], check=True)
os.remove(HERE + '/_v60.mp4'); os.remove(HERE + '/_a60.raw'); print('done', round(TOTAL, 2))
