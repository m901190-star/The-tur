"""Smotrich IG post (4:5), v4 — magazine-cover layering: giant 'מאוחד' set BEHIND MK Stark (cutout overlaps it),
rich night-teal stage, blessing set on a dark fade at the bottom. Text = Smotrich's own words, verbatim."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
TEAL, LT, PALE, NIGHT, GOLD, INK = (80, 146, 153), (105, 180, 189), (173, 213, 217), (8, 20, 24), (238, 194, 98), (14, 22, 26)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(4)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - 420) / H) ** 2) / .7, 0, 1)[..., None]
bg = np.array((46, 112, 120), np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t + rng.normal(0, 3.5, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(im)

# small kicker + giant word behind him
d.text((W / 2, 70), 'המחנה האמוני ישאר', font=F(64), fill=PALE, anchor='ma', direction='rtl')
big = F(330); word = 'מאוחד!'
for z in range(330, 100, -2):
    if d.textlength(word, font=F(z), direction='rtl') <= W - 50: big = F(z); break
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
ld.text((W / 2, 150), word, font=big, fill=GOLD, anchor='ma', direction='rtl')
gl = layer.filter(ImageFilter.GaussianBlur(30)); gl.putalpha(gl.getchannel('A').point(lambda v: v * .55))
im.alpha_composite(gl); im.alpha_composite(layer)

# Stark in front
st = Image.open(HERE + '/src/stark-cut.png').convert('RGBA'); st = st.crop(st.getbbox())
SH = 1110; st = st.resize((int(st.width * SH / st.height), SH), Image.LANCZOS)
sx, sy = (W - st.width) // 2 + 10, 345
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shadow.paste((0, 0, 0, 200), (sx + 14, sy + 10), st.getchannel('A'))
im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(22)))
im.alpha_composite(st, (sx, sy))

# bottom fade + blessing
fade = np.clip((yy - 860) / 200, 0, 1) ** 1.3
f_rgba = np.dstack([np.full((H, W, 3), NIGHT, np.float32), fade * 245]).astype(np.uint8)
im.alpha_composite(Image.fromarray(f_rgba, 'RGBA'))
d = ImageDraw.Draw(im)
y = 1010
for s in ['אני מבקש לברך את שליחו הנאמן', 'של האדמו״ר מבעלזא שליט״א,']:
    d.text((W / 2, y), s, font=F(42), fill='white', anchor='ma', direction='rtl'); y += 56
f = F(88); s = 'ח״כ אליוקים שטארק'
d.text((W / 2, y), s, font=f, fill=GOLD, anchor='ma', direction='rtl'); y += 116
d.text((W / 2, y), 'על ההכרעה האמיצה להתנגד לממשלת חילול השם.', font=F(42), fill='white', anchor='ma', direction='rtl'); y += 50
im.convert('RGB').save(HERE + '/post-v4.jpg', quality=95); print('ok', y, sx, st.width, big.size)
