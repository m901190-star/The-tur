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
    im = ImageOps.fit(Image.open(ph).convert('RGB'), (W, H), Image.LANCZOS, centering=(.5, .35)).convert('RGBA')
else:   # placeholder
    im = Image.new('RGBA', (W, H), (70, 74, 80, 255)); d = ImageDraw.Draw(im)
    for k in range(-H, W, 60): d.line((k, H, k + H, 0), fill=(80, 84, 90), width=18)
    d.text((W // 2, 760), f'[פריים של {guest} מתוך הפרק]', font=F(52), fill=(200, 200, 205), anchor='mm', direction='rtl')
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H):
    a = 200 * max(0, 1 - y / 560) ** 1.4 + 210 * max(0, (y - 1150) / 770) ** 1.3
    gd.line((0, y, W, y), fill=INK + (int(min(235, a)),))
im.alpha_composite(g); d = ImageDraw.Draw(im)
# night label
t = f'נר {NIGHTS[n - 1]} של חנוכה'; f = F(66); tw = d.textlength(t, font=f, direction='rtl')
d.rectangle((W // 2 - tw / 2 - 30, 120, W // 2 + tw / 2 + 30, 212), fill=YEL)
d.text((W // 2, 166), t, font=f, fill=INK, anchor='mm', direction='rtl')
# small menorah: 8 candles, rightmost n lit, shamash = play triangle
cx, base, step = W // 2, 400, 46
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
y = 1120
if quote:
    for l in quote.split('|'):
        d.text((W // 2 + 3, y + 4), l, font=F(56), fill=(0, 0, 0, 180), anchor='ma', direction='rtl'); d.text((W // 2, y), l, font=F(56), fill='white', anchor='ma', direction='rtl'); y += 70
d.text((W // 2, y + 10), guest, font=F(48), fill=YEL, anchor='ma', direction='rtl')
im.alpha_composite(frame)
im.convert('RGB').save(HERE + f'/story-{n}-{ep}.jpg', quality=93); print('ok')
