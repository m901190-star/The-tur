"""Smotrich IG post (4:5) on Kahana, v2 (client: 'more clear and organised').
Top: Kahana photo left (TV still from the kit, 2026-11-post-dirayon/kahana.jpg, red duotone) + headline right.
Below: 2x2 grid of numbered cards, each = a topic tag + an exact fragment from Smotrich's text. Closer line at the bottom.
No logo, no name (client)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
NIGHT, INK, PAPER, DEEP, LT = (16, 20, 24), (24, 28, 32), (243, 240, 235), (43, 81, 85), (105, 180, 189)
RED, RED_D = (204, 34, 46), (70, 8, 14)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

im = Image.new('RGBA', (W, H), PAPER + (255,))
# ---- top block: photo left, headline right ----
TOP = 600
src = Image.open(KIT + '/hatzionut-hadatit/2026-11-post-dirayon/kahana.jpg').convert('RGB')
sc = .635; cw, ch = int(W / sc), int(TOP / sc); x0 = 1224 - int(300 / sc); y0 = 580 - int(270 / sc)
ph = src.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, TOP), Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.4))
g = ImageEnhance.Contrast(ImageOps.grayscale(ph)).enhance(1.2)
ph = ImageOps.colorize(g, black=RED_D, white=(255, 232, 228), mid=(150, 56, 60)).convert('RGBA')
im.paste(NIGHT, (0, 0, W, TOP)); im.alpha_composite(ph)
ov = Image.new('RGBA', (W, TOP), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
import numpy as np
xs = np.clip((np.arange(W) - 380) / 230, 0, 1) ** 1.2 * 255
ys = np.clip((np.arange(TOP) - (TOP - 120)) / 120, 0, 1) ** 2 * 200
a = np.maximum(xs[None, :], ys[:, None]).astype(np.uint8)
ov.paste(NIGHT, (0, 0, W, TOP)); ov.putalpha(Image.fromarray(a))
im.alpha_composite(ov)
d = ImageDraw.Draw(im)
R = W - 60
y = 70
for s, size, marker in [('מתן כהנא מצליח', 70, False), ('בתוך שבועיים', 70, False), ('לשבור כל שיא', 92, True),
                        ('של תרבות שקר', 70, False), ('והרס הממלכתיות', 70, False)]:
    f = F(size)
    if marker:
        y += 14
        bb = d.textbbox((R - 16, y), s, font=f, anchor='ra', direction='rtl')
        d.rectangle((bb[0] - 22, bb[1] - 16, bb[2] + 16, bb[3] + 18), fill=RED)
        d.text((R - 16, y), s, font=f, fill='white', anchor='ra', direction='rtl'); y += int(size * 1.22) + 30
    else:
        d.text((R, y), s, font=f, fill='white', anchor='ra', direction='rtl'); y += int(size * 1.2)

# ---- 2x2 cards ----
CARDS = [('יו״ר הכנסת', ['ממונה ליו״ר כנסת', 'בידיהם של', 'תומכי טרור,', 'בניגוד להבטחותיו']),
         ('סגן היו״ר', ['ממנה לסגנו', 'את יועצו של', 'רב המרצחים', 'ערפאת ימ״ש']),
         ('הממשלה', ['תומך אקטיבית, שוב, בממשלה', 'שנשענת על אויבי ישראל']),
         ('ההתפטרות של טרופר', ['מסתיר מעיני הציבור', 'באופן חסר תקדים', 'את ההתפטרות', 'של חילי טרופר'])]
IMGS = {0: (KIT + '/hatzionut-hadatit/2026-11-post-dirayon/kahana2.jpg', (262, 30, 470, 357)),
        1: (KIT + '/hatzionut-hadatit/2026-12-post-two-governments/src/tibi1.jpg', (170, 130, 1090, 1576)),
        3: (HERE + '/src/tropper.jpg', (40, 20, 260, 366))}
PW = 140
M, GAP = 48, 22; CW = (W - 2 * M - GAP) // 2; CY0, CH = TOP + 36, 290
def wrap(text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f, direction='rtl') <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
for i, (tag, body) in enumerate(CARDS):
    col, row = i % 2, i // 2
    cx1 = W - M - col * (CW + GAP); cx0 = cx1 - CW; cy0 = CY0 + row * (CH + GAP); cy1 = cy0 + CH
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((cx0 + 6, cy0 + 8, cx1 + 6, cy1 + 8), fill=(0, 0, 0, 60))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rectangle((cx0, cy0, cx1, cy1), fill='white')
    d.rectangle((cx0, cy0, cx1, cy0 + 70), fill=INK)
    d.rectangle((cx1 - 78, cy0, cx1, cy0 + 70), fill=RED)
    d.text((cx1 - 39, cy0 + 37), str(i + 1), font=F(48), fill='white', anchor='mm')
    d.text((cx1 - 100, cy0 + 36), tag, font=F(36), fill='white', anchor='rm', direction='rtl')
    tw = CW - 56
    if i in IMGS:
        p, box = IMGS[i]; bh = CH - 70
        pim = Image.open(p).convert('RGB').crop(box).resize((PW, bh), Image.LANCZOS)
        im.paste(pim, (cx0, cy0 + 70)); d = ImageDraw.Draw(im)
        d.rectangle((cx0 + PW, cy0 + 70, cx0 + PW + 5, cy1), fill=RED)
        tw = CW - PW - 50
    f = F(36); lines = body
    while max(d.textlength(l, font=f, direction='rtl') for l in lines) > tw: f = F(f.size - 1)
    lh = int(f.size * 1.3); ty = cy0 + 70 + (CH - 70 - lh * len(lines)) // 2 + 4
    if i == 2:
        lg = Image.open(HERE + '/src/joint-list-logo.webp').convert('RGBA'); lg = lg.crop(lg.getbbox())
        lg = lg.resize((int(lg.width * 78 / lg.height), 78), Image.LANCZOS)
        ly = cy0 + 70 + 22; im.alpha_composite(lg, ((cx0 + cx1 - lg.width) // 2, ly)); d = ImageDraw.Draw(im)
        ty = ly + lg.height + 22
    for l in lines: d.text((cx1 - 28, ty), l, font=f, fill=INK, anchor='ra', direction='rtl'); ty += lh

# ---- closer ----
FY = CY0 + 2 * CH + GAP + 34
d.rectangle((0, FY, W, H), fill=DEEP); d.rectangle((0, FY, W, FY + 6), fill=LT)
s = 'הצלחה קצרת מועד שתיזכר כאפיזודה חולפת מול נצח ישראל'
f = F(40)
while d.textlength(s, font=f, direction='rtl') > W - 100: f = F(f.size - 2)
d.text((W // 2, (FY + 6 + H) // 2), s, font=f, fill='white', anchor='mm', direction='rtl')
cr = 'Photos: Tibi - 102fm, CC BY-SA 4.0; Tropper - Haim Zach, CC BY-SA 3.0; Wikimedia Commons'
c = Image.new('RGBA', (600, 24), (0, 0, 0, 0)); ImageDraw.Draw(c).text((0, 12), cr, font=ImageFont.truetype(KIT + '/fonts/Heebo-Black.ttf', 14), fill=(0, 0, 0, 120), anchor='lm')
im.alpha_composite(c.rotate(90, expand=True), (16, 640))
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', FY)
