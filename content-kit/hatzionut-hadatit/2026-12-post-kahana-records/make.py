"""Smotrich IG post (4:5) on Kahana: 'breaks every record' - headline + 4 counts, all exact fragments from Smotrich's text.
Photo: Kahana at the speaker's chair (TV still from the kit, 2026-11-post-dirayon/kahana.jpg), B&W + red tint, blurred a bit to hide moire.
No logo, no name (client)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
NIGHT, DEEP, LT, PALE = (14, 22, 26), (43, 81, 85), (105, 180, 189), (173, 213, 217)
RED, RED_D = (204, 34, 46), (70, 8, 14)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

PH = 700
ph = Image.open(KIT + '/hatzionut-hadatit/2026-11-post-dirayon/kahana.jpg').convert('RGB')
cw = 2000; x0 = 1224 - cw // 2; ch = int(cw * PH / W)
ph = ph.crop((x0, 60, x0 + cw, 60 + ch)).resize((W, PH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.6))
g = ImageEnhance.Contrast(ImageOps.grayscale(ph)).enhance(1.25)
ph = ImageOps.colorize(g, black=RED_D, white=(255, 236, 232), mid=(150, 60, 64)).convert('RGBA')
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.alpha_composite(ph)
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
for y in range(330, PH + 1): od.line((0, y, W, y), fill=(*NIGHT, int(255 * min(1, (y - 330) / (PH - 330)) ** 1.5)))
im.alpha_composite(ov)
d = ImageDraw.Draw(im)
R = W - 60
def fit(s, size, maxw):
    f = F(size)
    while d.textlength(s, font=f, direction='rtl') > maxw: f = F(f.size - 2)
    return f

# ---- headline (exact) ----
y = 470
for s, size, marker in [('מתן כהנא מצליח בתוך שבועיים', 62, False), ('לשבור כל שיא', 96, True), ('של תרבות שקר והרס הממלכתיות', 62, False)]:
    f = fit(s, size, W - 130)
    if marker:
        bb = d.textbbox((R - 14, y), s, font=f, anchor='ra', direction='rtl')
        d.polygon([(bb[0] - 24, bb[1] - 16), (bb[2] + 18, bb[1] - 24), (bb[2] + 26, bb[3] + 16), (bb[0] - 16, bb[3] + 22)], fill=RED)
        d.text((R - 14, y), s, font=f, fill='white', anchor='ra', direction='rtl')
    else:
        d.text((R + 3, y + 4), s, font=f, fill=(0, 0, 0, 160), anchor='ra', direction='rtl')
        d.text((R, y), s, font=f, fill='white', anchor='ra', direction='rtl')
    y += int(f.size * 1.32) + (26 if marker else 0)

# ---- 4 counts (exact fragments) ----
ITEMS = [['ממונה ליו״ר כנסת בידיהם של תומכי טרור,', 'בניגוד להבטחותיו'],
         ['ממנה לסגנו את יועצו', 'של רב המרצחים ערפאת'],
         ['תומך אקטיבית, שוב,', 'בממשלה שנשענת על אויבי ישראל'],
         ['מסתיר מעיני הציבור באופן חסר תקדים', 'את ההתפטרות של חילי טרופר']]
y0, rowh = 815, 118
NR = R - 70
for i, lines in enumerate(ITEMS):
    yy = y0 + i * rowh
    d.rounded_rectangle((R - 54, yy + 6, R, yy + 60), 12, fill=RED)
    d.text((R - 27, yy + 33), str(i + 1), font=F(40), fill='white', anchor='mm')
    f = F(38)
    d.text((NR, yy), lines[0], font=f, fill='white', anchor='ra', direction='rtl')
    d.text((NR, yy + 46), lines[1], font=f, fill=PALE, anchor='ra', direction='rtl')
    if i < 3: d.line((60, yy + rowh - 14, R, yy + rowh - 14), fill=(255, 255, 255, 40), width=2)

# ---- closer (exact) ----
d.rectangle((0, 1290, W, H), fill=DEEP); d.rectangle((0, 1290, W, 1295), fill=LT)
s = 'הצלחה קצרת מועד שתיזכר כאפיזודה חולפת מול נצח ישראל'
d.text((W // 2, 1322), s, font=fit(s, 38, W - 100), fill='white', anchor='mm', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok')
