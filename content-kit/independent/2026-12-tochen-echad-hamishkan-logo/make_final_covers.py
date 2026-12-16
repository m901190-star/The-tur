"""Final covers (client decision): white logo with the ש in light blue everywhere, Knesset background without the
light-blue wash, and the building larger. Uses the 4K upscale of the AI Knesset (ai/knesset-bg-1-4k.png)."""
import os
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, cv2
import make_options as mo, make_covers as mc
HERE = os.path.dirname(os.path.abspath(__file__)); F = HERE + '/final/'; os.makedirs(F, exist_ok=True)
KB = Image.open(HERE + '/ai/knesset-bg-1-4k.png').convert('RGB')
WHITE = HERE + '/hamishkan-logo-white.png'

def knesset(w, h, zoom=1.3, bottom=.98):
    s = max(w / KB.width, h / KB.height) * zoom; im = KB.resize((round(KB.width * s), round(KB.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = min(im.height - h, int(im.height * bottom) - h); return im.crop((x, y, x + w, y + h))
mo.knesset = lambda w, h, tint=0: knesset(w, h)          # no wash

def thumb():
    """Knesset photo straight from the hosts' photo edge (x 1410), no light-blue strip or gradient; the dots bump kept
    as a small blue tab on the seam."""
    src = mc.erase(Image.open(HERE + '/src/yt-episode12-thumb.jpg').convert('RGB'), (1590, 235, 2470, 530)); W, H = src.size
    X0 = 1403; out = src.copy(); out.paste(knesset(W - X0, H, zoom=1.09), (X0, 0))   # same building scale as before
    a = np.array(src).astype(int); blue = np.abs(a - np.array([110, 176, 226])).max(axis=2) < 20
    dz = (1400, 1185, 1510, 1230); dm = Image.fromarray(((~blue[dz[1]:dz[3], dz[0]:dz[2]]) * 255).astype(np.uint8))
    m = np.zeros((H, W), np.uint8)                                      # the original bump, mirrored onto the photo side
    for y in range(1070, 1330):
        xs = np.nonzero(blue[y, 1250:1411])[0]
        if len(xs): l = 1250 + xs.min(); m[y, l:1410 + (1410 - l)] = 255
    out.paste(Image.new('RGB', (W, H), mo.PANEL_BLUE), (0, 0), Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.5)))
    dz = (dz[0], dz[1], dz[2], dz[3]); shift = -38                       # dots centred on the seam
    out.paste(src.crop(dz), (dz[0] + shift, dz[1]), dm)               # the three dots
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


def notch_mask(t):
    """the blue bump with the three Tochen Echad dots on the panel's left edge, as in the original template"""
    u = np.array(t.convert('RGB')).astype(int); X0, X1, Y0, Y1 = 756, 1120, 1760, 2520
    r = u[Y0:Y1, X0:X1]; blue = (np.abs(r - np.array([111, 176, 226])).max(axis=2) < 22).astype(np.uint8) * 255
    n, lab = cv2.connectedComponents(blue); keep = np.isin(lab, np.unique(lab[:, 0][lab[:, 0] > 0]))
    m = (keep * 255).astype(np.uint8); ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (m.shape[1] - 1, m.shape[0] // 2), 255)
    m = m | cv2.bitwise_not(ff)                                   # fill the dots in
    full = np.zeros((t.height, t.width), np.uint8); full[Y0:Y1, X0:X1] = m
    w0 = int(np.nonzero(m[0])[0].max()) if m[0].any() else 0       # taper the top of the bump into the panel edge
    for i, y in enumerate(range(Y0 - 60, Y0)): full[y, X0:X0 + int(w0 * i / 60)] = 255
    return Image.fromarray(full).filter(ImageFilter.GaussianBlur(1.2))

def yt_classic():
    """1:1 with the old בחירות screen: blue side strip and top, the dots bump, Knesset photo in the panel."""
    src = Image.open(HERE + '/src/yt-template.png').convert('RGBA').rotate(90, expand=True)
    t = mc.erase(src, (1120, 1640, 2760, 2250), grow=19, mode='colour')
    sub_box = (1100, 2250, 2800, 2560); sub = t.crop(sub_box); sm = sub_mask(t, sub_box)
    X0, Y0 = 756, 1150; W, H = t.width - X0, t.height - Y0
    new = knesset(W, H).convert('RGBA'); fade = Image.new('L', new.size); d = ImageDraw.Draw(fade)
    for y in range(H): d.line((0, y, W, y), fill=int(255 * min(1, y / 300)))
    out = Image.new('RGBA', t.size, mo.PANEL_BLUE + (255,)); out.paste(Image.composite(new, Image.new('RGBA', new.size, mo.PANEL_BLUE + (255,)), fade), (X0, Y0))
    out.paste(src.convert('RGB'), (0, 0), notch_mask(src))
    L = Image.open(WHITE); k = (OLD_LETTERS[1] - OLD_LETTERS[0]) / (LOGO_LETTERS[1] - LOGO_LETTERS[0])
    lg = L.resize((round(L.width * k), round(L.height * k)), Image.LANCZOS); out.alpha_composite(lg, (VCX - lg.width // 2, round(OLD_LETTERS[3] - LOGO_LETTERS[3] * k)))
    b = sm.getbbox(); ks = (OLD_SUB[1] - OLD_SUB[0]) / (b[3] - b[1]); sub, sm = sub.crop(b), sm.crop(b)
    sub = sub.resize((round(sub.width * ks), round(sub.height * ks)), Image.LANCZOS); sm = sm.resize(sub.size, Image.LANCZOS)
    out.paste(sub, (VCX - sub.width // 2, OLD_SUB[0]), sm)
    return out

if __name__ == '__main__':
    c = yt_classic(); c.rotate(-90, expand=True).save(F + 'hamishkan-screen-classic.png')
    c.convert('RGB').resize((c.width // 4, c.height // 4)).save(F + 'preview-screen-classic-upright.jpg', quality=88)
    thumb().save(F + 'hamishkan-ep12-thumb.jpg', quality=93)
    y = yt(); y.rotate(-90, expand=True).save(F + 'hamishkan-youtube-template.png')
    y.convert('RGB').resize((y.width // 4, y.height // 4)).save(F + 'preview-youtube-template-upright.jpg', quality=88)
    knesset(1440, 2160).save(F + 'knesset-background-ai.jpg', quality=92)
    for n in ('hamishkan-logo-navy.png',):
        p = F + n
        if os.path.exists(p): os.remove(p)
    print('ok')
