"""Smotrich IG story (9:16), v3: support for protest organizer Berale Krombie at today's faction meeting (28.12.2026).
Editorial layout: photo top (slanted cut), light paper middle with the text, photo bottom (slanted cut), red seam lines.
Statement lines = Smotrich's exact words from today's faction statement (5:16-5:25), no quote marks (his own wording).
Photos: IMG_4468 (top), IMG_4473 (bottom). No party logo added (it's on the backdrop)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'; NS = HERE + '/../../fonts/NotoSansHebrew-VF.ttf'
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (234, 242, 243), (200, 32, 40)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
def N(s, wgt=500):
    f = ImageFont.truetype(NS, s, layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_axes([wgt])
    except Exception: pass
    return f
rng = np.random.default_rng(3)
paper = np.full((H, W, 3), ICE, np.float32) + rng.normal(0, 4, (H, W, 1))
im = Image.fromarray(np.clip(paper, 0, 255).astype(np.uint8)).convert('RGBA')
def photo(src, box, y0, y1):
    p = Image.open(HERE + '/' + src).convert('RGB').crop(box); p = ImageEnhance.Contrast(p).enhance(1.05)
    hh = y1 - y0; s = max(W / p.width, hh / p.height); p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
    x = (p.width - W) // 2; return p.crop((x, 0, x + W, hh))
TOPB, BOTT = 640, 1470                 # slant: top photo ends 700 (right) .. 800 (left); bottom starts 1470 (right) .. 1370 (left)
top = photo('photo1.jpg', (130, 0, 1870, 1126), 0, 740)
m = Image.new('L', (W, 740), 0); ImageDraw.Draw(m).polygon([(0, 0), (W, 0), (W, TOPB), (0, 740)], fill=255); im.paste(top, (0, 0), m)
bot = photo('photo2.jpg', (0, 150, 2000, 1126), 1370, H)
m = Image.new('L', (W, H - 1370), 0); ImageDraw.Draw(m).polygon([(0, 0), (W, BOTT - 1370), (W, H - 1370), (0, H - 1370)], fill=255); im.paste(bot, (0, 1370), m)
d = ImageDraw.Draw(im)
d.line([(0, 740), (W, TOPB)], fill=RED, width=10); d.line([(0, 1370), (W, BOTT)], fill=TEAL, width=10)
R = W - 80
# kicker
y = 800; d.ellipse((R - 22, y + 14, R, y + 36), fill=RED)
d.text((R - 38, y), 'היום בישיבת סיעת הציונות הדתית', font=N(36, 700), fill=DEEP, anchor='ra', direction='rtl')
y += 64
d.text((R, y), 'חיזוק למארגן המחאה', font=F(84), fill=NIGHT, anchor='ra', direction='rtl'); y += 100
n = 'ברל׳ה קרומבי'; fn = F(100); bb = d.textbbox((R, y), n, font=fn, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 22, bb[1] - 16), (bb[0] - 26, bb[1] - 8), (bb[0] - 18, bb[3] + 18), (bb[2] + 28, bb[3] + 10)], fill=TEAL)
d.text((R, y), n, font=fn, fill='white', anchor='ra', direction='rtl'); y = bb[3] + 46
# statement (exact words)
d.rectangle((R - 6, y + 4, R, y + 186), fill=RED)
for i, l in enumerate(['מים רבים, לא יכבו את המחאה.', 'נמשיך בעזרת השם עד שנחזיר את ישראל', 'לידי הרוב היהודי, לידיים ציוניות.']):
    d.text((R - 28, y + i * 58), l, font=N(40, 600 if i else 800), fill=NIGHT if i == 0 else DEEP, anchor='ra', direction='rtl')
y += 196
d.text((R - 28, y), 'בצלאל סמוטריץ׳', font=F(40), fill=RED, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/story.jpg', quality=95); print('ok', y)
