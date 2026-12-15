"""YouTube cover 1280x720 - Smotrich's political statement (speech video, 2026-12). Client's wording.
Photo right (frame from the speech itself), text left on a night panel (client convention), Haim font, party teal + red."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1280, 720; NIGHT, TEAL, RED = (10, 26, 30), (80, 146, 153), (200, 32, 40)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
from PIL import ImageChops
fr = Image.open(HERE + '/frame.png').convert('RGB')                 # v2: the speech set (flag + posters, without him) as a soft background
L = fr.crop((0, 0, 760, 1080)); bgf = Image.new('RGB', (1520, 1080)); bgf.paste(L, (0, 0)); bgf.paste(L.transpose(Image.FLIP_LEFT_RIGHT), (760, 0))
bgf = bgf.resize((round(1520 * 720 / 1080), 720), Image.LANCZOS).filter(ImageFilter.GaussianBlur(12))
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(bgf, (W - bgf.width, 0))
dk = Image.new('RGBA', (W, H), NIGHT + (255,)); dk.putalpha(110); im.alpha_composite(dk)
# client's studio portrait (approved in the Patriots story) instead of a mid-speech video frame
cut = Image.open(HERE + '/cut300.png'); s = 1.35   # v4: client's pick (5:00 speech frame, cutout300.py) over the v2 blurred set
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS); px, py = round(950 - 1003 * s), round(250 - 293 * s)
lay = blank(); lay.alpha_composite(cut.crop((-px, -py, -px + W, -py + H)), (0, 0)); A = lay.getchannel('A')
sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(A.point(lambda v: int(v * .55))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22)))
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(9)), A).filter(ImageFilter.GaussianBlur(8))
rl = Image.new('RGBA', (W, H), (215, 240, 242, 255)); rl.putalpha(ring.point(lambda v: int(v * .7))); im.alpha_composite(rl); im.alpha_composite(lay)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip((760 - xx) / 300, 0, 1) ** 1.2 * .96                      # night panel on the left, soft edge into the photo
t = np.maximum(t, np.clip((yy - 560) / 160, 0, 1) * .35)
ov = Image.new('RGBA', (W, H), NIGHT + (255,)); ov.putalpha(Image.fromarray((t * 255).astype(np.uint8))); im.alpha_composite(ov)
TXC = 330
def box(y, text, size, fill, maxw=600, padx=26):
    d = ImageDraw.Draw(im)
    while d.textlength(text, font=F(size), direction='rtl') > maxw - 2 * padx: size -= 2
    f = F(size); tw = d.textlength(text, font=f, direction='rtl'); bb = f.getbbox('בצלאל', direction='rtl'); h = bb[3] - bb[1] + int(size * .45)
    x0, x1 = TXC - tw / 2 - padx, TXC + tw / 2 + padx
    shd = blank(); ImageDraw.Draw(shd).rectangle((x0 + 6, y + 9, x1 + 6, y + h + 9), fill=(0, 0, 0, 150)); im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle((x0, y, x1, y + h), fill=fill); d.text((TXC, y + h / 2 + 2), text, font=f, fill='white', anchor='mm', direction='rtl'); return y + h
def text(y, s, size, fill='white'):
    d = ImageDraw.Draw(im); d.text((TXC, y), s, font=F(size), fill=fill, anchor='ma', direction='rtl'); return y + int(size * 1.15)
y = 170
y = box(y, 'הצהרה', 120, RED) + 10
y = box(y, 'מדינית', 120, RED) + 30
y = text(y, 'של יו״ר הציונות הדתית', 46) + 6
y = box(y, 'בצלאל סמוטריץ׳', 80, TEAL)
print('bottom', y)
arr = np.asarray(im.convert('RGB')).astype(np.float32) + np.random.default_rng(7).normal(0, 2, (H, W, 1))
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(HERE + '/cover.jpg', quality=95)
