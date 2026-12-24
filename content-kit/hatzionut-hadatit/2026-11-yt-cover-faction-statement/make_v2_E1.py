"""YouTube cover v2 (1280x720): Smotrich on the RIGHT, text on the LEFT. Quote = his exact words (statement text from the client):
'עצירת הבנייה בE1 ובעיקר השתיקה של מי שמתיימרים להיות מנהיגים- היא טעות קשה.'"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
YEL = (255, 222, 0)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')
s = H / src.height; ph = src.resize((int(src.width * s), H), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.9)).enhance(1.08)
X0 = 250                                   # face (src x~690) lands at ~930: right side of the frame
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (X0, 0))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((800 - xs) / 270, 0, 1)[None, :, None] ** .9       # opaque up to x=530 (hides the Knesset-99 bug), fades out by 800
panel = np.array(DEEP, np.float32) * .5 + np.array(NIGHT, np.float32) * .5
a = a * (1 - m) + panel * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
R, L = 700, 50; MAXW = R - L
k = 'סמוטריץ׳ בפתח ישיבת הסיעה'
d.text((R, 118), k, font=F(38), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(38), direction='rtl'), 172, R, 177), fill=LT)
def fit(t, size):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > MAXW: f = F(f.size - 2)
    return f
def line(t, y, size, col='white', shadow=True):
    f = fit(t, size)
    if shadow: d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl')
    d.text((R, y), t, font=f, fill=col, anchor='ra', direction='rtl'); return f
d.text((R + 8, 178), '״', font=F(120), fill=LT, anchor='la')     # opening quote mark, hanging right
y = 210
HEEBO = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'Heebo-Black.ttf'))
f = fit('עצירת הבנייה ב־E1', 104); fl = ImageFont.truetype(HEEBO, int(f.size * .92))
he = 'עצירת הבנייה ב־'; wh = d.textlength(he, font=f, direction='rtl')
for dx, dy, col in ((4, 5, (0, 0, 0)), (0, 0, 'white')):
    d.text((R + dx, y + dy), he, font=f, fill=col, anchor='ra', direction='rtl')
    d.text((R - wh + dx - 4, y + dy + int(f.size * .80)), 'E1', font=fl, fill=col, anchor='rs')   # Latin glyphs from Heebo, baseline-matched
y += int(f.size * 1.02)
for t in ['ובעיקר השתיקה של מי', 'שמתיימרים להיות מנהיגים']:
    f = line(t, y, 64, PALE); y += int(f.size * 1.08)
y += 12
f = fit('היא טעות קשה', 104); d.text((R + 4, y + 5), 'היא', font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), 'היא', font=f, fill='white', anchor='ra', direction='rtl'); wa = d.textlength('היא ', font=f, direction='rtl')
t2 = 'טעות קשה'; xr = R - wa; bb = d.textbbox((xr, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 12), (bb[0] - 16, bb[1] - 6), (bb[0] - 10, bb[3] + 14), (bb[2] + 18, bb[3] + 8)], fill=(204, 34, 46))
d.text((xr, y), t2, font=f, fill='white', anchor='ra', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok', y, bb)
