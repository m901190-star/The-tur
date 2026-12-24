"""Reel cover (1080x1920) for Smotrich at tonight's rally (client photo: from behind, facing the crowd in the rain).
Text = Smotrich's own words; placed on the lower part (his back / podium), inside the 4:5 grid-safe band (y 285-1635)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
LT, PALE, NIGHT, RED = (105, 180, 189), (173, 213, 217), (8, 14, 24), (204, 34, 46)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

ph = Image.open(HERE + '/photo.jpg').convert('RGB')
ph = ph.resize((int(ph.width * H / ph.height), H), Image.LANCZOS)
ph = ph.crop(((ph.width - W) // 2, 0, (ph.width - W) // 2 + W, H))
im = ImageEnhance.Contrast(ph).enhance(1.05).convert('RGBA')
yy = np.arange(H)[:, None]
a = np.clip((yy - 1050) / 420, 0, 1) ** 1.3 * 235
ov = np.zeros((H, W, 4), np.uint8); ov[..., :3] = NIGHT; ov[..., 3] = np.repeat(a, W, 1).astype(np.uint8)
im.alpha_composite(Image.fromarray(ov))
d = ImageDraw.Draw(im); R = W - 70

y = 1235
f = F(150); s = 'עם ישראל חי'
bb = d.textbbox((R - 20, y), s, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 28, bb[1] - 20), (bb[2] + 22, bb[1] - 28), (bb[2] + 30, bb[3] + 20), (bb[0] - 20, bb[3] + 28)], fill=RED)
d.text((R - 20, y), s, font=f, fill='white', anchor='ra', direction='rtl'); y += 210
d.text((R, y), 'לא מתייאש ולא נבהל.', font=F(78), fill='white', anchor='ra', direction='rtl'); y += 104
d.text((R, y), 'אנחנו ננצח.', font=F(96), fill=LT, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y + 96)
