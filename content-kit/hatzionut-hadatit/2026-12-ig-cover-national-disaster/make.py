"""IG reel cover (1080x1920) - same idea as the YouTube cover (2026-12-yt-cover-national-disaster), vertical photo.
Exact words: 'אנחנו בפתחו של אסון לאומי' / 'ממשלת שמאל קיצונית, שתגרום נזקים אדירים לביטחון, להתיישבות, לכלכלה ולזהות היהודית'.
Text kept inside the 3:4 grid-safe area (y 240-1680)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
DEEP, LT, PALE, NIGHT, RED = (43, 81, 85), (105, 180, 189), (173, 213, 217), (14, 26, 28), (204, 34, 46)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')
src = src.crop((0, 0, src.width, int(src.height * .80)))           # drop the share-icon strip at the bottom
s = W / src.width; ph = src.resize((W, int(src.height * s)), Image.LANCZOS)
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.92)).enhance(1.06)
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(ph, (0, 0))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H):
    a = min(1, max(0, (y - 880) / 420)) ** 1.15
    gd.line((0, y, W, y), fill=(int(DEEP[0] * .45 + NIGHT[0] * .55), int(DEEP[1] * .45 + NIGHT[1] * .55), int(DEEP[2] * .45 + NIGHT[2] * .55), int(250 * a)))
im.alpha_composite(g); d = ImageDraw.Draw(im)
R = W - 80
k = 'סמוטריץ׳ בפתח ישיבת הסיעה'
d.text((R, 1150), k, font=F(44), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(44), direction='rtl'), 1212, R, 1218), fill=LT)
d.text((R + 10, 1222), '״', font=F(130), fill=LT, anchor='la')
y = 1250
t = 'אנחנו בפתחו של'; f = F(112)
d.text((R + 5, y + 6), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill='white', anchor='ra', direction='rtl')
y += 132
t2 = 'אסון לאומי'; f = F(150); bb = d.textbbox((R, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 16, bb[1] - 16), (bb[0] - 20, bb[1] - 8), (bb[0] - 12, bb[3] + 18), (bb[2] + 22, bb[3] + 10)], fill=RED)
d.text((R, y), t2, font=f, fill='white', anchor='ra', direction='rtl'); y += 205
for t in ['ממשלת שמאל קיצונית, שתגרום נזקים', 'אדירים לביטחון, להתיישבות,', 'לכלכלה ולזהות היהודית']:
    f = F(46); d.text((R + 3, y + 3), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill=PALE, anchor='ra', direction='rtl'); y += 60
print('bottom', y)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95)
