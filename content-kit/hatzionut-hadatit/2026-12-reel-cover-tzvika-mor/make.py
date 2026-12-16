"""Reel cover 1080x1920 - Tzvika Mor maiden speech (crying over his son Eitan, released hostage).
Real broadcast frames (Knesset channel 99): Mor at 9:51 (head down, choked up), Eitan in the gallery at 11:41.
Quote = his exact words: 'איתן שלנו' / 'שנתיים חיכינו לך'. Text kept inside the 4:5 grid band (285-1635), none on faces."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920; NIGHT, DEEP, TEAL, LT, PALE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (200, 32, 40)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
im = Image.new('RGBA', (W, H), NIGHT + (255,))
# Mor: source crop x 300-900, y 0-620 -> x1.8
fr = Image.open(HERE + '/src/mor591.png').convert('RGB').crop((300, 0, 900, 600))
S = 1.8; fr = fr.resize((round(fr.width * S), round(fr.height * S)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
fr = ImageEnhance.Color(fr).enhance(.85); PY = 140
ph = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ph.paste(fr, (0, PY))
a = np.clip((PY + 1000 - yy) / 330, 0, 1) * np.clip((yy - PY) / 260, 0, 1) ** .8
ph.putalpha(Image.fromarray((a * 255).astype(np.uint8))); im.alpha_composite(ph)
# night/teal tint at the top and sides so the photo sits in the party palette
v = np.clip(1 - np.exp(-((xx - 500) / 620) ** 2 - ((yy - 520) / 700) ** 2) * 1.15, 0, 1) * 150
tint = Image.new('RGBA', (W, H), NIGHT + (255,)); tint.putalpha(Image.fromarray(v.astype(np.uint8))); im.alpha_composite(tint)
# Eitan circle (gallery frame), teal ring
D = 340; e = Image.open(HERE + '/src/eitan701.png').convert('RGB').crop((907 - 190, 10, 907 + 190, 390)).resize((D, D), Image.LANCZOS)
e = e.filter(ImageFilter.UnsharpMask(2, 60, 2)); m = Image.new('L', (D * 4, D * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, D * 4, D * 4), fill=255); m = m.resize((D, D), Image.LANCZOS)
EX, EY = 700, 700
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((EX - 4, EY + 14, EX + D + 4, EY + D + 22), fill=(0, 0, 0, 170)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
ImageDraw.Draw(im).ellipse((EX - 11, EY - 11, EX + D + 11, EY + D + 11), fill=LT + (255,))
ec = Image.new('RGBA', (D, D)); ec.paste(e, (0, 0)); ec.putalpha(m); im.alpha_composite(ec, (EX, EY))
d = ImageDraw.Draw(im); C = W / 2
def text(y, s_, size, fill):
    d.text((C, y), s_, font=F(size), fill=fill, anchor='ma', direction='rtl'); return y + int(size * 1.12)
def box(y, s_, size, fill, fg='white'):
    f = F(size); tw = d.textlength(s_, font=f, direction='rtl'); bb = f.getbbox('נכנע', direction='rtl'); h = bb[3] - bb[1] + int(size * .42)
    d.rectangle((C - tw / 2 - 28, y, C + tw / 2 + 28, y + h), fill=fill); d.text((C, y + h / 2 + 2), s_, font=f, fill=fg, anchor='mm', direction='rtl'); return y + h
y = 1135
y = text(y, 'ח״כ צביקה מור, נאום הבכורה', 52, 'white') + 22
y = box(y, 'איתן שלנו,', 118, TEAL) + 12
y = box(y, 'שנתיים חיכינו לך', 112, RED) + 34
y = text(y, 'האב שבנו חזר מהשבי, נשבר על דוכן הכנסת', 44, PALE)
print('bottom', y)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95)
