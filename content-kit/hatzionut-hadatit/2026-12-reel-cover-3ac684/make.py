"""Vertical reel cover 1080x1920: Smotrich, faction talk to youth: no violence, no foul language.
Clean frame (no burned captions): work/f.png = 23.2 s (chosen; alts cover_15.5/9.2). His exact words (24.1-27.2, matches burned captions), no quote marks:
'אנחנו לא מרימים יד חס וחלילה על אף אדם'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda s: ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1080, 1920
NIGHT, TEAL, LT, PALE, RED = (10,26,30),(80,146,153),(105,180,189),(173,213,217),(200,32,40)
ph = ImageEnhance.Contrast(Image.open(HERE + '/work/f.png').convert('RGB').resize((W, H), Image.LANCZOS)).enhance(1.04)
a = np.asarray(ph).astype(np.float32); ys = np.arange(H)[:, None, None]
m = np.clip((ys - 860) / 420, 0, 1) ** 1.1 * .92; a = a * (1 - m) + np.array(NIGHT) * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); R = W - 70
def t(y, s, size, col):
    d.text((R + 3, y + 4), s, font=F(size), fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), s, font=F(size), fill=col, anchor='ra', direction='rtl')
def slant(y, s, size, fill):
    bb = d.textbbox((R, y), s, font=F(size), anchor='ra', direction='rtl')
    d.polygon([(bb[2] + 22, bb[1] - 16), (bb[0] - 26, bb[1] - 10), (bb[0] - 20, bb[3] + 18), (bb[2] + 26, bb[3] + 12)], fill=fill)
    d.text((R, y), s, font=F(size), fill='white', anchor='ra', direction='rtl')
t(1225, 'אנחנו לא מרימים יד', 100, 'white')
slant(1370, 'חס וחלילה על אף אדם', 84, RED)
im.save(HERE + '/cover.jpg', quality=94); print('ok')
