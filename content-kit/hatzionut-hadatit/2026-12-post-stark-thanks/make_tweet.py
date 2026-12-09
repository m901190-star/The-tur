"""Smotrich IG post (4:5), tweet version: his own X post (client screenshot) as a card over the same stage + Stark cutout. Based on v3 (client: no photo background, less generic): MK Eliyakim Stark cut out (cutout.py, colour-key +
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
t = np.clip(np.sqrt(((xx - 380) / W) ** 2 + ((yy - 900) / H) ** 2) / .75, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
glow = np.exp(-(((xx - 380) / 330) ** 2 + ((yy - 900) / 420) ** 2))[..., None]          # warm light behind him
bg = bg * (1 - .55 * glow) + np.array(GOLD, np.float32) * .55 * glow * .75 + rng.normal(0, 3, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
# fine light rays from the glow
rays = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
for a in np.linspace(-np.pi, np.pi, 36, endpoint=False):
    x1, y1 = 380 + np.cos(a) * 1600, 900 + np.sin(a) * 1600
    x2, y2 = 380 + np.cos(a + .035) * 1600, 900 + np.sin(a + .035) * 1600
    rd.polygon([(380, 900), (x1, y1), (x2, y2)], fill=(255, 236, 190, 16))
im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(3)))


# ---- Stark ----
st = Image.open(HERE + '/src/stark-cut.png').convert('RGBA'); st = st.crop(st.getbbox())
SH = 790; st = st.resize((int(st.width * SH / st.height), SH), Image.LANCZOS)
sx, sy = -30, H - SH + 10
rim = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rim.paste((255, 226, 160, 255), (sx, sy), st.getchannel('A'))
im.alpha_composite(rim.filter(ImageFilter.GaussianBlur(14)))
im.alpha_composite(st, (sx, sy))

# ---- tweet card (client screenshot; the 'message' button painted out) ----
tw = Image.open(HERE + '/src/tweet.jpg').convert('RGB')
ImageDraw.Draw(tw).rectangle((15, 20, 180, 110), fill=(0, 0, 0))
TW = 1000; tw = tw.resize((TW, int(tw.height * TW / tw.width)), Image.LANCZOS)
tx, ty = (W - TW) // 2, 70
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((tx + 8, ty + 18, tx + TW + 8, ty + tw.height + 18), 30, fill=(0, 0, 0, 170))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
m = Image.new('L', tw.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, tw.height - 1), 30, fill=255)
im.paste(tw, (tx, ty), m)
d = ImageDraw.Draw(im)
d.rounded_rectangle((tx - 3, ty - 3, tx + TW + 3, ty + tw.height + 3), 32, outline=(*GOLD, 255), width=3)

# ---- name tag ----
R = W - 50; y = 1060
d.text((R, y), 'ח״כ', font=F(48), fill=PALE, anchor='ra', direction='rtl'); y += 60
f = F(78); s = 'אליוקים שטארק'
bb = d.textbbox((R - 18, y + 10), s, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 24, bb[1] - 16), (bb[2] + 18, bb[1] - 22), (bb[2] + 24, bb[3] + 16), (bb[0] - 18, bb[3] + 22)], fill=GOLD)
d.text((R - 18, y + 10), s, font=f, fill=INK, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/post-tweet.jpg', quality=95); print('ok', ty + tw.height, bb)
