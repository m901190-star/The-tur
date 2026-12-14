"""YouTube cover (1280x720), weekly faction statement 14.12.2026 / ד׳ טבת תשפ״ז. Smotrich right, teal text panel left.
Quote = his exact words (speech text from the client): 'אבל היא לא ממשלה לגיטימית בשום צורה. מוסרית, יהודית וציונית.'"""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')
ph = src.crop((0, 600, src.width, 1400)); s = H / ph.height; ph = ph.resize((round(ph.width * s), H), Image.LANCZOS)   # eyes at ~y300 (client: face not sunk in the corner)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.95)).enhance(1.06)
X0 = 930 - round(500 * s)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (X0, 0))
if X0 + ph.width < W: im.paste(ph.crop((ph.width - (W - X0 - ph.width), 0, ph.width, H)).transpose(Image.FLIP_LEFT_RIGHT), (X0 + ph.width, 0))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((820 - xs) / 300, 0, 1)[None, :, None] ** .9
panel = np.array(DEEP, np.float32) * .55 + np.array(NIGHT, np.float32) * .45
im = Image.fromarray((a * (1 - m) + panel * m).astype(np.uint8)); d = ImageDraw.Draw(im)
R, L = 700, 50; MAXW = R - L
k = 'סמוטריץ׳ בישיבת הסיעה'
d.text((R, 70), k, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(40), direction='rtl'), 126, R, 131), fill=LT)
def line(t, y, size, col='white'):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > MAXW: f = F(f.size - 2)
    d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill=col, anchor='ra', direction='rtl'); return f
d.text((R + 8, 138), '״', font=F(120), fill=LT, anchor='la')
y = 165
f = line('היא לא ממשלה', y, 104); y += int(f.size * 1.06)
t2 = 'לגיטימית'; f = F(118); bb = d.textbbox((R, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 14), (bb[0] - 18, bb[1] - 6), (bb[0] - 12, bb[3] + 14), (bb[2] + 18, bb[3] + 8)], fill=(200, 32, 40))   # client: red marker (shouted line)
d.text((R, y), t2, font=f, fill='white', anchor='ra', direction='rtl'); y += int(f.size * 1.16)
f = line('בשום צורה״', y, 104); y += int(f.size * 1.18)
f = line('מוסרית, יהודית וציונית', y, 50, PALE); y += int(f.size * 1.3)
d.text((R, y), 'ד׳ טבת תשפ״ז · 14.12.2026', font=F(32), fill=LT, anchor='ra', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok', y)
