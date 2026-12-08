"""Smotrich IG post (4:5): deficit below target + ~10% revenue growth.
Headline = his own words. Figures: 'כ-10%' from his text; 3.3% (Nov.) and 4.9% target from the article on the Finance Ministry
monthly report. Cut-out from the kit (e1 explainer). Party logo (white) bottom band."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (12, 30, 33)
GREEN, GOLD = (72, 214, 140), (246, 196, 92)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(7)
BAND = 1190

# ---- background: radial teal glow + faint grid + rising chart line ----
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - 300) / W) ** 2 + ((yy - 620) / H) ** 2)
t = np.clip(r / .85, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
bg += rng.normal(0, 3, bg.shape)
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for x in range(0, W, 60): gd.line((x, 0, x, BAND), fill=(255, 255, 255, 14))
for y in range(0, BAND, 60): gd.line((0, y, W, y), fill=(255, 255, 255, 14))
im.alpha_composite(g)
# rising line (decorative) behind everything
pts = [(-20, 1080), (120, 1010), (230, 1040), (360, 900), (470, 930), (600, 780), (720, 820), (860, 640), (1100, 520)]
ln = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(ln)
area = pts + [(1100, BAND), (-20, BAND)]
ld.polygon(area, fill=(105, 180, 189, 38))
ld.line(pts, fill=(*GREEN, 120), width=7, joint='curve')
glow = ln.filter(ImageFilter.GaussianBlur(10)); im.alpha_composite(glow); im.alpha_composite(ln)

# ---- Smotrich cut-out, left ----
sm = Image.open(KIT + '/hatzionut-hadatit/2026-11-reel-e1-explainer/src/smotrich-cut.png').convert('RGBA'); sm = sm.crop(sm.getbbox())
SH = 780; sm = sm.resize((int(sm.width * SH / sm.height), SH), Image.LANCZOS)
sx, sy = -150, BAND - SH
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), (sx + 18, sy + 10), sm.getchannel('A').point(lambda v: int(v * .55)))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22))); im.alpha_composite(sm, (sx, sy))
fd = Image.new('RGBA', (W, H), (0, 0, 0, 0)); fdd = ImageDraw.Draw(fd)
for y in range(BAND - 160, BAND): fdd.line((0, y, W, y), fill=(*NIGHT, int(235 * ((y - (BAND - 160)) / 160) ** 1.6)))
im.alpha_composite(fd)
d = ImageDraw.Draw(im)

# ---- headline (his words) ----
R = W - 60
def fit(s, size, maxw):
    f = F(size)
    while d.textlength(s, font=f, direction='rtl') > maxw: f = F(f.size - 2)
    return f
y = 62
f1 = fit('הגירעון השנתי יהיה', 84, W - 120)
d.text((R + 3, y + 4), 'הגירעון השנתי יהיה', font=f1, fill=(0, 0, 0, 120), anchor='ra', direction='rtl')
d.text((R, y), 'הגירעון השנתי יהיה', font=f1, fill='white', anchor='ra', direction='rtl'); y += 104
f2 = fit('נמוך משמעותית מהיעד', 84, W - 160)
bb = d.textbbox((R - 14, y), 'נמוך משמעותית מהיעד', font=f2, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 22, bb[1] - 14), (bb[2] + 18, bb[1] - 20), (bb[2] + 24, bb[3] + 14), (bb[0] - 16, bb[3] + 20)], fill=GREEN)
d.text((R - 14, y), 'נמוך משמעותית מהיעד', font=f2, fill=NIGHT, anchor='ra', direction='rtl'); y += 122
f3 = fit('וזו בשורה מעולה לכלכלת ישראל', 56, W - 120)
d.text((R, y), 'וזו בשורה מעולה לכלכלת ישראל', font=f3, fill=PALE, anchor='ra', direction='rtl')

# ---- stat cards, right column ----
CX0, CX1 = 520, W - 60
def card(y0, y1):
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((CX0 + 8, y0 + 12, CX1 + 8, y1 + 12), 30, fill=(0, 0, 0, 110))
    im.alpha_composite(c.filter(ImageFilter.GaussianBlur(14)))
    c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
    cd.rounded_rectangle((CX0, y0, CX1, y1), 30, fill=(255, 255, 255, 240))
    im.alpha_composite(c)
# card 1: ~10% revenue growth
Y1, Y2 = 400, 700
card(Y1, Y2); d = ImageDraw.Draw(im)
d.text((CX1 - 34, Y1 + 30), 'הכנסות המדינה', font=F(44), fill=DEEP, anchor='ra', direction='rtl')
big = F(136); num = '10%'; kf = F(72)
kw = d.textlength('כ-', font=kf, direction='rtl')
d.text((CX1 - 34, Y1 + 150), 'כ-', font=kf, fill=TEAL, anchor='ra', direction='rtl')
d.text((CX1 - 34 - kw - 6, Y1 + 100), num, font=big, fill=TEAL, anchor='ra')
# up arrow
ax, ay = CX0 + 62, Y1 + 150
d.polygon([(ax, ay - 62), (ax + 44, ay - 10), (ax + 17, ay - 10), (ax + 17, ay + 50), (ax - 17, ay + 50), (ax - 17, ay - 10), (ax - 44, ay - 10)], fill=GREEN)
d.text((CX1 - 34, Y2 - 34), 'גידול ביחס לאשתקד', font=F(42), fill=NIGHT, anchor='rd', direction='rtl')
# card 2: deficit vs target bars
Y3, Y4 = 730, 1100
card(Y3, Y4); d = ImageDraw.Draw(im)
d.text((CX1 - 34, Y3 + 28), 'הגירעון מהתוצר', font=F(44), fill=DEEP, anchor='ra', direction='rtl')
BR, BLmax = CX1 - 34, CX0 + 34; span = BR - BLmax - 150
def bar(yb, val, label, col, txtcol):
    w = int(span * val / 4.9)
    d.rounded_rectangle((BR - w, yb, BR, yb + 66), 14, fill=col)
    d.text((BR - w - 14, yb + 33), f'{val}%', font=F(52), fill=col if col != PALE else TEAL, anchor='rm')
    d.text((BR, yb + 76), label, font=F(34), fill=txtcol, anchor='ra', direction='rtl')
bar(Y3 + 100, 4.9, 'היעד', PALE, (90, 110, 112))
bar(Y3 + 228, 3.3, 'בפועל, נובמבר', TEAL, NIGHT)

# ---- bottom band ----
d.rectangle((0, BAND, W, H), fill=DEEP); d.rectangle((0, BAND, W, BAND + 7), fill=LT)
LOGO = Image.open(KIT + '/clients/hatzionut-hadatit/logo.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((int(LOGO.width * 112 / LOGO.height), 112), Image.LANCZOS)
im.alpha_composite(LOGO, (52, BAND + (H - BAND - LOGO.height) // 2 + 3))
d.text((R, BAND + 34), 'בצלאל סמוטריץ׳', font=F(58), fill='white', anchor='ra', direction='rtl')
d.text((R, BAND + 108), 'לפי הדו״ח החודשי של משרד האוצר', font=F(30), fill=PALE, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok')
