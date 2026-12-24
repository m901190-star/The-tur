"""YouTube cover (1920x1080) for the full conversation 'מה תפקידנו כעת' - Smotrich with Hodaya Karish-Hazony,
education conference of Bnei Akiva yeshivot & Makor Rishon, Naharia (17.12.2026).
Real frame (work/cut-620.png, bg removed) over the real event backdrop, blurred and toned to the RZ palette. No logo."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1920, 1080
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

# backdrop: the real stage wall, blurred, toned into deep teal
src = Image.open(HERE + '/work/cover-620.5.png').convert('L').filter(ImageFilter.GaussianBlur(14))
L = (np.asarray(src).astype(np.float32) / 255)[..., None]
bg = np.array(NIGHT, np.float32) * (1 - L) + np.array(TEAL, np.float32) * L
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = np.exp(-(((xx - 560) / 700) ** 2 + ((yy - 600) / 600) ** 2))[..., None]
bg = bg * (.55 + .35 * g)                                   # dim, brighter behind him
side = np.clip((xx - 1050) / 500, 0, 1)[..., None] * .55   # darker on the text side
bg = bg * (1 - side) + np.array(NIGHT, np.float32) * side
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

cut = Image.open(HERE + '/work/cut-620.png').convert('RGBA')
S, OX = 1.02, -330
cut = cut.resize((round(cut.width * S), round(cut.height * S)), Image.LANCZOS)
cut = ImageEnhance.Contrast(cut).enhance(1.06)
OY = H - cut.height + 10
rim = Image.new('RGBA', cut.size, LT + (0,)); rim.putalpha(cut.split()[-1].filter(ImageFilter.GaussianBlur(22)).point(lambda p: p * .32))
im.alpha_composite(rim, (OX, OY)); im.alpha_composite(cut, (OX, OY))
d = ImageDraw.Draw(im)

R = 1840   # right edge of text block (RTL)
def t(xy, s, f, fill, anchor='ra'): d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl'); return d.textbbox(xy, s, font=f, anchor=anchor, direction='rtl')
b = t((R, 170), 'מה תפקידנו', F(170), 'white')
b2 = t((R, b[3] + 26), 'כעת?', F(170), 'white')
# teal marker bar under the second line
d.rectangle([b2[0] - 10, b2[3] + 18, R, b2[3] + 34], fill=LT)
y = b2[3] + 80
b3 = t((R, y), 'בצלאל סמוטריץ׳', F(84), PALE)
b4 = t((R, b3[3] + 18), 'בשיחה עם הודיה כריש חזוני', F(58), 'white')
# event tag
tag = 'ועידת החינוך | נהריה'
f = F(46); tb = d.textbbox((R, 0), tag, font=f, anchor='ra', direction='rtl'); y5 = b4[3] + 56
d.rounded_rectangle([tb[0] - 28, y5 - 14, R + 28 - 28, y5 + (tb[3] - tb[1]) + 22], 14, fill=DEEP)
t((R - 28 + 14, y5), tag, f, 'white')
os.makedirs(HERE + '/out', exist_ok=True)
im.convert('RGB').save(HERE + '/out/cover-youtube-full.jpg', quality=93)
im.convert('RGB').resize((1280, 720), Image.LANCZOS).save(HERE + '/out/cover-youtube-full-1280.jpg', quality=90)
print('ok', b, b2, b4)
