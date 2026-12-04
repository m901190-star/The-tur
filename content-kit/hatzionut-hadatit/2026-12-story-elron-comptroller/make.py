"""Smotrich IG story (9:16): congratulations to Justice Yosef Elron on his election as State Comptroller.
Photo cropped from the client's screenshot (credit kept: Yonatan Sindel / Flash90). Body = his exact text."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/src.jpg').convert('RGB')
ph = src.crop((262, 0, 996, 680)).resize((1080, 1000), Image.LANCZOS)          # photo part only, judge centred
ph = ImageEnhance.Sharpness(ph).enhance(1.3)
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(ph, (0, 0))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H):
    a = min(1, max(0, (y - 640) / 360)); gd.line((0, y, W, y), fill=NIGHT + (int(255 * a ** 1.2),))
im.alpha_composite(g); d = ImageDraw.Draw(im)
d.text((40, 960), 'צילום: יונתן זינדל, פלאש 90', font=F(24), fill=(200, 200, 200), anchor='ls', direction='rtl')
R = W - 80; y = 1010
pill = 'מבקר המדינה'; pf = F(46); tw = d.textlength(pill, font=pf, direction='rtl')
d.rounded_rectangle((R - tw - 56, y, R, y + 74), 37, fill=LT); d.text((R - 28, y + 12), pill, font=pf, fill=NIGHT, anchor='ra', direction='rtl')
y += 110
for l in ['ברכות לשופט', 'יוסף אלרון']:
    d.text((R + 5, y + 6), l, font=F(108), fill=DEEP, anchor='ra', direction='rtl'); d.text((R, y), l, font=F(108), fill='white', anchor='ra', direction='rtl'); y += 112
y += 30; d.rectangle((R - 180, y, R, y + 7), fill=LT); y += 44
body = ('אני מברך את השופט יוסף אלרון על היבחרו לתפקיד מבקר המדינה ומאחל לו הצלחה רבה בהובלת משרד המבקר לשיתוף פעולה '
        'ולטיוב עבודת משרדי הממשלה לטובת הציבור, ובחיזוק אמון הציבור במוסד מבקר המדינה.')
f = F(44); words = body.split(); line = ''
for w in words:
    t = (line + ' ' + w).strip()
    if d.textlength(t, font=f, direction='rtl') > W - 160: d.text((R, y), line, font=f, fill=PALE, anchor='ra', direction='rtl'); y += 62; line = w
    else: line = t
d.text((R, y), line, font=f, fill=PALE, anchor='ra', direction='rtl'); y += 62
im.convert('RGB').save(HERE + '/story.jpg', quality=95); print('ok', y)
