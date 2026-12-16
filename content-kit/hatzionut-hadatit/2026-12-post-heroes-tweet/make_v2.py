"""IG post v2 (client: v1 too generic). Editorial: Knesset plenum duotone, tweet card tilted, names as a staggered roll of
honour, 'גיבורים!' in metallic gold. Exact tweet text only. No logo, no name."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
NIGHT, DEEP, TEAL, LT, PALE = (8, 20, 24), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
GOLD = (236, 192, 96)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

# plenum duotone
bg = Image.open(HERE + '/src/knesset-bg.jpg').convert('L')
r = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, 0, (bg.width - W) // 2 + W, H))
bg = ImageOps.autocontrast(bg, cutoff=1).filter(ImageFilter.GaussianBlur(1.2))
duo = ImageOps.colorize(bg, NIGHT, (120, 190, 196), mid=DEEP)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
vig = np.clip(1 - 0.75 * (((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .55) / (H * .7)) ** 2), .25, 1)[..., None]
a = np.array(duo, np.float32) * .55 * vig
glow = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 1130) / 260) ** 2))[..., None]
a = a + np.array(GOLD, np.float32) * glow * .28
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

# tweet card, slight tilt
tw = Image.open(HERE + '/src/tweet.jpg').convert('RGB')
ImageDraw.Draw(tw).rectangle((30, 30, 230, 140), fill=(0, 0, 0))
TW = 900; tw = tw.resize((TW, int(tw.height * TW / tw.width)), Image.LANCZOS)
card = Image.new('RGBA', (TW + 8, tw.height + 8), (0, 0, 0, 0))
cm = Image.new('L', tw.size, 0); ImageDraw.Draw(cm).rounded_rectangle((0, 0, TW - 1, tw.height - 1), 28, fill=255)
card.paste(tw, (4, 4), cm); ImageDraw.Draw(card).rounded_rectangle((1, 1, TW + 6, tw.height + 6), 30, outline=GOLD + (255,), width=3)
card = card.rotate(2.2, resample=Image.BICUBIC, expand=True)
cx, cy = (W - card.width) // 2, 64
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 190), (cx + 10, cy + 22), card.getchannel('A'))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); im.alpha_composite(card, (cx, cy))
top = cy + card.height

d = ImageDraw.Draw(im)
def shadow_text(xy, s, f, fill, anchor, blur=10, off=(6, 10), alpha=170):
    l = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(l).text((xy[0] + off[0], xy[1] + off[1]), s, font=f, fill=(0, 0, 0, alpha), anchor=anchor, direction='rtl')
    im.alpha_composite(l.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(im).text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl')

# roll of honour: staggered names with gold rules
f = F(132); L, R = 70, W - 70; y = top + 40
rows = [('שטארק', 'r'), ('שרעבי', 'l'), ('פרץ', 'r'), ('פורוש', 'l')]
for i, (s, side) in enumerate(rows):
    x, anc = (R, 'ra') if side == 'r' else (L, 'la')
    bb = d.textbbox((x, y), s, font=f, anchor=anc, direction='rtl')
    # gold rule running from the name to the opposite margin
    ry = (bb[1] + bb[3]) // 2 + 6
    if side == 'r': d = ImageDraw.Draw(im); d.line([(L, ry), (bb[0] - 34, ry)], fill=GOLD, width=3); d.ellipse((bb[0] - 30, ry - 7, bb[0] - 16, ry + 7), fill=GOLD)
    else: d = ImageDraw.Draw(im); d.line([(bb[2] + 34, ry), (R, ry)], fill=GOLD, width=3); d.ellipse((bb[2] + 16, ry - 7, bb[2] + 30, ry + 7), fill=GOLD)
    shadow_text((x, y), s, f, 'white', anc)
    y += 142

# hero: 'אתם' + metallic gold 'גיבורים!'
d = ImageDraw.Draw(im); hy = y + 34
shadow_text((W // 2, hy), 'אתם', F(84), PALE, 'mt', blur=8, off=(4, 6))
gf = F(262); gs = 'גיבורים!'; gy = hy + 92
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).text((W // 2, gy), gs, font=gf, fill=255, anchor='mt', direction='rtl')
bb = mask.getbbox(); t = np.clip((yy - bb[1]) / (bb[3] - bb[1]), 0, 1)[..., None]
stops = [(0, (255, 240, 196)), (.38, (236, 192, 96)), (.55, (176, 124, 40)), (.72, (232, 186, 88)), (1, (255, 226, 150))]
grad = np.zeros((H, W, 3), np.float32)
for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
    k = np.clip((t - t0) / (t1 - t0), 0, 1); sel = (t >= t0) & (t <= t1)
    grad = np.where(sel, np.array(c0) * (1 - k) + np.array(c1) * k, grad)
metal = Image.fromarray(grad.astype(np.uint8)).convert('RGBA')
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 200), (10, 16), mask)
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gl.paste((255, 214, 120, 120), (0, 0), mask.filter(ImageFilter.MaxFilter(9)))
im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(26)))
dark = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dark.paste((110, 72, 18, 255), (0, 4), mask); im.alpha_composite(dark)  # bevel edge
im.paste(metal, (0, 0), mask)
hl = ImageChops.subtract(mask, mask.transform(mask.size, Image.AFFINE, (1, 0, 0, 0, 1, 3)))  # top-edge highlight
im.paste((255, 250, 225), (0, 0), hl.point(lambda v: int(v * .7)))

ImageDraw.Draw(im).text((W - 24, H - 18), 'צילום רקע: נועם מושקוביץ / דני שם טוב, דוברות הכנסת', font=F(16), fill=(170, 200, 204), anchor='rd', direction='rtl')
im.convert('RGB').save(HERE + '/post-v2.jpg', quality=95); print('ok', top, y, bb)
