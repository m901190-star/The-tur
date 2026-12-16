"""Instagram highlight covers for @bezalel_smotrich - 3 concept directions, mocked into the client's profile screenshot.
A: duotone photo (party teal) + bold white icon   B: party-gradient disc + bold white icon   C: one word in Haim (party font)
Icons are the existing highlight icons lifted from the screenshot and thickened (keeps the account's iconography).
Photos in A are AI placeholders (src/ai/*.png) - to be swapped for real photos."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
NIGHT, DEEP, TEAL, LT, PALE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (200, 32, 40)
PROF = Image.open(HERE + '/src/profile.png').convert('RGB')
CX = [137.5 + 246 * i for i in range(5)]; CY = 1545.5; RIN = 76   # measured on the 1320x2868 screenshot
NAMES = ['התיישבות', 'מילואימניקים', 'בחירות 2022', 'עם כלביא', 'פריימריז']   # left -> right as on screen
WORDS = ['התיישבות', 'מילואים', 'בחירות', 'כלביא', 'פריימריז']
S = 1080   # cover export size

def icon(i, frac=.56):
    """lift the blue line icon from the screenshot (cropped to its bbox), upscale, thicken slightly, return white RGBA SxS"""
    c = PROF.crop((int(CX[i] - RIN + 6), int(CY - RIN + 6), int(CX[i] + RIN - 6), int(CY + RIN - 6)))
    c = c.resize((c.width * 8, c.height * 8), Image.LANCZOS)
    a = np.asarray(c).astype(np.float32); sat = a.max(2) - a.min(2)
    m = Image.fromarray(np.clip((sat - 30) * 5, 0, 255).astype(np.uint8))
    m = m.crop(m.point(lambda v: 255 if v > 128 else 0).getbbox())
    t = int(S * frac); sc = t / max(m.size); m = m.resize((max(1, int(m.width * sc)), max(1, int(m.height * sc))), Image.LANCZOS)
    m = m.filter(ImageFilter.GaussianBlur(4)).point(lambda v: 0 if v < 80 else (255 if v > 110 else (v - 80) * 8))   # smooth, slightly bolder outline
    full = Image.new('L', (S, S)); full.paste(m, ((S - m.width) // 2, (S - m.height) // 2))
    out = Image.new('RGBA', (S, S), (255, 255, 255, 0)); out.putalpha(full); return out

def shadow(ic, r=18, a=.55):
    s = Image.new('RGBA', ic.size, (0, 0, 0, 0)); s.putalpha(ic.getchannel('A').point(lambda v: int(v * a)))
    return s.filter(ImageFilter.GaussianBlur(r))

def grad():
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    t = np.clip((xx * .35 + yy * .65), 0, 1)[..., None]
    img = np.array(LT, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
    hl = np.exp(-(((xx - .3) / .35) ** 2 + ((yy - .2) / .3) ** 2))[..., None] * 40
    return Image.fromarray(np.clip(img + hl, 0, 255).astype(np.uint8)).convert('RGBA')

def cover_A(i):
    ph = ImageOps.fit(Image.open(f'{HERE}/src/ai/{i + 1}.png').convert('L'), (S, S), Image.LANCZOS)
    ph = ImageOps.autocontrast(ph, cutoff=1)
    duo = ImageOps.colorize(ph, black=NIGHT, mid=TEAL, white=PALE).convert('RGBA')
    v = Image.new('RGBA', (S, S), NIGHT + (0,)); vd = ImageDraw.Draw(v)
    for r in range(0, 300, 6): vd.ellipse((-r, -r, S + r, S + r), outline=NIGHT + (int(90 * r / 300),), width=8)
    duo.alpha_composite(Image.new('RGBA', (S, S), NIGHT + (70,))); duo.alpha_composite(v)
    ic = icon(i, .5); o = (0, 0)
    duo.alpha_composite(shadow(ic), (o[0] + 6, o[1] + 10)); duo.alpha_composite(ic, o); return duo

def cover_B(i):
    g = grad(); ic = icon(i, .52); o = (0, -30)
    g.alpha_composite(shadow(ic, 14, .4), (o[0] + 6, o[1] + 10)); g.alpha_composite(ic, o)
    d = ImageDraw.Draw(g); d.ellipse((S * .5 - 26, S * .86 - 26, S * .5 + 26, S * .86 + 26), fill=RED)   # small red dot accent
    return g

def cover_C(i):
    g = Image.new('RGBA', (S, S), NIGHT + (255,)); gd = ImageDraw.Draw(g)
    gd.ellipse((-S * .2, S * .45, S * 1.2, S * 1.85), fill=DEEP)
    w = WORDS[i]; size = 330
    while ImageFont.truetype(HAIM, size).getlength(w) > S * .8: size -= 8
    f = ImageFont.truetype(HAIM, size, layout_engine=ImageFont.Layout.RAQM)
    gd.text((S / 2 + 6, S / 2 + 10), w, font=f, fill=(0, 0, 0, 160), anchor='mm', direction='rtl')
    gd.text((S / 2, S / 2), w, font=f, fill='white', anchor='mm', direction='rtl')
    gd.rectangle((S * .38, S / 2 + size * .62, S * .62, S / 2 + size * .62 + 22), fill=RED)
    return g

def circ(im, d):
    im = im.convert('RGB').resize((d, d), Image.LANCZOS); m = Image.new('L', (d * 4, d * 4)); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    return im, m.resize((d, d), Image.LANCZOS)

dirs = {'A': cover_A, 'B': cover_B, 'C': cover_C}
mocks = {}
for k, fn in dirs.items():
    os.makedirs(f'{HERE}/{k}', exist_ok=True)
    p = PROF.copy()
    for i in range(5):
        cv = fn(i); cv.convert('RGB').save(f'{HERE}/{k}/{i + 1}-{WORDS[i]}.jpg', quality=95)
        d = int(RIN * 2 + 2); im, m = circ(cv, d)
        p.paste(im, (int(CX[i] - d / 2), int(CY - d / 2)), m)
    p.crop((0, 0, 1320, 1760)).save(f'{HERE}/mock-{k}.jpg', quality=92); mocks[k] = p

# comparison sheet: zoomed highlight rows (as they really appear) + full profile crop per direction
TITLES = {'A': 'א · תמונה בגוון המפלגה + אייקון', 'B': 'ב · גרדיאנט טורקיז + אייקון מלא', 'C': 'ג · מילה אחת בפונט חיים'}
fT = ImageFont.truetype(HAIM, 56, layout_engine=ImageFont.Layout.RAQM)
W = 1320; rowH = 420; sheet = Image.new('RGB', (W, 120 + rowH * 4), 'white'); sd = ImageDraw.Draw(sheet)
sd.text((W - 50, 40), 'הדמיית היילייטס · סמוטריץ׳', font=fT, fill=NIGHT, anchor='ra', direction='rtl')
for r, k in enumerate(['now'] + list(dirs)):
    src = PROF if k == 'now' else mocks[k]
    y0 = 120 + r * rowH
    sd.text((W - 50, y0 + 10), 'היום' if k == 'now' else TITLES[k], font=ImageFont.truetype(HAIM, 44, layout_engine=ImageFont.Layout.RAQM), fill=(TEAL if k != 'now' else (120, 120, 120)), anchor='ra', direction='rtl')
    sheet.paste(src.crop((0, 1430, 1320, 1720)), (0, y0 + 90))
    sd.line((40, y0 + rowH - 6, W - 40, y0 + rowH - 6), fill=(225, 225, 225), width=2)
sheet.save(HERE + '/compare.jpg', quality=92)
print('ok')
