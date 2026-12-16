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

def yt():
    t = Image.open(HERE + '/src/yt-template.png').convert('RGBA').rotate(90, expand=True)
    t = mc.erase(t, (1120, 1640, 2760, 2250), grow=19, mode='colour')
    sub_box = (1100, 2250, 2800, 2560); sub = t.crop(sub_box); sm = sub_mask(t, sub_box)
    X0, Y0 = 755, 1150; W, H = t.width - X0, t.height - Y0
    new = knesset(W, H).convert('RGBA'); fade = Image.new('L', new.size); d = ImageDraw.Draw(fade)
    for y in range(H): d.line((0, y, W, y), fill=int(255 * min(1, y / 250)))
    a = t.split()[3]; base = t.crop((X0, Y0, t.width, t.height)); t.paste(Image.composite(new, base, fade), (X0, Y0))
    a.paste(Image.composite(Image.new('L', new.size, 255), a.crop((X0, Y0, t.width, t.height)), fade), (X0, Y0)); t.putalpha(a)
    lg = mc.fit(Image.open(WHITE), 1560); lx = 2742 - lg.width; t.alpha_composite(lg, (lx, 2236 - lg.height))
    b = sm.getbbox(); sub_c = sub_box[0] + (b[0] + b[2]) / 2; logo_c = lx + lg.width / 2   # centre the guests line under the logo
    t.paste(sub, (sub_box[0] + round(logo_c - sub_c), sub_box[1]), sm)
    return t

if __name__ == '__main__':
    thumb().save(F + 'hamishkan-ep12-thumb.jpg', quality=93)
    y = yt(); y.rotate(-90, expand=True).save(F + 'hamishkan-youtube-template.png')
    y.convert('RGB').resize((y.width // 4, y.height // 4)).save(F + 'preview-youtube-template-upright.jpg', quality=88)
    knesset(1440, 2160).save(F + 'knesset-background-ai.jpg', quality=92)
    for n in ('hamishkan-logo-navy.png',):
        p = F + n
        if os.path.exists(p): os.remove(p)
    print('ok')
