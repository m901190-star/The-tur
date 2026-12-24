"""YouTube cover (1280x720) for Smotrich's statement at the opening of today's faction meeting.
Headline is a factual description (srugim headline: 'פנייה ישירה לח"כים הסרוגים ב"ישר"'), NOT a quote — swap HEAD for his exact line if wanted."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
YEL = (255, 222, 0)
KICK = 'סמוטריץ׳ בפתח ישיבת הסיעה'
HEAD = ['פנייה ישירה', 'לח״כים', 'הסרוגים']
MARK = 'ב״ישר״'
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')
crop = src.crop((300, 0, src.width, src.height))            # drops the 'Knesset 99' bug at top-left
s = H / crop.height; crop = crop.resize((int(crop.width * s), H), Image.LANCZOS)
crop = ImageEnhance.Contrast(ImageEnhance.Color(crop).enhance(.9)).enhance(1.08)
im = Image.new('RGB', (W, H), NIGHT); X0 = W - crop.width; im.paste(crop, (X0, 0))
# left panel: deep teal fading into the photo
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((620 - xs) / 240, 0, 1)[None, :, None] ** .9
grad = np.array(NIGHT, np.float32) * (1 - np.linspace(0, 1, H))[:, None, None] * .0 + np.array(DEEP, np.float32) * .55 + np.array(NIGHT, np.float32) * .45
a = a * (1 - m) + grad * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
R = 555
d.text((R, 70), KICK, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(KICK, font=F(40), direction='rtl'), 128, R, 134), fill=LT)
y = 160
for i, line in enumerate(HEAD):
    f = F(112)
    while d.textlength(line, font=f, direction='rtl') > 510: f = F(f.size - 4)
    d.text((R + 5, y + 6), line, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl')
    d.text((R, y), line, font=f, fill='white', anchor='ra', direction='rtl'); y += int(f.size * .98)
# yellow marker word
f = F(112); bb = d.textbbox((R, y), MARK, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 16, bb[1] - 10), (bb[0] - 18, bb[1] - 4), (bb[0] - 12, bb[3] + 14), (bb[2] + 20, bb[3] + 8)], fill=YEL)
d.text((R, y), MARK, font=f, fill=NIGHT, anchor='ra', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok', y)
