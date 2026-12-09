"""Smotrich IG post (4:5), v2 (client: 'less generic'): congratulating MK Eliyakim Stark (Belz).
Left: Stark (client photo, src/stark.jpg) full-bleed, cut by a diagonal edge with a gold rule. Right: dark-teal panel with
the text (Smotrich's own words), name as hero, gold quote mark. Bottom band: closing line. No logo, no name."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (10, 24, 27)
GOLD = (233, 190, 98)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(4)
BAND = 1075

# ---- panel background (right) ----
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((xx - 900) / W) ** 2 + ((yy - 300) / H) ** 2) / .9, 0, 1)[..., None]
bg = np.array(DEEP, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t + rng.normal(0, 3, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

# ---- photo (left), diagonal cut ----
PW = 600
ph = Image.open(HERE + '/src/stark.jpg').convert('RGB')
ph = ImageOps.fit(ph, (PW, BAND), Image.LANCZOS, centering=(.5, .12))
ph = ImageEnhance.Contrast(ph).enhance(1.06)
X_TOP, X_BOT = 560, 450                      # diagonal edge
mask = Image.new('L', (PW, BAND), 0)
ImageDraw.Draw(mask).polygon([(0, 0), (X_TOP, 0), (X_BOT, BAND), (0, BAND)], fill=255)
im.paste(ph, (0, 0), mask)
d = ImageDraw.Draw(im)
d.line((X_TOP + 6, -10, X_BOT + 6, BAND + 10), fill=GOLD, width=10)
# soft shadow at the bottom of the photo into the band
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for y in range(BAND - 90, BAND): sd.line((0, y, W, y), fill=(0, 0, 0, int(120 * ((y - BAND + 90) / 90) ** 2)))
im.alpha_composite(sh); d = ImageDraw.Draw(im)

# ---- text panel ----
R = W - 58
d.text((R + 6, 18), '״', font=F(220), fill=GOLD, anchor='ra')
y = 140
for s in ['אני מבקש לברך', 'את שליחו הנאמן', 'של האדמו״ר מבעלזא', 'שליט״א,']:
    d.text((R, y), s, font=F(42), fill=PALE, anchor='ra', direction='rtl'); y += 54
y += 34
d.text((R, y), 'ח״כ', font=F(60), fill=GOLD, anchor='ra', direction='rtl'); y += 72
for s in ['אליקים', 'שטארק']:
    d.text((R, y), s, font=F(124), fill='white', anchor='ra', direction='rtl'); y += 128
y += 30
d.rectangle((R - 90, y, R, y + 8), fill=GOLD); y += 46
d.text((R, y), 'על', font=F(52), fill='white', anchor='ra', direction='rtl')
f = F(52); s = 'ההכרעה האמיצה'
x1 = R - d.textlength('על ', font=f, direction='rtl')
bb = d.textbbox((x1, y), s, font=f, anchor='ra', direction='rtl')
d.rectangle((bb[0] - 12, bb[1] - 8, bb[2] + 10, bb[3] + 12), fill=GOLD)
d.text((x1, y), s, font=f, fill=NIGHT, anchor='ra', direction='rtl'); y += 74
for s in ['להתנגד לממשלת', 'חילול השם.']:
    d.text((R, y), s, font=F(52), fill='white', anchor='ra', direction='rtl'); y += 70

# ---- bottom band ----
d.rectangle((0, BAND, W, H), fill=NIGHT); d.rectangle((0, BAND, W, BAND + 8), fill=GOLD)
cy = (BAND + 8 + H) // 2
f = F(80)
d.text((W // 2, BAND + 40), 'המחנה האמוני', font=f, fill='white', anchor='ma', direction='rtl')
bb = d.textbbox((W // 2, BAND + 150), 'ישאר מאוחד!', font=f, anchor='ma', direction='rtl')
d.rectangle((bb[0] - 26, bb[1] - 14, bb[2] + 26, bb[3] + 18), fill=LT)
d.text((W // 2, BAND + 150), 'ישאר מאוחד!', font=f, fill=NIGHT, anchor='ma', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', y)
