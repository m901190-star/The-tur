"""Reel-cover STYLE SAMPLES 1080x1920 for Bezalel's personal accounts (no party logo).
Subject: real photo (faction podium 07.12) cut out with Higgsfield background remover (src/cutout.png).
Style A uses an AI-generated abstract background plate (src/bg-ai.png, no people). Sample quote = his exact words 21.12:
'זה כבר לא שמאל ישראלי, זה ימין פלשתיני'. Text inside the 4:5 band (285-1635), never on the face."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (234, 242, 243), (200, 32, 40)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
L1, L2 = 'זה כבר לא שמאל ישראלי,', 'זה ימין פלשתיני'
SUB = 'בצלאל סמוטריץ׳ | ישיבת הסיעה'
cut = Image.open(HERE + '/src/cutout.png').convert('RGBA').crop((0, 170, 1152, 1240))   # down to the podium line
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def person(w):
    s = w / cut.width; return cut.resize((w, round(cut.height * s)), Image.LANCZOS)
def fade_bottom(p, start, length):
    a = np.asarray(p.split()[-1]).astype(np.float32); h = a.shape[0]
    r = np.clip((h - start - np.arange(h)) / length + 1, 0, 1)[:, None]; r = np.clip((start + length - np.arange(h)) / length, 0, 1)[:, None]
    p = p.copy(); p.putalpha(Image.fromarray((a * r).astype(np.uint8))); return p
def T(d, xy, s, size, fill, anchor='ma', stroke=0, sf=None):
    d.text(xy, s, font=F(size), fill=fill, anchor=anchor, direction='rtl', stroke_width=stroke, stroke_fill=sf)
def fit(d, s, size, maxw):
    while d.textlength(s, font=F(size), direction='rtl') > maxw: size -= 2
    return size
def save(im, n): im.convert('RGB').save(f'{HERE}/out/{n}.jpg', quality=93); print(n)
os.makedirs(HERE + '/out', exist_ok=True)

# A - cinematic: AI light-beam plate, rim-lit cutout, big white type with a teal glow word
im = ImageOps.fit(Image.open(HERE + '/src/bg-ai.png').convert('RGB'), (W, H)).convert('RGBA')
p = fade_bottom(person(1080), 860, 220)
glow = Image.new('RGBA', p.size, LT + (0,)); glow.putalpha(p.split()[-1].filter(ImageFilter.GaussianBlur(28)).point(lambda v: v * .55))
im.alpha_composite(glow, (0, 150)); im.alpha_composite(p, (0, 150))
d = ImageDraw.Draw(im); C = W / 2
s1 = fit(d, L1, 96, 980); T(d, (C, 1210), L1, s1, 'white', stroke=2, sf=NIGHT)
s2 = fit(d, L2, 150, 980)
g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).text((C, 1330), L2, font=F(s2), fill=LT, anchor='ma', direction='rtl'); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18)))
T(d, (C, 1330), L2, s2, (225, 246, 248))
d.rectangle((C - 70, 1540, C + 70, 1546), fill=LT); T(d, (C, 1568), SUB, 40, PALE)
save(im, 'A-cinematic')

# B - magazine: huge type BEHIND the figure on a teal field
im = Image.new('RGBA', (W, H), TEAL + (255,))
v = np.clip(((xx - 540) / 900) ** 2 + ((yy - 700) / 1300) ** 2, 0, 1) * 120
sh = Image.new('RGBA', (W, H), DEEP + (255,)); sh.putalpha(Image.fromarray(v.astype(np.uint8))); im.alpha_composite(sh)
d = ImageDraw.Draw(im)
T(d, (C, 205), 'זה כבר לא שמאל ישראלי, זה', 60, 'white')
T(d, (C, 300), 'ימין', fit(d, 'ימין', 330, 1000), ICE)
T(d, (C, 570), 'פלשתיני', fit(d, 'פלשתיני', 330, 1040), ICE)
p = person(860); PX, PY = 150, 660
sh = Image.new('RGBA', p.size, (0, 0, 0, 0)); sh.putalpha(p.split()[-1].filter(ImageFilter.GaussianBlur(20)).point(lambda v: v * .45))
im.alpha_composite(sh, (PX + 12, PY + 20)); im.alpha_composite(p, (PX, PY))
d = ImageDraw.Draw(im)
yb = PY + p.height - 10; d.rectangle((0, yb, W, 1635), fill=NIGHT)
T(d, (C, yb + 40), SUB, 44, PALE)
save(im, 'B-magazine')

# C - editorial paper: ice paper, duotone cutout, heavy type, red pen underline
im = Image.new('RGBA', (W, H), ICE + (255,))
noise = Image.fromarray((np.random.default_rng(3).normal(0, 7, (H, W)) + 128).clip(0, 255).astype(np.uint8)).convert('RGBA'); noise.putalpha(22); im.alpha_composite(noise)
p = person(980); g = ImageOps.grayscale(p.convert('RGB')); g = ImageEnhance.Contrast(g).enhance(1.25)
duo = ImageOps.colorize(g, NIGHT, ICE, mid=TEAL).convert('RGBA'); duo.putalpha(p.split()[-1])
d = ImageDraw.Draw(im); d.rectangle((90, 300, 990, 300 + 760), fill=PALE)
im.alpha_composite(fade_bottom(duo, 700, 1).crop((0, 0, 980, 760 + 60)), (50, 240))
d = ImageDraw.Draw(im)
d.rectangle((90, 1060, 990, 1068), fill=NIGHT)
T(d, (990, 1100), 'ישיבת הסיעה · 21.12', 36, DEEP, anchor='ra')
s1 = fit(d, L1, 100, 900); T(d, (990, 1170), L1, s1, NIGHT, anchor='ra')
s2 = fit(d, L2, 150, 900); bb = d.textbbox((990, 1290), L2, font=F(s2), anchor='ra', direction='rtl'); T(d, (990, 1290), L2, s2, NIGHT, anchor='ra')
pts = [(bb[0] - 10, bb[3] + 18), (bb[0] + 200, bb[3] + 8), (bb[2] - 200, bb[3] + 14), (bb[2] + 10, bb[3] + 4)]
d.line(pts, fill=RED, width=14, joint='curve')
T(d, (990, 1520), 'בצלאל סמוטריץ׳', 44, DEEP, anchor='ra')
save(im, 'C-editorial')

# D - diagonal split: real photo duotone top, angled teal band with the line
src = Image.open(HERE + '/../2026-12-story-faction-meeting-07/photo.jpg').convert('RGB')
ph = ImageOps.fit(src.crop((0, 180, src.width, 2400)), (W, 1300))
ph = ImageEnhance.Color(ph).enhance(.7)
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(ph, (0, 0))
tint = Image.new('RGBA', (W, H), DEEP + (0,)); tint.putalpha(Image.fromarray((np.clip((yy - 600) / 700, 0, 1) * 255).astype(np.uint8))); im.alpha_composite(tint)
d = ImageDraw.Draw(im)
d.polygon([(0, 1080), (W, 960), (W, 1240), (0, 1360)], fill=TEAL)
d.polygon([(0, 1360), (W, 1240), (W, H), (0, H)], fill=NIGHT)
band = Image.new('RGBA', (W, 400)); bd = ImageDraw.Draw(band)
bd.text((C, 200), L2, font=F(fit(bd, L2, 140, 960)), fill='white', anchor='mm', direction='rtl')
band = band.rotate(6.3, resample=Image.BICUBIC); im.alpha_composite(band, (0, 960))
d = ImageDraw.Draw(im)
T(d, (C, 905), L1, fit(d, L1, 84, 960), 'white', stroke=3, sf=NIGHT)
T(d, (C, 1420), SUB, 40, PALE)
save(im, 'D-diagonal')

# E - TV-news stack: full photo, stacked lower-third bars + date chip
im = Image.new('RGBA', (W, H), NIGHT + (255,))
ph = ImageOps.fit(src.crop((0, 0, src.width, 2576)), (W, H), centering=(.4, .3)); im.paste(ph, (0, 0))
v = np.clip((yy - 900) / 700, 0, 1) * 235
sh = Image.new('RGBA', (W, H), NIGHT + (255,)); sh.putalpha(Image.fromarray(v.astype(np.uint8))); im.alpha_composite(sh)
d = ImageDraw.Draw(im)
chip = 'ישיבת הסיעה'; cf = F(40); cw = d.textlength(chip, font=cf, direction='rtl')
d.rectangle((W - 60 - cw - 40, 1160, W - 60, 1222), fill=RED); d.text((W - 80, 1191), chip, font=cf, fill='white', anchor='rm', direction='rtl')
s1 = fit(d, L1, 78, 940); w1 = d.textlength(L1, font=F(s1), direction='rtl')
d.rectangle((W - 60 - w1 - 50, 1222, W - 60, 1340), fill='white'); d.text((W - 85, 1281), L1, font=F(s1), fill=NIGHT, anchor='rm', direction='rtl')
s2 = fit(d, L2, 120, 940); w2 = d.textlength(L2, font=F(s2), direction='rtl')
d.rectangle((W - 60 - w2 - 50, 1340, W - 60, 1500), fill=TEAL); d.text((W - 85, 1422), L2, font=F(s2), fill='white', anchor='rm', direction='rtl')
T(d, (W - 60, 1530), SUB, 38, PALE, anchor='ra')
save(im, 'E-news-stack')

# contact sheet
ims = [Image.open(f'{HERE}/out/{n}.jpg').resize((360, 640)) for n in ['A-cinematic', 'B-magazine', 'C-editorial', 'D-diagonal', 'E-news-stack']]
sheet = Image.new('RGB', (360 * 5 + 40, 700), 'white'); dd = ImageDraw.Draw(sheet)
for i, (a, n) in enumerate(zip(ims, 'אבגדה')): sheet.paste(a, (10 + i * 366, 10)); dd.text((10 + i * 366 + 180, 668), n, font=F(30), fill=NIGHT, anchor='mm')
sheet.save(f'{HERE}/out/styles-sheet.jpg', quality=90)
