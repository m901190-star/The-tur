"""YouTube cover (1280x720): faction-meeting statement 28.12.2026. Client photo IMG_4477 (vertical), cropped square to the right.
Headline = Smotrich's exact words (316-318 s): מים רבים, לא יכבו את המחאה."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT, RED = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28), (200, 32, 40)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB'); sw, sh = src.size
src = src.crop((0, int(sh * .17), sw, int(sh * .17) + int(sw * .98)))
s = H / src.height; ph = src.resize((int(src.width * s), H), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.95)).enhance(1.06)
X0 = W - ph.width + 20; im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (X0, 0))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((X0 + 300 - xs) / 270, 0, 1)[None, :, None] ** .9
panel = np.array(DEEP, np.float32) * .5 + np.array(NIGHT, np.float32) * .5
a = a * (1 - m) + panel * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
R = 690
k = 'סמוטריץ׳ בפתח ישיבת הסיעה'
d.text((R, 120), k, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(40), direction='rtl'), 176, R, 181), fill=LT)
y = 225
for t in ['מים רבים', 'לא יכבו']:
    d.text((R + 4, y + 5), t, font=F(118), fill=(0, 0, 0), anchor='ra', direction='rtl')
    d.text((R, y), t, font=F(118), fill='white', anchor='ra', direction='rtl'); y += 122
t2 = 'את המחאה'; f = F(118); bb = d.textbbox((R, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 14), (bb[0] - 18, bb[1] - 8), (bb[0] - 12, bb[3] + 16), (bb[2] + 18, bb[3] + 10)], fill=RED)
d.text((R, y), t2, font=f, fill='white', anchor='ra', direction='rtl'); y = bb[3] + 46
d.text((R, y), 'י״ח טבת תשפ״ז · 28.12.2026', font=F(34), fill=PALE, anchor='ra', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok', y)
