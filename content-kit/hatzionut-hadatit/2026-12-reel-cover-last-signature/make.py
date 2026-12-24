"""Smotrich reel cover (1080x1920): last signature as Finance Minister - 350M offset from the PA to terror victims' families.
Client video frame. Text = Smotrich's own quote. Party palette, no logo/name. Text in grid-safe band (y 285-1635), off his face."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

ph = Image.open(HERE + '/src/frame.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
ph = ph.filter(ImageFilter.UnsharpMask(2, 80, 2)); ph = ImageEnhance.Color(ph).enhance(1.08)
a = np.asarray(ph).astype(np.float32); yy = np.arange(H)[:, None, None]
t = np.clip((yy - 900) / 520, 0, 1) ** 1.2 * .9
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

C = W / 2; y = 1110
d.text((C, y), '״החתימה האחרונה שלי״', font=F(80), fill='white', anchor='ma', direction='rtl'); y += 120
f = F(150); s = '350 מיליון ₪'
bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl')
d.polygon([(bb[0] - 34, bb[1] - 22), (bb[2] + 26, bb[1] - 30), (bb[2] + 34, bb[3] + 22), (bb[0] - 26, bb[3] + 30)], fill=TEAL)
d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 64
d.text((C, y), 'מכספי רשות הטרור', font=F(74), fill='white', anchor='ma', direction='rtl'); y += 92
d.text((C, y), 'למשפחות נפגעי הטרור', font=F(74), fill=LT, anchor='ma', direction='rtl'); y += 92
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y)
