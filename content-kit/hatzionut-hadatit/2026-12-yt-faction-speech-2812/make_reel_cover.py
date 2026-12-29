"""Vertical cover 1080x1920 for the end-of-statement reel (faction meeting 28.12.2026).
Client photo IMG_4477 full-bleed; text on the lower part only (no text on the face). Smotrich's own words -> no quote marks.
v_a: 'אלימות היא כרסום יסודות הדמוקרטיה / אבל אכיפה בררנית חמורה בהרבה'; v_b: 'מים רבים / לא יכבו את המחאה'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda s: ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE, RED = (10,26,30),(43,81,85),(80,146,153),(105,180,189),(173,213,217),(200,32,40)
def base():
    ph = Image.open(HERE + '/photo.jpg').convert('RGB'); ph = ImageEnhance.Contrast(ph.resize((W, int(ph.height * W / ph.width)), Image.LANCZOS)).enhance(1.04).crop((0, 0, W, H))
    a = np.asarray(ph).astype(np.float32); ys = np.arange(H)[:, None, None]
    m = np.clip((ys - 900) / 420, 0, 1) ** 1.1 * .93; a = a * (1 - m) + np.array(NIGHT) * m
    return Image.fromarray(a.astype(np.uint8))
def slant(d, R, y, s, size, fill, col='white'):
    bb = d.textbbox((R, y), s, font=F(size), anchor='ra', direction='rtl')
    d.polygon([(bb[2] + 22, bb[1] - 16), (bb[0] - 26, bb[1] - 10), (bb[0] - 20, bb[3] + 18), (bb[2] + 26, bb[3] + 12)], fill=fill)
    d.text((R, y), s, font=F(size), fill=col, anchor='ra', direction='rtl')
def t(d, R, y, s, size, col):
    d.text((R + 3, y + 4), s, font=F(size), fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), s, font=F(size), fill=col, anchor='ra', direction='rtl')
def foot(d, R, y):
    d.rectangle((R - 8, y, R, y + 46), fill=RED)
    d.text((R - 24, y + 2), 'ישיבת סיעת הציונות הדתית · 28.12.2026', font=F(36), fill=LT, anchor='ra', direction='rtl')
R = W - 70
im = base(); d = ImageDraw.Draw(im)
y = 1210
for ln in ['אלימות היא כרסום', 'יסודות הדמוקרטיה']: t(d, R, y, ln, 84, 'white'); y += 100
y += 36
slant(d, R, y, 'אבל אכיפה בררנית', 92, RED); y += 128
slant(d, R, y, 'חמורה בהרבה', 92, RED); y += 150
foot(d, R, y)
im.save(HERE + '/reel_cover_a.jpg', quality=94)
im = base(); d = ImageDraw.Draw(im)
y = 1300
t(d, R, y, 'מים רבים', 130, 'white'); y += 160
slant(d, R, y, 'לא יכבו את המחאה', 104, RED); y += 190
foot(d, R, y)
im.save(HERE + '/reel_cover_b.jpg', quality=94); print('ok')
