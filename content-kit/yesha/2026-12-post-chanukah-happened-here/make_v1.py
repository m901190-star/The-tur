"""Yesha carousel (4:5 x6): 'החנוכה קרה כאן' - Maccabean battle sites in Judea & Samaria.
Facts per 1 Maccabees (3:13-24 Beth Horon; 4:28-35 Beth Zur; 6:32-47 Beth Zechariah; 7:39-50 Adasa; 4:52 25 Kislev),
locations per Hebrew Wikipedia / Hamichlol / Wikipedia. Mini-maps show positions relative to Jerusalem only (no borders drawn).
No '!' (Yesha). White Yesha logo."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
NAVY, BLUE, LB, GOLD, NIGHT = (23, 64, 104), (37, 102, 162), (39, 164, 209), (246, 190, 90), (10, 24, 42)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(9)
# approximate coordinates (lat, lon)
JER = (31.778, 35.235)
SITES = {'בית חורון': (31.885, 35.115), 'בית צור': (31.590, 35.095), 'בית זכריה': (31.664, 35.125), 'אדסה': (31.860, 35.180)}

def background():
    """night-navy with faint contour 'hills' and a warm glow low on the page"""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = sum(np.asarray(Image.fromarray((rng.random((H // s + 2, W // s + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) * w
            for s, w in [(90, .6), (40, .3), (15, .1)]) / 255
    base = np.array(NIGHT, np.float32) * (1 - yy[..., None] / H * .3) + np.array(NAVY, np.float32) * (yy[..., None] / H * .5)
    lines = (np.abs(((n * 14) % 1) - .5) < .025).astype(np.float32)[..., None]
    img = base + lines * np.array((40, 70, 100), np.float32) * .35
    glow = np.exp(-(((xx - W * .5) / (W * .55)) ** 2 + ((yy - H * 1.02) / (H * .32)) ** 2))[..., None]
    img = img + glow * np.array((120, 80, 30), np.float32) * .55
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')
BG = background()
YE = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); YE = YE.crop(YE.getbbox()); YE = YE.resize((int(YE.width * 90 / YE.height), 90), Image.LANCZOS)

def proj(p, cx, cy, sc):   # lat/lon -> px, km-ish equirectangular
    return cx + (p[1] - JER[1]) * 94.6 * sc, cy - (p[0] - JER[0]) * 111 * sc
def minimap(d, cx, cy, sc, hi=None, all_=False, label_all=False):
    jx, jy = proj(JER, cx, cy, sc)
    d.ellipse((jx - 13, jy - 13, jx + 13, jy + 13), fill=GOLD)
    d.text((jx - 22, jy), 'ירושלים', font=F(30), fill=GOLD, anchor='rm', direction='rtl')
    for name, p in SITES.items():
        if not all_ and name != hi: continue
        x, y = proj(p, cx, cy, sc)
        d.line((jx, jy, x, y), fill=LB + (110,), width=3)
        r = 15 if name == hi or all_ else 10
        d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), outline=LB, width=3); d.ellipse((x - r, y - r, x + r, y + r), fill='white')
        if label_all or name == hi:
            d.text((x + 28, y), name, font=F(34 if all_ else 36), fill='white', anchor='lm', direction='rtl')
        if not label_all and name == hi:
            km = round(math.hypot((p[1] - JER[1]) * 94.6, (p[0] - JER[0]) * 111))
            d.text((x + 28, y + 42), f'כ־{km} ק״מ מירושלים', font=F(26), fill=(190, 205, 220), anchor='lm', direction='rtl')
    d.text((W - 80, 1150), 'צפון ↑', font=F(24), fill=(150, 170, 190), anchor='rm', direction='rtl')

def footer(im, k, n=6, src=None):
    d = ImageDraw.Draw(im)
    im.alpha_composite(YE, (W - 70 - YE.width, H - 70 - YE.height))
    for i in range(n):
        x = 90 + i * 34; d.ellipse((x - 8, H - 115 - 8, x + 8, H - 115 + 8), fill=(GOLD if i == k else (90, 110, 140)))
    if src: d.text((70, H - 72), src, font=F(24), fill=(150, 170, 190), anchor='ls', direction='rtl')
def wrap(d, text, f, maxw):
    out, line = [], ''
    for w in text.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=f, direction='rtl') > maxw and line: out.append(line); line = w
        else: line = t
    return out + [line]
R = W - 80

# ---- slide 1: cover ----
im = BG.copy(); d = ImageDraw.Draw(im)
d.text((R, 110), 'חנוכה תשפ״ז', font=F(46), fill=GOLD, anchor='ra', direction='rtl')
for i, l in enumerate(['החנוכה', 'קרה כאן']):
    d.text((R + 5, 180 + i * 165 + 7), l, font=F(170), fill=(0, 0, 0, 160), anchor='ra', direction='rtl')
    d.text((R, 180 + i * 165), l, font=F(170), fill='white', anchor='ra', direction='rtl')
for i, l in enumerate(['המקומות שבהם נלחמו המכבים', 'בגבעות יהודה ושומרון']):
    d.text((R, 540 + i * 62), l, font=F(48), fill=(200, 220, 235), anchor='ra', direction='rtl')
minimap(d, 600, 880, 15.0, all_=True, label_all=True)
d.text((70, 160), '← החליקו', font=F(40), fill=GOLD, anchor='la', direction='rtl')
footer(im, 0); im.convert('RGB').save(HERE + '/s1.jpg', quality=93)

# ---- site slides ----
S = [('בית חורון', '166 לפנה״ס', 'הקרב הראשון',
      'במעלה בית חורון יצא יהודה המכבי עם לוחמים מעטים מול צבאו של סרון, שר הצבא היווני, וניצח.',
      'היום: היישוב בית חורון, לצד כביש 443', 'מקבים א׳, ג׳'),
     ('בית צור', '164 לפנה״ס', 'הדרך לירושלים נפתחת',
      'בדרך מחברון לירושלים ניצח יהודה המכבי את צבאו של ליסיאס. מכאן עלו המכבים לירושלים.',
      'היום: ליד כרמי צור', 'מקבים א׳, ד׳'),
     ('בית זכריה', '162 לפנה״ס', 'הגבורה של אלעזר',
      'כאן נפל אלעזר החשמונאי, אחיו של יהודה, כשהסתער על פיל המלחמה של צבא היוונים.',
      'היום: גוש עציון, ליד אלון שבות', 'מקבים א׳, ו׳'),
     ('אדסה', '161 לפנה״ס', 'יום ניקנור',
      'מצפון לירושלים, באזור בית חורון, ניצח יהודה את ניקנור. היום ההוא, י״ג באדר, נקבע כיום חג.',
      'מיקומה המדויק של אדסה שנוי במחלוקת בין החוקרים', 'מקבים א׳, ז׳')]
for k, (name, year, kick, body, today, src) in enumerate(S, start=1):
    im = BG.copy(); d = ImageDraw.Draw(im)
    d.rounded_rectangle((R - d.textlength(year, font=F(40), direction='rtl') - 50, 100, R, 168), 34, fill=GOLD)
    d.text((R - 25, 112), year, font=F(40), fill=NIGHT, anchor='ra', direction='rtl')
    d.text((R + 5, 200 + 7), name, font=F(190), fill=(0, 0, 0, 160), anchor='ra', direction='rtl')
    d.text((R, 200), name, font=F(190), fill='white', anchor='ra', direction='rtl')
    d.text((R, 420), kick, font=F(56), fill=LB, anchor='ra', direction='rtl')
    y = 510
    for l in wrap(d, body, F(46), W - 160): d.text((R, y), l, font=F(46), fill='white', anchor='ra', direction='rtl'); y += 64
    y += 14; d.rectangle((R - 120, y, R, y + 6), fill=GOLD); y += 30
    for l in wrap(d, today, F(36), W - 160): d.text((R, y), l, font=F(36), fill=(190, 210, 228), anchor='ra', direction='rtl'); y += 50
    p = SITES[name]; sc = 15.0; dx, dy = (p[1] - JER[1]) * 94.6 * sc, -(p[0] - JER[0]) * 111 * sc
    my = max(y + 120, 820) + (1150 - max(y + 120, 820)) / 2                    # centre the Jerusalem-site pair in the free area
    minimap(d, 560 - dx / 2, my - dy / 2, sc, hi=name)
    footer(im, k, src=src); im.convert('RGB').save(HERE + f'/s{k + 1}.jpg', quality=93)

# ---- slide 6: Jerusalem, 25 Kislev ----
im = BG.copy(); d = ImageDraw.Draw(im)
d.rounded_rectangle((R - d.textlength('כ״ה בכסלו', font=F(40), direction='rtl') - 50, 100, R, 168), 34, fill=GOLD)
d.text((R - 25, 112), 'כ״ה בכסלו', font=F(40), fill=NIGHT, anchor='ra', direction='rtl')
d.text((R, 200), 'ירושלים', font=F(190), fill='white', anchor='ra', direction='rtl')
y = 430
for l in ['אחרי הקרבות בגבעות האלה טוהר המקדש', 'והודלקה המנורה. מאז, בכל שנה, מדליקים.']:
    d.text((R, y), l, font=F(46), fill='white', anchor='ra', direction='rtl'); y += 64
# menorah (8 + shamash), lit
cx, base = W // 2, 1175
d.rectangle((cx - 230, base, cx + 230, base + 14), fill=GOLD); d.rectangle((cx - 7, base - 150, cx + 7, base), fill=GOLD)
d.rectangle((cx - 80, base + 14, cx + 80, base + 30), fill=GOLD)
xs = [cx - 220 + i * 55 for i in range(4)] + [cx + 55 + i * 55 for i in range(4)]
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
for x in xs + [cx]:
    top = base - (230 if x == cx else 160)
    d.rectangle((x - 5, top, x + 5, base), fill=GOLD); d.rectangle((x - 10, top - 50, x + 10, top), fill=(235, 235, 240))
    gd.ellipse((x - 28, top - 120, x + 28, top - 30), fill=(255, 190, 80, 200))
im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14))); d = ImageDraw.Draw(im)
for x in xs + [cx]:
    top = base - (230 if x == cx else 160)
    d.ellipse((x - 11, top - 92, x + 11, top - 52), fill=(255, 214, 120)); d.ellipse((x - 5, top - 76, x + 5, top - 56), fill=(255, 250, 225))
d.text((W // 2, 610), 'הנר דולק כאן שוב', font=F(96), fill=GOLD, anchor='ma', direction='rtl')
d.text((W // 2, 725), 'חנוכה שמח מיהודה ושומרון', font=F(54), fill='white', anchor='ma', direction='rtl')
footer(im, 5, src='מקבים א׳, ד׳'); im.convert('RGB').save(HERE + '/s6.jpg', quality=93)

sheet = Image.new('RGB', (6 * 360 + 70, 450 + 20), (20, 20, 20))
for k in range(6): sheet.paste(Image.open(HERE + f'/s{k + 1}.jpg').resize((360, 450)), (10 + k * 370, 10))
sheet.save('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/chsheet.jpg'); print('ok')
