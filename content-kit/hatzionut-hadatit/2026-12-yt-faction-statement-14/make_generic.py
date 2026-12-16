"""YouTube cover (1280x720), weekly faction statement 14.12.2026 / ד׳ טבת תשפ״ז. Smotrich right, teal text panel left.
Generic version (no quote yet - the speech video was not received)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')
ph = src.crop((0, 500, src.width, 1300)); s = H / ph.height; ph = ph.resize((round(ph.width * s), H), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.95)).enhance(1.06)
X0 = 930 - round(500 * s)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (X0, 0))
if X0 + ph.width < W: im.paste(ph.crop((ph.width - (W - X0 - ph.width), 0, ph.width, H)).transpose(Image.FLIP_LEFT_RIGHT), (X0 + ph.width, 0))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((820 - xs) / 300, 0, 1)[None, :, None] ** .9
panel = np.array(DEEP, np.float32) * .55 + np.array(NIGHT, np.float32) * .45
im = Image.fromarray((a * (1 - m) + panel * m).astype(np.uint8)); d = ImageDraw.Draw(im)
R = 690
k = 'ישיבת סיעת הציונות הדתית'
d.text((R, 120), k, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(40), direction='rtl'), 176, R, 181), fill=LT)
y = 215
for t, sz in (('ההצהרה', 120), ('השבועית', 120)):
    f = F(sz); d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill='white', anchor='ra', direction='rtl'); y += 122
y += 22
pill = 'ד׳ טבת תשפ״ז · 14.12.2026'; pf = F(40); tw = d.textlength(pill, font=pf, direction='rtl')
d.rounded_rectangle((R - tw - 52, y, R, y + 66), 33, fill=LT); d.text((R - 26, y + 33), pill, font=pf, fill=NIGHT, anchor='rm', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok')
