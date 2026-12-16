"""Tochen Echad (Haredi podcast channel) Chanukah: greeting post (4:5) + 'נר לכל לילה' story template (9:16).
Brand: ink/charcoal, yellow highlight, white text, logo.png on dark. The shamash of the menorah is the brand's play-triangle.
Lit candles = the rightmost n (first night's candle is placed on the right). usage: python3 make.py [night 1-8]"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
YEL, YELD, INK, CHAR, GREY = (255, 228, 25), (224, 184, 0), (20, 24, 29), (38, 44, 51), (138, 146, 155)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
LOGO = Image.open(KIT + '/clients/tochen-echad/logo.png').convert('RGBA')
NIGHTS = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שביעי', 'שמיני']

def bg(W, H):
    rng = np.random.default_rng(2); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    g = np.exp(-(((xx - W / 2) / (W * .55)) ** 2 + ((yy - H * .58) / (H * .35)) ** 2))[..., None]
    a = np.array(INK, np.float32) + g * (np.array(CHAR, np.float32) - np.array(INK, np.float32)) * 1.4 + rng.normal(0, 2.5, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def menorah(im, cx, base, scale, lit):
    W, H = im.size; s = scale; d = ImageDraw.Draw(im)
    step = 74 * s; cw = 26 * s; ch = 150 * s
    xs = [cx + (k - 3.5) * step + (40 * s if k >= 4 else -40 * s) for k in range(8)]   # gap in the middle for the shamash
    xs = sorted(xs, reverse=True)                     # index 0 = rightmost (first night)
    d.rounded_rectangle((xs[-1] - cw, base, xs[0] + cw, base + 22 * s), 11 * s, fill=YEL)            # arm
    d.rounded_rectangle((cx - 14 * s, base, cx + 14 * s, base + 170 * s), 8 * s, fill=YEL)           # stem
    d.rounded_rectangle((cx - 120 * s, base + 170 * s, cx + 120 * s, base + 196 * s), 13 * s, fill=YEL)
    # shamash = play triangle, raised
    ty = base - ch - 70 * s; tw = 70 * s
    d.polygon([(cx - tw * .55, ty - tw * .6), (cx - tw * .55, ty + tw * .6), (cx + tw * .55, ty)], fill=YEL)
    d.rounded_rectangle((cx - 10 * s, ty + tw * .5, cx + 10 * s, base), 6 * s, fill=YEL)
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    flames = [(cx, ty - tw * .6 - 18 * s)] + [(x, base - ch - 20 * s) for x in xs[:lit]]
    for k, x in enumerate(xs):
        d.rounded_rectangle((x - cw / 2, base - ch, x + cw / 2, base), 8 * s, fill=(YEL if k < lit else (70, 78, 88)))
    for fx, fy in flames: gd.ellipse((fx - 40 * s, fy - 70 * s, fx + 40 * s, fy + 30 * s), fill=(255, 200, 60, 190))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22 * s))); d = ImageDraw.Draw(im)
    for fx, fy in flames:
        d.polygon([(fx, fy - 46 * s), (fx + 17 * s, fy), (fx - 17 * s, fy)], fill=(255, 214, 90))
        d.ellipse((fx - 17 * s, fy - 18 * s, fx + 17 * s, fy + 16 * s), fill=(255, 214, 90))
        d.ellipse((fx - 8 * s, fy - 10 * s, fx + 8 * s, fy + 10 * s), fill=(255, 252, 230))

def logo(im, w, y):
    l = LOGO.resize((w, int(w * LOGO.height / LOGO.width)), Image.LANCZOS); im.alpha_composite(l, ((im.width - l.width) // 2, y))

# ---- greeting post 4:5 ----
W, H = 1080, 1350; im = bg(W, H); d = ImageDraw.Draw(im)
d.text((W // 2, 120), 'חנוכה', font=F(190), fill='white', anchor='ma', direction='rtl')
f = F(150); t = 'שמח'; bb = d.textbbox((W // 2, 320), t, font=f, anchor='ma', direction='rtl')
d.rectangle((bb[0] - 40, bb[1] - 18, bb[2] + 40, bb[3] + 22), fill=YEL); d.text((W // 2, 320), t, font=f, fill=INK, anchor='ma', direction='rtl')
menorah(im, W // 2, 860, 1.0, 1)
d = ImageDraw.Draw(im); d.text((W // 2, 1120), 'שיהיה לכם חג מואר', font=F(52), fill=(225, 228, 232), anchor='ma', direction='rtl')
logo(im, 300, 1215); im.convert('RGB').save(HERE + '/post.jpg', quality=95)

# ---- story template 'נר לכל לילה' ----
n = int(sys.argv[1]) if len(sys.argv) > 1 else 1
W, H = 1080, 1920; im = bg(W, H); d = ImageDraw.Draw(im)
d.text((W // 2, 190), 'נר לכל לילה', font=F(64), fill=YEL, anchor='ma', direction='rtl')
d.text((W // 2, 280), f'נר {NIGHTS[n - 1]}', font=F(200), fill='white', anchor='ma', direction='rtl')
d.text((W // 2, 500), 'של חנוכה', font=F(70), fill=(225, 228, 232), anchor='ma', direction='rtl')
menorah(im, W // 2, 1000, 1.05, n)
d = ImageDraw.Draw(im)
cy = 1300; d.rounded_rectangle((90, cy, W - 90, cy + 330), 34, fill=CHAR, outline=YEL, width=4)
d.text((W - 140, cy + 40), 'הפרק של הערב:', font=F(46), fill=YEL, anchor='ra', direction='rtl')
d.text((W - 140, cy + 115), '[שם הפרק]', font=F(70), fill='white', anchor='ra', direction='rtl')
d.text((W - 140, cy + 215), '[המרואיין]', font=F(46), fill=(200, 205, 212), anchor='ra', direction='rtl')
d.rounded_rectangle((W // 2 - 200, cy + 360, W // 2 + 200, cy + 450), 45, fill=YEL)
d.text((W // 2, cy + 405), 'להאזנה ←', font=F(50), fill=INK, anchor='mm', direction='rtl')
logo(im, 340, 1790); im.convert('RGB').save(HERE + f'/story-night{n}.jpg', quality=95); print('ok')
