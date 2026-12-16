"""Yesha IG story (9:16): two morning-sky photos stacked, blue band at the bottom with the question
'ואיך השמיים שלכם הבוקר הזה?' and the white Yesha logo. No '!' (Yesha rule)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; NAVY, BLUE, LB = (23, 64, 104), (37, 102, 162), (39, 164, 209)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def cover(p, w, h, fy=.5, cut=0):
    im = Image.open(p).convert('RGB'); im = im.crop((0, 0, im.width, im.height - cut)); k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x = (im.width - w) // 2; y = round((im.height - h) * fy); return im.crop((x, y, x + w, y + h))
PH = 700; GAP = 10; BAND = H - 2 * PH - GAP
im = Image.new('RGB', (W, H), BLUE)
im.paste(cover(HERE + '/src/sky1.jpg', W, PH, .5), (0, 0))
im.paste(cover(HERE + '/src/sky2.jpg', W, PH, .5, cut=70), (0, PH + GAP))
d = ImageDraw.Draw(im)
d.rectangle((0, PH, W, PH + GAP), fill=(255, 255, 255))
# band: subtle gradient + light-blue top rule
by = 2 * PH + GAP
for y in range(by, H): t = (y - by) / (H - by); d.line((0, y, W, y), fill=tuple(round(BLUE[i] * (1 - t) + NAVY[i] * t) for i in range(3)))
d.rectangle((0, by, W, by + 10), fill=LB)
for i, (txt, y) in enumerate((('ואיך השמיים שלכם', by + 120), ('הבוקר הזה?', by + 230))):
    d.text((W // 2 + 3, y + 4), txt, font=F(96), fill=(10, 30, 55), anchor='ms', direction='rtl')
    d.text((W // 2, y), txt, font=F(96), fill=(255, 255, 255) if i == 0 else (180, 228, 245), anchor='ms', direction='rtl')
logo = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); logo = logo.crop(logo.getbbox())
lh = 120; logo = logo.resize((round(logo.width * lh / logo.height), lh), Image.LANCZOS)
im.paste(logo, ((W - logo.width) // 2, H - lh - 70), logo)
im.save(HERE + '/yesha-story-morning-sky.jpg', quality=94); print('ok', BAND)
