"""Smotrich IG post (4:5): protection-racket compensation pilot extended by two months.
Photo top, headline (exact words), a '380' stat card with a shield. Exact phrases from his text only."""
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
ph = ImageOps.fit(ph, (W, 800), Image.LANCZOS, centering=(.62, .2))
ph = ImageEnhance.Contrast(ph).enhance(1.05)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (0, 0))
fade = np.clip((np.arange(H) - 470) / 330, 0, 1) ** 1.1
im = Image.composite(Image.new('RGB', (W, H), NIGHT), im, Image.fromarray((fade[:, None] * 255).repeat(W, 1).astype(np.uint8))).convert('RGBA')
d = ImageDraw.Draw(im); R = W - 64
# headline
y = 640
k = 'פיילוט הפיצויים לעסקים שנפגעו מפרוטקשן'
fk = fit(d, k, 44, W - 180); bb = d.textbbox((0, 0), k, font=fk, anchor='ls', direction='rtl'); tw, th = bb[2] - bb[0], bb[3] - bb[1]
d.rounded_rectangle((R - tw - 50, y, R, y + th + 34), 14, fill=LT)
d.text((R - 25, y + 17 - bb[1]), k, font=fk, fill=NIGHT, anchor='rs', direction='rtl')
y += th + 34 + 26
h1 = 'מאריכים בחודשיים נוספים'
fh = fit(d, h1, 112, W - 128)
d.text((R + 5, y + 6), h1, font=fh, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), h1, font=fh, fill='white', anchor='ra', direction='rtl')
y += int(fh.size * 1.18) + 34
# stat card
CX0, CY0, CX1, CY1 = 64, y, W - 64, y + 300
card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
cd.rounded_rectangle((CX0, CY0, CX1, CY1), 28, fill=DEEP + (235,)); cd.rectangle((CX1 - 10, CY0 + 30, CX1, CY1 - 30), fill=LT + (255,))
im.alpha_composite(card); d = ImageDraw.Draw(im)
# shield icon (left side of the card)
sx, sy, sw = CX0 + 130, CY0 + 150, 78
pts = [(sx, sy - sw), (sx + sw * .85, sy - sw * .62), (sx + sw * .72, sy + sw * .35), (sx, sy + sw), (sx - sw * .72, sy + sw * .35), (sx - sw * .85, sy - sw * .62)]
d.polygon(pts, fill=LT); d.line([(sx - 30, sy + 2), (sx - 6, sy + 28), (sx + 34, sy - 22)], fill=NIGHT, width=12, joint='curve')
# number + label (RTL: number on the right)
num = '380'; fn = F(150)
kw = d.textlength('כ-', font=F(70), direction='rtl'); nx = CX1 - 50
d.text((nx, CY0 + 72), 'כ-', font=F(70), fill=PALE, anchor='ra', direction='rtl')          # RTL: 'כ-' reads first, on the right
d.text((nx - kw - 14, CY0 + 40), num, font=fn, fill='white', anchor='ra')
lab1, lab2 = 'תיקי חקירה בגין סחיטת או גביית', 'דמי חסות נפתחו במשטרה בחודשיים האלה'
fl = fit(d, lab2, 40, CX1 - CX0 - 300)
d.text((CX1 - 50, CY0 + 200), lab1, font=fl, fill=PALE, anchor='ra', direction='rtl')
d.text((CX1 - 50, CY0 + 248), lab2, font=fl, fill=PALE, anchor='ra', direction='rtl')
# bottom line
yb = CY1 + 36
t = 'המנגנון שבנינו עומד מאחורי בעלי העסקים'
ft = fit(d, t, 46, W - 140)
d.text((R, yb), t, font=ft, fill='white', anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('bottom', yb + 60)
