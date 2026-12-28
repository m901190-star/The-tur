"""Reel cover (1080x1920) for Smotrich's personal pages: J&S local-authority heads thank Smotrich & Strook.
Client video frame (IMG_4371 @1.6s, handshake at the event). Quote = Israel Ganz's exact words from the reel. No party logo.
Text in grid-safe band, below faces."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
ph = Image.open(HERE + '/src/frame.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
ph = ph.filter(ImageFilter.UnsharpMask(2, 70, 2)); ph = ImageEnhance.Color(ph).enhance(1.06)
a = np.asarray(ph).astype(np.float32); yy = np.arange(H)[:, None, None]
t = np.clip((yy - 820) / 480, 0, 1) ** 1.2 * .92
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
C = W / 2; y = 1120
d.text((C, y), '״איזה מזל שיש לנו', font=F(88), fill='white', anchor='ma', direction='rtl'); y += 112
d.text((C, y), 'משוגעים כמוך״', font=F(120), fill=LT, anchor='ma', direction='rtl'); y += 196
f = F(66); s = 'ראשי הרשויות ביהודה ושומרון'
bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl')
d.polygon([(bb[0] - 30, bb[1] - 20), (bb[2] + 24, bb[1] - 26), (bb[2] + 30, bb[3] + 20), (bb[0] - 24, bb[3] + 26)], fill=TEAL)
d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 54
d.text((C, y), 'אומרים תודה', font=F(80), fill='white', anchor='ma', direction='rtl'); y += 100
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y)
