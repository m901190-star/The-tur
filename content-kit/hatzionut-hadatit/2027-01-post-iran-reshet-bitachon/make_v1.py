"""Post graphics for Smotrich's personal accounts (no party logo, no name): Iran statement, motzei Shabbat 2.1.2027.
Text = exact words from the statement (his own words, no quote marks). Photo: frame from the 31.12 party-centre speech (63.8 s).
Outputs: insta.jpg 1080x1350 (4:5), telegram.jpg 1280x720."""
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

# Instagram 4:5 - photo on top, text below his chest
W, H = 1080, 1350; CW = 620   # tight: face + chest, no lectern
ph = fr.crop((960 - CW // 2, 0, 960 + CW // 2, 1080)).resize((W, round(1080 * W / CW)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph.crop((0, 0, W, min(H, ph.height))), (0, -20))
im = shade(im, lambda y, x, W, H: np.clip((y - 700) / 240, 0, 1) ** 1.1 * .97)
d = ImageDraw.Draw(im)
y = lines(d, W / 2, 930, ['נעניק רשת ביטחון ונעמיד כל סיוע', 'שיידרש לממשלה'], 58, 'white') + 22
box(d, W / 2, y, 'עד להשלמת המשימה', 92, TEAL)
im.save(HERE + '/insta.jpg', quality=95)

# Telegram 16:9 - tight crop of him on the left, text on the right over a soft backdrop
W, H = 1280, 720
ph = fr.crop((960 - 255, 20, 960 + 255, 592)).resize((642, 720), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
bg = fr.crop((0, 0, 700, 394)).resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(26))
bg.paste(ph, (60, 0), Image.fromarray(np.minimum(np.clip(np.arange(642) / 60, 0, 1), np.clip((641 - np.arange(642)) / 160, 0, 1))[None].repeat(720, 0).__mul__(255).astype(np.uint8)))
im = shade(bg, lambda y, x, W, H: np.clip((x - 520) / 260, 0, 1) * .93)
d = ImageDraw.Draw(im); cx = 950
y = lines(d, cx, 205, ['נעניק רשת ביטחון', 'ונעמיד כל סיוע', 'שיידרש לממשלה'], 52, 'white') + 14
box(d, cx, y, 'עד להשלמת המשימה', 50, TEAL)
im.save(HERE + '/telegram.jpg', quality=95)
print('ok')
