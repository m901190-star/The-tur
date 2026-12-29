"""Vertical cover 1080x1920 for reel 2 (Shin Bet detention). Frame from the speech (Knesset 99 feed, 261 s), cropped above the burned-in banner.
Smotrich's own exact words (no quote marks): 'ישבתי אז שלושה שבועות במעצר שב״כ' (290.8-294.0), 'תראו כמה מהר זה קורה שוב' (319.6-322.0)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda s: ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE, RED = (10,26,30),(43,81,85),(80,146,153),(105,180,189),(173,213,217),(200,32,40)
fr = Image.open(HERE + '/work/f261.png').convert('RGB').crop((330, 0, 870, 555))
ph = ImageEnhance.Contrast(fr.resize((1080, 1110), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 70, 2))).enhance(1.04)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (0, 0))
a = np.asarray(im).astype(np.float32); ys = np.arange(H)[:, None, None]
m = np.clip((ys - 820) / 290, 0, 1); a = a * (1 - m) + np.array(NIGHT) * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); R = W - 70
def t(y, s, size, col):
    d.text((R + 3, y + 4), s, font=F(size), fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), s, font=F(size), fill=col, anchor='ra', direction='rtl')
def slant(y, s, size, fill):
    bb = d.textbbox((R, y), s, font=F(size), anchor='ra', direction='rtl')
    d.polygon([(bb[2] + 22, bb[1] - 16), (bb[0] - 26, bb[1] - 10), (bb[0] - 20, bb[3] + 18), (bb[2] + 26, bb[3] + 12)], fill=fill)
    d.text((R, y), s, font=F(size), fill='white', anchor='ra', direction='rtl')
d.rectangle((R - 8, 1080, R, 1126), fill=RED)
d.text((R - 24, 1082), 'נאום במליאה · הצעת אי אמון', font=F(38), fill=LT, anchor='ra', direction='rtl')
t(1180, 'ישבתי אז שלושה שבועות', 78, 'white')
slant(1300, 'במעצר שב״כ', 128, RED)
d.rectangle((R - 360, 1500, R, 1505), fill=TEAL)
t(1548, 'תראו כמה מהר', 72, PALE)
t(1636, 'זה קורה שוב', 72, PALE)
d.text((R, 1780), 'מליאת הכנסת · 28.12.2026', font=F(34), fill=LT, anchor='ra', direction='rtl')
d.text((24, 1060), 'צילום מסך: ערוץ כנסת 99', font=F(22), fill=(200, 215, 218), anchor='ld', direction='rtl')
im.save(HERE + '/cover_shabak.jpg', quality=94); print('ok')
