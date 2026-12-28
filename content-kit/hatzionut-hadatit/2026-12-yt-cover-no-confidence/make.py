"""YouTube cover 1280x720 v2 - Smotrich, no-confidence motion against the minority government (28.12.2026).
Photo: client's photo from today in the Knesset (IMG_4477), right side. Left: night panel over the dimmed plenum (credit kept).
No speech footage yet: headline = the topic as the client phrased it (no quote)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
F = lambda s: ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1280, 720
NIGHT, DEEP, TEAL, LT, PALE, RED = (10, 26, 32), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (200, 32, 40)
bg = Image.open(HERE + '/src/knesset-bg.jpg').convert('RGB'); r = max(W / bg.width, H / bg.height)
bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1)).crop((0, 0, W, H))
bg = Image.blend(ImageEnhance.Color(bg).enhance(.3).filter(ImageFilter.GaussianBlur(3)), Image.new('RGB', (W, H), NIGHT), .8)
src = Image.open(HERE + '/src/smotrich_2812.jpg').convert('RGB'); sw, sh = src.size
src = src.crop((0, int(sh * .17), sw, int(sh * .17) + int(sw * .98)))
src = ImageEnhance.Contrast(src).enhance(1.05); s = H / src.height; ph = src.resize((int(src.width * s), H), Image.LANCZOS)
X0 = W - ph.width + 20
canvas = bg.copy(); canvas.paste(ph, (X0, 0))
a = np.asarray(canvas).astype(np.float32); b = np.asarray(bg).astype(np.float32); xs = np.arange(W)
m = np.clip((X0 + 300 - xs) / 280, 0, 1)[None, :, None] ** .9
im = Image.fromarray((a * (1 - m) + b * m).astype(np.uint8)); d = ImageDraw.Draw(im)
R = 690
def t(y, s, size, col):
    d.text((R + 4, y + 5), s, font=F(size), fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), s, font=F(size), fill=col, anchor='ra', direction='rtl')
t(96, 'נאום יו״ר הציונות הדתית', 42, PALE); d.rectangle((R - 450, 158, R, 163), fill=LT)
t(196, 'הצעת', 96, 'white')
s_ = 'אי אמון'; f = F(124); bb = d.textbbox((R, 306), s_, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 14), (bb[0] - 18, bb[1] - 8), (bb[0] - 12, bb[3] + 16), (bb[2] + 18, bb[3] + 10)], fill=RED)
d.text((R, 306), s_, font=f, fill='white', anchor='ra', direction='rtl')
t(474, 'בממשלת המיעוט', 76, 'white')
d.text((R, 612), 'מליאת הכנסת · י״ח טבת תשפ״ז · 28.12.2026', font=F(28), fill=LT, anchor='ra', direction='rtl')
d.text((12, H - 10), 'צילום רקע: נועם מושקוביץ / דני שם טוב, דוברות הכנסת', font=F(13), fill=(200, 215, 218), anchor='ld', direction='rtl')
im.save(HERE + '/cover.jpg', quality=94); print('ok')
