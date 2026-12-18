"""Smotrich Instagram carousel (4:5, no party logo): Yair Golan then (June 2024, police vs MK Naama Lazimi) and now.
Design: 'receipts' - his two real tweets as tilted cards on a dark teal ground, the key phrases marked with a highlighter
(painted behind the text pixels only, the words themselves untouched), big ghost years behind.
Slide 1 = both cards; slides 2-3 = each tweet full size. Caption = Smotrich's text, verbatim (caption.txt)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (10, 24, 27)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(7)

# highlight boxes in source pixels: (x0, y0, x1, y1); found from the text-line / word-gap profile of each screenshot
HL_2024 = [(140, 452, 703, 493), (470, 508, 1068, 549)]     # "היא חציית קו אדום, מבהילה / ומזכירה משטרים טוטליטריים."
HL_NOW = [(26, 766, 370, 812), (562, 831, 1006, 869)]       # "ומעמד ציבורי אינו / מקנה זכות להפר אותו."

def marked(src, boxes, dark):
    im = Image.open(HERE + '/src/' + src).convert('RGB'); a = np.asarray(im).astype(np.float32)
    lum = a.mean(2); text = (lum > 120) if dark else (lum < 140)
    col = np.array(TEAL if dark else PALE, np.float32)
    for x0, y0, x1, y1 in boxes:
        sub = a[y0:y1, x0:x1]; t = text[y0:y1, x0:x1]
        w = np.clip((lum[y0:y1, x0:x1] - 120) / 120, 0, 1) if dark else np.clip((lum[y0:y1, x0:x1] - 60) / 150, 0, 1)
        w = (1 - w)[..., None] if dark else w[..., None]      # weight of the highlighter on each pixel (0 on the letters)
        a[y0:y1, x0:x1] = sub * (1 - w) + col * w
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def ground(years):
    t = np.linspace(0, 1, H)[:, None, None]; g = np.array(DEEP, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t
    g = np.repeat(g, W, 1) + rng.normal(0, 3.5, (H, W, 3)); im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
    gl = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(gl)
    for txt, xy, anc in years: d.text(xy, txt, font=F(420), fill=(0, 0, 0, 0), anchor=anc, stroke_width=3, stroke_fill=TEAL + (70,))
    im.alpha_composite(gl); return im

def card(img, width, angle, radius=30):
    img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, img.width - 1, img.height - 1), radius=radius, fill=255)
    img.putalpha(m); return img.rotate(angle, resample=Image.BICUBIC, expand=True)

def place(im, c, x, y):
    sh = Image.new('RGBA', im.size); a = c.getchannel('A').point(lambda v: v * 190 // 255)
    sh.paste(Image.new('RGBA', c.size, (0, 0, 0, 255)), (x + 14, y + 26), a); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    im.alpha_composite(c, (x, y))

def sticker(im, cx, cy, t, fill, col, angle, size=54):
    f = F(size); d0 = ImageDraw.Draw(im); tw = d0.textlength(t, font=f, direction='rtl'); a, b = f.getbbox('אב2')[1], f.getbbox('אב2')[3]
    s = Image.new('RGBA', (int(tw) + 80, b - a + 46)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((0, 0, s.width - 1, s.height - 1), radius=16, fill=fill)
    d.text((s.width / 2, s.height / 2), t, font=f, fill=col, anchor='mm', direction='rtl')
    s = s.rotate(angle, resample=Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', im.size); sh.paste((0, 0, 0, 150), (cx - s.width // 2 + 6, cy - s.height // 2 + 10), s.getchannel('A'))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(s, (cx - s.width // 2, cy - s.height // 2))

T24 = marked('tweet-2024.jpg', HL_2024, True).crop((0, 0, 1098, 1160))
TNOW = marked('tweet-now.jpg', HL_NOW, False)

# ---------- slide 1: both receipts ----------
im = ground([('2024', (W - 40, -40), 'ra'), ('היום', (40, H + 60), 'ld')])
a = card(T24, 830, 3.0); place(im, a, 22, 46)
b = card(TNOW, 850, -2.4); place(im, b, W - b.width - 18, H - b.height - 36)
sticker(im, 760, 70, 'יוני 2024', NIGHT, PALE, 3.0)
sticker(im, W - 140, H - b.height - 36 + 4, 'היום', LT, NIGHT, -2.4)
im.convert('RGB').save(HERE + '/slide-1.jpg', quality=93)

# ---------- slides 2-3: each tweet, full ----------
def single(img, label, fill, col, ghost, out):
    im = ground([ghost])
    c = card(img, W - 130, 0); maxh = H - 300
    if c.height > maxh: c = card(img, round((W - 130) * maxh / c.height), 0)
    x, y = (W - c.width) // 2, 200 + (H - 260 - c.height) // 2
    place(im, c, x, y); sticker(im, W - 190, y - 6, label, fill, col, -3)
    im.convert('RGB').save(HERE + '/' + out, quality=93)

single(T24, 'יוני 2024', NIGHT, PALE, ('2024', (W // 2, H + 40), 'md'), 'slide-2.jpg')
single(TNOW, 'היום', LT, NIGHT, ('היום', (W // 2, H + 40), 'md'), 'slide-3.jpg')
print('ok')
