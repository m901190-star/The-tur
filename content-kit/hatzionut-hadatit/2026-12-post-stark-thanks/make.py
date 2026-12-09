"""Smotrich IG post (4:5): congratulating MK Eliyakim Stark (Belz) for opposing the government. Text = Smotrich's own words.
Photo of Stark (optional, src/stark.jpg) on the left; no text on his face. No logo, no name (client)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (12, 26, 29)
GOLD = (236, 196, 110)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(4)
PHOTO = HERE + '/src/stark.jpg'
CROP = os.environ.get('CROP')  # "x0,y0,x1,y1" on the source

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((xx - 300) / W) ** 2 + ((yy - 420) / H) ** 2) / .9, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t + rng.normal(0, 3, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

TOP = 700
if os.path.exists(PHOTO):
    ph = Image.open(PHOTO).convert('RGB')
    if CROP: ph = ph.crop(tuple(int(v) for v in CROP.split(',')))
    ph = ImageOps.fit(ph, (620, TOP), Image.LANCZOS, centering=(.5, .3)).convert('RGBA')
    m = Image.new('L', ph.size, 255); md = ImageDraw.Draw(m)
    for x in range(420, 620): md.line((x, 0, x, TOP), fill=int(255 * (1 - (x - 420) / 200) ** 1.2))
    for y in range(TOP - 220, TOP): md.line((0, y, 420, y), fill=int(255 * (1 - (y - TOP + 220) / 220) ** 1.2))
    a = np.minimum(np.asarray(m), np.asarray(ph.getchannel('A'))); ph.putalpha(Image.fromarray(a))
    im.alpha_composite(ph, (0, 0))
d = ImageDraw.Draw(im); R = W - 60

# ---- text ----
y = 90
d.text((R, y), 'אני מבקש לברך', font=F(64), fill=PALE, anchor='ra', direction='rtl'); y += 92
for s in ['את שליחו הנאמן', 'של האדמו״ר מבעלזא', 'שליט״א,']:
    d.text((R, y), s, font=F(58), fill='white', anchor='ra', direction='rtl'); y += 76
y += 24
f = F(92); s = 'ח״כ אליקים שטארק'
while d.textlength(s, font=f, direction='rtl') > 600: f = F(f.size - 2)
bb = d.textbbox((R - 16, y), s, font=f, anchor='ra', direction='rtl')
d.rectangle((bb[0] - 22, bb[1] - 16, bb[2] + 16, bb[3] + 18), fill=GOLD)
d.text((R - 16, y), s, font=f, fill=NIGHT, anchor='ra', direction='rtl'); y = bb[3] + 60
d.text((R, y), 'על ההכרעה האמיצה', font=F(58), fill='white', anchor='ra', direction='rtl'); y += 76
d.text((R, y), 'להתנגד לממשלת חילול השם.', font=F(58), fill='white', anchor='ra', direction='rtl')

# ---- closer ----
BY = 1010
d.rectangle((60, BY, R, BY + 4), fill=LT)
f = F(108); s1, s2 = 'המחנה האמוני', 'ישאר מאוחד!'
d.text((W // 2, BY + 50), s1, font=f, fill='white', anchor='ma', direction='rtl')
bb = d.textbbox((W // 2, BY + 178), s2, font=f, anchor='ma', direction='rtl')
d.rectangle((bb[0] - 30, bb[1] - 16, bb[2] + 30, bb[3] + 20), fill=LT)
d.text((W // 2, BY + 178), s2, font=f, fill=NIGHT, anchor='ma', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', y)
