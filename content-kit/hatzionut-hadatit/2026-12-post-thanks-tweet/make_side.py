"""IG post 4:5, cover style (client: Smotrich on the right, text on the left). Client photo full-bleed, original background
(channel logo + phone UI cropped out), dark party-teal gradient on the left under the text. Exact tweet text."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
W, H = 1080, 1350
NIGHT, TEAL, LT, PALE = (8, 24, 30), (80, 146, 153), (105, 180, 189), (173, 213, 217)
F = lambda n: ImageFont.truetype(FONT, n)

ph = Image.open(HERE + '/src/client_photo.jpg').convert('RGB')
ph = ph.crop((0, 6, ph.width, ph.height))
sc = H / ph.height; X0 = 175                                   # crop start (logo + UI circle are left of it)
ph = ph.resize((int(ph.width * sc), H), Image.LANCZOS).crop((int(X0 * sc), 0, int(X0 * sc) + W, H))
im = ph.convert('RGBA')
g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
for x in range(W): gd.line([(x, 0), (x, H)], fill=int(242 * max(0, min(1, (720 - x) / 460)) ** .8))
im.alpha_composite(Image.composite(Image.new('RGBA', (W, H), NIGHT + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), g))

d = ImageDraw.Draw(im); RX = 610
def txt(y, s, n, fill):
    f = F(n); bb = d.textbbox((0, 0), s, font=f, direction='rtl'); d.text((RX - bb[2], y - bb[1]), s, font=f, fill=fill, direction='rtl')
def marker(y, s, n, pad=22):
    f = F(n); bb = d.textbbox((0, 0), s, font=f, direction='rtl'); w_, h_ = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle([RX - w_ - 2 * pad, y - 16, RX + 8, y + h_ + 20], fill=TEAL)
    d.text((RX - pad - bb[2] + 8, y - bb[1]), s, font=f, fill='white', direction='rtl'); return y + h_ + 20
y = 190
for s in ['״תודה על הזכות', 'לשרת את עם ישראל', 'בארבע השנים', 'האחרונות.']:
    txt(y, s, 56, 'white'); y += 74
y += 40; txt(y, 'אחי ואחיותי,', 58, PALE); y += 96
y = marker(y, 'אל ייאוש!', 124) + 46
for s in ['נחזיר בעזרת השם', 'את המדינה לשליטת', 'הרוב היהודי במהרה.״']:
    txt(y, s, 46, LT); y += 62
im.convert('RGB').save(HERE + '/post-side.jpg', quality=95); print('ok', y)
