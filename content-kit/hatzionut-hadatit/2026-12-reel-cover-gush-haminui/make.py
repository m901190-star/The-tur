"""Reel cover 1080x1920 - 'גוש המינוי' formal reel (Beliak/Lapid vs. Tesler appointment).
Same family as the Knesset reel covers: photo top, teal/red boxes in the grid-safe band 285-1635.
Text: Beliak's words (quoted) + Smotrich's own line from the closer (no quotes)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920; NIGHT, TEAL, RED, PALE = (10, 26, 30), (80, 146, 153), (200, 32, 40), (173, 213, 217)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
im = Image.new('RGBA', (W, H), NIGHT + (255,))
PY = 170
for path, x0, dx in (('src/f_10.0.png', 0, 540), ('src/f_6.0.png', 230, 0)):   # Beliak right, Lapid left (RTL order)
    fr = Image.open(HERE + '/' + path).convert('RGB').crop((x0, 0, x0 + 600, 1150)).resize((540, 1035), Image.LANCZOS)
    im.paste(fr, (dx, PY))
yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
a = np.maximum(np.clip((yy - 880) / 300, 0, 1) ** 1.2, np.clip(1 - (yy - PY) / 140, 0, 1)) * 255
fo = Image.new('RGBA', (W, H), NIGHT + (255,)); fo.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(fo)
d = ImageDraw.Draw(im); d.rectangle((538, PY + 60, 542, 1000), fill=(255, 255, 255, 200))
C = W / 2
def text(y, s, size, fill):
    d.text((C, y), s, font=F(size), fill=fill, anchor='ma', direction='rtl'); return y + int(size * 1.12)
def box(y, s, size, fill):
    f = F(size); tw = d.textlength(s, font=f, direction='rtl'); bb = f.getbbox('משרד', direction='rtl'); h = bb[3] - bb[1] + int(size * .42)
    d.rectangle((C - tw / 2 - 28, y, C + tw / 2 + 28, y + h), fill=fill); d.text((C, y + h / 2 + 2), s, font=f, fill='white', anchor='mm', direction='rtl'); return y + h
y = 1120
y = box(y, '"משרד ההתיישבות', 112, TEAL) + 10
y = box(y, 'המיותר"', 112, TEAL) + 46
y = text(y, 'הם אפילו ממנים בו', 64, 'white') + 8
y = box(y, 'סגן שר', 120, RED)
print('bottom', y)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95)
