"""Smotrich IG story (9:16): support for protest organizer Berale Krombie at today's faction meeting (28.12.2026).
Two client photos (IMG_4468 top, IMG_4473 below) stacked on a deep-teal field; Haim title. No party logo added (it's on the backdrop)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (16, 36, 39)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
p1 = Image.open(HERE + '/photo1.jpg').convert('RGB'); p2 = Image.open(HERE + '/photo2.jpg').convert('RGB')
bg = p1.resize((int(p1.width * H / p1.height), H)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))
im = Image.blend(bg, Image.new('RGB', (W, H), NIGHT), .82).convert('RGBA')
def place(p, box, y, hgt):
    c = p.crop(box); c = c.resize((W, hgt), Image.LANCZOS); im.paste(c, (0, y))
place(p1, (0, 0, 2000, 1126), 220, 608)         # Smotrich + guest, wide
place(p2, (0, 360, 2000, 948), 848, 318)          # the meeting table, strip
d = ImageDraw.Draw(im); d.rectangle((0, 828, W, 847), fill=NIGHT); d.rectangle((0, 828, W, 834), fill=LT)
R = W - 80; y = 1290
pill = 'ישיבת סיעת הציונות הדתית'; pf = F(46); tw = d.textlength(pill, font=pf, direction='rtl')
d.rounded_rectangle((R - tw - 52, y, R, y + 74), 37, fill=LT); d.text((R - 26, y + 12), pill, font=pf, fill=NIGHT, anchor='ra', direction='rtl')
y += 112; d.rectangle((R - 6, y + 6, R, y + 196), fill=LT)
for i, (l, c) in enumerate([('חיזוק למארגן המחאה', 'white'), ('ברל׳ה קרומבי', LT)]):
    d.text((R - 30 + 5, y + 8 + i * 100 + 5), l, font=F(92), fill=DEEP, anchor='ra', direction='rtl')
    d.text((R - 30, y + 8 + i * 100), l, font=F(92), fill=c, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/story.jpg', quality=95)
