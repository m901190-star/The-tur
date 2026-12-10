"""YouTube cover 1280x720 - Knesset speech, Eisenkot-Abbas government swearing-in."""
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
    gd.line([(x, 0), (x, H)], fill=int(235 * max(0, min(1, (820 - x) / 600))))
cv.alpha_composite(Image.composite(Image.new('RGBA', (W, H), NIGHT + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), g))

# cutout, flush right/bottom
cut = Image.open(HERE + '/src/cut.png')
ch = 860; cw = int(cut.width * ch / cut.height); cut = cut.resize((cw, ch), Image.LANCZOS)
cx, cy = W - cw + 40, H - ch + 150
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); a = cut.split()[3].filter(ImageFilter.GaussianBlur(28))
glow.paste(Image.new('RGBA', cut.size, LT + (150,)), (cx, cy), a); cv.alpha_composite(glow)
cv.alpha_composite(cut, (cx, cy))

d = ImageDraw.Draw(cv)
RX = 700  # right edge of text block
def txt(y, s, size, fill):
    f = F(size); bb = d.textbbox((0, 0), s, font=f, direction='rtl')
    d.text((RX - bb[2], y - bb[1]), s, font=f, fill=fill, direction='rtl'); return bb[2] - bb[0], bb[3] - bb[1]
def marker(y, s, size, pad=18):
    f = F(size); bb = d.textbbox((0, 0), s, font=f, direction='rtl'); w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle([RX - w - 2 * pad, y - 14, RX + 6, y + h + 18], fill=TEAL)
    d.text((RX - pad - bb[2] + 6, y - bb[1]), s, font=f, fill='white', direction='rtl')

txt(70, '״הממשלה שקמה היום', 62, 'white')
txt(152, 'מורכבת מאנשים', 62, 'white')
txt(234, 'שבזים אחד לשני', 62, PALE)
marker(350, 'היא לא תחזיק', 92)
marker(478, 'מעמד״', 92)
txt(628, 'נאום במליאת הכנסת · השבעת ממשלת איזנקוט-עבאס', 26, LT)
d.text((12, H - 10), 'צילום רקע: נועם מושקוביץ / דני שם טוב, דוברות הכנסת', font=F(13), fill=(200, 215, 218), anchor='ld', direction='rtl')
cv.convert('RGB').save(HERE + '/cover.jpg', quality=93); print('ok')
