"""Smotrich IG post (4:5): 'גם הבוקר, / אחים. / יהודים. / זמן אחדות!' (his exact words).
Background: his rally photo (from behind, facing the crowd) - he is moved right, the words stack down the left like a chant."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')                     # 2576x1450, him at x~1417
s = .62; sm = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)   # zoomed out: him + the crowd
PX, PY = -80, H - sm.height                                              # bottom-aligned, he lands at ~x 800
bg = src.resize((W // 6, H // 6)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BICUBIC)   # bokeh fill above
ph = bg.copy(); mk = Image.new('L', sm.size, 255); md = np.asarray(mk, np.float32).copy(); md[:120] *= np.linspace(0, 1, 120)[:, None]
ph.paste(sm, (PX, PY), Image.fromarray(md.astype(np.uint8)))
ph = ImageEnhance.Color(ph).enhance(.85)
a = np.asarray(ph).astype(np.float32); xs = np.arange(W)[None, :, None]
m = np.clip((720 - xs) / 560, 0, 1) ** 1.1
a = a * (1 - .82 * m) + np.array(NIGHT, np.float32) * (.82 * m)
a *= 1 - .3 * np.clip((np.arange(H)[:, None, None] - 1000) / 350, 0, 1)
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(im); L = 70
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
def word(t, y, size, fill, right=None):
    f = F(size); x = right if right else L + ld.textlength(t, font=f, direction='rtl')
    ld.text((x + 5, y + 7), t, font=f, fill=(0, 0, 0, 170), anchor='ra', direction='rtl')
    ld.text((x, y), t, font=f, fill=fill, anchor='ra', direction='rtl'); return f
R = 600
word('גם הבוקר,', 200, 64, PALE, R)
word('אחים.', 300, 190, (255, 255, 255, 255), R)
word('יהודים.', 500, 190, (255, 255, 255, 255), R)
# 'זמן אחדות!' on a teal band - the point of the post
f = F(150); t = 'זמן אחדות!'; tw = ld.textlength(t, font=f, direction='rtl')
while tw > R - 40: f = F(f.size - 4); tw = ld.textlength(t, font=f, direction='rtl')
y = 760; bb = ld.textbbox((R, y), t, font=f, anchor='ra', direction='rtl')
ld.polygon([(bb[0] - 26, bb[1] - 18), (bb[2] + 22, bb[1] - 26), (bb[2] + 28, bb[3] + 18), (bb[0] - 20, bb[3] + 26)], fill=LT + (255,))
ld.text((R, y), t, font=f, fill=NIGHT, anchor='ra', direction='rtl')
ld.rectangle((R - 150, 1010, R, 1018), fill=PALE + (255,))
im.alpha_composite(lay)
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok')
