"""Reel cover for the farewell walk-out (1080x1920). Frame 34.6s of the graded/blurred video: smiling, the wall of past
Finance Ministers behind him. 'פרידה ממשרד האוצר' (client's file title) + '4 שנים מאתגרות ומספקות' (his own words).
Party palette, no logo/name, text in grid-safe band and off his face."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NIGHT, TEAL, LT = (10, 26, 30), (80, 146, 153), (105, 180, 189)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
a = np.asarray(Image.open(HERE + '/chk/cover_frame.png').convert('RGB')).astype(np.float32)
yy = np.arange(H)[:, None, None]; t = np.clip((yy - 980) / 480, 0, 1) ** 1.2 * .9
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
C = W / 2; y = 1210
d.text((C, y), 'פרידה', font=F(150), fill='white', anchor='ma', direction='rtl'); y += 182
f = F(96); s = 'ממשרד האוצר'
bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl')
d.polygon([(bb[0] - 30, bb[1] - 20), (bb[2] + 22, bb[1] - 26), (bb[2] + 30, bb[3] + 20), (bb[0] - 22, bb[3] + 26)], fill=TEAL)
d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 62
d.text((C, y), '4 שנים מאתגרות ומספקות', font=F(62), fill=LT, anchor='ma', direction='rtl'); y += 70
im.save(HERE + '/cover.jpg', quality=95); print('ok', y)
