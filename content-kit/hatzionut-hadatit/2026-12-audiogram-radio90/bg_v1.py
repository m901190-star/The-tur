"""Audiogram background 1920x1080: Smotrich on Radio 90 (no captions). Waveform is added by ffmpeg."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1920, 1080; NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.hypot((xx - W / 2) / W, (yy - 420) / H)
g = np.clip(1 - r * 1.6, 0, 1)[..., None]
bg = np.array(NIGHT) * (1 - g) + np.array(DEEP) * g
im = Image.fromarray(bg.astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(im)
def card(img, cx, cy, size, ring):
    img = ImageOps.fit(img.convert('RGB'), (size, size), Image.LANCZOS, centering=(0.5, 0.3))
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - size / 2, cy - size / 2 + 14, cx + size / 2, cy + size / 2 + 14), fill=(0, 0, 0, 150))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
    ImageDraw.Draw(im).ellipse((cx - size / 2 - 9, cy - size / 2 - 9, cx + size / 2 + 9, cy + size / 2 + 9), fill=ring)
    im.paste(img, (int(cx - size / 2), int(cy - size / 2)), m)
# Smotrich (studio portrait cutout on a pale backdrop)
cut = Image.open(HERE + '/../2026-12-story-patriots-guest/src/smotrich_cut3.png')
bb = cut.getbbox(); cut = cut.crop(bb); h = cut.height; cx = cut.width // 2
sq = Image.new('RGBA', (h, h), (205, 214, 218, 255)); sq.alpha_composite(cut.crop((cx - h // 2, 0, cx - h // 2 + h, h)))
inter = Image.open(HERE + '/src/interviewer.png').convert('RGB'); inter = inter.crop((230, 0, 230 + 600, 600))
SZ = 400; CY = 430
card(sq, 1350, CY, SZ, PALE + (255,))
card(inter, 570, CY, SZ, (255, 255, 255, 255))
d = ImageDraw.Draw(im)
d.text((1350, CY + SZ / 2 + 40), 'בצלאל סמוטריץ׳', font=F('HaimClassicv2FM-Bold.ttf', 64), fill='white', anchor='ma', direction='rtl')
d.text((1350, CY + SZ / 2 + 118), 'יו״ר הציונות הדתית', font=F('Heebo-Black.ttf', 36), fill=PALE, anchor='ma', direction='rtl')
d.text((570, CY + SZ / 2 + 40), 'דוד פורר', font=F('HaimClassicv2FM-Bold.ttf', 64), fill='white', anchor='ma', direction='rtl')
d.text((570, CY + SZ / 2 + 118), 'מראיין', font=F('Heebo-Black.ttf', 36), fill=PALE, anchor='ma', direction='rtl')
# Radio 90 logo, centre, on a white disc
lg = Image.open(HERE + '/src/logo90.jpg').convert('RGB'); L = 250
lg = lg.resize((L, L), Image.LANCZOS); m = Image.new('L', (L, L), 0); ImageDraw.Draw(m).ellipse((0, 0, L - 1, L - 1), fill=255)
d.ellipse((960 - L / 2 - 14, CY - L / 2 - 14, 960 + L / 2 + 14, CY + L / 2 + 14), fill=(255, 255, 255, 255))
im.paste(lg, (960 - L // 2, CY - L // 2), m)
d.text((960, CY + L / 2 + 50), 'ראיון ברדיו 90', font=F('Heebo-Black.ttf', 40), fill=LT, anchor='ma', direction='rtl')
im.convert('RGB').save(HERE + '/work/bg.png')
