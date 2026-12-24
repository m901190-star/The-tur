"""Yesha carousel 1080x1350 x6: Israel Ganz at the 'Ir HaNadlan' conference (Israel Builders Association), 16.12.26.
House style of the recent Yesha posts (Chanukah carousel / caucus post): Haim Classic everywhere, big white headlines
with a dark drop shadow, body lines on Yesha-blue bars, gold labels, page dots, white logo bottom-right.
All quoted text is verbatim from the Yesha Council press release. Cover photo: Ganz at the conference
(photo-ir-hanadlan.jpg, from the client)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350; R = W - 80; N = 6
NAVY, BLUE, LB, GOLD, NIGHT = (23, 64, 104), (37, 102, 162), (39, 164, 209), (246, 190, 90), (10, 24, 42)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(16)

def background(glow_y=1.02):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = sum(np.asarray(Image.fromarray((rng.random((H // s + 2, W // s + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) * w
            for s, w in [(90, .6), (40, .3), (15, .1)]) / 255
    base = np.array(NIGHT, np.float32) * (1 - yy[..., None] / H * .3) + np.array(NAVY, np.float32) * (yy[..., None] / H * .55)
    lines = (np.abs(((n * 14) % 1) - .5) < .025).astype(np.float32)[..., None]
    img = base + lines * np.array((40, 70, 100), np.float32) * .35
    glow = np.exp(-(((xx - W * .5) / (W * .6)) ** 2 + ((yy - H * glow_y) / (H * .3)) ** 2))[..., None]
    img = img + glow * np.array((37, 102, 162), np.float32) * .55
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')

YE = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); YE = YE.crop(YE.getbbox()); YE = YE.resize((int(YE.width * 95 / YE.height), 95), Image.LANCZOS)
def foot(im, k):
    d = ImageDraw.Draw(im); im.alpha_composite(YE, (W - 60 - YE.width, H - 50 - YE.height))
    for i in range(N):
        x = W // 2 - 85 + i * 34; d.ellipse((x - 8, H - 75 - 8, x + 8, H - 75 + 8), fill=(GOLD if i == k else (160, 170, 190)))
def wrap(d, text, f, maxw):
    out, line = [], ''
    for w in text.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=f, direction='rtl') > maxw and line: out.append(line); line = w
        else: line = t
    return out + [line]
def stxt(d, xy, t, f, fill='white', anchor='ra'):
    d.text((xy[0] + 4, xy[1] + 6), t, font=f, fill=(0, 0, 0, 220), anchor=anchor, direction='rtl'); d.text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')
def head(d, y, text, size, maxw=W - 160, lh=None, fill='white'):
    f = F(size); lh = lh or int(size * 1.02)
    for l in wrap(d, text, f, maxw): stxt(d, (R, y), l, f, fill); y += lh
    return y
def bars(d, y, text, size=46, maxw=W - 190, lh=None, col=BLUE):
    f = F(size); lh = lh or int(size * 1.5); asc, desc = f.getbbox('אב')[1], f.getbbox('אב')[3]
    for l in wrap(d, text, f, maxw):
        tw = d.textlength(l, font=f, direction='rtl')
        d.rectangle((R - tw - 16, y + asc - 10, R + 16, y + desc + 12), fill=col)
        d.text((R, y), l, font=f, fill='white', anchor='ra', direction='rtl'); y += lh
    return y
def label(d, y, txt, size=40):
    f = F(size); tw = d.textlength(txt, font=f, direction='rtl')
    d.rectangle((R - tw - 40, y, R + 2, y + size + 24), fill=GOLD); d.text((R - 20, y + 10), txt, font=f, fill=NIGHT, anchor='ra', direction='rtl')
def ghost(im, txt, size, xy, anchor='la', a=38):
    g = Image.new('RGBA', (W, H)); ImageDraw.Draw(g).text(xy, txt, font=F(size), fill=LB + (a // 2,), anchor=anchor, direction='rtl'); im.alpha_composite(g)
def save(im, k):
    foot(im, k - 1); im.convert('RGB').save(f'{HERE}/slide-{k}.jpg', quality=95); return im

def art(k, top_dark=900, bottom=1080):
    """full-bleed AI illustration ai/k.png, dark gradient on top (text) and bottom (footer), marked 'איור AI'"""
    from PIL import ImageOps
    im = ImageOps.fit(Image.open(f'{HERE}/ai/{k}.png').convert('RGB'), (W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.1).convert('RGBA')
    g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H):
        a = (150 + 50 * max(0, 1 - y / 500)) if y < top_dark - 280 else 150 * max(0, 1 - (y - top_dark + 280) / 380)
        b = 225 * max(0, (y - bottom) / (H - bottom)) ** 1.3 if y > bottom else 0
        gd.line((0, y, W, y), fill=NIGHT + (int(min(250, a + b)),))
    im.alpha_composite(g)
    ImageDraw.Draw(im).text((80, H - 140), 'איור AI', font=ImageFont.truetype(KIT + '/fonts/SecularOne-Regular.ttf', 24, layout_engine=ImageFont.Layout.RAQM), fill=(200, 210, 225), anchor='ls', direction='rtl')
    return im

out = []
# 1 - cover: photo on top, quote below
src = Image.open(HERE + '/photo-ir-hanadlan.jpg').convert('RGB')  # Ganz at the conference (sent by the client)
cw = int(src.height * W / 740); cx = int(src.width * .5); src = src.crop((cx - cw // 2, 0, cx + cw // 2, src.height))
im = background(.9)
ph = src.resize((W, int(W * src.height / src.width)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 80, 2))
ph = ImageEnhance.Color(ph).enhance(1.05).convert('RGBA'); PH = ph.height
m = Image.new('L', (W, PH)); md = ImageDraw.Draw(m)
for y in range(PH): md.line((0, y, W, y), fill=int(255 * min(1, (PH - y) / 260)))
im.paste(ph, (0, 0), m); d = ImageDraw.Draw(im)
stxt(d, (80, H - 100), '← החליקו', F(40), GOLD, 'la')
label(d, 690, 'ועידת עיר הנדל״ן')
stxt(d, (R, 778), 'ישראל גנץ, יו״ר מועצת יש״ע, לממשלה החדשה:', F(38), (215, 228, 240))
head(d, 860, '״לא ניתן לכם להחזיר את יהודה ושומרון למקפיא״', 108, lh=112)
out.append(save(im, 1))

# 2 - the first test: 2,688
im = art(2, 1120); d = ImageDraw.Draw(im)
label(d, 110, 'המבחן הראשון של הממשלה החדשה')
stxt(d, (R, 215), '2,688', F(300), GOLD)
stxt(d, (R, 520), 'יחידות דיור', F(130))
stxt(d, (R, 650), 'ביהודה ושומרון על שולחן המת״ע', F(60), LB)
bars(d, 790, '״ממש ברגעים אלו עומדת הממשלה החדשה במבחן הראשון שלה, עם התכנסות המת״ע לאישור של 2,688 יחידות דיור ביהודה ושומרון״')
out.append(save(im, 2))

# 3 - not asking for favours
im = art(3, 1180); d = ImageDraw.Draw(im)
label(d, 110, 'לממשלה החדשה')
y = head(d, 210, '״אנחנו לא מבקשים מהממשלה החדשה טובות״', 116, lh=118)
y = bars(d, y + 40, '״תושבי יהודה ושומרון משרתים בצבא, משלמים מיסים ונושאים באחריות הלאומית כמו כל אזרח אחר במדינת ישראל.')
stxt(d, (R, y + 30), 'מגיעות להם אותן זכויות״', F(84), GOLD)
out.append(save(im, 3))

# 4 - demand
im = art(4, 1300); d = ImageDraw.Draw(im)
label(d, 110, 'תנופת הבנייה')
y = bars(d, 220, '״ביישובים החדשים שהקמנו נרשמים ביקושים אדירים, ביישובים הוותיקים ישנן רשימות המתנה ארוכות וצעירים מכל רחבי הארץ מבקשים להגיע.')
y = head(d, y + 50, 'האתגר שלנו היום הוא לא להביא אנשים ליהודה ושומרון, אלא לבנות מספיק בתים עבורם״', 100, lh=104)
out.append(save(im, 4))

# 5 - not the periphery
im = art(5, 1060); d = ImageDraw.Draw(im)
label(d, 110, 'לא פריפריה')
y = head(d, 230, '״יהודה ושומרון היא כבר מזמן לא הפריפריה של מדינת ישראל,', 112, lh=116)
y = head(d, y + 10, 'אלא מרחב הטבעי של מרכז הארץ״', 112, lh=116, fill=GOLD)
out.append(save(im, 5))

# 6 - closer
im = art(6, 1150); d = ImageDraw.Draw(im)
label(d, 110, 'הסיפור הבא של הנדל״ן')
y = head(d, 230, '״אחד מסיפורי ההצלחה הגדולים של ענף הנדל״ן הישראלי בשנים הקרובות', 106, lh=110)
y = head(d, y + 10, 'ייכתב ביהודה ושומרון״', 106, lh=110, fill=GOLD)
bars(d, y + 50, 'ישראל גנץ, ראש המועצה האזורית בנימין ויו״ר מועצת יש״ע', 38)
out.append(save(im, 6))

sheet = Image.new('RGB', (3 * 360 + 40, 2 * 450 + 30), (20, 20, 20))
for k, im in enumerate(out):
    sheet.paste(Image.open(f'{HERE}/slide-{k + 1}.jpg').resize((360, 450), Image.LANCZOS), (10 + (k % 3) * 370, 10 + (k // 3) * 460))
sheet.save(HERE + '/contact-sheet.jpg', quality=90); print('ok')
