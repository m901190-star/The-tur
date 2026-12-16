"""Parody of the UTJ poster 'הזכות להיות חרדי!' -> 'הזכות לצייץ בשבת!' (client request). Only the two white lines are replaced;
everything else is the original poster (src/poster.png). Font: Heebo Black, sized to the original letter height."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HEEBO = KIT + '/fonts/Heebo-Black.ttf'; NAVY = (13, 23, 61)
im = Image.open(HERE + '/src/poster.png').convert('RGB'); d = ImageDraw.Draw(im)
d.rectangle((140, 535, 990, 1020), fill=NAVY)
def F(s): return ImageFont.truetype(HEEBO, s, layout_engine=ImageFont.Layout.RAQM)
# size so that a base letter (ב) is 200px tall like the original
b = d.textbbox((0, 0), 'ב', font=F(400), anchor='ls'); size = round(400 * 200 / (b[3] - b[1]))
size = 300; f = F(size); CX = 562; MAXW = 790
for txt, base in (('לצייץ', 750), ('בשבת!', 1025)):
    bb = d.textbbox((0, 0), txt, font=f, anchor='ls', direction='rtl'); w, h = bb[2] - bb[0], bb[3] - bb[1]
    lay = Image.new('L', (w + 20, h + 20), 0); ImageDraw.Draw(lay).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255, anchor='ls', direction='rtl')
    nw = min(w, MAXW) + 20; lay = lay.resize((nw, lay.height), Image.LANCZOS)
    im.paste((255, 255, 255), (round(CX - nw / 2), base + bb[1] - 10), lay)
    print(txt, w, nw, base + bb[1], base + bb[3])
im.save(HERE + '/post.jpg', quality=95)
