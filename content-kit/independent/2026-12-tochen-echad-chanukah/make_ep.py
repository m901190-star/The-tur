"""Tochen Echad 'נר לכל לילה' stories built on the channel's own episode frames (covers/*.png: yellow frame, episode logo,
colour strip, transparent window). Behind the frame: a real frame from the episode (frames/<ep>.jpg) - placeholder until supplied.
On top of the photo: 'נר X של חנוכה' + menorah with n lit (rightmost), guest name, optional verbatim quote.
usage: python3 make_ep.py <ep> <night> "<guest>" ["<quote>"]"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
YEL, INK, CHAR = (255, 228, 25), (20, 24, 29), (38, 44, 51)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
NIGHTS = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שביעי', 'שמיני']
ep, n, guest = sys.argv[1], int(sys.argv[2]), sys.argv[3]; quote = sys.argv[4] if len(sys.argv) > 4 else None
W, H = 1080, 1920
frame = Image.open(HERE + f'/covers/{ep}.png').convert('RGBA').resize((W, H), Image.LANCZOS)
ph = HERE + f'/frames/{ep}.jpg'
if os.path.exists(ph):
    src = Image.open(ph).convert('RGB')
    if src.width / src.height > .8:   # landscape studio frame: blurred fill + sharp 4:5-ish panel (keeps hands & mug)
        im = ImageOps.fit(src, (W // 4, H // 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BICUBIC).convert('RGBA')
        ch = src.height; cw = int(ch * .98); fx = float(os.environ.get('FX', .48))
        x0 = int(min(max(fx * src.width - cw / 2, 0), src.width - cw)); p = src.crop((x0, 0, x0 + cw, ch))
        pw = W - 120; p = p.resize((pw, int(p.height * pw / p.width)), Image.LANCZOS).convert('RGBA')
        m = np.ones((p.height, p.width), np.float32); r = 90
        m[:r] *= np.linspace(0, 1, r)[:, None]; m[-r:] *= np.linspace(1, 0, r)[:, None]
        p.putalpha(Image.fromarray((m * 255).astype(np.uint8)))
        im.alpha_composite(p, (60, int(os.environ.get('PY', 470))))
    else:
        im = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=(.5, .35)).convert('RGBA')
else:   # placeholder
    im = Image.new('RGBA', (W, H), (70, 74, 80, 255)); d = ImageDraw.Draw(im)
    for k in range(-H, W, 60): d.line((k, H, k + H, 0), fill=(80, 84, 90), width=18)
    d.text((W // 2, 760), f'[פריים של {guest} מתוך הפרק]', font=F(52), fill=(200, 200, 205), anchor='mm', direction='rtl')
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H):
    a = 200 * max(0, 1 - y / 560) ** 1.4 + 245 * min(1, max(0, (y - 1250) / 330)) ** 1.1
    gd.line((0, y, W, y), fill=INK + (int(min(235, a)),))
im.alpha_composite(g); d = ImageDraw.Draw(im)
# night label
d.text((W // 2, 148), 'פרק לכל נר', font=F(42), fill=YEL, anchor='ms', direction='rtl')
t = f'נר {NIGHTS[n - 1]} של חנוכה'; f = F(66); tw = d.textlength(t, font=f, direction='rtl')
d.rectangle((W // 2 - tw / 2 - 30, 172, W // 2 + tw / 2 + 30, 264), fill=YEL)
d.text((W // 2, 218), t, font=f, fill=INK, anchor='mm', direction='rtl')
# small menorah: 8 candles, rightmost n lit, shamash = play triangle
cx, base, step = W // 2, 440, 46
xs = sorted([cx + (k - 3.5) * step + (26 if k >= 4 else -26) for k in range(8)], reverse=True)
d.rounded_rectangle((xs[-1] - 14, base, xs[0] + 14, base + 12), 6, fill=YEL)
for k, x in enumerate(xs): d.rounded_rectangle((x - 8, base - 70, x + 8, base), 5, fill=(YEL if k < n else (90, 96, 104)))
d.polygon([(cx - 18, base - 120), (cx - 18, base - 84), (cx + 18, base - 102)], fill=YEL); d.rectangle((cx - 5, base - 90, cx + 5, base), fill=YEL)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gl = ImageDraw.Draw(glow)
fl = [(cx, base - 136)] + [(x, base - 86) for x in xs[:n]]
for x, y in fl: gl.ellipse((x - 26, y - 40, x + 26, y + 20), fill=(255, 200, 60, 200))
im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12))); d = ImageDraw.Draw(im)
for x, y in fl: d.ellipse((x - 9, y - 16, x + 9, y + 12), fill=(255, 214, 90)); d.ellipse((x - 4, y - 8, x + 4, y + 6), fill=(255, 250, 225))
# quote + guest (above the episode logo, which sits at ~y 1440-1530 in the frame)
y = 1575
if quote:
    for l in quote.split('|'):
        d.text((W // 2 + 3, y + 4), l, font=F(52), fill=(0, 0, 0, 180), anchor='ma', direction='rtl'); d.text((W // 2, y), l, font=F(52), fill='white', anchor='ma', direction='rtl'); y += 64
    y += 14
fg = F(54); tw = d.textlength(guest, font=fg, direction='rtl')
d.rectangle((W // 2 - tw / 2 - 26, y, W // 2 + tw / 2 + 26, y + 80), fill=YEL); d.text((W // 2, y + 40), guest, font=fg, fill=INK, anchor='mm', direction='rtl')
im.alpha_composite(frame)
im.convert('RGB').save(HERE + f'/story-{n}-{ep}.jpg', quality=93); print('ok')
