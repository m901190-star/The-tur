"""גוש המינוי — hook + title + user's video with fun stickers/captions + news screenshots outro."""
import subprocess, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H, FPS = 1080, 1920, 30
F = '/home/user/The-tur/content-kit/fonts/'
RUBIK = F + 'Rubik-Black-hebrew.ttf'
EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
SRC = 'src/user.mov'
random.seed(7)

YEL, PINK, CYAN, PURP, RED = (255, 214, 0), (255, 64, 150), (0, 200, 235), (120, 60, 230), (235, 30, 45)

# ---------------- helpers ----------------
def font(sz): return ImageFont.truetype(RUBIK, sz, layout_engine=ImageFont.Layout.RAQM)

def text_img(txt, sz, fill=(255, 255, 255), stroke=0, sfill=(0, 0, 0)):
    f = font(sz); d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    b = d.textbbox((0, 0), txt, font=f, direction='rtl', stroke_width=stroke)
    im = Image.new('RGBA', (b[2] - b[0] + 4, b[3] - b[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-b[0] + 2, -b[1] + 2), txt, font=f, fill=fill, direction='rtl',
                            stroke_width=stroke, stroke_fill=sfill)
    return im

def outline(im, px=10, col=(255, 255, 255), shadow=True):
    p = px + 18
    big = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p), (0, 0, 0, 0)); big.paste(im, (p, p), im)
    a = big.split()[3].filter(ImageFilter.MaxFilter(2 * (px // 2) + 1))
    for _ in range(px // 6): a = a.filter(ImageFilter.MaxFilter(5))
    base = Image.new('RGBA', big.size, col + (0,)); base.putalpha(a)
    out = Image.new('RGBA', big.size, (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', big.size, (0, 0, 0, 0)); sa = a.point(lambda v: v * 0.55)
        sh.putalpha(sa); sh = sh.filter(ImageFilter.GaussianBlur(5))
        out.alpha_composite(sh, (6, 9))
    out.alpha_composite(base); out.alpha_composite(big)
    return out

def pill(txt, sz, bg, fg=(255, 255, 255), padx=34, pady=18, stroke=0):
    t = text_img(txt, sz, fg, stroke)
    im = Image.new('RGBA', (t.width + 2 * padx, t.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=min(28, im.height // 2), fill=bg + (255,),
                                         outline=(0, 0, 0, 255), width=6)
    im.alpha_composite(t, (padx, pady)); return im

_emo = ImageFont.truetype(EMO, 109)
def emoji(ch, size):
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=_emo, embedded_color=True)
    im = im.crop(im.getbbox()); s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

def easeback(x):
    x = max(0.0, min(1.0, x)); c1 = 1.25; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def pop(t, t0, dur=0.28): return easeback((t - t0) / dur) if t >= t0 else 0.0

def place(canvas, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01: return
    w, h = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    s = im.resize((w, h), Image.BILINEAR)
    if rot: s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1: s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    canvas.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2)))


def soft(img, im, cx, cy, k, dur, rot=0.0, tin=0.4, tout=0.45):
    """gentle in (fade + small rise + slight scale, ease-out), gentle out (fade)."""
    if k < 0 or k > dur: return
    e = 1 - (1 - min(1, k / tin)) ** 3
    o = min(1, max(0, (dur - k) / tout))
    place(img, im, cx, cy + 28 * (1 - e), 0.94 + 0.06 * e, rot, e * o)

def frames(ss, dur):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', SRC, '-t', str(dur), '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-r', str(FPS), '-'], stdout=subprocess.PIPE)
    n = W * H * 3
    while True:
        b = p.stdout.read(n)
        if len(b) < n: break
        yield Image.frombytes('RGB', (W, H), b)

def zoom(img, z, dx=0, dy=0, cy=700):
    if z == 1 and not dx and not dy: return img
    w, h = W / z, H / z; x0 = (W - w) / 2 + dx; y0 = cy - cy / z + dy
    return img.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((W, H), Image.BILINEAR)



from PIL import ImageChops
rng = np.random.default_rng(5)
PAPER = (250, 248, 242)
def shadowed(img, off=(10, 14), blur=12, op=110):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sh.putalpha(img.split()[3].point(lambda v: v * op // 255))
    sh = sh.filter(ImageFilter.GaussianBlur(blur)); big = Image.new('RGBA', (img.width + 60, img.height + 60), (0, 0, 0, 0))
    big.alpha_composite(sh, (30 + off[0], 30 + off[1])); big.alpha_composite(img, (30, 30)); return big

def torn_sticker(path, width=520):
    cut = Image.open(path).convert('RGBA'); cut = cut.crop(cut.getbbox()); s = width / cut.width
    cut = cut.resize((width, int(cut.height * s)), Image.LANCZOS)
    pad = 40; cv = Image.new('RGBA', (cut.width + 2 * pad, cut.height + 2 * pad), (0, 0, 0, 0)); cv.paste(cut, (pad, pad), cut)
    a = cv.split()[3].point(lambda v: 255 if v > 90 else 0)
    border = a.filter(ImageFilter.MaxFilter(27)).filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255 if v > 120 else 0)
    w, h = cv.size; tear = Image.new('L', (w, h), 255); d = ImageDraw.Draw(tear)
    y0 = int(h * 0.80); pts = [(0, y0)]; x = 0
    while x < w: x += int(rng.integers(6, 16)); pts.append((x, y0 + int(rng.normal(0, 9)) + int(18 * math.sin(x / 55))))
    pts += [(w, h), (0, h)]; d.polygon(pts, fill=0)
    border = ImageChops.multiply(border, tear)
    paper = Image.new('RGBA', (w, h), PAPER + (255,)); paper.putalpha(border)
    photo = cv.copy(); photo.putalpha(ImageChops.multiply(a, tear))
    fib = Image.new('L', (w, h), 0); df = ImageDraw.Draw(fib)
    for (x1, y1), (x2, y2) in zip(pts[:-3], pts[1:-2]): df.line((x1, y1 - 3, x2, y2 - 3), fill=255, width=5)
    fib = ImageChops.multiply(fib.filter(ImageFilter.GaussianBlur(1)), border)
    st = Image.alpha_composite(paper, photo); white = Image.new('RGBA', (w, h), (255, 255, 255, 255)); white.putalpha(fib.point(lambda v: int(v * 0.8)))
    st = Image.alpha_composite(st, white)
    tape = Image.new('RGBA', (170, 52), (235, 228, 200, 170)).rotate(-14, expand=True, resample=Image.BICUBIC)
    st.alpha_composite(tape, (w // 2 - 90, max(0, border.getbbox()[1] - 22)))
    return shadowed(st)

def label(txt, sz=80, fg=(10, 26, 30), check=False, bg=PAPER):
    t = htext(txt, int(sz * 1.02), fg); extra = int(sz * 1.0) if check else 0
    w, h = t.width + 70 + extra, t.height + 50
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=int(h * 0.28), fill=bg + (255,))
    im.alpha_composite(t, (w - 35 - t.width, 25))
    if check:
        r = int(h * 0.3); cx, cy = 30 + r, h // 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,))
        d.line((cx - r * 0.45, cy, cx - r * 0.1, cy + r * 0.38, cx + r * 0.5, cy - r * 0.35), fill='white', width=max(6, r // 4), joint='curve')
    return shadowed(im, (6, 8), 8, 120)

# ---------- drawn stickers (no emoji) ----------
HEEBO = F + 'Heebo-Black.ttf'
def htext(txt, sz, fill):
    f = ImageFont.truetype(HEEBO, sz, layout_engine=ImageFont.Layout.RAQM); d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    b = d.textbbox((0, 0), txt, font=f, direction='rtl')
    im = Image.new('RGBA', (b[2] - b[0] + 4, b[3] - b[1] + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-b[0] + 2, -b[1] + 2), txt, font=f, fill=fill, direction='rtl'); return im

def starburst(txt, col, r=170, n=14, fg=(0, 0, 0), heebo=False, sz=None):
    im = Image.new('RGBA', (2 * r + 20, 2 * r + 20), (0, 0, 0, 0)); c = r + 10
    pts = [(c + (r if i % 2 == 0 else r * 0.7) * math.cos(math.pi * i / n), c + (r if i % 2 == 0 else r * 0.7) * math.sin(math.pi * i / n)) for i in range(2 * n)]
    ImageDraw.Draw(im).polygon(pts, fill=col + (255,), outline=(0, 0, 0, 255), width=7)
    t = htext(txt, sz or int(r * 0.6), fg) if heebo else text_img(txt, sz or int(r * 0.5), fg)
    if t.width > r * 1.35: t = t.resize((int(r * 1.35), int(t.height * r * 1.35 / t.width)), Image.LANCZOS)
    im.alpha_composite(t, (c - t.width // 2, c - t.height // 2)); return outline(im, 12)

def bubble(txt, sz=90, col=(255, 255, 255)):
    t = text_img(txt, sz, (0, 0, 0)); w, h = t.width + 80, t.height + 60
    im = Image.new('RGBA', (w, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(w * 0.62, h - 10), (w * 0.82, h + 52), (w * 0.78, h - 10)], fill=col + (255,), outline=(0, 0, 0, 255), width=7)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=40, fill=col + (255,), outline=(0, 0, 0, 255), width=7)
    d.rectangle((w * 0.63, h - 14, w * 0.77, h - 2), fill=col + (255,))
    im.alpha_composite(t, (40, 30)); return outline(im, 12)

def trash():
    im = Image.new('RGBA', (220, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im); K = (0, 0, 0, 255)
    d.polygon([(35, 70), (185, 70), (165, 250), (55, 250)], fill=(150, 160, 175, 255), outline=K, width=7)
    for x in (80, 110, 140): d.line((x, 95, x - (x - 110) * 0.1, 228), fill=K, width=6)
    d.rounded_rectangle((15, 42, 205, 74), radius=10, fill=(120, 130, 145, 255), outline=K, width=7)
    d.rounded_rectangle((85, 18, 135, 46), radius=8, outline=K, width=7); return outline(im, 12)

def bills(n=3):
    im = Image.new('RGBA', (420, 340), (0, 0, 0, 0))
    for k in range(n):
        b = Image.new('RGBA', (250, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
        d.rounded_rectangle((2, 2, 247, 127), radius=10, fill=(95, 190, 100, 255), outline=(0, 0, 0, 255), width=6)
        d.rounded_rectangle((16, 16, 233, 113), radius=6, outline=(30, 110, 40, 255), width=4)
        d.ellipse((90, 30, 160, 100), fill=(170, 230, 160, 255), outline=(30, 110, 40, 255), width=4)
        sh = htext('₪', 56, (20, 90, 30)); b.alpha_composite(sh, (125 - sh.width // 2, 65 - sh.height // 2))
        b = b.rotate(-25 + k * 22, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(b, (40 + k * 30, 60 - k * 18))
    return outline(im.crop(im.getbbox()), 12)

def chair():
    im = Image.new('RGBA', (180, 230), (0, 0, 0, 0)); d = ImageDraw.Draw(im); K = (0, 0, 0, 255); Wd = (190, 120, 60, 255)
    d.rounded_rectangle((40, 8, 140, 120), radius=12, fill=Wd, outline=K, width=6)
    d.rounded_rectangle((25, 112, 155, 140), radius=8, fill=(160, 95, 45, 255), outline=K, width=6)
    for x in (35, 135): d.rectangle((x, 138, x + 12, 222), fill=Wd, outline=K, width=5)
    return outline(im, 9)

def arrow():
    im = Image.new('RGBA', (200, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = [(60 + 40 * math.sin(i / 10 * math.pi), 20 + i * 18) for i in range(11)]
    d.line(pts, fill=(0, 0, 0, 255), width=18, joint='curve')
    x, y = pts[-1]; d.polygon([(x - 45, y - 30), (x + 45, y - 30), (x, y + 35)], fill=(0, 0, 0, 255))
    return outline(im.crop(im.getbbox()), 10)

def tape_note(txt, col=(255, 250, 230)):
    t = text_img(txt, 70, (0, 0, 0)); w, h = t.width + 70, t.height + 60
    im = Image.new('RGBA', (w, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    jag = [(0, 20)] + [(x, 20 + random.randint(-4, 4)) for x in range(20, w, 20)] + [(w, 20), (w, h + 20)] + \
          [(x, h + 20 + random.randint(-7, 7)) for x in range(w - 20, 0, -20)] + [(0, h + 20)]
    d.polygon(jag, fill=col + (255,), outline=(0, 0, 0, 255))
    im.alpha_composite(t, (35, 50))
    tp = Image.new('RGBA', (150, 46), (240, 220, 150, 190)); im.alpha_composite(tp.rotate(-6, expand=True), (w // 2 - 80, 0))
    return outline(im, 10)

def photo_sticker(path, h=560):
    c = Image.open(path).convert('RGBA'); c = c.crop(c.getbbox()); s = h / c.height
    c = c.resize((int(c.width * s), h), Image.LANCZOS)
    return outline(c, 26)

# ---------------- assets ----------------
CAP_Y = 1665
def caption(txt, kw=None):
    """white words, keyword on yellow tilted box."""
    words = txt.split(' '); parts = []
    for wd in words:
        if kw and wd == kw:
            t = text_img(wd, 96, (0, 0, 0))
            box = Image.new('RGBA', (t.width + 40, t.height + 28), YEL + (255,))
            ImageDraw.Draw(box).rectangle((0, 0, box.width - 1, box.height - 1), outline=(0, 0, 0, 255), width=6)
            box.alpha_composite(t, (20, 14)); box = box.rotate(-3, expand=True, resample=Image.BICUBIC)
            parts.append(box)
        else:
            parts.append(text_img(wd, 96, (255, 255, 255), 9, (0, 0, 0)))
    gap = 26; tw = sum(p.width for p in parts) + gap * (len(parts) - 1); th = max(p.height for p in parts)
    im = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); x = tw
    for p in parts:  # RTL: first word on the right
        x -= p.width; im.alpha_composite(p, (x, (th - p.height) // 2)); x -= gap
    if im.width > 1000: im = im.resize((1000, int(im.height * 1000 / im.width)), Image.LANCZOS)
    return im

# caption chunks on the user's video (source seconds) — words from transcript
CAPS = [(0.00, 1.32, 'לסגור את המשרדים', None), (1.32, 2.20, 'המיותרים', 'המיותרים'),
        (2.20, 3.32, 'משרד ההתיישבות', None), (3.32, 4.14, 'המיותר', 'המיותר'),
        (4.14, 5.92, 'להעיף לעזאזל', 'לעזאזל'), (5.92, 8.58, 'את הכספים הקואליציוניים', 'הכספים'),
        (8.58, 10.30, 'אין צורך לממן דרך', None), (10.30, 13.18, 'משרד פוליטי מפלגתי', 'פוליטי'),
        (13.18, 14.74, 'תוכיח לפחות שאתם', None), (14.74, 16.28, 'כואבים איתנו ביחד', 'כואבים'),
        (16.28, 18.92, 'נטו צרכים פוליטיים', 'פוליטיים'), (18.92, 20.84, 'של המפלגה', None),
        (20.84, 22.34, "מפלגת סמוטריץ'", None), (22.34, 23.92, 'ומפלגת סטרוק', None),
        (23.92, 25.60, 'זה מה שהיה חשוב להם', None), (25.60, 27.47, 'כסף פוליטי', 'כסף')]
CAPIMG = [caption(c[2], c[3]) for c in CAPS]

# speakers per shot (as identified by the user: Lapid / Beliak)
LAPID = label('יאיר לפיד', 66)
BELIAK = label('ולדימיר בליאק', 66)
SHOTS = [(0.0, 2.47, LAPID), (2.47, 4.2, BELIAK), (4.2, 8.63, LAPID), (8.63, 13.47, BELIAK),
         (13.47, 16.37, LAPID), (16.37, 27.47, BELIAK)]

# emoji stickers on the user's video: (src t, emoji, x, y, size, rot)
EMOIMG = {'trash': trash(), 'zochrim': label('זוכרים?', 84), 'bang': starburst('!!!', RED, 140, fg=(255, 255, 255), heebo=True, sz=110),
          'bills': bills(), 'note': label('תזכרו את זה', 80, check=True), 'really': label('באמת?', 84), 'bills2': bills()}
EMOS = [(3.4, 'zochrim', 300, 1650, 1, -5), (10.6, 'note', 620, 1660, 1, 4)]

# title assets
T_SMALL = label('הכירו את', 90)
HAIM = F + 'HaimClassicv2FM-Bold.ttf'
def haim(txt, sz, fill=(255, 255, 255)):
    f = ImageFont.truetype(HAIM, sz, layout_engine=ImageFont.Layout.RAQM); d = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    b = d.textbbox((0, 0), txt, font=f, direction='rtl'); im = Image.new('RGBA', (b[2] - b[0] + 8, b[3] - b[1] + 8), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((-b[0] + 4, -b[1] + 4), txt, font=f, fill=fill, direction='rtl'); return shadowed(im, (0, 10), 18, 140)
T_GUSH = haim('גוש', 330)
T_SHINUI = haim('השינוי', 220)
T_MINUI = label('המינוי', 190, (255, 255, 255), bg=RED)
_tp = Image.new('RGBA', (190, 56), (235, 228, 200, 185)).rotate(8, expand=True, resample=Image.BICUBIC); T_MINUI.alpha_composite(_tp, (T_MINUI.width - 230, 4))
CHAIR = chair()
POINT = arrow()

# outro assets
CARDS = []
for n in ['ynet', 'emess', 'ashdods', 'srugim']:
    c = Image.open(f'work/card_{n}.png').convert('RGBA'); s = 860 / c.width
    c = c.resize((860, int(c.height * s)), Image.LANCZOS)
    fr = Image.new('RGBA', (c.width + 28, c.height + 28), (255, 255, 255, 255))
    ImageDraw.Draw(fr).rectangle((0, 0, fr.width - 1, fr.height - 1), outline=(0, 0, 0, 255), width=6)
    fr.alpha_composite(c, (14, 14)); CARDS.append(outline(fr, 4, (0, 0, 0)))
NOW = label('ועכשיו...', 130)
EYES = Image.new('RGBA', (2, 2), (0, 0, 0, 0))
HOOKLAB = label('כשהיו באופוזיציה', 80, check=False)
TESLER = torn_sticker('work/tesler_cut.png', 600)
TESLER_TAG = label('יעקב טסלר', 70)
TESLER_TAG2 = label('סגן שר ההתיישבות המיועד', 52, (255, 255, 255), bg=RED)
FIN1 = label('ממנים סגן שר', 110, (255, 255, 255), bg=RED)
FIN2 = label('למשרד ההתיישבות', 110)
UPSIDE = starburst('?!', YEL, 120, heebo=True, sz=110)
STAMP = Image.new('RGBA',(1,1))
_sf=ImageFont.truetype(F+'Heebo-Black.ttf',130,layout_engine=ImageFont.Layout.RAQM)
_b=ImageDraw.Draw(STAMP).textbbox((0,0),'המיותר?!',font=_sf,direction='rtl')
STAMP=Image.new('RGBA',(_b[2]-_b[0]+4,_b[3]-_b[1]+4),(0,0,0,0));ImageDraw.Draw(STAMP).text((-_b[0]+2,-_b[1]+2),'המיותר?!',font=_sf,fill=RED,direction='rtl')
st = Image.new('RGBA', (STAMP.width + 60, STAMP.height + 40), (0, 0, 0, 0))
ImageDraw.Draw(st).rounded_rectangle((4, 4, st.width - 5, st.height - 5), radius=18, fill=(255, 255, 255, 235), outline=RED + (255,), width=12)
st.alpha_composite(STAMP, (30, 20)); STAMP = st

_g = np.linspace(0, 1, H)[:, None, None]
_BGA = (np.array((10, 26, 30)) * (1 - _g) + np.array((43, 81, 85)) * _g).repeat(W, 1)
_GRAIN = np.random.default_rng(3).normal(0, 5, (H, W, 1))
_BG = Image.fromarray(np.clip(_BGA + _GRAIN, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
def dots_bg(c1, c2, t): return _BG.copy()

# ---------------- encoder ----------------
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', 'work/video.mp4'],
                       stdin=subprocess.PIPE)
import os
STILLS = [float(x) for x in os.environ.get('STILLS', '').split(',') if x]
_n = [0]
def emit(im):
    t = _n[0] / FPS; _n[0] += 1
    if STILLS:
        for k, st in enumerate(STILLS):
            if abs(t - st) < 0.5 / FPS: im.convert('RGB').save(f'work/still_{k:02d}.jpg', quality=92)
        return
    enc.stdin.write(im.convert('RGB').tobytes())

SFX = []  # (out time, kind)
T = 0.0

# ---- A: hook (src 4.2–8.5, Lapid) ----
HA, HB = 4.2, 8.5
SFX += [(0.0, 'boom')]
for i, fr in enumerate(frames(HA, HB - HA)):
    t = i / FPS; st_ = HA + t
    z = 1.18 - 0.08 * min(1, t / 0.35) + 0.015 * math.sin(t * 9)
    sh = 14 * math.exp(-t * 5)
    img = zoom(fr, z, random.uniform(-sh, sh), random.uniform(-sh, sh)).convert('RGBA')
    if t < 0.12: img = Image.blend(img, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.6 * (1 - t / 0.12))
    for (a, b, *_), ci in zip(CAPS, CAPIMG):
        if False and a <= st_ < b: place(img, ci, W / 2, CAP_Y, pop(st_, max(a, HA), 0.22))
    soft(img, HOOKLAB, W / 2, 1640, t - 0.3, (HB - HA) - 0.3 + 0.5, -3)

    emit(img)
T += HB - HA

# ---- B: title card (2.4 s) ----
last = next(frames(HB - 0.05, 0.04)).filter(ImageFilter.GaussianBlur(18))
last = Image.blend(last, Image.new('RGB', (W, H), (10, 26, 30)), 0.72).convert('RGBA')
BD = 3.0; SFX += [(T, 'whoosh'), (T + 0.95, 'scratch')]  # sung jingle 'גוש המינוי' (user) plays under this
chairs = [(random.uniform(80, 1000), random.uniform(-400, -100), random.uniform(-40, 40), random.uniform(500, 900), random.uniform(0.6, 1.1)) for _ in range(9)]
for i in range(int(BD * FPS)):
    t = i / FPS; img = last.copy()
    for (x, y0, r, v, s) in chairs:
        if False: place(img, CHAIR, x, y0 + v * (t - 1.15) * 1.6, s, r + 90 * (t - 1.15))
    place(img, T_SMALL, W / 2, 560, pop(t, 0.0), -4)
    place(img, T_GUSH, W / 2, 820, pop(t, 0.30), 0)
    if t < 0.95:
        place(img, T_SHINUI, W / 2, 1060, pop(t, 0.55), -2)
    else:
        place(img, T_SHINUI, W / 2, 1060, 1, -2, max(0.25, 1 - (t - 0.95) * 3))
        # red marker strike-through
        p = min(1, (t - 0.95) / 0.15); d = ImageDraw.Draw(img)
        x1 = W / 2 + T_SHINUI.width / 2 + 20; x0 = x1 - (T_SHINUI.width + 40) * p
        d.line((x1, 1075, x0, 1060), fill=RED + (255,), width=20)
        place(img, T_MINUI, W / 2 - 40, 1290, pop(t, 1.15, 0.3), -5)
    if False: place(img, POINT, W / 2, 1580 + 20 * math.sin(t * 10), pop(t, 1.9))
    emit(img)
T += BD

# ---- C: user's full video with stickers ----
CD = 27.45; C0 = T
for i, fr in enumerate(frames(0, CD)):
    t = i / FPS; img = fr.convert('RGBA')
    # little punch-zoom on each cut
    for a, b, tag in SHOTS:
        if a <= t < b:
            k = t - a; z = 1 + 0.05 * math.exp(-k * 6)
            if z > 1.001: img = zoom(fr, z).convert('RGBA')
            soft(img, tag, 300 if tag is LAPID else 330, 1360, k - 0.1, (b - a) - 0.1, -5 if tag is LAPID else 4)
    for (a, b, *_), ci in zip(CAPS, CAPIMG):
        if False and a <= t < b: place(img, ci, W / 2, CAP_Y, pop(t, a, 0.2))
    for (et, ch, x, y, s, r) in EMOS:
        if et <= t < et + 3.6:
            soft(img, EMOIMG[ch], x, y, t - et, 3.6, r)
    emit(img)
for a, *_ in SHOTS[1:]: SFX.append((C0 + a, 'tick'))
for e in EMOS: SFX.append((C0 + e[0], 'pop'))
T += CD

# ---- C2: Lapid "נבטל 104 מיליון שקלים למשרד ההתיישבות..." (user's second clip, full sentence) ----
L2A, L2B = 2.93, 12.10; L2D = L2B - L2A; C2_0 = T
_grad = np.ones((H, 1, 1), np.float32); _gy = np.arange(H)
_grad[:, 0, 0] = np.clip(1 - (_gy - 1050) / 410, 0, 1); _grad[1458:] = 0
p2 = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(L2A), '-i', 'src/lapid2.mp4', '-t', str(L2D),
    '-vf', 'crop=400:540:360:0,scale=1080:1458:flags=lanczos,pad=1080:1920:0:0:black,fps=30',
    '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
i = 0
while True:
    b = p2.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = i / FPS; arr = (np.frombuffer(b, np.uint8).reshape(H, W, 3) * _grad).astype(np.uint8)
    fr = Image.fromarray(arr); z = 1 + 0.05 * math.exp(-t * 6)
    img = zoom(fr, z).convert('RGBA') if z > 1.001 else fr.convert('RGBA')
    soft(img, LAPID, 300, 1360, t - 0.1, L2D - 0.1, -5)
    emit(img); i += 1
SFX.append((C2_0, 'tick'))
T += L2D

# ---- D: outro — "ועכשיו..." + news screenshots ----
DD = 8.6; SFX += [(T, 'scratch'), (T + 0.1, 'pop')]
pos = [(540, 640, -6), (540, 900, 5), (540, 1150, -4), (540, 1420, 6)]
for k in range(4): SFX.append((T + 1.3 + k * 0.7, 'whoosh'))
SFX += [(T + 4.2, 'boom'), (T + 4.6, 'pop'), (T + 4.9, 'pop'), (T + 5.6, 'pop'), (T + 6.1, 'pop'), (T + 6.7, 'stamp')]
for i in range(int(DD * FPS)):
    t = i / FPS
    img = dots_bg((0, 175, 230), (120, 60, 230), t)
    if t < 1.3:
        place(img, NOW, W / 2, 860, pop(t, 0.0), -4 + 2 * math.sin(t * 8))
        place(img, EYES, W / 2, 1060, pop(t, 0.25), 3 * math.sin(t * 10))
    else:
        for k, (cx, cy, r) in enumerate(pos):
            t0 = 1.3 + k * 0.7
            if t >= t0:
                s = pop(t, t0, 0.32)
                place(img, CARDS[k], cx + 200 * (1 - s) * (1 if k % 2 else -1), cy, 0.98 * max(s, 0.01), r)
        if t >= 4.2:
            dark = Image.new('RGBA', (W, H), (0, 0, 0, int(120 * min(1, (t - 4.2) / 0.2)))); img.alpha_composite(dark)
            place(img, TESLER, W / 2, 1060, pop(t, 4.2, 0.35), -5 + 1.5 * math.sin(t * 3))
            place(img, TESLER_TAG, W / 2 + 190, 1500, pop(t, 4.6), 4)
            place(img, TESLER_TAG2, W / 2 - 40, 1630, pop(t, 4.9), -3)
        if t >= 5.6:
            dark = Image.new('RGBA', (W, H), (0, 0, 0, int(90 * min(1, (t - 5.6) / 0.2)))); img.alpha_composite(dark)
            place(img, FIN1, W / 2, 330, pop(t, 5.6), -3)
            place(img, FIN2, W / 2, 510, pop(t, 6.1), 3)
            if t >= 6.7:
                k = (t - 6.7) / 0.18; s = 2.2 - 1.2 * min(1, k)
                place(img, STAMP, W / 2 + 110, 1790, s, -10, min(1, k * 1.5))
    emit(img)
T += DD
enc.stdin.close(); enc.wait()
TOTAL = T
if STILLS: raise SystemExit('stills done')

# ---------------- audio ----------------
SR = 48000
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def synth(kind):
    if kind == 'pop':
        n = int(0.12 * SR); x = np.arange(n) / SR; f = 900 * np.exp(-x * 25) + 300
        return 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.03)
    if kind == 'tick':
        n = int(0.05 * SR); return 0.3 * np.random.randn(n) * env(n, 0.001, 0.008)
    if kind == 'ding':
        n = int(0.9 * SR); x = np.arange(n) / SR
        return 0.3 * (np.sin(2 * np.pi * 1568 * x) + 0.5 * np.sin(2 * np.pi * 2349 * x)) * env(n, 0.002, 0.25)
    if kind == 'whoosh':
        n = int(0.45 * SR); w = np.random.randn(n); x = np.arange(n) / SR
        k = np.sin(np.pi * x / x[-1]) ** 2; out = np.zeros(n); y = 0
        a = 0.03 + 0.25 * k
        for j in range(n): y += a[j] * (w[j] - y); out[j] = y
        return 0.9 * out * k
    if kind == 'boom':
        n = int(0.8 * SR); x = np.arange(n) / SR; f = 90 * np.exp(-x * 4) + 40
        return 0.8 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.25) + 0.15 * np.random.randn(n) * env(n, 0.001, 0.03)
    if kind == 'stamp':
        n = int(0.4 * SR); x = np.arange(n) / SR
        return 0.7 * np.sin(2 * np.pi * 70 * x) * env(n, 0.001, 0.08) + 0.4 * np.random.randn(n) * env(n, 0.001, 0.02)
    if kind == 'scratch':
        n = int(0.35 * SR); x = np.arange(n) / SR; w = np.random.randn(n)
        m = 0.5 + 0.5 * np.sin(2 * np.pi * (6 + 20 * x) * x)
        out = np.zeros(n); y = 0
        for j in range(n): c = 0.05 + 0.4 * m[j]; y += c * (w[j] - y); out[j] = y
        return 0.8 * out * env(n, 0.005, 0.15)
fx = np.zeros(int((TOTAL + 1) * SR), np.float32)
for t0, k in SFX:
    s = synth(k).astype(np.float32); i0 = int(t0 * SR); fx[i0:i0 + len(s)] += s[:len(fx) - i0]
fx[:int(TOTAL * SR)].tofile('work/sfx.f32')

ATRIM = f'{TOTAL:.3f}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', 'work/sfx.f32', '-i', 'src/jingle.wav', '-i', 'src/lapid2.mp4',
    '-filter_complex',
    f"[0:a]aresample={SR},aformat=channel_layouts=stereo,asplit=2[v1][v2];"
    f"[v1]atrim={HA}:{HB},asetpts=PTS-STARTPTS[h];"
    f"[v2]atrim=0:{CD},asetpts=PTS-STARTPTS[c];"
    f"[3:a]aresample={SR},aformat=channel_layouts=stereo,atrim={L2A}:{L2B},asetpts=PTS-STARTPTS[l2];"
    f"[2:a]aresample={SR},aformat=channel_layouts=stereo,apad,atrim=0:{BD}[s1];aevalsrc=0:d={DD}:s={SR}:c=stereo[s2];"
    f"[h][s1][c][l2][s2]concat=n=5:v=0:a=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample={SR}[voice];"
    f"[1:a]aformat=channel_layouts=stereo,volume=0.55[fx];"
    f"[voice][fx]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,atrim=0:{ATRIM}[a]",
    '-map', '[a]', '-c:a', 'pcm_s16le', 'work/audio.wav'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'work/video.mp4', '-i', 'work/audio.wav', '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', 'out/gush-haminui.mp4'], check=True)
print('done', round(TOTAL, 2))
