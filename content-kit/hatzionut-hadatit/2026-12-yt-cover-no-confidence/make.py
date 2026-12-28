"""YouTube cover 1280x720 - Smotrich in the plenum, no-confidence motion against the minority government (28.12.2026).
No speech footage yet: headline = the topic as the client phrased it (no quote). Same plenum bg + podium photo as the swearing-in cover."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1280, 720
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 32), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
F = lambda s: ImageFont.truetype(FONT, s)

# background: Knesset plenum, dimmed + teal tint + blur
bg = Image.open(HERE + '/src/knesset-bg.jpg').convert('RGB')
r = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * r) + 1, int(bg.height * r) + 1))
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
bg = ImageEnhance.Color(bg).enhance(.35).filter(ImageFilter.GaussianBlur(3))
bg = Image.blend(bg, Image.new('RGB', (W, H), DEEP), .55)
cv = bg.convert('RGBA')
# left-side darkening for text
g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
for x in range(W):
    gd.line([(x, 0), (x, H)], fill=int(235 * max(0, min(1, (900 - x) / 600))))
cv.alpha_composite(Image.composite(Image.new('RGBA', (W, H), NIGHT + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), g))

# photo: original frame (no cutting of the face) with background softened, portrait-style
src = Image.open(HERE + '/src/smotrich_podium.jpg').convert('RGB'); y0 = int(.08 * src.height)
alpha = Image.open(HERE + '/src/cut.png').split()[3]  # mask in crop coords (starts at y0)
OFF = 90; box = (0, y0 - OFF, 1100, y0 - OFF + 1440); ph = src.crop(box)
m = Image.new('L', ph.size, 0); m.paste(alpha.crop((0, 0, 1100, 1440 - OFF)), (0, OFF))
m = m.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(10))
soft = ImageEnhance.Brightness(ImageEnhance.Color(ph.filter(ImageFilter.GaussianBlur(32))).enhance(.5)).enhance(.55)
soft = Image.blend(soft, Image.new('RGB', ph.size, DEEP), .35)
ph = Image.composite(ph, soft, m).resize((550, 720), Image.LANCZOS)
PX = W - 550; pm = Image.new('L', ph.size, 255); pd = ImageDraw.Draw(pm)
for x in range(260): pd.line([(x, 0), (x, H)], fill=int(255 * (x / 260) ** 1.2))
cv.paste(ph, (PX, 0), pm)

d = ImageDraw.Draw(cv)
RX = 760  # right edge of text block
def txt(y, s, size, fill):
    f = F(size); bb = d.textbbox((0, 0), s, font=f, direction='rtl')
    d.text((RX - bb[2], y - bb[1]), s, font=f, fill=fill, direction='rtl'); return bb[2] - bb[0], bb[3] - bb[1]
def marker(y, s, size, pad=18):
    f = F(size); bb = d.textbbox((0, 0), s, font=f, direction='rtl'); w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle([RX - w - 2 * pad, y - 14, RX + 6, y + h + 18], fill=TEAL)
    d.text((RX - pad - bb[2] + 6, y - bb[1]), s, font=f, fill='white', direction='rtl')

txt(96, 'נאום יו״ר הציונות הדתית', 44, PALE)
d.rectangle([RX - 470, 164, RX, 169], fill=LT)
txt(214, 'הצעת', 84, 'white')
marker(322, 'אי אמון', 108)
txt(476, 'בממשלת המיעוט', 84, 'white')
txt(628, 'מליאת הכנסת · י״ח טבת תשפ״ז · 28.12.2026', 26, LT)
d.text((12, H - 10), 'צילום רקע: נועם מושקוביץ / דני שם טוב, דוברות הכנסת', font=F(13), fill=(200, 215, 218), anchor='ld', direction='rtl')
cv.convert('RGB').save(HERE + '/cover.jpg', quality=93); print('ok')
