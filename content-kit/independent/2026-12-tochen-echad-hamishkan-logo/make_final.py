"""Final 'המשכן' logo: Haim word + AI ש (Higgsfield merge of variants C roof and D body, ai/cm.png, background removed).
The ש is larger than the other letters; neighbours are pushed apart so it doesn't touch them.
Writes hamishkan-logo-white.png / hamishkan-logo-navy.png (used by make_covers.py)."""
import os
from PIL import Image, ImageFilter, ImageChops
from make_logo import letters_mask, FS, KEY
HERE = os.path.dirname(os.path.abspath(__file__))
SCALE = 1.55

def build(letter_col, shadow):
    shin = Image.open(HERE + '/ai/cm.png').convert('RGBA'); shin = shin.crop(shin.getbbox())
    size, ms = letters_mask(); kb = ms[KEY].getbbox()
    w = int((kb[2] - kb[0]) * SCALE); shin = shin.resize((w, round(shin.height * w / shin.width)), Image.LANCZOS)
    g = max(0, int((w * .8 - (kb[2] - kb[0])) / 2 + FS * .03))   # body is ~80% of the art; the roof may overhang
    ms = [ImageChops.offset(m, g if i < KEY else -g if i > KEY else 0, 0) for i, m in enumerate(ms)]
    up = max(0, shin.height - (kb[3] + int(FS * .06)))
    W, H = size[0], size[1] + up; im = Image.new('RGBA', (W, H))
    allm = Image.new('L', (W, H))
    for i, m in enumerate(ms):
        if i != KEY: allm.paste(ImageChops.lighter(allm.crop((0, up, W, H)), m), (0, up))
    if shadow:
        sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sl.putalpha(allm.filter(ImageFilter.GaussianBlur(FS * .03)).point(lambda v: v * 150 // 255))
        im.alpha_composite(sl, (int(FS * .035), int(FS * .045)))
    lay = Image.new('RGBA', (W, H), letter_col + (255,)); lay.putalpha(allm); im.alpha_composite(lay)
    x = (kb[0] + kb[2]) // 2 - w // 2; y = up + kb[3] + int(FS * .06) - shin.height
    if shadow:
        s2 = Image.new('RGBA', (W, H)); s2.alpha_composite(shin, (x, y)); a = s2.split()[3].filter(ImageFilter.GaussianBlur(FS * .03)).point(lambda v: v * 120 // 255)
        sl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sl.putalpha(a); im.alpha_composite(sl, (int(FS * .035), int(FS * .045)))
    im.alpha_composite(shin, (x, y))
    return im.crop(im.getbbox())

if __name__ == '__main__':
    for name, col, sh in [('white', (255, 255, 255), True), ('navy', (19, 42, 74), False)]:
        im = build(col, sh); im = im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS); im.save(HERE + f'/hamishkan-logo-{name}.png')
    print('ok')
