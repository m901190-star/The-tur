"""Yesha Council story slides (5 x 1080x1920): the security budgets letter (16.12.2026).
All facts and the closing line come word for word from the letter (letter.pdf) and the press release. No '!'.
Backgrounds are AI (approved for Yesha): ai/bg-fence.png, ai/bg-room-on.png, ai/bg-room-off.png. White logo, Haim font."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H, M = 1080, 1920, 80
NAVY, BLUE, LB, NIGHT, SOFT, WHITE, RED = (23, 64, 104), (37, 102, 162), (39, 164, 209), (10, 24, 42), (214, 228, 239), (255, 255, 255), (214, 64, 58)
N = 5
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((int(LOGO.width * 120 / LOGO.height), 120), Image.LANCZOS)

def bg(path, centering=(.5, .5), shade=None):
    im = ImageOps.fit(Image.open(HERE + '/' + path).convert('RGB'), (W, H), Image.LANCZOS, centering=centering).convert('RGBA')
    g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
    for y in range(H): gd.line((0, y, W, y), fill=NIGHT + (int(shade(y / H)),))
    return Image.alpha_composite(im, g)

def plain():
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for y in range(H): t = y / H; d.line((0, y, W, y), fill=tuple(int(NIGHT[i] + (NAVY[i] - NIGHT[i]) * t) for i in range(3)) + (255,))
    return im

def wrap(d, s, f, width):
    out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f, direction='rtl') <= width or not cur: cur = t
        else: out.append(cur); cur = w
    return out + [cur]

def fit(d, t, size, width=W - 2 * M):
    while size > 30 and d.textlength(t, font=F(size), direction='rtl') > width: size -= 2
    return size

def ctext(d, t, y, size, fill=WHITE, sh=True):
    size = fit(d, t, size); f = F(size)
    if sh: d.text((W // 2 + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ma', direction='rtl')
    d.text((W // 2, y), t, font=f, fill=fill, anchor='ma', direction='rtl')

def para(d, s, y, size, fill=WHITE, lh=1.22, width=W - 2 * M, sh=True):
    for ln in wrap(d, s, F(size), width): ctext(d, ln, y, size, fill, sh); y += int(size * lh)
    return y

def boxed(d, t, y, size, bg=BLUE, fg=WHITE):
    size = fit(d, t, size, W - 2 * M - 60); f = F(size); tw = d.textlength(t, font=f, direction='rtl')
    d.rectangle((W // 2 - tw / 2 - 30, y + 4, W // 2 + tw / 2 + 30, y + size * 1.12), fill=bg); ctext(d, t, y - 6, size, fg, False)
    return y + int(size * 1.2)

def chrome(im, n):
    im.alpha_composite(LOGO, ((W - LOGO.width) // 2, 90)); d = ImageDraw.Draw(im)
    for i in range(N):
        x = W // 2 + (i - (N - 1) / 2) * 34
        d.ellipse((x - 8, 1700, x + 8, 1716), fill=WHITE if i == n - 1 else (0x4A, 0x6E, 0x94))
    return d

def save(im, n): im.convert('RGB').save(HERE + f'/story-0{n}.jpg', quality=94)

# 1 — the alarm
im = bg('ai/bg-fence.png', shade=lambda t: 150 * max(0, 1 - t / .45) + 40 + 200 * min(1, max(0, (t - .62) / .25)))
d = chrome(im, 1)
ctext(d, 'מועצת יש״ע מתריעה', 300, 54, LB, False)
ctext(d, 'האבטחה ביישובי', 380, 112); ctext(d, 'יהודה ושומרון', 505, 112)
boxed(d, 'בסכנה', 640, 140, bg=RED)
para(d, 'מוקדי הביטחון ברשויות בכל רחבי יהודה ושומרון עומדים בפני סגירה', 1380, 58)
save(im, 1)

# 2 — why
im = bg('ai/bg-room-on.png', centering=(.4, .5), shade=lambda t: 200 * max(0, 1 - t / .2) + 60 + 190 * min(1, max(0, (t - .36) / .14)))
d = chrome(im, 2)
ctext(d, 'לאורך כל השנה', 880, 52, LB, False)
y = para(d, 'הרשויות נשאו בהוצאות הביטחון מכספן', 950, 76)
y = boxed(d, 'ועכשיו הן עומדות', y + 20, 76); y = boxed(d, 'בפני סכנת קריסה כלכלית', y + 6, 76)
para(d, 'עבודת מטה במשרד הפנים הצביעה באופן חד־משמעי על הצורך הביטחוני הדחוף. התקציבים טרם הועברו.', y + 40, 42, SOFT)
save(im, 2)

# 3 — what happens
im = bg('ai/bg-room-off.png', centering=(.6, .5), shade=lambda t: 210 * max(0, 1 - t / .2) + 50 + 200 * min(1, max(0, (t - .36) / .14)))
d = chrome(im, 3)
ctext(d, 'בלי תקציבי הביטחון', 880, 52, LB, False)
y = para(d, 'ייסגרו אגפי הביטחון ומוקדי הביטחון', 950, 80)
y = para(d, 'השבתת מערכי הביטחון תפגע ישירות בהגנה על היישובים ותסכן את חייהם של', y + 30, 46, SOFT)
y = boxed(d, 'למעלה מחצי מיליון', y + 20, 92, bg=RED); ctext(d, 'אזרחי מדינת ישראל', y + 6, 76)
save(im, 3)

# 4 — the letter
im = plain(); d = chrome(im, 4)
ctext(d, 'מכתב דחוף', 290, 56, LB, False)
ctext(d, 'לראש הממשלה ולשרים', 360, 96)
pg = Image.open(HERE + '/letter-1.png').convert('RGB'); pg = pg.crop((0, 0, pg.width, int(pg.height * .78)))
pg = pg.resize((760, int(760 * pg.height / pg.width)), Image.LANCZOS).convert('RGBA')
sh = Image.new('RGBA', (pg.width + 80, pg.height + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((40, 40, 40 + pg.width, 40 + pg.height), fill=(0, 0, 0, 150))
sh = sh.filter(ImageFilter.GaussianBlur(22)); card = Image.new('RGBA', sh.size); card.alpha_composite(sh, (14, 20)); card.alpha_composite(pg, (40, 40))
card = card.rotate(-3, Image.BICUBIC, expand=True); im.alpha_composite(card, ((W - card.width) // 2, 500))
d = ImageDraw.Draw(im); y = 500 + card.height - 40
y = boxed(d, '20 ראשי רשויות', min(y, 1460), 84); ctext(d, 'חתמו על הדרישה', y + 4, 64)
save(im, 4)

# 5 — the line from the letter
im = bg('ai/bg-fence.png', centering=(.5, 1), shade=lambda t: 215)
im = Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(6)), Image.new('RGBA', (W, H), (0, 0, 0, 0))); d = chrome(im, 5)
y = para(d, 'עבור תושבי יהודה ושומרון, העברת תקציבי הביטחון היא', 640, 84)
y = boxed(d, 'עניין של חיים ומוות', y + 30, 110, bg=RED)
d.rectangle((W // 2 - 45, y + 70, W // 2 + 45, y + 78), fill=LB)
ctext(d, 'מתוך מכתב מועצת יש״ע לראש הממשלה ולשרים', y + 110, 42, SOFT, False)
save(im, 5)

sheet = Image.new('RGB', (5 * 372, 660), WHITE)
for k in range(5): sheet.paste(Image.open(HERE + f'/story-0{k + 1}.jpg').resize((360, 640)), (k * 372, 0))
sheet.save(HERE + '/sheet.jpg', quality=88); print('done')
