"""Smotrich IG post (4:5): invite to tonight's emergency rally & prayer (client text, exact).
Background: Smotrich from behind facing the crowd (photo from the kit, 2026-12-yt-cover-rally/photo.jpg) + drawn rain streaks
(graphic element for 'למרות הגשם'). No text on faces."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, LT, PALE, NIGHT = (43, 81, 85), (105, 180, 189), (173, 213, 217), (8, 14, 24)
RED = (204, 34, 46)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(11)

ph = Image.open(KIT + '/hatzionut-hadatit/2026-12-yt-cover-rally/photo.jpg').convert('RGB')
PHH = 1160; cw = int(1450 * W / PHH); x0 = 1420 - cw // 2
ph = ph.crop((x0, 0, x0 + cw, 1450)).resize((W, PHH), Image.LANCZOS)
m = Image.linear_gradient('L').resize((W, PHH)); m = m.point(lambda v: min(255, v * 9))  # feather top ~110px
base = Image.new('RGB', (W, H), NIGHT); base.paste(ph, (0, 170), m); ph = base
ph = ImageEnhance.Brightness(ImageEnhance.Color(ph).enhance(.8)).enhance(.78)
im = ph.convert('RGBA')
# rain
rain = Image.new('RGBA', (W, H), (0, 0, 0, 0)); rd = ImageDraw.Draw(rain)
for _ in range(1400):
    x, y = rng.uniform(-200, W + 100), rng.uniform(-100, H)
    L = rng.uniform(30, 90); a = int(rng.uniform(60, 160)); w = 1 if rng.random() < .8 else 2
    rd.line((x, y, x + L * .22, y + L), fill=(210, 225, 240, a), width=w)
# rain removed (client)
# grade: top + bottom darkening
ov = np.zeros((H, W, 4), np.uint8); ov[..., :3] = NIGHT
yy = np.arange(H)[:, None]
a = np.maximum(np.clip((420 - yy) / 250, 0, 1) * 230, np.clip((yy - 660) / 320, 0, 1) ** 1.2 * 255)
ov[..., 3] = np.repeat(a, W, 1).astype(np.uint8)
im.alpha_composite(Image.fromarray(ov))
d = ImageDraw.Draw(im); R = W - 60

# ---- top ----
d.text((R, 56), 'למרות הגשם', font=F(78), fill=PALE, anchor='ra', direction='rtl')
f = F(150); s = 'לא שותקים!'
bb = d.textbbox((R - 20, 156), s, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 28, bb[1] - 20), (bb[2] + 22, bb[1] - 28), (bb[2] + 30, bb[3] + 20), (bb[0] - 20, bb[3] + 28)], fill=RED)
d.text((R - 20, 156), s, font=f, fill='white', anchor='ra', direction='rtl')

# ---- bottom info ----
y = 790
f = F(46); s = 'הערב, רביעי'
bb = d.textbbox((R, y), s, font=f, anchor='ra', direction='rtl')
d.rounded_rectangle((bb[0] - 26, bb[1] - 14, bb[2] + 26, bb[3] + 16), 40, fill='white')
d.text((R, y), s, font=f, fill=NIGHT, anchor='ra', direction='rtl'); y += 88
d.text((R, y), 'עצרת חירום ותפילה', font=F(100), fill='white', anchor='ra', direction='rtl'); y += 122
d.text((R, y), 'נגד הקמת ממשלת האסון', font=F(58), fill='white', anchor='ra', direction='rtl'); y += 70
d.text((R, y), 'בשותפות תומכי טרור', font=F(58), fill=PALE, anchor='ra', direction='rtl'); y += 98
# details row
d.rectangle((60, y, R, y + 4), fill=LT); y += 26
d.text((R, y), 'כ״ט כסלו - 9.12', font=F(50), fill='white', anchor='ra', direction='rtl')
bb = d.textbbox((60, y - 8), '19:30', font=F(72), anchor='la')
d.rectangle((bb[0] - 16, bb[1] - 12, bb[2] + 16, bb[3] + 12), fill=RED)
d.text((60, y - 8), '19:30', font=F(72), fill='white', anchor='la')
y += 72
d.text((R, y), 'מול משכן הכנסת - ירושלים', font=F(50), fill=PALE, anchor='ra', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', y)
