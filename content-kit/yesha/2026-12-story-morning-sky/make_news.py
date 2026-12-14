"""Yesha stories (9:16), news lower-third style like 2026-12-reel-joseph-tomb: white tag 'מזרח גוש עציון' over a translucent
blue band 'ואיך השמיים שלכם הבוקר הזה?'. One story per sky photo. White Yesha logo top. No '!'."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; BLUE = (37, 102, 162)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

def layer(tag, lines, y0, size):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = F(size); lh = int(size * 1.22); bh = lh * len(lines) + 56; by = y0 + 104
    d.rectangle((0, by, W, by + bh), fill=BLUE + (215,)); y = by + 30
    for t in lines: d.text((W / 2, y), t, font=f, fill='white', anchor='ma', direction='rtl'); y += lh
    ft = F(50); tw = d.textlength(tag, font=ft, direction='rtl')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((W / 2 - tw / 2 - 44, y0 + 8, W / 2 + tw / 2 + 44, by - 14 + 8), fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im); im = sh; d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - tw / 2 - 44, y0, W / 2 + tw / 2 + 44, by - 14), fill=(255, 255, 255, 255))
    d.text((W / 2, (y0 + by - 14) / 2 + 2), tag, font=ft, fill=BLUE, anchor='mm', direction='rtl')
    return im

st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
for y in range(H):
    a = 150 * max(0, 1 - y / 420) ** 1.5 + 90 * min(1, max(0, (y - 1300) / 620)) ** 1.4
    sd.line((0, y, W, y), fill=(0, 0, 0, int(min(225, a))))
lg = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 96 / lg.height), 96), Image.LANCZOS); st.alpha_composite(lg, ((W - lg.width) // 2, 120))

if __name__ == '__main__':
  for n, cx, ty in ((1, 1000, 1260), (2, 1150, 1400)):   # band kept off each photo's bright horizon
      TXT = layer('מזרח גוש עציון', ['ואיך השמיים שלכם', 'הבוקר הזה?'], ty, 76)
      src = Image.open(f'{HERE}/src/sky{n}.jpg').convert('RGB'); src = src.crop((0, 0, src.width, src.height - (40 if n == 2 else 0)))
      cw = round(src.height * W / H); x0 = max(0, min(src.width - cw, cx - cw // 2))
      im = src.crop((x0, 0, x0 + cw, src.height)).resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2)).convert('RGBA')
      im.alpha_composite(st); im.alpha_composite(TXT)
      im.convert('RGB').save(f'{HERE}/yesha-story-sky-{n}.jpg', quality=94)
  print('ok')
