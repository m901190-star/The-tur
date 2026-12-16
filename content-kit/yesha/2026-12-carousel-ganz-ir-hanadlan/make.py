"""Yesha carousel 1080x1350 x6: Israel Ganz at the 'Ir HaNadlan' conference (Israel Builders Association), 16.12.26.
All quoted text is verbatim from the Yesha Council press release. Visual motif: architectural blueprint grid
(real-estate conference), Yesha blues. Cover photo: archive photo of Ganz at a podium (photo.jpg) - swap for a
photo from the conference itself if one arrives."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
FD = HERE + '/../../fonts/'
LOGO = HERE + '/../../clients/yesha/logo_white.png'
W, H = 1080, 1350
NAVY, DEEP, BLUE, ACC = (0x17, 0x40, 0x68), (0x0C, 0x24, 0x3D), (0x25, 0x66, 0xA2), (0x27, 0xA4, 0xD1)
WHITE, SOFT = (255, 255, 255), (0xD6, 0xE4, 0xEF)
N = 6
def F(name, s): return ImageFont.truetype(FD + name, s, layout_engine=ImageFont.Layout.RAQM)
KB = lambda s: F('Karantina-Bold.ttf', s)
SO = lambda s: F('SecularOne-Regular.ttf', s)
R = W - 80; LFT = 80

def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font, direction='rtl') <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

def logo(im, w=150, xy=None):
    lg = Image.open(LOGO).convert('RGBA'); lg = lg.crop(lg.getchannel('A').getbbox())
    lg = lg.resize((w, int(w * lg.height / lg.width)), Image.LANCZOS)
    im.alpha_composite(lg, xy or (W - 60 - lg.width, 60)); return lg.size

def blueprint():
    im = Image.new('RGBA', (W, H), DEEP + (255,))
    g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)  # radial-ish glow
    for r in range(900, 0, -12):
        a = int(70 * (1 - r / 900) ** 1.6); gd.ellipse((W * .7 - r, H * .35 - r, W * .7 + r, H * .35 + r), fill=NAVY + (a,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40)))
    ln = Image.new('RGBA', (W, H)); ld = ImageDraw.Draw(ln)
    for x in range(0, W, 30): ld.line((x, 0, x, H), fill=ACC + (14 if x % 150 else 34,))
    for y in range(0, H, 30): ld.line((0, y, W, y), fill=ACC + (14 if y % 150 else 34,))
    im.alpha_composite(ln); return im

def house(d, x, y, s, a=60):
    """thin line-drawn building elevation, plan style, bottom-left corner decoration"""
    c = ACC + (a,)
    d.line((x, y, x + 4 * s, y), fill=c, width=2)
    d.rectangle((x + .3 * s, y - 2.2 * s, x + 1.9 * s, y), outline=c, width=2)
    d.line((x + .1 * s, y - 2.2 * s, x + 1.1 * s, y - 3 * s, x + 2.1 * s, y - 2.2 * s), fill=c, width=2)
    d.rectangle((x + 2.1 * s, y - 3.6 * s, x + 3.7 * s, y), outline=c, width=2)
    for i in range(3):
        for j in range(2):
            d.rectangle((x + (2.35 + .75 * j) * s, y - (3.3 - i) * s, x + (2.7 + .75 * j) * s, y - (2.9 - i) * s), outline=c, width=2)
    d.rectangle((x + .9 * s, y - .9 * s, x + 1.3 * s, y), outline=c, width=2)
    d.line((x, y + 18, x + 4 * s, y + 18), fill=c, width=1)  # dimension line
    for xx in (x, x + 4 * s): d.line((xx, y + 10, xx, y + 26), fill=c, width=1)

def frame(i, kicker, deco=True):
    im = blueprint(); d = ImageDraw.Draw(im, 'RGBA')
    if deco: house(d, LFT, H - 150, 58, 55)
    logo(im, 140)
    d.text((LFT, 70), f'{i:02d}/{N:02d}', font=SO(30), fill=SOFT + (170,), anchor='la')
    fl = SO(44); lw = d.textlength(kicker, font=fl, direction='rtl')
    d.rectangle((R - lw - 40, 250, R + 4, 322), fill=BLUE); d.text((R - 18, 257), kicker, font=fl, fill=WHITE, anchor='ra', direction='rtl')
    sig = 'ישראל גנץ  ·  ועידת עיר הנדל״ן'
    d.line((R - d.textlength(sig, font=SO(32), direction='rtl'), H - 128, R, H - 128), fill=ACC, width=3)
    d.text((R, H - 112), sig, font=SO(32), fill=SOFT, anchor='ra', direction='rtl')
    return im, d

def big(d, y, text, size, maxw=W - 160, gap=None, col=WHITE):
    f = KB(size); gap = gap or int(size * .98)
    for l in wrap(d, text, f, maxw):
        d.text((R + 5, y + 5), l, font=f, fill=BLUE, anchor='ra', direction='rtl')
        d.text((R, y), l, font=f, fill=col, anchor='ra', direction='rtl'); y += gap
    return y

def body(d, y, text, size=40, col=SOFT, maxw=W - 160):
    f = SO(size)
    for l in wrap(d, text, f, maxw):
        d.text((R, y), l, font=f, fill=col, anchor='ra', direction='rtl'); y += int(size * 1.45)
    return y

out = []
# 1 - cover
src = Image.open(HERE + '/photo.jpg').convert('RGB')
bg = src.resize((int(src.width * H / src.height), H), Image.LANCZOS); x0 = (bg.width - W) // 2
im = ImageEnhance.Brightness(bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(28))).enhance(.4).convert('RGBA')
im.paste(src.resize((W, int(W * src.height / src.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2)), (0, 0))
ov = Image.new('RGBA', (W, H)); od = ImageDraw.Draw(ov)
for y in range(H):
    a = int(240 * min(1, max(0, (y - 520) / 300)) ** 1.1)
    if a: od.line((0, y, W, y), fill=DEEP + (a,))
im.alpha_composite(ov)
bp = blueprint(); m = Image.new('L', (W, H)); md = ImageDraw.Draw(m)
for y in range(H): md.line((0, y, W, y), fill=int(255 * min(1, max(0, (y - 760) / 200))))
im = Image.composite(bp, im, m); d = ImageDraw.Draw(im, 'RGBA'); logo(im, 170)
d.text((R, 790), 'ועידת עיר הנדל״ן · קריאה לממשלה החדשה', font=SO(36), fill=SOFT, anchor='ra', direction='rtl')
lab = 'ישראל גנץ, יו״ר מועצת יש״ע:'; fl = SO(50); lw = d.textlength(lab, font=fl, direction='rtl')
d.rectangle((R - lw - 44, 852, R + 4, 928), fill=BLUE); d.text((R - 20, 860), lab, font=fl, fill=WHITE, anchor='ra', direction='rtl')
big(d, 965, '״לא ניתן לכם להחזיר את יהודה ושומרון למקפיא״', 128, gap=122)
d.text((LFT + 52, H - 70), 'החליקו', font=SO(32), fill=SOFT, anchor='ls', direction='rtl')
d.line((LFT, H - 82, LFT + 38, H - 82), fill=SOFT, width=3); d.line((LFT, H - 82, LFT + 12, H - 94), fill=SOFT, width=3); d.line((LFT, H - 82, LFT + 12, H - 70), fill=SOFT, width=3)
out.append(im)

# 2 - the first test
im, d = frame(2, 'המבחן הראשון')
f = KB(330); d.text((R + 7, 330 + 7), '2,688', font=f, fill=BLUE, anchor='ra'); d.text((R, 330), '2,688', font=f, fill=ACC, anchor='ra')
d.text((R, 650), 'יחידות דיור ביהודה ושומרון', font=KB(92), fill=WHITE, anchor='ra', direction='rtl')
d.text((R, 755), 'על שולחן מועצת התכנון העליונה', font=SO(40), fill=SOFT, anchor='ra', direction='rtl')
body(d, 870, '״ממש ברגעים אלו עומדת הממשלה החדשה במבחן הראשון שלה, עם התכנסות המת״ע לאישור של 2,688 יחידות דיור ביהודה ושומרון״', 44, WHITE)
out.append(im)

# 3 - equal rights
im, d = frame(3, 'לממשלה החדשה')
y = big(d, 360, '״אנחנו לא מבקשים מהממשלה החדשה טובות״', 120, gap=116)
y = body(d, y + 40, '״תושבי יהודה ושומרון משרתים בצבא, משלמים מיסים ונושאים באחריות הלאומית כמו כל אזרח אחר במדינת ישראל״', 44)
d.text((R, y + 40), '״מגיעות להם אותן זכויות״', font=KB(104), fill=ACC, anchor='ra', direction='rtl')
out.append(im)

# 4 - demand
im, d = frame(4, 'תנופת הבנייה', deco=False)
y = body(d, 365, '״ביישובים החדשים שהקמנו נרשמים ביקושים אדירים, ביישובים הוותיקים ישנן רשימות המתנה ארוכות וצעירים מכל רחבי הארץ מבקשים להגיע״', 44)
y = big(d, y + 45, '״האתגר שלנו היום הוא לא להביא אנשים ליהודה ושומרון, אלא לבנות מספיק בתים עבורם״', 112, gap=108)
out.append(im)

# 5 - not the periphery
im, d = frame(5, 'לא פריפריה')
y = big(d, 400, '״יהודה ושומרון היא כבר מזמן לא הפריפריה של מדינת ישראל, אלא מרחב הטבעי של מרכז הארץ״', 126, gap=120)
out.append(im)

# 6 - closer
im, d = frame(6, 'סיפור ההצלחה הבא')
y = big(d, 400, '״אחד מסיפורי ההצלחה הגדולים של ענף הנדל״ן הישראלי בשנים הקרובות ייכתב ביהודה ושומרון״', 132, gap=126)
out.append(im)

for k, im in enumerate(out, 1):
    im.convert('RGB').save(f'{HERE}/slide-{k}.jpg', quality=95)
sheet = Image.new('RGB', (3 * 360 + 40, 2 * 450 + 30), (20, 20, 20))
for k, im in enumerate(out):
    sheet.paste(im.convert('RGB').resize((360, 450), Image.LANCZOS), (10 + (k % 3) * 370, 10 + (k // 3) * 460))
sheet.save(HERE + '/contact-sheet.jpg', quality=90); print('ok')
