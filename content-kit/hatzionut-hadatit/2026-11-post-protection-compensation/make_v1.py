"""Smotrich IG post (4:5): protection-racket compensation pilot extended by two months (client: only the extension, no 380 stat)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def fit(d, t, size, maxw):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > maxw: f = F(f.size - 2)
    return f
ph = Image.open(HERE + '/photo.jpg').convert('RGB')
ph = ImageOps.fit(ph, (W, 1060), Image.LANCZOS, centering=(.62, .2))
ph = ImageEnhance.Contrast(ph).enhance(1.05)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (0, 0))
fade = np.clip((np.arange(H) - 800) / 320, 0, 1) ** 1.1
im = Image.composite(Image.new('RGB', (W, H), NIGHT), im, Image.fromarray((fade[:, None] * 255).repeat(W, 1).astype(np.uint8))).convert('RGBA')
d = ImageDraw.Draw(im); R = W - 64
# headline
y = 1070
k = 'פיילוט הפיצויים לעסקים שנפגעו מפרוטקשן'
fk = fit(d, k, 44, W - 180); bb = d.textbbox((0, 0), k, font=fk, anchor='ls', direction='rtl'); tw, th = bb[2] - bb[0], bb[3] - bb[1]
d.rounded_rectangle((R - tw - 50, y, R, y + th + 34), 14, fill=LT)
d.text((R - 25, y + 17 - bb[1]), k, font=fk, fill=NIGHT, anchor='rs', direction='rtl')
y += th + 34 + 26
h1 = 'מאריכים בחודשיים נוספים'
fh = fit(d, h1, 112, W - 128)
d.text((R + 5, y + 6), h1, font=fh, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), h1, font=fh, fill='white', anchor='ra', direction='rtl')
y += int(fh.size * 1.18) + 34
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('bottom', y)
