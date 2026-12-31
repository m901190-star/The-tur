"""Audiogram background v2 1920x1080: Smotrich on Radio 90. Studio look: big cutout, ON-AIR pill,
FM dial at 90, interviewer card. Equalizer bars are overlaid by render.sh (bars.py) at BX,BY."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1920, 1080; NIGHT, DEEP, TEAL, LT, PALE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (200, 32, 40)
ORANGE = (245, 130, 32)
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# background: night, teal glow behind the speaker, faint scanlines
g1 = np.exp(-(((xx - 1480) / 620) ** 2 + ((yy - 520) / 520) ** 2))[..., None]
g2 = np.exp(-(((xx - 520) / 700) ** 2 + ((yy - 900) / 380) ** 2))[..., None] * .45
bg = np.array(NIGHT) + (np.array(DEEP) - np.array(NIGHT)) * np.clip(g1 * 1.25 + g2, 0, 1)
bg *= (1 - .05 * ((yy.astype(int) // 3) % 2))[..., None]
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
# giant outlined "90" watermark behind the speaker
wm = blank(); ImageDraw.Draw(wm).text((1500, 560), '90', font=ImageFont.truetype(FD + 'Oswald-Medium.ttf', 900), anchor='mm',
                                     fill=(0, 0, 0, 0), stroke_width=4, stroke_fill=LT + (40,))
im.alpha_composite(wm)
# Smotrich cutout, big, bottom-anchored, rim light
cut = Image.open(HERE + '/../2026-12-story-patriots-guest/src/smotrich_cut3.png'); cut = cut.crop(cut.getbbox())
s = 780 / cut.height; cut = cut.resize((round(cut.width * s), 780), Image.LANCZOS)
lay = blank(); px = 1490 - cut.width // 2; lay.alpha_composite(cut.crop((max(0, -px), 0, cut.width, cut.height)), (max(0, px), H - 780))
A = lay.getchannel('A')
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(13)), A).filter(ImageFilter.GaussianBlur(9))
rl = Image.new('RGBA', (W, H), PALE + (255,)); rl.putalpha(ring.point(lambda v: int(v * .7))); im.alpha_composite(rl); im.alpha_composite(lay)
fo = Image.new('RGBA', (W, H), NIGHT + (255,)); fo.putalpha(Image.fromarray((np.clip((yy - 860) / 220, 0, 1) * 235).astype(np.uint8))); im.alpha_composite(fo)
d = ImageDraw.Draw(im)
def box(cx, y, s_, f, fill, fg='white', pad=26):
    tw = d.textlength(s_, font=f, direction='rtl'); bb = f.getbbox('בצלאל', direction='rtl'); h = bb[3] - bb[1] + int(f.size * .42)
    d.rectangle((cx - tw / 2 - pad, y, cx + tw / 2 + pad, y + h), fill=fill); d.text((cx, y + h / 2 + 2), s_, font=f, fill=fg, anchor='mm', direction='rtl'); return y + h
y = box(1490, 880, 'בצלאל סמוטריץ׳', F('HaimClassicv2FM-Bold.ttf', 76), TEAL)
box(1490, y + 8, 'יו״ר הציונות הדתית', F('Heebo-Black.ttf', 34), 'white', NIGHT, 20)
# left column: logo + ON AIR + title
L = 190; lg = Image.open(HERE + '/src/logo90.jpg').convert('RGB').resize((L, L), Image.LANCZOS)
m = Image.new('L', (L, L), 0); ImageDraw.Draw(m).ellipse((0, 0, L - 1, L - 1), fill=255)
LX, LY = 900, 90
d.ellipse((LX - 10, LY - 10, LX + L + 10, LY + L + 10), fill=(255, 255, 255, 255)); im.paste(lg, (LX, LY), m)
d = ImageDraw.Draw(im)
f = F('Heebo-Black.ttf', 34); pw = d.textlength('בשידור', font=f) + 90
d.rounded_rectangle((LX - 40 - pw, LY + 30, LX - 40, LY + 90), 30, fill=RED)
d.ellipse((LX - 40 - 50, LY + 48, LX - 40 - 26, LY + 72), fill='white')
d.text((LX - 40 - 62, LY + 60), 'בשידור', font=f, fill='white', anchor='rm', direction='rtl')
fh = F('HaimClassicv2FM-Bold.ttf', 96); d.text((LX - 40, LY + 112), 'ראיון ברדיו', font=fh, fill='white', anchor='ra', direction='rtl')
tw = d.textlength('ראיון ברדיו', font=fh, direction='rtl'); d.text((LX - 40 - tw - 26, LY + 112 - 22), '90', font=F('Heebo-Black.ttf', 100), fill=ORANGE, anchor='ra')
# interviewer card
IS = 230; ip = Image.open(HERE + '/src/interviewer.png').convert('RGB').crop((260, 0, 860, 600)).resize((IS, IS), Image.LANCZOS)
IX, IY = 900 - 40 - IS, 400
mk = Image.new('L', (IS, IS), 0); ImageDraw.Draw(mk).rounded_rectangle((0, 0, IS - 1, IS - 1), 26, fill=255)
d.rounded_rectangle((IX - 6, IY - 6, IX + IS + 6, IY + IS + 6), 30, fill=(255, 255, 255, 255)); im.paste(ip, (IX, IY), mk)
d = ImageDraw.Draw(im)
d.text((IX - 34, IY + 70), 'דוד פורר', font=F('HaimClassicv2FM-Bold.ttf', 66), fill='white', anchor='ra', direction='rtl')
d.text((IX - 34, IY + 150), 'מראיין', font=F('Heebo-Black.ttf', 34), fill=PALE, anchor='ra', direction='rtl')
# FM dial under the bars: 88-108, needle at 90
DX0, DX1, DY = 120, 1000, 960
for k in range(0, 201):
    fq = 88 + k * .1; x = DX0 + (DX1 - DX0) * k / 200
    if k % 10 == 0:
        d.line((x, DY, x, DY + 26), fill=PALE + (200,), width=3)
        if k % 20 == 0: d.text((x, DY + 36), str(int(fq)), font=F('Heebo-Black.ttf', 22), fill=PALE + (170,), anchor='ma')
    elif k % 2 == 0: d.line((x, DY + 8, x, DY + 20), fill=PALE + (90,), width=2)
nx = DX0 + (DX1 - DX0) * 20 / 200
gl = blank(); ImageDraw.Draw(gl).line((nx, DY - 16, nx, DY + 44), fill=ORANGE + (255,), width=14); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(8)))
d = ImageDraw.Draw(im); d.line((nx, DY - 16, nx, DY + 44), fill=ORANGE + (255,), width=5)
im.convert('RGB').save(HERE + '/work/bg.png')
