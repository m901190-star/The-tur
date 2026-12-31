"""Reel cover 1080x1920: Iran sync from the 31.12 party-centre speech. Same family as the Knesset reel covers.
Text = Smotrich's own words (no quote marks): 'מתקפה נוספת על איראן היא הכרחית' + 'בעניין הקיומי הזה' + boxes 'אין קואליציה' / 'ואין אופוזיציה'.
Frame from the speech (221 s). Text in the grid-safe band 285-1635, below the face."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920; NIGHT, TEAL, LT, PALE, RED = (10, 26, 30), (80, 146, 153), (105, 180, 189), (173, 213, 217), (200, 32, 40)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
fr = Image.open(HERE + '/src/frame.png').convert('RGB')
CX, CW = 1030, 640; ph = fr.crop((CX - CW // 2, 0, CX + CW // 2, 700)).resize((W, round(700 * W / CW)), Image.LANCZOS)
ph = ph.filter(ImageFilter.UnsharpMask(2, 60, 2))
PY = 190
# client: no black band on top -> soft blurred backdrop (same frame, enlarged) behind, sharp photo feathered in on top
bgi = fr.crop((0, 0, 560, 760)).resize((W, round(760 * W / 560)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(22))
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(bgi.crop((0, 0, W, min(H, bgi.height))), (0, 0))
fm = Image.fromarray(np.repeat(np.clip(np.arange(ph.height) / 120, 0, 1)[:, None] * 255, W, 1).astype(np.uint8))
im.paste(ph, (0, PY), fm)
yy = np.mgrid[0:H, 0:W][0].astype(np.float32)
a = np.clip((yy - 860) / 330, 0, 1) ** 1.1 * 255
fo = Image.new('RGBA', (W, H), NIGHT + (255,)); fo.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(fo)
d = ImageDraw.Draw(im); C = W / 2
def text(y, s, size, fill):
    d.text((C, y), s, font=F(size), fill=fill, anchor='ma', direction='rtl'); return y + int(size * 1.15)
def box(y, s, size, fill):
    f = F(size); tw = d.textlength(s, font=f, direction='rtl'); bb = f.getbbox('אין', direction='rtl'); h = bb[3] - bb[1] + int(size * .42)
    d.rectangle((C - tw / 2 - 28, y, C + tw / 2 + 28, y + h), fill=fill); d.text((C, y + h / 2 + 2), s, font=f, fill='white', anchor='mm', direction='rtl'); return y + h
y = 1050
y = text(y, 'מתקפה נוספת על איראן', 66, 'white')
y = text(y, 'היא הכרחית', 66, 'white') + 24
y = text(y, 'בעניין הקיומי הזה', 54, PALE) + 6
y = box(y, 'אין קואליציה', 126, TEAL) + 12
y = box(y, 'ואין אופוזיציה', 126, RED)
print('bottom', y)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95)
