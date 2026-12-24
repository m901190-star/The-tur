"""Smotrich IG post (4:5): Beit Amra (Meged) blue line approved - the Arutz 7 clipping as a tilted card with a yellow marker
on '1,681 דונם', under his own line 'לא מפסיקים לעבוד עד הרגע האחרון'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
YEL = (255, 222, 0)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(4)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
n = np.asarray(Image.fromarray((rng.random((H // 6, W // 6)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
v = 1 - .45 * (((xx - W / 2) / W) ** 2 + ((yy - H * .55) / H) ** 2) * 2
bg = (np.array(DEEP, np.float32) * (1 + .06 * (n[..., None] - .5)) * v[..., None])
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
R = W - 70
d.text((R + 4, 62 + 6), 'לא מפסיקים לעבוד', font=F(104), fill=(0, 0, 0, 150), anchor='ra', direction='rtl')
d.text((R, 62), 'לא מפסיקים לעבוד', font=F(104), fill='white', anchor='ra', direction='rtl')
f = F(80); t = 'עד הרגע האחרון'; bb = d.textbbox((R, 186), t, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 20, bb[1] - 12), (bb[2] + 16, bb[1] - 18), (bb[2] + 20, bb[3] + 14), (bb[0] - 14, bb[3] + 20)], fill=LT)
d.text((R, 186), t, font=f, fill=NIGHT, anchor='ra', direction='rtl')
# clipping card with a yellow marker on '1,681 דונם' (multiply, so the print stays legible)
c = Image.open(HERE + '/clip.jpg').convert('RGB'); a = np.asarray(c).astype(np.float32)
x0, y0, x1, y1 = 662, 158, 1030, 236
mk = np.zeros(a.shape[:2], np.float32); mk[y0:y1, x0:x1] = 1
lum = a.mean(2, keepdims=True) / 255
hl = np.array(YEL, np.float32) * (1 - lum) + np.array((20, 20, 20), np.float32) * lum   # dark bg -> yellow, white text -> dark
a = a * (1 - mk[..., None]) + hl * mk[..., None]
c = Image.fromarray(a.astype(np.uint8))
cw = 850; c = c.resize((cw, int(c.height * cw / c.width)), Image.LANCZOS).convert('RGBA')
card = Image.new('RGBA', (cw + 24, c.height + 24), (255, 255, 255, 255)); card.alpha_composite(c, (12, 12))
card = card.rotate(-2.2, expand=True, resample=Image.BICUBIC)
sh = Image.new('RGBA', (card.width + 80, card.height + 80), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), (40, 52), card.getchannel('A'))
sh = sh.filter(ImageFilter.GaussianBlur(22)); sh.putalpha(sh.getchannel('A').point(lambda q: int(q * .55)))
cx, cy = (W - card.width) // 2, 292
im.alpha_composite(sh, (cx - 40, cy - 40)); im.alpha_composite(card, (cx, cy))
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', cy + card.height)
