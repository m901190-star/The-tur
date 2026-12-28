"""Smotrich IG story (9:16), v2: support for protest organizer Berale Krombie at today's faction meeting (28.12.2026).
Collage look: two client photos as tilted prints (top / bottom) on a grained teal field, taped; text in the middle band.
Photos: IMG_4468 (top), IMG_4473 (bottom). No party logo added (it's on the backdrop)."""
import os, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (234, 242, 243), (200, 32, 40)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(7)
# background: deep teal, vertical light falloff + grain
yy = np.linspace(0, 1, H)[:, None, None]
bg = np.array(DEEP, np.float32) * (1 - .45 * np.abs(yy - .5) * 2) + np.array(NIGHT, np.float32) * (.45 * np.abs(yy - .5) * 2)
bg = np.broadcast_to(bg, (H, W, 3)).copy() + rng.normal(0, 7, (H, W, 1))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

def print_(src, box, w, ang, cx, cy, tapes):
    p = Image.open(HERE + '/' + src).convert('RGB').crop(box)
    p = ImageEnhance.Contrast(p).enhance(1.05); h = round(w * p.height / p.width); p = p.resize((w, h), Image.LANCZOS)
    b = 16; card = Image.new('RGBA', (w + 2 * b, h + 2 * b), ICE + (255,)); card.paste(p, (b, b))
    sh = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((40, 52, 40 + card.width, 52 + card.height), fill=(0, 0, 0, 150)); sh = sh.filter(ImageFilter.GaussianBlur(18))
    sh.alpha_composite(card, (40, 40)); r = sh.rotate(ang, Image.BICUBIC, expand=True)
    im.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))
    for tx, ty, ta in tapes:                                    # translucent tape strips
        t = Image.new('RGBA', (170, 46), PALE + (175,)); td = ImageDraw.Draw(t)
        for k in range(0, 170, 9): td.line((k, 0, k, 46), fill=ICE + (40,))
        t = t.rotate(ta, Image.BICUBIC, expand=True); im.alpha_composite(t, (int(tx - t.width / 2), int(ty - t.height / 2)))

print_('photo1.jpg', (0, 0, 2000, 1126), 930, 2.6, W / 2 + 8, 420, [(W / 2 - 330, 118, -8), (W / 2 + 350, 140, 10)])
print_('photo2.jpg', (0, 200, 2000, 1126), 930, -2.2, W / 2 - 6, 1500, [(W / 2 + 320, 1752, -6), (W / 2 - 300, 1238, 7)])

d = ImageDraw.Draw(im); R = W - 92
y = 818
k = 'היום בישיבת סיעת הציונות הדתית'; d.text((R, y), k, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(40), direction='rtl'), y + 56, R, y + 61), fill=LT)
y += 84
f = F(150); t = 'חיזוק'
d.text((R + 5, y + 6), t, font=f, fill=NIGHT, anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill='white', anchor='ra', direction='rtl')
tw = d.textlength(t, font=f, direction='rtl')
d.text((R - tw - 30, y + 46), 'למארגן', font=F(64), fill=PALE, anchor='ra', direction='rtl')
d.text((R - tw - 30, y + 108), 'המחאה', font=F(64), fill=PALE, anchor='ra', direction='rtl')
y += 168
n = 'ברל׳ה קרומבי'; fn = F(92); bb = d.textbbox((R, y), n, font=fn, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 22, bb[1] - 16), (bb[0] - 26, bb[1] - 6), (bb[0] - 18, bb[3] + 18), (bb[2] + 28, bb[3] + 8)], fill=RED)
d.text((R, y), n, font=fn, fill='white', anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/story.jpg', quality=95); print('ok', bb)
