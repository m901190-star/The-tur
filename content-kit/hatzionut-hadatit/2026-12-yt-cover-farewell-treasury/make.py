"""Smotrich YouTube cover (1280x720): farewell speech as Finance Minister, Chief Economist conference.
Photo: Roni Natan (client-supplied, credit in the video description). Text = client's own words. Masked man on the
right is cropped out (tight crop); nothing on Smotrich's face. No logo, no name.
v2: client convention - photo on the right, text on the left (v1 kept in make_v1.py)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1280, 720
NIGHT, TEAL, LT, PALE = (12, 34, 38), (80, 146, 153), (105, 180, 189), (173, 213, 217)   # party palette (client: no orange)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

ph = Image.open(HERE + '/src/photo.jpg').convert('RGB')
s = 1.2; ph = ph.resize((int(ph.width * s), int(ph.height * s)), Image.LANCZOS)   # between v1 (1.11) and the too-tight 1.32
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.1)).enhance(1.05)
im = Image.new('RGB', (W, H)); im.paste(ph, (round(880 - 690 * s), round(230 - 250 * s)))   # masked man's face falls off the right edge
a = np.asarray(im).astype(np.float32)
xx = np.arange(W)[None, :, None]
t = np.clip((830 - xx) / 230, 0, 1) ** 1.1 * .97 + np.clip((xx - 1205) / 45, 0, 1) * .92   # dark panel left; right edge darkened (masked man's shoulder)
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
yy = np.arange(H)[:, None, None]; a *= 1 - .35 * np.clip((yy - 520) / 200, 0, 1)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

R, MW = 640, 580
fit = lambda s, z: next(F(k) for k in range(z, 20, -2) if d.textlength(s, font=F(k), direction='rtl') <= MW)
f1 = fit('נאום הפרידה', 140); d.text((R, 70), 'נאום הפרידה', font=f1, fill='white', anchor='ra', direction='rtl')
y = 70 + f1.size + 40
f2 = fit('מתפקיד שר האוצר', 86); s2 = 'מתפקיד שר האוצר'
bb = d.textbbox((R - 16, y), s2, font=f2, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 20, bb[1] - 14), (bb[2] + 14, bb[1] - 20), (bb[2] + 20, bb[3] + 14), (bb[0] - 14, bb[3] + 20)], fill=TEAL)
d.text((R - 16, y), s2, font=f2, fill='white', anchor='ra', direction='rtl')
y = bb[3] + 56
d.rectangle((R - 90, y, R, y + 7), fill=LT); y += 34
for s3, c in [('4 שנים מאתגרות', LT), ('ומספקות', LT)]:
    f3 = F(78); d.text((R, y), s3, font=f3, fill=c, anchor='ra', direction='rtl'); y += 92
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', f1.size, f2.size, y)
