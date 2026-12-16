"""Yesha carousel v2 (4:5 x6): full-bleed AI illustrations (ai/1-6.png, Higgsfield GPT Image, marked 'איור AI') +: 'החנוכה קרה כאן' - Maccabean battle sites in Judea & Samaria.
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
def minimap(d, cx, cy, sc, hi=None, all_=False, label_all=False, fs=1.0):
    jx, jy = proj(JER, cx, cy, sc)
    d.ellipse((jx - 13, jy - 13, jx + 13, jy + 13), fill=GOLD)
    d.text((jx - 22, jy), 'ירושלים', font=F(int(30 * fs)), fill=GOLD, anchor='rm', direction='rtl')
    for name, p in SITES.items():
        if not all_ and name != hi: continue
        x, y = proj(p, cx, cy, sc)
        d.line((jx, jy, x, y), fill=LB + (110,), width=3)
        r = 15 if name == hi or all_ else 10
        d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), outline=LB, width=3); d.ellipse((x - r, y - r, x + r, y + r), fill='white')
        if label_all or name == hi:
            d.text((x + 28, y), name, font=F(int((34 if all_ else 36) * fs)), fill='white', anchor='lm', direction='rtl')
        if not label_all and name == hi:
            km = round(math.hypot((p[1] - JER[1]) * 94.6, (p[0] - JER[0]) * 111))
            d.text((x + 28, y + 42), f'כ־{km} ק״מ מירושלים', font=F(int(26 * fs)), fill=(190, 205, 220), anchor='lm', direction='rtl')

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


def art(i, top_dark=760, bottom_dark=(1000, 230)):
    im = Image.open(HERE + f'/ai/{i}.png').convert('RGB').resize((W, H), Image.LANCZOS)
    if False:   # (v2 painterly art only) tone down the blood on the sword/arm (keep it suitable for a holiday post)
        a = np.asarray(im).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
        box = np.zeros(r.shape, bool); box[780:1300, 420:760] = True
        m = box & (r > 1.55 * g) & (r > 1.4 * b) & (r > 90)
        gray = (r * .3 + g * .59 + b * .11)
        a[m] = np.stack([gray * 1.05, gray * .95, gray * .9], -1)[m]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im = ImageEnhance.Color(im).enhance(1.08).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(H):
        a = 235 * max(0, 1 - y / top_dark) ** 1.15
        b = 220 * max(0, (y - bottom_dark[0]) / (H - bottom_dark[0])) ** 1.3 if y > bottom_dark[0] else 0
        gd.line((0, y, W, y), fill=NIGHT + (int(min(250, a + b)),))
    im.alpha_composite(g); return im
from PIL import ImageEnhance, ImageOps
def stxt(d, xy, t, f, fill='white', anchor='ra'):
    d.text((xy[0] + 3, xy[1] + 5), t, font=f, fill=(0, 0, 0, 190), anchor=anchor, direction='rtl'); d.text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')
def mapcard(im, hi=None, all_=False):
    """realistic terrain texture (ai/map.png) + accurate relative positions of the sites (schematic, no borders)"""
    CWd, CHd = 500, 470
    tex = Image.open(HERE + '/ai/map.png').convert('RGB'); tex = ImageOps.fit(tex, (CWd, CHd), Image.LANCZOS)
    tex = ImageEnhance.Brightness(ImageEnhance.Color(tex).enhance(.85)).enhance(.72).convert('RGBA')
    v = Image.new('RGBA', (CWd, CHd), (0, 0, 0, 0)); vd = ImageDraw.Draw(v)
    for r in range(0, 140, 4): vd.rounded_rectangle((r // 2, r // 2, CWd - r // 2, CHd - r // 2), 30, outline=(0, 0, 0, max(0, 60 - r // 3)), width=4)
    tex.alpha_composite(v); cd = ImageDraw.Draw(tex)
    sc = 10.0; cx, cy = 320, 195
    jx, jy = proj(JER, cx, cy, sc)
    def label(x, y, t, f, fill, side='l'):
        tw = cd.textlength(t, font=f, direction='rtl'); x0 = x + 22 if side == 'l' else x - 22 - tw
        cd.rounded_rectangle((x0 - 10, y - f.size * .62, x0 + tw + 10, y + f.size * .62), 10, fill=(10, 24, 42, 200))
        cd.text((x0 + tw, y), t, font=f, fill=fill, anchor='rm', direction='rtl')
    pts = {n: proj(p, cx, cy, sc) for n, p in SITES.items()}
    for n, (x, y) in pts.items():
        for k in range(0, 100, 6):   # dashed route line to Jerusalem
            t0, t1 = k / 100, min(1, (k + 3) / 100)
            cd.line((jx + (x - jx) * t0, jy + (y - jy) * t0, jx + (x - jx) * t1, jy + (y - jy) * t1), fill=(255, 255, 255, 170), width=3)
    glow = Image.new('RGBA', (CWd, CHd), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    gd.ellipse((jx - 30, jy - 30, jx + 30, jy + 30), fill=GOLD + (200,))
    for n, (x, y) in pts.items(): gd.ellipse((x - 22, y - 22, x + 22, y + 22), fill=(255, 255, 255, 120))
    tex.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10))); cd = ImageDraw.Draw(tex)
    cd.ellipse((jx - 13, jy - 13, jx + 13, jy + 13), fill=GOLD, outline=(255, 255, 255), width=3)
    for n, (x, y) in pts.items(): cd.ellipse((x - 11, y - 11, x + 11, y + 11), fill='white', outline=BLUE, width=4)
    side = {'בית חורון': 'r', 'אדסה': 'l', 'בית זכריה': 'l', 'בית צור': 'l'}
    for n, (x, y) in pts.items(): label(x, y, n, F(30), 'white', side[n])
    label(jx, jy, 'ירושלים', F(32), GOLD, 'l')
    cd.text((CWd - 26, CHd - 22), 'צפון', font=F(22), fill=(220, 225, 235), anchor='rs', direction='rtl')
    ax = CWd - 26 - cd.textlength('צפון', font=F(22), direction='rtl') - 18; cd.polygon([(ax, CHd - 46), (ax - 9, CHd - 26), (ax + 9, CHd - 26)], fill=(220, 225, 235))
    m = Image.new('L', (CWd, CHd), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CWd - 1, CHd - 1), 30, fill=255); tex.putalpha(m)
    sh = Image.new('RGBA', (CWd + 60, CHd + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), (30, 36), m); sh = sh.filter(ImageFilter.GaussianBlur(16))
    sh.putalpha(sh.getchannel('A').point(lambda q: int(q * .6)))
    X, Y = 50, H - 100 - CHd; im.alpha_composite(sh, (X - 30, Y - 30)); im.alpha_composite(tex, (X, Y))
    ImageDraw.Draw(im).rounded_rectangle((X, Y, X + CWd - 1, Y + CHd - 1), 30, outline=(255, 255, 255, 200), width=3)
def rich(d, y, text, f, maxw, lh, fill='white'):
    """wrap text; words inside [[...]] get a solid Yesha-blue marker behind them"""
    toks = []; hl = False
    for w in text.replace('[[', ' [[ ').replace(']]', ' ]] ').split():
        if w == '[[': hl = True; continue
        if w == ']]': hl = False; continue
        if hl and toks and toks[-1][1] and not toks[-1][0].endswith(('.', ',')): toks[-1] = (toks[-1][0] + ' ' + w, True)   # keep a highlighted phrase on one line
        else: toks.append((w, hl))
    sp = d.textlength(' ', font=f, direction='rtl'); lines, cur, cw = [], [], 0
    for w, h in toks:
        ww = d.textlength(w, font=f, direction='rtl')
        if cur and cw + sp + ww > maxw: lines.append(cur); cur, cw = [], 0
        cur.append((w, h, ww)); cw += (sp if len(cur) > 1 else 0) + ww
    if cur: lines.append(cur)
    asc = f.getbbox('אב')[1]; desc = f.getbbox('אב')[3]
    for ln in lines:
        x = R; runs = []
        for i, (w, h, ww) in enumerate(ln):
            if h:
                nxt_h = i + 1 < len(ln) and ln[i + 1][1]
                runs.append((x - ww - (sp if nxt_h else 0), x))
            x -= ww + sp
        for a, b in runs: d.rectangle((a - 10, y + asc - 8, b + 10, y + desc + 10), fill=BLUE)
        x = R
        for w, h, ww in ln:
            if not h: d.text((x + 3, y + 4), w, font=f, fill=(0, 0, 0, 170), anchor='ra', direction='rtl')
            d.text((x, y), w, font=f, fill=fill, anchor='ra', direction='rtl'); x -= ww + sp
        y += lh
    return y
def bars(d, y, text, f, maxw, lh):
    """whole paragraph on Yesha-blue bars, one bar per line (client)"""
    text = text.replace('[[', '').replace(']]', '')
    asc, desc = f.getbbox('אב')[1], f.getbbox('אב')[3]
    for l in wrap(d, text, f, maxw):
        tw = d.textlength(l, font=f, direction='rtl')
        d.rectangle((R - tw - 14, y + asc - 9, R + 14, y + desc + 11), fill=BLUE)
        d.text((R, y), l, font=f, fill='white', anchor='ra', direction='rtl'); y += lh
    return y
def pill(d, txt):   # year: sharp gold label instead of a round pill
    f = F(38); tw = d.textlength(txt, font=f, direction='rtl')
    d.rectangle((R - tw - 36, 84, R, 142), fill=GOLD); d.text((R - 18, 94), txt, font=f, fill=NIGHT, anchor='ra', direction='rtl')
def foot(im, k, src=None):
    d = ImageDraw.Draw(im); im.alpha_composite(YE, (W - 60 - YE.width, H - 50 - YE.height))
    for i in range(6):
        x = W // 2 - 85 + i * 34; d.ellipse((x - 8, H - 60 - 8, x + 8, H - 60 + 8), fill=(GOLD if i == k else (160, 170, 190)))
R = W - 80
S = [('בית חורון', '166 לפנה״ס', 'הקרב הראשון',
      'במעלה בית חורון יצא יהודה המכבי [[עם לוחמים מעטים]] מול צבאו של סרון, שר הצבא היווני, [[וניצח.]]',
      'היום: היישוב בית חורון, לצד כביש 443', 'מקבים א׳, ג׳'),
     ('בית צור', '164 לפנה״ס', 'הדרך לירושלים נפתחת',
      'בדרך מחברון לירושלים ניצח יהודה המכבי את צבאו של ליסיאס. [[מכאן עלו המכבים לירושלים.]]',
      'היום: ליד כרמי צור', 'מקבים א׳, ד׳'),
     ('בית זכריה', '162 לפנה״ס', 'הגבורה של אלעזר',
      'כאן נפל [[אלעזר החשמונאי,]] אחיו של יהודה, [[כשהסתער על פיל המלחמה]] של צבא היוונים.',
      'היום: גוש עציון, ליד אלון שבות', 'מקבים א׳, ו׳'),
     ('אדסה', '161 לפנה״ס', 'יום ניקנור',
      'מצפון לירושלים, באזור בית חורון, ניצח יהודה את ניקנור. היום ההוא, [[י״ג באדר, נקבע כיום חג.]]',
      'מיקומה המדויק של אדסה שנוי במחלוקת בין החוקרים', 'מקבים א׳, ז׳')]

# ---- slide 1 ----
im = art(1, 820); d = ImageDraw.Draw(im)
stxt(d, (R, 90), 'חנוכה תשפ״ז', F(46), GOLD)
for i, l in enumerate(['החנוכה', 'קרה כאן']): stxt(d, (R, 160 + i * 165), l, F(170))
bars(d, 515, 'המקומות שבהם נלחמו המכבים [[בגבעות יהודה ושומרון]]', F(46), W - 200, 70)
stxt(d, (70, 100), '← החליקו', F(40), GOLD, 'la')
mapcard(im, all_=True); foot(im, 0); im.convert('RGB').save(HERE + '/s1.jpg', quality=93)
for k, (name, year, kick, body_, today, src) in enumerate(S, start=1):
    im = art(k + 1, 800); d = ImageDraw.Draw(im)
    pill(d, year)
    stxt(d, (R, 170), name, F(180))
    stxt(d, (R, 380), kick, F(54), LB)
    y = bars(d, 465, body_, F(44), W - 170, 66)
    p = SITES[name]; km = round(math.hypot((p[1] - JER[1]) * 94.6, (p[0] - JER[0]) * 111))
    y += 6; stxt(d, (R, y), today, F(34), GOLD); y += 48
    stxt(d, (R, y), f'כ־{km} ק״מ מירושלים', F(30), (215, 225, 235))
    foot(im, k, src); im.convert('RGB').save(HERE + f'/s{k + 1}.jpg', quality=93)
im = art(6, 700, (980, 230)); d = ImageDraw.Draw(im)
pill(d, 'כ״ה בכסלו')
stxt(d, (R, 170), 'ירושלים', F(180)); y = 390
y = bars(d, y, 'אחרי הקרבות בגבעות האלה טוהר המקדש והודלקה המנורה. [[מאז, בכל שנה, מדליקים.]]', F(44), W - 160, 66)
stxt(d, (W // 2, 1080), 'הנר דולק כאן שוב', F(96), GOLD, 'ma'); stxt(d, (W // 2, 1185), 'חנוכה שמח מיהודה ושומרון', F(50), 'white', 'ma')
foot(im, 5, 'מקבים א׳, ד׳'); im.convert('RGB').save(HERE + '/s6.jpg', quality=93)
sheet = Image.new('RGB', (6 * 360 + 70, 450 + 20), (20, 20, 20))
for k in range(6): sheet.paste(Image.open(HERE + f'/s{k + 1}.jpg').resize((360, 450)), (10 + k * 370, 10))
sheet.save('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/chsheet.jpg'); print('ok')
