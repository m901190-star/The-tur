"""Post graphics for Smotrich's personal accounts (no party logo, no name): Iran statement, motzei Shabbat 2.1.2027.
Text = exact words from the statement (his own words, no quote marks). Photo (v2, client disliked the speech frame): A = formal portrait cutout on a teal/night backdrop; B = press photo with the Israeli flag; C = faction meeting 28.12 (client: faction-meeting photo, a better one).
v1 (speech frame) kept in make_v1.py.
Outputs: insta_A/B.jpg 1080x1350 (4:5), telegram_A/B.jpg 1280x720."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
NIGHT, TEAL, PALE = (10, 26, 30), (80, 146, 153), (173, 213, 217)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
fr = Image.open(HERE + '/src/frame.png').convert('RGB')          # 1920x1080, face centred ~x960

def shade(im, fn):
    W, H = im.size; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.asarray(im).astype(np.float32); t = fn(yy, xx, W, H)[..., None]
    return Image.fromarray(np.clip(a * (1 - t) + np.array(NIGHT, np.float32) * t, 0, 255).astype(np.uint8))

def box(d, cx, y, s, size, fill):
    f = F(size); tw = d.textlength(s, font=f, direction='rtl'); bb = f.getbbox('אין', direction='rtl'); h = bb[3] - bb[1] + int(size * .42)
    d.rectangle((cx - tw / 2 - 26, y, cx + tw / 2 + 26, y + h), fill=fill); d.text((cx, y + h / 2 + 2), s, font=f, fill='white', anchor='mm', direction='rtl'); return y + h

def lines(d, cx, y, rows, size, fill, lead=1.18):
    for r in rows: d.text((cx, y), r, font=F(size), fill=fill, anchor='ma', direction='rtl'); y += int(size * lead)
    return y

DEEP = (43, 81, 85)
def backdrop(W, H, cx, cy):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.sqrt(((xx - cx) / W) ** 2 + ((yy - cy) / H) ** 2)
    t = np.clip(r / .75, 0, 1)[..., None]; a = np.array(DEEP, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
    return Image.fromarray(a.astype(np.uint8))
cut = Image.open(HERE + '/src/cut.png').convert('RGBA'); cut = cut.crop(cut.getbbox())
flag = Image.open(HERE + '/src/flag.jpg').convert('RGB')
fac = Image.open(HERE + '/src/faction.jpg').convert('RGB')     # 1450x2576, face ~ (650, 875)        # 1450x2576 portrait, face ~ upper third

def photo_A(W, H, box_):       # cutout placed inside box_ (x0, y0, x1, y1), bottom aligned
    x0, y0, x1, y1 = box_; im = backdrop(W, H, (x0 + x1) / 2, y0 + (y1 - y0) * .35).convert('RGBA')
    c = cut.copy(); c.thumbnail((10 ** 5, y1 - y0)); c = c.resize((round(c.width * (y1 - y0) / c.height), y1 - y0), Image.LANCZOS)
    if c.width > x1 - x0 + 200: c = c.crop(((c.width - (x1 - x0 + 200)) // 2, 0, (c.width + (x1 - x0 + 200)) // 2, c.height))
    glow = Image.new('RGBA', c.size, (105, 180, 189, 0)); glow.putalpha(c.getchannel('A').filter(ImageFilter.GaussianBlur(22)).point(lambda v: v * .45))
    px = (x0 + x1 - c.width) // 2; im.alpha_composite(glow, (px, y0)); im.alpha_composite(c, (px, y0)); return im.convert('RGB')

def photo_B(W, H, cropbox, src=None):
    return (src or flag).crop(cropbox).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 40, 2))

for V in 'ABC':
    # Instagram 4:5
    W, H = 1080, 1350
    if V == 'A': im = photo_A(W, H, (0, 60, W, 860)); fade = lambda y, x, W, H: np.clip((y - 700) / 200, 0, 1) * .98
    elif V == 'C': im = photo_B(W, H, (110, 420, 1190, 420 + 1350), fac); fade = lambda y, x, W, H: np.clip((y - 720) / 240, 0, 1) ** 1.1 * .97
    else: im = photo_B(W, H, (0, 250, 1450, 250 + 1812)); fade = lambda y, x, W, H: np.clip((y - 720) / 240, 0, 1) ** 1.1 * .97
    im = shade(im, fade); d = ImageDraw.Draw(im)
    y = lines(d, W / 2, 930, ['נעניק רשת ביטחון ונעמיד כל סיוע', 'שיידרש לממשלה'], 58, 'white') + 22
    box(d, W / 2, y, 'עד להשלמת המשימה', 92, TEAL)
    im.save(HERE + f'/insta_{V}.jpg', quality=95)
    # Telegram 16:9
    W, H = 1280, 720
    if V == 'A': im = photo_A(W, H, (60, 110, 600, 720))
    else:
        p = photo_B(642, 720, (0, 180, 1450, 180 + 1626)) if V == 'B' else photo_B(642, 720, (250, 520, 1100, 520 + 953), fac); im = Image.new('RGB', (W, H), NIGHT)
        im.paste(p, (0, 0), Image.fromarray((np.clip((641 - np.arange(642)) / 140, 0, 1)[None].repeat(720, 0) * 255).astype(np.uint8)))
    im = shade(im, lambda y, x, W, H: np.clip((x - 560) / 200, 0, 1) * .95)
    d = ImageDraw.Draw(im); cx = 950
    y = lines(d, cx, 205, ['נעניק רשת ביטחון', 'ונעמיד כל סיוע', 'שיידרש לממשלה'], 52, 'white') + 14
    box(d, cx, y, 'עד להשלמת המשימה', 50, TEAL)
    im.save(HERE + f'/telegram_{V}.jpg', quality=95)
print('ok')
