"""Smotrich IG post (4:5), v3 (client: no photo background, less generic): MK Eliyakim Stark cut out (cutout.py, colour-key +
GrabCut, no AI) on a deep teal stage with a warm light behind him; closing line as the hero headline on top; Smotrich's
blessing in a white quote card on the right (his own words). No logo, no name."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (9, 22, 26)
GOLD, INK = (236, 192, 96), (20, 30, 34)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(8)

# ---- stage ----
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((xx - 330) / W) ** 2 + ((yy - 700) / H) ** 2) / .75, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
glow = np.exp(-(((xx - 330) / 330) ** 2 + ((yy - 640) / 420) ** 2))[..., None]          # warm light behind him
bg = bg * (1 - .55 * glow) + np.array(GOLD, np.float32) * .55 * glow * .75 + rng.normal(0, 3, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
# fine light rays from the glow
rays = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
for a in np.linspace(-np.pi, np.pi, 36, endpoint=False):
    x1, y1 = 330 + np.cos(a) * 1600, 640 + np.sin(a) * 1600
    x2, y2 = 330 + np.cos(a + .035) * 1600, 640 + np.sin(a + .035) * 1600
    rd.polygon([(330, 640), (x1, y1), (x2, y2)], fill=(255, 236, 190, 16))
im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(3)))

# ---- Stark ----
st = Image.open(HERE + '/src/stark-cut.png').convert('RGBA'); st = st.crop(st.getbbox())
SH = 1000; st = st.resize((int(st.width * SH / st.height), SH), Image.LANCZOS)
sx, sy = -40, H - SH + 10
rim = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rim.paste((255, 226, 160, 255), (sx, sy), st.getchannel('A'))
im.alpha_composite(rim.filter(ImageFilter.GaussianBlur(14)))
im.alpha_composite(st, (sx, sy))
d = ImageDraw.Draw(im)

# ---- hero headline (closing line) ----
R = W - 56
d.text((R + 4, 58 + 5), 'המחנה האמוני', font=F(124), fill=(0, 0, 0, 120), anchor='ra', direction='rtl')
d.text((R, 58), 'המחנה האמוני', font=F(124), fill='white', anchor='ra', direction='rtl')
f = F(124); s = 'ישאר מאוחד!'
bb = d.textbbox((R - 20, 210), s, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 28, bb[1] - 18), (bb[2] + 20, bb[1] - 26), (bb[2] + 28, bb[3] + 18), (bb[0] - 20, bb[3] + 26)], fill=GOLD)
d.text((R - 20, 210), s, font=f, fill=INK, anchor='ra', direction='rtl')

# ---- quote card ----
CX0, CX1, CY0 = 560, W - 50, 520
lines = [('אני מבקש לברך', 40, DEEP), ('את שליחו הנאמן', 40, DEEP), ('של האדמו״ר מבעלזא', 40, DEEP), ('שליט״א,', 40, DEEP)]
card_h = 700
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((CX0 + 10, CY0 + 16, CX1 + 10, CY0 + card_h + 16), 26, fill=(0, 0, 0, 140))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(im)
d.rounded_rectangle((CX0, CY0, CX1, CY0 + card_h), 26, fill=(255, 255, 255))
d.rounded_rectangle((CX0, CY0, CX1, CY0 + 18), 9, fill=TEAL); d.rectangle((CX0, CY0 + 9, CX1, CY0 + 18), fill=TEAL)
d.text((CX1 - 26, CY0 + 6), '״', font=F(150), fill=GOLD, anchor='ra')
TR = CX1 - 40; y = CY0 + 120
fit = lambda s, size, mw: next(F(z) for z in range(size, 10, -1) if d.textlength(s, font=F(z), direction='rtl') <= mw)
for s, z, c in lines:
    d.text((TR, y), s, font=fit(s, z, CX1 - CX0 - 80), fill=c, anchor='ra', direction='rtl'); y += 52
y += 22
d.text((TR, y), 'ח״כ', font=F(46), fill=TEAL, anchor='ra', direction='rtl'); y += 56
f = fit('אליוקים שטארק', 82, CX1 - CX0 - 80)
d.text((TR, y), 'אליוקים שטארק', font=f, fill=INK, anchor='ra', direction='rtl'); y += f.size + 30
d.rectangle((TR - 80, y, TR, y + 7), fill=GOLD); y += 36
for s in ['על ההכרעה האמיצה', 'להתנגד לממשלת', 'חילול השם.']:
    d.text((TR, y), s, font=F(40), fill=INK, anchor='ra', direction='rtl'); y += 52
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', y, CY0 + card_h)
