"""RZ Instagram carousel (4:5): Yair Golan then (June 2024, police vs MK Naama Lazimi) and now (police restraint with elected officials).
Slide 1: his own words, quoted exactly (omission marked (...)); slides 2-3: the screenshots themselves.
Caption is Smotrich's text, verbatim (caption.txt)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, MIST, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (234, 242, 243), (14, 30, 33)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(3)

def bg(top=DEEP, bot=NIGHT):
    t = np.linspace(0, 1, H)[:, None, None]; a = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    a = np.repeat(a, W, 1) + rng.normal(0, 3, (H, W, 3)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def logo(im, w=200):
    lg = Image.open(KIT + '/clients/hatzionut-hadatit/logo.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
    lg = lg.resize((w, round(lg.height * w / lg.width)), Image.LANCZOS); im.alpha_composite(lg, (W - 60 - w, 56)); return lg.height

def pill(d, xr, y, t, f, fill, col='white'):
    tw = d.textlength(t, font=f, direction='rtl'); a, b = f.getbbox('אב')[1], f.getbbox('אב')[3]
    d.rounded_rectangle((xr - tw - 56, y + a - 16, xr, y + b + 18), radius=14, fill=fill)
    d.text((xr - 28, y), t, font=f, fill=col, anchor='ra', direction='rtl')

def lines(d, xr, y, ls, f, lh):
    for t, col in ls:
        d.text((xr, y), t, font=f, fill=col, anchor='ra', direction='rtl'); y += lh
    return y

R = W - 80
# ---------- slide 1: his words, then and now ----------
im = bg(); d = ImageDraw.Draw(im); logo(im)
fq, fa = F(54), F(34)
# then
pill(d, R, 230, 'יוני 2024', F(40), NIGHT, PALE)
d.text((80, 150), '“', font=F(260), fill=TEAL + (255,), anchor='la')
y = lines(d, R, 320, [('אלימות המשטרה שהופנתה הערב', 'white'), ('כלפי ח״כ נעמה לזימי (...)', 'white'),
                      ('היא חציית קו אדום,', LT), ('מבהילה ומזכירה משטרים טוטליטריים', LT)], fq, 72)
d.text((R, y + 12), 'יאיר גולן, 30 ביוני 2024', font=fa, fill=PALE, anchor='ra', direction='rtl')
# divider
d.line((80, 730, R, 730), fill=TEAL, width=3)
# now
pill(d, R, 790, 'היום', F(40), LT, NIGHT)
y = lines(d, R, 880, [('לשוטרות ולשוטרים יהיה גיבוי מלא', 'white'), ('ממני למילוי תפקידם.', 'white'),
                      ('איפוק אינו ויתור על אכיפת החוק,', 'white'), ('ומעמד ציבורי אינו מקנה', LT), ('זכות להפר אותו', LT)], fq, 72)
d.text((R, y + 12), 'יאיר גולן, היום', font=fa, fill=PALE, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/slide-1.jpg', quality=93)

# ---------- slides 2-3: the screenshots ----------
def shot(src, crop, label, lab_fill, lab_col, out):
    im = bg(); d = ImageDraw.Draw(im); logo(im)
    s = Image.open(HERE + '/src/' + src).convert('RGB'); s = s.crop(crop)
    sw = W - 120; s = s.resize((sw, round(s.height * sw / s.width)), Image.LANCZOS)
    maxh = H - 330 - 60
    if s.height > maxh: s = s.resize((round(s.width * maxh / s.height), maxh), Image.LANCZOS)
    x, y = (W - s.width) // 2, 300 + (maxh - s.height) // 2
    m = Image.new('L', s.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s.width - 1, s.height - 1), radius=28, fill=255)
    sh = Image.new('RGBA', (W, H)); sh.paste((0, 0, 0, 170), (x + 10, y + 18), m); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    im.paste(s, (x, y), m)
    pill(d, R, 200, label, F(44), lab_fill, lab_col)
    im.convert('RGB').save(HERE + '/' + out, quality=93)

shot('tweet-2024.jpg', (0, 0, 1098, 1280), 'יוני 2024', NIGHT, PALE, 'slide-2.jpg')
shot('tweet-now.jpg', (0, 0, 1206, 1003), 'היום', LT, NIGHT, 'slide-3.jpg')
print('ok')
