"""Smotrich IG story (9:16): guest on 'הפטריוטים' - 'מוזמנים לצפות'. Faction-statement photo (14.12) + teal fade, Haim title.
No time/channel added (not given by the client). No party logo."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (16, 36, 39)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
ph = Image.open(HERE + '/photo.jpg').convert('RGB')
ph = ph.crop((0, 380, ph.width, 380 + round(ph.width * H / W)))          # head higher, text room below
ph = ph.resize((W, H), Image.LANCZOS); im = ph.convert('RGBA')
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H):
    a = max(0, (y - 760) / (H - 760)); gd.line((0, y, W, y), fill=NIGHT + (int(250 * min(1, a * 1.9) ** 1.0),))
    if y < 260: gd.line((0, y, W, y), fill=NIGHT + (int(120 * (1 - y / 260)),))
im.alpha_composite(g); d = ImageDraw.Draw(im)
R = W - 80; y = 1150   # block ends ~1720: clear of the story reply bar
d.text((R + 3, y + 3), 'יו״ר הציונות הדתית', font=F(52), fill=NIGHT, anchor='ra', direction='rtl'); d.text((R, y), 'יו״ר הציונות הדתית', font=F(52), fill=PALE, anchor='ra', direction='rtl'); y += 70
for t in ['בצלאל סמוטריץ׳']:
    d.text((R + 5, y + 5), t, font=F(112), fill=DEEP, anchor='ra', direction='rtl'); d.text((R, y), t, font=F(112), fill='white', anchor='ra', direction='rtl'); y += 130
d.text((R, y), 'יתארח בתוכנית', font=F(80), fill='white', anchor='ra', direction='rtl'); y += 104
t = 'הפטריוטים'; f = F(128); bb = d.textbbox((R - 24, y), t, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 30, bb[1] - 16), (bb[0] - 22, bb[1] - 8), (bb[0] - 16, bb[3] + 18), (bb[2] + 34, bb[3] + 10)], fill=TEAL)
d.text((R - 24, y), t, font=f, fill='white', anchor='ra', direction='rtl'); y = bb[3] + 70
pill = 'מוזמנים לצפות'; pf = F(56); tw = d.textlength(pill, font=pf, direction='rtl')
d.rounded_rectangle((R - tw - 64, y, R, y + 90), 45, fill=PALE); d.text((R - 32, y + 45), pill, font=pf, fill=NIGHT, anchor='rm', direction='rtl')
print('bottom', y + 90)
im.convert('RGB').save(HERE + '/story.jpg', quality=95)
