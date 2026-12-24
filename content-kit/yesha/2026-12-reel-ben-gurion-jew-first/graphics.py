"""Transparent 1080x1920 overlays for the home edit: lower-third title for Ben-Gurion, opening hook, end card with logo."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, H = 1080, 1920; BLUE, NAVY, GOLD = (37, 102, 162), (23, 64, 104), (246, 190, 90)
def new(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
def stxt(im, xy, t, f, fill='white', anchor='ra'):
    s = new(); ImageDraw.Draw(s).text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 200), anchor=anchor, direction='rtl')
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(3))); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')
def bar(im, y, t, f, col=BLUE, R=W - 70):
    d = ImageDraw.Draw(im); tw = d.textlength(t, font=f, direction='rtl'); a, b = f.getbbox('אב')[1], f.getbbox('אב')[3]
    d.rectangle((R - tw - 30, y + a - 14, R + 16, y + b + 16), fill=col); d.text((R - 8, y), t, font=f, fill='white', anchor='ra', direction='rtl')
# 1. lower third (sits above the subtitle zone)
im = new(); bar(im, 1180, 'דוד בן גוריון', F(64)); bar(im, 1272, 'ראש הממשלה הראשון', F(42), NAVY)
im.save(HERE + '/overlay-lowerthird.png')
# 2. opening hook (first 2-3 s)
im = new(); stxt(im, (W // 2, 330), 'מה אמר', F(110), 'white', 'ma'); stxt(im, (W // 2, 450), 'בן גוריון', F(170), GOLD, 'ma')
stxt(im, (W // 2, 640), 'על הזהות שלנו', F(90), 'white', 'ma'); im.save(HERE + '/overlay-hook.png')
# 3. end card (over the last shot, darkened in the edit)
im = new(); lg = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
lg = lg.resize((420, round(lg.height * 420 / lg.width)), Image.LANCZOS); im.alpha_composite(lg, ((W - lg.width) // 2, 760))
im.save(HERE + '/overlay-endcard.png')
prev = Image.new('RGB', (W * 3 // 2, H // 2), (40, 70, 100))
for i, n in enumerate(['overlay-hook.png', 'overlay-lowerthird.png', 'overlay-endcard.png']):
    o = Image.open(HERE + '/' + n).resize((W // 2, H // 2)); prev.paste(o, (i * W // 2, 0), o)
prev.save(HERE + '/overlays-preview.jpg', quality=90)
