"""Smotrich IG post (4:5): his X post (client screenshot) as a card + the four MKs' names as the hero.
Same stage as 2026-12-post-stark-thanks/make_tweet.py. Typographic only (no photos of the MKs). No logo, no name."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (9, 22, 26)
GOLD, INK = (236, 192, 96), (20, 30, 34)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(8)
CX, CY = 540, 1120

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((xx - CX) / W) ** 2 + ((yy - CY) / H) ** 2) / .75, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
glow = np.exp(-(((xx - CX) / 420) ** 2 + ((yy - CY) / 380) ** 2))[..., None]
bg = bg * (1 - .5 * glow) + np.array(GOLD, np.float32) * .5 * glow * .7 + rng.normal(0, 3, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
rays = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rays)
for a in np.linspace(-np.pi, np.pi, 40, endpoint=False):
    rd.polygon([(CX, CY), (CX + np.cos(a) * 1700, CY + np.sin(a) * 1700), (CX + np.cos(a + .03) * 1700, CY + np.sin(a + .03) * 1700)], fill=(255, 236, 190, 16))
im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(3)))

# tweet card ('message' button painted out)
tw = Image.open(HERE + '/src/tweet.jpg').convert('RGB')
ImageDraw.Draw(tw).rectangle((30, 30, 230, 140), fill=(0, 0, 0))
TW = 1000; tw = tw.resize((TW, int(tw.height * TW / tw.width)), Image.LANCZOS)
tx, ty = (W - TW) // 2, 70
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((tx + 8, ty + 18, tx + TW + 8, ty + tw.height + 18), 30, fill=(0, 0, 0, 170))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
m = Image.new('L', tw.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, TW - 1, tw.height - 1), 30, fill=255)
im.paste(tw, (tx, ty), m)
d = ImageDraw.Draw(im)
d.rounded_rectangle((tx - 3, ty - 3, tx + TW + 3, ty + tw.height + 3), 32, outline=(*GOLD, 255), width=3)
card_bottom = ty + tw.height

# four names: 2x2 plaques, tilted-marker style like the Stark tag
names = ['שטארק', 'שרעבי', 'פרץ', 'פורוש']
f = F(112); PW, PH = 440, 170; GX = 40; top = card_bottom + 95
for i, s in enumerate(names):
    r, c = divmod(i, 2)
    x1 = W // 2 + GX // 2 + PW if c == 0 else W // 2 - GX // 2   # right column first (RTL)
    x0 = x1 - PW; y0 = top + r * (PH + 44); y1 = y0 + PH
    gold = (r + c) % 2 == 0
    sk = 8 if gold else -8
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.polygon([(x0 + 10, y0 + 16 + sk), (x1 + 10, y0 + 16 - sk), (x1 + 10, y1 + 16 + sk), (x0 + 10, y1 + 16 - sk)], fill=(0, 0, 0, 150))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
    d.polygon([(x0, y0 + sk), (x1, y0 - sk), (x1, y1 + sk), (x0, y1 - sk)], fill=GOLD if gold else NIGHT, outline=GOLD, width=0 if gold else 4)
    d.text(((x0 + x1) / 2, (y0 + y1) / 2 + 4), s, font=f, fill=INK if gold else 'white', anchor='mm', direction='rtl')
# closing words of the tweet as the headline
d = ImageDraw.Draw(im); hy = y1 + 70
d.text((W // 2, hy), 'אתם', font=F(96), fill='white', anchor='mt', direction='rtl')
gb = 'גיבורים!'; gf = F(250); bb = d.textbbox((W // 2, hy + 100), gb, font=gf, anchor='mt', direction='rtl')
sh2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh2).text((W // 2 + 8, hy + 112), gb, font=gf, fill=(0, 0, 0, 170), anchor='mt', direction='rtl')
im.alpha_composite(sh2.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
d.text((W // 2, hy + 100), gb, font=gf, fill=GOLD, anchor='mt', direction='rtl'); print('hero', bb)
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', card_bottom, y1)
