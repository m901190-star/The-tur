"""Final covers (client decision): white logo with the ש in light blue everywhere, Knesset background without the
light-blue wash, and the building larger. Uses the 4K upscale of the AI Knesset (ai/knesset-bg-1-4k.png)."""
import os
from PIL import Image, ImageDraw
import numpy as np
import make_options as mo, make_covers as mc
HERE = os.path.dirname(os.path.abspath(__file__)); F = HERE + '/final/'; os.makedirs(F, exist_ok=True)
KB = Image.open(HERE + '/ai/knesset-bg-1-4k.png').convert('RGB')
WHITE = HERE + '/hamishkan-logo-white.png'

def knesset(w, h, zoom=1.3, bottom=.98):
    s = max(w / KB.width, h / KB.height) * zoom; im = KB.resize((round(KB.width * s), round(KB.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = min(im.height - h, int(im.height * bottom) - h); return im.crop((x, y, x + w, y + h))
mo.knesset = lambda w, h, tint=0: knesset(w, h)          # no wash

def thumb():
    src = mc.erase(Image.open(HERE + '/src/yt-episode12-thumb.jpg').convert('RGB'), (1590, 235, 2470, 530)); W, H = src.size
    X0 = 1640; new = knesset(W - X0, H); fade = Image.new('L', new.size); d = ImageDraw.Draw(fade)
    for x in range(new.width): d.line((x, 0, x, H), fill=int(255 * min(1, x / 140)))
    out = src.copy(); out.paste(Image.composite(new, Image.new('RGB', new.size, mo.PANEL_BLUE), fade), (X0, 0))
    pill = (1540, 640, 2520, 880); out.paste(src.crop(pill), pill[:2], mo.keep_mask(src, pill))
    o = out.convert('RGBA'); lg = mc.fit(Image.open(WHITE), 800); o.alpha_composite(lg, (2440 - lg.width, 520 - lg.height))
    return o.convert('RGB')

def sub_mask(img, box):
    """white subtitle letters only, soft edges, no hole-fill (closed letters like ם keep the new background inside)"""
    a = np.array(img.convert('RGB'))[box[1]:box[3], box[0]:box[2]].min(axis=2).astype(np.float32)
    return Image.fromarray(np.clip((a - 150) / (225 - 150) * 255, 0, 255).astype(np.uint8))

# Studio screen: measured from the client's photo of the screen (src/studio/screen-photo.jpg), the screen shows only
# about x 583..2953, y 337..4275 of the upright template. Everything is laid out inside that window.
VIS = (756, 350, 2953, 4270); VCX = (VIS[0] + VIS[2]) // 2       # the blue side strip (x < 756) is margin, not shown: centre on the rest

# Sizes and positions follow the client's reference (the old בחירות screen, src/studio/old-reference.png):
# old letters box x 1147..2736, y 1731..2224; old guests line y 2295..2471.
OLD_LETTERS = (1147, 2736, 1731, 2224); OLD_SUB = (2295, 2471)
LOGO_LETTERS = (98, 2255, 265, 650)      # letter bodies inside hamishkan-logo-white.png (2400 wide): x0, x1, top, baseline

def yt():
    t = Image.open(HERE + '/src/yt-template.png').convert('RGBA').rotate(90, expand=True)
    t = mc.erase(t, (1120, 1640, 2760, 2250), grow=19, mode='colour')
    sub_box = (1100, 2250, 2800, 2560); sub = t.crop(sub_box); sm = sub_mask(t, sub_box)
    W, H = t.size                                        # full-bleed Knesset: one sky colour all the way to the top
    s = max(2 * VCX / KB.width, H / KB.height) * 1.01; im = KB.resize((round(KB.width * s), round(KB.height * s)), Image.LANCZOS)
    x = im.width // 2 - VCX; y = min(im.height - H, int(im.height * .98) - H); out = im.crop((x, y, x + W, y + H)).convert('RGBA')
    L = Image.open(WHITE); k = (OLD_LETTERS[1] - OLD_LETTERS[0]) / (LOGO_LETTERS[1] - LOGO_LETTERS[0])
    lg = L.resize((round(L.width * k), round(L.height * k)), Image.LANCZOS)
    lx = VCX - lg.width // 2; ly = round(OLD_LETTERS[3] - LOGO_LETTERS[3] * k); out.alpha_composite(lg, (lx, ly))
    b = sm.getbbox(); ks = (OLD_SUB[1] - OLD_SUB[0]) / (b[3] - b[1])
    sub, sm = sub.crop(b), sm.crop(b); sub = sub.resize((round(sub.width * ks), round(sub.height * ks)), Image.LANCZOS); sm = sm.resize(sub.size, Image.LANCZOS)
    cx = VCX                                                          # logo and guests line centred on the screen
    out.paste(sub, (cx - sub.width // 2, OLD_SUB[0]), sm)
    return out

if __name__ == '__main__':
    thumb().save(F + 'hamishkan-ep12-thumb.jpg', quality=93)
    y = yt(); y.rotate(-90, expand=True).save(F + 'hamishkan-youtube-template.png')
    y.convert('RGB').resize((y.width // 4, y.height // 4)).save(F + 'preview-youtube-template-upright.jpg', quality=88)
    knesset(1440, 2160).save(F + 'knesset-background-ai.jpg', quality=92)
    for n in ('hamishkan-logo-navy.png',):
        p = F + n
        if os.path.exists(p): os.remove(p)
    print('ok')
