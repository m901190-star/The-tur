"""Yesha story (9:16) collage: sky photo 1 on top, sky photo 2 below, the news-style blue band between them
(white tag 'מזרח גוש עציון' + 'ואיך השמיים שלכם הבוקר הזה?'). White Yesha logo top. No '!'."""
import os
from PIL import Image, ImageDraw, ImageFilter
from make_news import layer, lg, BLUE, W, H, HERE   # same band/tag/logo as the single stories
BAND = 240; PH = (H - BAND) // 2
def cover(p, w, h, cx=.5, cy=.5, cut=0):
    im = Image.open(p).convert('RGB'); im = im.crop((0, 0, im.width, im.height - cut)); k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x = round((im.width - w) * cx); y = round((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
im = Image.new('RGB', (W, H)).convert('RGBA')
im.paste(cover(HERE + '/src/sky1.jpg', W, PH, cx=.45), (0, 0))
im.paste(cover(HERE + '/src/sky2.jpg', W, H - PH - BAND, cx=.5, cut=60), (0, PH + BAND))
im = im.filter(ImageFilter.UnsharpMask(2, 40, 2))
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for y in range(420): sd.line((0, y, W, y), fill=(0, 0, 0, int(150 * (1 - y / 420) ** 1.5)))
im.alpha_composite(sh); im.alpha_composite(lg, ((W - lg.width) // 2, 120))
ImageDraw.Draw(im).rectangle((0, PH, W, PH + BAND), fill=BLUE + (255,))
L = layer('מזרח גוש עציון', ['ואיך השמיים שלכם', 'הבוקר הזה?'], PH - 104, 76)
im.alpha_composite(L)
im.convert('RGB').save(HERE + '/yesha-story-sky-collage.jpg', quality=94); print('ok', PH)
