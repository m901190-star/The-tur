"""Smotrich IG story (9:16): quote from the 07.12 statement (exact words), photo top + teal-night fade, last line on LT marker."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; DEEP, LT, PALE, NIGHT = (43, 81, 85), (105, 180, 189), (173, 213, 217), (16, 36, 39)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
ph = Image.open(HERE + '/photo.jpg').convert('RGB'); s = W / ph.width
ph = ph.resize((W, int(ph.height * s)), Image.LANCZOS).crop((0, 0, W, H))
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(ph, (0, -40))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H):
    a = max(0, (y - 640) / 560); gd.line((0, y, W, y), fill=NIGHT + (int(255 * min(1, a) ** 1.2),))
im.alpha_composite(g); d = ImageDraw.Draw(im)
R = W - 80
# quote mark
d.text((R + 6, 1040), '״', font=F(220), fill=LT, anchor='ra', direction='rtl')
f = F(68); y = 1190; LH = 90
lines = ['אי אפשר לפרט -', 'אבל אם איראן תהפוך בקרוב', 'לאיום קיומי על מדינת ישראל,', 'זה יהיה על הראש', 'של איזנקוט']
for i, l in enumerate(lines):
    tw = d.textlength(l, font=f, direction='rtl')
    if i >= len(lines) - 2:
        d.rectangle((R - tw - 22, y + 2, R + 18, y + 86), fill=(200, 30, 40))
        d.text((R, y + 12), l, font=f, fill='white', anchor='ra', direction='rtl')
    else:
        d.text((R + 4, y + 16), l, font=f, fill=DEEP, anchor='ra', direction='rtl')
        d.text((R, y + 12), l, font=f, fill='white', anchor='ra', direction='rtl')
    y += LH + (16 if i == len(lines) - 3 else 0) - (4 if i == len(lines) - 2 else 0)
y += 40; d.rectangle((R - 70, y, R, y + 6), fill=LT)
d.text((R, y + 30), 'בצלאל סמוטריץ׳', font=F(52), fill='white', anchor='ra', direction='rtl')
d.text((R, y + 96), 'יו״ר הציונות הדתית', font=F(40), fill=PALE, anchor='ra', direction='rtl')
print([int(d.textlength(l, font=f, direction='rtl')) for l in lines])
im.convert('RGB').save(HERE + '/story.jpg', quality=95)
