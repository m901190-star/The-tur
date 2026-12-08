"""Telegram cover (1080x1350) for the Chanukah events message: the Jericho menorah photo (client's) + title,
and a week-at-a-glance calendar: each day, its candle count and the areas that have events. Yesha palette, no '!'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
NAVY, BLUE, LB, NIGHT, GOLD = (23, 64, 104), (37, 102, 162), (39, 164, 209), (10, 24, 42), (255, 200, 90)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
AREA_COL = {'גוש עציון': (46, 140, 90), 'יריחו': (196, 120, 40), 'שומרון': (120, 84, 170), 'אריאל': (37, 102, 162)}
DAYS = [('ראשון', '6.12', 3, ['גוש עציון']), ('שני', '7.12', 4, ['יריחו']),
        ('שלישי', '8.12', 5, ['גוש עציון', 'יריחו', 'שומרון', 'אריאל']), ('רביעי', '9.12', 6, ['יריחו', 'שומרון']),
        ('חמישי', '10.12', 7, ['גוש עציון', 'שומרון', 'אריאל']), ('שישי', '11.12', 8, ['גוש עציון', 'אריאל'])]

ph = Image.open(HERE + '/src/11-jericho/menorah.jpg').convert('RGB')
ph = ImageEnhance.Color(ph).enhance(1.1); ph = ImageOps.fit(ph, (W, 640), Image.LANCZOS, centering=(.5, .45))
im = Image.new('RGBA', (W, H), NIGHT + (255,)); im.paste(ph, (0, 0))
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(0, 700):
    a = 120 * max(0, 1 - y / 260) + 255 * min(1, max(0, (y - 380) / 260)) ** 1.4
    gd.line((0, y, W, y), fill=NIGHT + (int(min(255, a)),))
im.alpha_composite(g); d = ImageDraw.Draw(im); R = W - 70
d.text((R + 4, 330 + 6), 'אירועי חנוכה', font=F(118), fill=(0, 0, 0, 170), anchor='ra', direction='rtl')
d.text((R, 330), 'אירועי חנוכה', font=F(118), fill='white', anchor='ra', direction='rtl')
f = F(70); t = 'ביהודה ושומרון'; bb = d.textbbox((R, 470), t, font=f, anchor='ra', direction='rtl')
d.rectangle((bb[0] - 22, bb[1] - 12, bb[2] + 22, bb[3] + 16), fill=BLUE); d.text((R, 470), t, font=f, fill='white', anchor='ra', direction='rtl')
d.text((70, 488), '6.12 עד 11.12', font=F(44), fill=(200, 220, 240), anchor='la', direction='rtl')

# calendar rows (drawn on a layer so stripes are translucent)
y0, rh = 600, 102
lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
for i in range(len(DAYS)):
    if i % 2 == 0: ld.rounded_rectangle((40, y0 + i * rh, W - 40, y0 + i * rh + rh - 6), 16, fill=(255, 255, 255, 18))
im.alpha_composite(lay); d = ImageDraw.Draw(im)
for i, (day, date, n, areas) in enumerate(DAYS):
    y = y0 + i * rh
    d.text((R - 10, y + 14), f'{day} {date}', font=F(44), fill='white', anchor='ra', direction='rtl')
    d.text((R - 10, y + 62), f'נר {["","ראשון","שני","שלישי","רביעי","חמישי","שישי","שביעי","שמיני"][n]}', font=F(28), fill=(150, 180, 210), anchor='ra', direction='rtl')
    cx = R - 270                                  # mini menorah: rightmost n lit
    for k in range(8):
        x = cx - k * 15; lit = k < n
        d.rounded_rectangle((x - 4, y + 48, x + 4, y + 76), 3, fill=((255, 255, 255) if lit else (60, 80, 105)))
        if lit: d.ellipse((x - 5, y + 34, x + 5, y + 46), fill=GOLD)
    x = cx - 8 * 15 - 22
    for a in areas:
        fa = F(30); tw = d.textlength(a, font=fa, direction='rtl')
        d.rounded_rectangle((x - tw - 26, y + 28, x, y + 72), 22, fill=AREA_COL[a])
        d.text((x - 13, y + 51), a, font=fa, fill='white', anchor='rm', direction='rtl'); x -= tw + 36
# footer
yf = y0 + 6 * rh + 6
d.line((70, yf, W - 70, yf), fill=(60, 90, 125), width=2)
d.text((R, yf + 24), 'ולאורך כל החג: בקעת הירדן וגבעת זאב', font=F(40), fill=(200, 220, 240), anchor='ra', direction='rtl')
logo = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); logo = logo.crop(logo.getbbox())
logo = logo.resize((int(logo.width * 80 / logo.height), 80), Image.LANCZOS); im.alpha_composite(logo, (70, yf + 10))
im.convert('RGB').save(HERE + '/telegram-cover.jpg', quality=94); print('ok', yf)
