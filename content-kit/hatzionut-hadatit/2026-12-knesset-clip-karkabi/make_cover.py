"""Vertical cover 1080x1920 for Smotrich: MK Maha Karkabi-Sabah's maiden speech, plenum 22.12.2026.
Frame from the Knesset 99 clip (via Yinon's Telegram), credited. Exact quotes (her words -> in quote marks). No party logo."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda s: ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10,26,30),(43,81,85),(80,146,153),(105,180,189),(173,213,217),(234,242,243),(200,32,40)
fr = Image.open(HERE + '/work/frame9.png').convert('RGB').crop((0, 0, 464, 440))
ph = fr.resize((1080, 1024), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
ph = ImageEnhance.Color(ph).enhance(.85)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (0, 0))
# fade photo bottom into night
a = np.asarray(im).astype(np.float32); ys = np.arange(H)[:, None, None]
m = np.clip((ys - 760) / 264, 0, 1); a = a * (1 - m) + np.array(NIGHT) * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
R = W - 70
def t(y, s, size, col, sh=True):
    if sh: d.text((R + 3, y + 4), s, font=F(size), fill=(0, 0, 0), anchor='ra', direction='rtl')
    d.text((R, y), s, font=F(size), fill=col, anchor='ra', direction='rtl')
# kicker
d.rectangle((R - 8, 1012, R, 1064), fill=RED)
R -= 26
t(1012, 'נאום הבכורה של ח״כ מהא כרכבי סבאח', 46, PALE, False)
# quote 1
R += 26
y = 1120
for ln in ['״הנכבה שהתרחשה', 'ב-48׳ היא נקודת', 'המפנה ההיסטורית״']:
    t(y, ln, 92, 'white'); y += 108
# quote 2 on red slanted box
y += 40; s2 = ['״אני עומדת כאן היום', 'כאישה פלסטינית״']
for ln in s2:
    bb = d.textbbox((R, y), ln, font=F(84), anchor='ra', direction='rtl')
    d.polygon([(bb[2] + 24, bb[1] - 16), (bb[0] - 26, bb[1] - 10), (bb[0] - 20, bb[3] + 18), (bb[2] + 28, bb[3] + 12)], fill=RED)
    d.text((R, y), ln, font=F(84), fill='white', anchor='ra', direction='rtl'); y += 122
d.rectangle((R - 300, y + 36, R, y + 40), fill=LT)
t(y + 62, 'מליאת הכנסת · י״ב טבת תשפ״ז · 22.12.2026', 34, LT, False)
d.text((24, 900), 'צילום מסך: ערוץ כנסת 99', font=F(22), fill=(200, 215, 218), anchor='ld', direction='rtl')
im.save(HERE + '/cover.jpg', quality=94); print('ok', y)
