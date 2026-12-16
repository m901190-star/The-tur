"""'המשכן' logo for Tochen Echad (successor of the 'בחירות' show logo).
Same concept as the old logo: Haim Classic, white letters with a soft drop shadow, one letter in blue that carries an icon.
Here the blue ש is the Knesset: its three prongs are the columns and a wide flat roof slab sits on top (the Knesset's
iconic overhang), with a small flag on the roof. Outputs transparent PNGs in two colourways."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
FS = 900
F = ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', FS, layout_engine=ImageFont.Layout.RAQM)
WORD = 'המשכן'; KEY = 2          # index of ש
TRACK = 0.0 * FS

def letters_mask():
    """each letter as its own mask, laid out right-to-left; returns canvas size, masks, boxes"""
    adv = [F.getlength(ch) for ch in WORD]; total = sum(adv) + TRACK * (len(WORD) - 1)
    pad = int(FS * .55); Wc, Hc = int(total + 2 * pad), int(FS * 1.9)
    x = Wc - pad; base_y = int(FS * .62); out = []
    for ch, a in zip(WORD, adv):
        m = Image.new('L', (Wc, Hc)); ImageDraw.Draw(m).text((x - a, base_y), ch, font=F, fill=255)
        out.append(m); x -= a + TRACK
    return (Wc, Hc), out

def roof(size, box, fill, line):
    """Knesset roof slab over the ש: wide, thin, slightly overhanging, with a flag pole on the left side"""
    l, t, r, b = box; w = r - l; lw = int(FS * .035)
    im = Image.new('RGBA', size); d = ImageDraw.Draw(im)
    ov = w * .2; slab_h = FS * .13; gap = -lw * .5
    y1 = t - gap; y0 = y1 - slab_h
    d.rounded_rectangle((l - ov, y0, r + ov, y1), radius=int(FS * .02), fill=fill, outline=line, width=lw)
    # cornice band and a thin shadow line under the slab
    d.line((l - ov + lw, y0 + slab_h * .38, r + ov - lw, y0 + slab_h * .38), fill=line, width=int(lw * .6))
    # flag on the roof (left of centre: the building reads right-to-left)
    px = l + w * .12; py0 = y0 - FS * .3
    d.line((px, y0, px, py0), fill=line, width=int(lw * .8))
    fw, fh = FS * .2, FS * .14
    d.rectangle((px, py0, px + fw, py0 + fh), fill='white', outline=line, width=int(lw * .5))
    for k in (.18, .74):
        d.rectangle((px, py0 + fh * k, px + fw, py0 + fh * (k + .09)), fill=(37, 99, 190))
    cx, cy, s = px + fw / 2, py0 + fh / 2, fh * .2
    import math
    tri = lambda rot: [(cx + s * math.sin(rot + i * 2 * math.pi / 3), cy - s * math.cos(rot + i * 2 * math.pi / 3)) for i in range(3)]
    d.polygon(tri(0), outline=(37, 99, 190), width=max(2, int(lw * .25))); d.polygon(tri(math.pi), outline=(37, 99, 190), width=max(2, int(lw * .25)))
    return im

def build(letter_col, key_col, roof_fill, roof_line, shadow=True, gloss=60):
    size, ms = letters_mask()
    im = Image.new('RGBA', size)
    allm = Image.new('L', size)
    for m in ms: allm = ImageChops.lighter(allm, m)
    kb = ms[KEY].getbbox()
    rf = roof(size, kb, roof_fill, roof_line)
    if shadow:
        sh = ImageChops.lighter(allm, rf.split()[3]).filter(ImageFilter.GaussianBlur(FS * .03))
        sl = Image.new('RGBA', size, (0, 0, 0, 0)); sl.putalpha(sh.point(lambda v: v * 150 // 255))
        im.alpha_composite(sl, (int(FS * .035), int(FS * .045)))
    for i, m in enumerate(ms):
        col = key_col if i == KEY else letter_col
        lay = Image.new('RGBA', size, col + (255,)); lay.putalpha(m); im.alpha_composite(lay)
    # subtle top-light on the blue letter like the original (lighter upper part)
    km = ms[KEY]; l, t, r, b = kb
    grad = Image.new('L', size); gd = ImageDraw.Draw(grad)
    for y in range(t, b): gd.line((l, y, r, y), fill=int(gloss * max(0, 1 - (y - t) / (b - t) * 1.6)))
    hl = Image.new('RGBA', size, (255, 255, 255, 0)); hl.putalpha(ImageChops.multiply(grad, km)); im.alpha_composite(hl)
    im.alpha_composite(rf)
    return im.crop(im.getbbox())

def save(im, name, width=2400):
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS); im.save(HERE + '/' + name); return im

if __name__ == '__main__':
    BLUE, LBLUE, NAVY = (102, 175, 234), (150, 205, 245), (19, 42, 74)
    a = save(build((255, 255, 255), BLUE, LBLUE + (255,), (28, 52, 86)), 'hamishkan-logo-white.png')
    b = save(build(NAVY, (47, 111, 189), (255, 255, 255, 255), NAVY, shadow=False, gloss=0), 'hamishkan-logo-navy.png')
    prev = Image.new('RGB', (2600, a.height + b.height + 300), (120, 120, 120))
    prev.paste(a, (100, 100), a); light = Image.new('RGB', (2600, b.height + 100), (111, 176, 226)); prev.paste(light, (0, a.height + 200))
    prev.paste(b, (100, a.height + 250), b); prev.thumbnail((1300, 1300)); prev.save(HERE + '/preview-logo.jpg', quality=90)
    print('ok')
