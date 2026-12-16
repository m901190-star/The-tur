"""YouTube cover (1280x720): Smotrich on the RIGHT, text on the LEFT. Exact words from the client:
'אנחנו בפתחו של אסון לאומי' / 'ממשלת שמאל קיצונית, שתגרום נזקים אדירים לביטחון, להתיישבות, לכלכלה ולזהות היהודית'"""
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
d.text((R, 160), k, font=F(38), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(38), direction='rtl'), 214, R, 219), fill=LT)
def fit(t, size):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > MAXW: f = F(f.size - 2)
    return f
def line(t, y, size, col='white', shadow=True):
    f = fit(t, size)
    if shadow: d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl')
    d.text((R, y), t, font=f, fill=col, anchor='ra', direction='rtl'); return f
d.text((R + 8, 228), '״', font=F(120), fill=LT, anchor='la')     # opening quote mark
y = 265
f = line('אנחנו בפתחו של', y, 96); y += int(f.size * 1.1)
RED = (204, 34, 46)
t2 = 'אסון לאומי'; f = fit(t2, 118); bb = d.textbbox((R, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 12), (bb[0] - 16, bb[1] - 6), (bb[0] - 10, bb[3] + 14), (bb[2] + 18, bb[3] + 8)], fill=RED)
d.text((R, y), t2, font=f, fill='white', anchor='ra', direction='rtl'); y += int(f.size * 1.25)
for t in ['ממשלת שמאל קיצונית, שתגרום נזקים אדירים', 'לביטחון, להתיישבות, לכלכלה ולזהות היהודית']:
    f = line(t, y, 40, PALE); y += int(f.size * 1.25)
im.save(HERE + '/cover.jpg', quality=95); print('ok', y)
