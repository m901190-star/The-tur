"""Smotrich IG post (4:5): compensation pilot for protection-racket victims extended.
Concept: an official notice on paper (torn edges) over a dark-graded photo, with a red rubber stamp 'הוארך'.
Wording from his text; the stamp/label words are design labels for 'מאריכים בחודשיים נוספים'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
INK, PAPER, RED = (24, 30, 36), (244, 239, 226), (196, 36, 40)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(7)
# ---- photo, graded ----
ph = Image.open(HERE + '/photo.jpg').convert('RGB')
ph = ImageOps.fit(ph, (W, H), Image.LANCZOS, centering=(.6, .15))
ph = ImageEnhance.Color(ph).enhance(.75); ph = ImageEnhance.Contrast(ph).enhance(1.05)
g = np.clip((np.arange(H) - 380) / 520, 0, 1)[:, None, None] ** 1.2
a = np.asarray(ph).astype(np.float32); a = a * (1 - .78 * g) + np.array(NIGHT, np.float32) * (.78 * g)
im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')

# ---- paper notice ----
CW, CH = 900, 600
card = Image.new('RGB', (CW, CH), PAPER)
n = np.asarray(Image.fromarray(rng.integers(0, 255, (CH // 3, CW // 3), dtype=np.uint8)).resize((CW, CH), Image.BICUBIC), np.float32)
card = Image.fromarray(np.clip(np.asarray(card, np.float32) * (0.95 + .07 * (n / 255))[..., None], 0, 255).astype(np.uint8))
d = ImageDraw.Draw(card); R = CW - 56
d.rectangle((0, 0, CW, 92), fill=DEEP)
d.text((R, 24), 'משרד האוצר', font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.text((56, 30), 'הודעה', font=F(34), fill=LT, anchor='la', direction='rtl')
y = 128
d.text((R, y), 'פיילוט הפיצויים', font=F(86), fill=INK, anchor='ra', direction='rtl'); y += 100
d.text((R, y), 'לעסקים שנפגעו מפרוטקשן', font=F(60), fill=DEEP, anchor='ra', direction='rtl'); y += 98
d.line((56, y, R, y), fill=(190, 182, 160), width=3); y += 26
for line in ['לכל בעל עסק שרכושו או ביתו', 'נפגע כתוצאה מסחיטה:', 'להגיש תביעה ולקבל פיצוי']:
    d.text((R, y), line, font=F(36), fill=(70, 70, 70), anchor='ra', direction='rtl'); y += 48
def torn(c, seed):
    r = np.random.default_rng(seed); w, h = c.size
    m = Image.new('L', (w, h), 255); md = ImageDraw.Draw(m)
    for edge in ('top', 'bot'):
        xs = np.arange(0, w + 10, 10); ys = np.clip(np.cumsum(r.normal(0, 2.2, len(xs))), -7, 7); ys = ys - ys.mean() + 9
        pts = [(x, yv if edge == 'top' else h - yv) for x, yv in zip(xs, ys)]
        md.polygon(pts + ([(w, 0), (0, 0)] if edge == 'top' else [(w, h), (0, h)]), fill=0)
    out = Image.new('RGBA', (w + 140, h + 140), (0, 0, 0, 0))
    sh = Image.new('L', out.size, 0); sh.paste(m, (70 + 14, 70 + 26)); sh = sh.filter(ImageFilter.GaussianBlur(20))
    out.paste(Image.new('RGBA', out.size, (0, 0, 0, 255)), (0, 0), sh.point(lambda v: int(v * .7)))
    cc = c.convert('RGBA'); cc.putalpha(m); out.alpha_composite(cc, (70, 70)); return out
CARD = torn(card, 3).rotate(1.8, resample=Image.BICUBIC, expand=True)
CY = 620
im.alpha_composite(CARD, ((W - CARD.width) // 2, CY))

# ---- rubber stamp ----
SW, SH_ = 470, 260
st = Image.new('L', (SW, SH_), 0); sd = ImageDraw.Draw(st)
sd.rounded_rectangle((8, 8, SW - 8, SH_ - 8), 26, outline=255, width=12)
sd.rounded_rectangle((30, 30, SW - 30, SH_ - 30), 18, outline=255, width=5)
sd.text((SW // 2, 110), 'הוארך', font=F(128), fill=255, anchor='mm', direction='rtl')
sd.text((SW // 2, 198), 'בחודשיים נוספים', font=F(44), fill=255, anchor='mm', direction='rtl')
# worn-ink texture
tex = np.asarray(Image.fromarray(rng.integers(0, 255, (SH_ // 2, SW // 2), dtype=np.uint8)).resize((SW, SH_), Image.BICUBIC), np.float32) / 255
tex2 = (rng.random((SH_, SW)) > .07).astype(np.float32)
alpha = np.asarray(st, np.float32) / 255 * np.clip(.55 + .6 * tex, 0, 1) * tex2
stamp = Image.new('RGBA', (SW, SH_), RED + (0,)); stamp.putalpha(Image.fromarray((alpha * 235).astype(np.uint8)))
stamp = stamp.rotate(-11, resample=Image.BICUBIC, expand=True)
im.alpha_composite(stamp, (0, CY + 400))
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok')
