"""Reel 1 cover (1080x1920): 'אנחנו לא טרמפיסטים' - Smotrich, Makor Rishon conference, Naharia (17.12.2026).
Frame from the event video (fist raised), background removed (Higgsfield) and set on the party palette.
Background: AI road (ai/road.png, Higgsfield nano_banana_3), dimmed and toned to the palette.
Text = his exact words, no quote marks. Haim font, no logo."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NIGHT, PANEL, TEAL, LT = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

# background: night with a soft teal glow behind him
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
g = np.exp(-(((xx - 470) / 620) ** 2 + ((yy - 1420) / 620) ** 2))
v = np.clip(yy / H, 0, 1)
bg = np.array(NIGHT, np.float32) * (1 - v[..., None] * .4) + np.array(PANEL, np.float32) * (v[..., None] * .4)
bg = bg * (1 - g[..., None] * .9) + np.array(TEAL, np.float32) * (g[..., None] * .9)
road = Image.open(HERE + '/ai/road.png').convert('L').resize((W, round(W * 2720 / 1530)), Image.LANCZOS).crop((0, 0, W, H))
L = (np.asarray(road).astype(np.float32) / 255)[..., None]
duo = np.array(NIGHT, np.float32) * (1 - L) + np.array(LT, np.float32) * L       # teal duotone of the road
R = float(os.environ.get('ROAD', .42))                                          # how much road shows
bg = bg * (1 - R) + duo * R
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

cut = Image.open(HERE + '/work/cut-620.png').convert('RGBA')
S, OX = .92, -335
cut = cut.resize((round(cut.width * S), round(cut.height * S)), Image.LANCZOS)
cut = ImageEnhance.Contrast(cut).enhance(1.05)
OY = H - cut.height
sh = Image.new('RGBA', cut.size, (0, 0, 0, 0)); sh.putalpha(cut.split()[-1].point(lambda p: p * .5).filter(ImageFilter.GaussianBlur(18)))
im.alpha_composite(sh, (OX + 14, OY + 10)); im.alpha_composite(cut, (OX, OY))
# fade the cut-off bottom of the body into night
a = np.asarray(im).astype(np.float32); t = np.clip((yy - 1700) / 220, 0, 1)[..., None] * .85
a[..., :3] = a[..., :3] * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)

C = W / 2; y = 330
for s, sk in (('אנחנו לא', 1), ('טרמפיסטים', -1)):
    f = F(172); bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl'); k = 8 * sk
    d.polygon([(bb[0] - 36, bb[1] - 22 + k), (bb[2] + 32, bb[1] - 22 - k), (bb[2] + 36, bb[3] + 26 - k), (bb[0] - 32, bb[3] + 26 + k)], fill=TEAL)
    d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 62
d.text((C, y + 4), 'במדינת ישראל', font=F(88), fill=LT, anchor='ma', direction='rtl')
os.makedirs(HERE + '/out', exist_ok=True)
im.convert('RGB').save(HERE + '/out/cover-reel1-trampistim.jpg', quality=95); print('ok', OY, y)
