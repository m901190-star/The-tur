"""'המשכן' logo v3: the Knesset roof (from the AI ש, ai/cm.png) runs over the whole word.
Roof = slab + lit underside, rebuilt wide: left end, a stretched clean middle slice, right end. The ש keeps its columns
and capitals (AI art) under the roof; the other Haim letters stand under it. Flag centred on the roof."""
import os
from PIL import Image, ImageFilter, ImageChops
from make_logo import letters_mask, FS, KEY
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = Image.open(HERE + '/ai/cm.png').convert('RGBA'); SRC = SRC.crop(SRC.getbbox())   # 836x785
R0, R1 = 147, 252          # roof rows (slab top .. underside bottom)
CAP0, BODY0 = 200, 270     # ש art: capitals start / column body start

def wide_roof(width, s):
    h = R1 - R0; band = SRC.crop((0, R0, SRC.width, R1))
    left, right, mid = band.crop((0, 0, 62, h)), band.crop((SRC.width - 62, 0, SRC.width, h)), band.crop((255, 0, 320, h))
    W = round(width / s); out = Image.new('RGBA', (W, h))
    out.alpha_composite(left, (0, 0)); out.alpha_composite(mid.resize((W - 124, h), Image.LANCZOS), (62, 0)); out.alpha_composite(right, (W - 62, 0))
    return out.resize((width, round(h * s)), Image.LANCZOS)

def build(letter_col, shadow, refined=False):
    size, ms = letters_mask(); kb = ms[KEY].getbbox()
    allm = Image.new('L', size)
    for m in ms: allm = ImageChops.lighter(allm, m)
    mb = ms[1].getbbox(); top, base = mb[1], mb[3]; LH = base - top          # height of a regular letter (מ), not the ן descender
    bw = int((kb[2] - kb[0]) * 1.12); s = bw / (756 - 80)                    # body x-range in the art is 80..756
    g = (bw - (kb[2] - kb[0])) // 2 + int(FS * (.015 if refined else .04))
    ms = [ImageChops.offset(m, g if i < KEY else -g if i > KEY else 0, 0) for i, m in enumerate(ms)]
    others = Image.new('L', size)
    for i, m in enumerate(ms):
        if i != KEY: others = ImageChops.lighter(others, m)
    # ש art: capitals at natural scale, body stretched vertically to the letter height
    capsrc = SRC.crop((70, CAP0 + 8, 766, BODY0)); bodysrc = SRC.crop((70, BODY0, 766, SRC.height))   # no roof edges
    cap = capsrc.resize((round(capsrc.width * s), round(capsrc.height * s)), Image.LANCZOS)
    body = bodysrc.resize((round(bodysrc.width * s), LH), Image.LANCZOS)
    shin = Image.new('RGBA', (cap.width, cap.height + body.height)); shin.alpha_composite(body, (0, cap.height)); shin.alpha_composite(cap, (0, 0))
    # roof over the word
    bb = others.getbbox(); x0 = min(bb[0], kb[0]) - int(FS * .12); x1 = max(bb[2], kb[2]) + int(FS * .12)
    roof = wide_roof(x1 - x0, s * 1.05)
    flag = SRC.crop((395, 0, 570, R0 + 4)); flag = flag.resize((round(flag.width * s * 1.1), round(flag.height * s * 1.1)), Image.LANCZOS)
    # vertical layout: roof underside bottom sits a little below the letter tops' line minus capitals
    up = roof.height + flag.height + cap.height
    W, H = size[0], size[1] + up; im = Image.new('RGBA', (W, H))
    oth = Image.new('L', (W, H)); oth.paste(others, (0, up))
    ltop = top + up; shin_y = ltop - cap.height; roof_y = shin_y - int(roof.height * .62)
    sx = (kb[0] + kb[2]) // 2 - shin.width // 2
    if shadow:
        a = oth.copy(); tmp = Image.new('RGBA', (W, H)); tmp.alpha_composite(shin, (sx, shin_y)); tmp.alpha_composite(roof, (x0, roof_y))
        a = ImageChops.lighter(a, tmp.split()[3]).filter(ImageFilter.GaussianBlur(FS * .03)).point(lambda v: v * 140 // 255)
        sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sl.putalpha(a); im.alpha_composite(sl, (int(FS * .035), int(FS * .045)))
    lay = Image.new('RGBA', (W, H), letter_col + (255,))
    if refined:   # light from the roof: warm at the top of the letters, cooler at the foot
        from PIL import ImageDraw
        gd = ImageDraw.Draw(lay); t0, t1 = ltop, ltop + LH
        for yy in range(0, H):
            f = min(1, max(0, (yy - t0) / LH))
            if letter_col == (255, 255, 255):
                c = (255, int(238 + 17 * min(1, f * 2.5)), int(205 + 50 * min(1, f * 2.5))) if f < .4 else tuple(int(255 - 22 * (f - .4) / .6) for _ in range(3))
            else:
                c = tuple(min(255, int(v + 40 * max(0, .35 - f))) for v in letter_col)
            gd.line((0, yy, W, yy), fill=c + (255,))
    lay.putalpha(oth); im.alpha_composite(lay)
    im.alpha_composite(roof, (x0, roof_y))
    if refined:   # a soft downlight over every letter, not only over the ש
        from PIL import ImageDraw
        glow = Image.new('L', (W, H)); gd = ImageDraw.Draw(glow); yb = roof_y + roof.height
        for i, m in enumerate(ms):
            if i == KEY: continue
            b = m.getbbox(); cx = (b[0] + b[2]) // 2; r = int(FS * .17)
            gd.ellipse((cx - r * 1.4, yb - r * .5, cx + r * 1.4, yb + r * .6), fill=200)
        glow = glow.filter(ImageFilter.GaussianBlur(FS * .06))
        gl = Image.new('RGBA', (W, H), (255, 200, 120, 0)); gl.putalpha(glow.point(lambda v: v * 170 // 255)); im.alpha_composite(gl)
        im.alpha_composite(roof, (x0, roof_y))
    im.alpha_composite(shin, (sx, shin_y))
    fx = (x0 + x1) // 2 - flag.width // 2; im.alpha_composite(flag, (fx, roof_y - flag.height + int(4 * s)))
    return im.crop(im.getbbox())

if __name__ == '__main__':
    import sys
    ref = '--refined' in sys.argv; out = HERE + ('/options/refined-logo-{}.png' if ref else '/hamishkan-logo-{}.png')
    for name, col, sh in [('white', (255, 255, 255), True), ('navy', (19, 42, 74), False)]:
        im = build(col, sh, ref); im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS); im.save(out.format(name))
    print('ok')
