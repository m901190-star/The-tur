"""Yesha Council - handover: thanks to Israel Ganz (outgoing chair, head of Binyamin council),
good luck to Shai Alon (incoming chair, head of Beit El council). Story 9:16 + 2-slide 4:5 post.
Real photos (src/), Yesha palette, Haim font, white logo, no '!'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA')
NAVY, BLUE, MID, LB, ICE, DEEP = (0x17,0x40,0x68), (0x25,0x66,0xA2), (0x25,0x87,0xBE), (0x27,0xA4,0xD1), (0xE8,0xF2,0xF8), (0x0E,0x2A,0x47)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
GANZ = Image.open(HERE + '/src/IMG_3827.jpg').convert('RGB')   # per user: Israel Ganz (outgoing)
ALON = Image.open(HERE + '/src/IMG_3795.jpg').convert('RGB')   # per user: Shai Alon (incoming)

def bg(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = (yy / H)[..., None]
    a = np.array(DEEP, np.float32) * (1 - v) + np.array(NAVY, np.float32) * v
    g = np.exp(-(((xx - W * .5) / (W * .7)) ** 2 + ((yy - H * .3) / (H * .35)) ** 2))[..., None]
    a = a * (1 - .45 * g) + np.array(BLUE, np.float32) * (.45 * g)
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
def crop(im, cx, cy, w, h, out):
    return im.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)).resize(out, Image.LANCZOS)
def logo(im, w, y):
    l = LOGO.resize((w, round(w * LOGO.height / LOGO.width)), Image.LANCZOS); im.alpha_composite(l, ((im.width - w) // 2, y)); return y + l.height
def text(d, xy, s, f, fill, anchor='ma'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl'); return d.textbbox(xy, s, font=f, anchor=anchor, direction='rtl')
def lines(d, x, y, ls, f, fill, gap, anchor='ma'):
    for s in ls: b = text(d, (x, y), s, f, fill, anchor); y = b[3] + gap
    return y
def label(d, cx, y, s, f, fill=LB, col='white', pad=(34, 14)):
    b = d.textbbox((cx, y), s, font=f, anchor='ma', direction='rtl')
    d.rectangle([b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1] + 4], fill=fill)
    d.text((cx, y), s, font=f, fill=col, anchor='ma', direction='rtl')
def card(im, photo, x, y, angle=0, border=14):
    c = Image.new('RGBA', (photo.width + 2 * border, photo.height + 2 * border), 'white'); c.paste(photo, (border, border))
    c = c.rotate(angle, Image.BICUBIC, expand=True)
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(c.split()[-1].point(lambda p: p * .55).filter(ImageFilter.GaussianBlur(24)))
    im.alpha_composite(sh, (x + 10, y + 22)); im.alpha_composite(c, (x, y)); return c.size
def circle(im, photo, cx, cy, r, ring=LB):
    p = photo.resize((2 * r, 2 * r), Image.LANCZOS); m = Image.new('L', (8 * r, 8 * r)); ImageDraw.Draw(m).ellipse([0, 0, 8 * r, 8 * r], fill=255)
    d = ImageDraw.Draw(im); d.ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=ring)
    im.paste(p, (cx - r, cy - r), m.resize((2 * r, 2 * r), Image.LANCZOS))

BODY = ['על למעלה משנתיים וחצי של מסירות', 'וביטחון למען עם ישראל, ארץ ישראל,', 'תנופת הבנייה וההתיישבות']
os.makedirs(HERE + '/out', exist_ok=True)

# ---------- story 1080x1920 ----------
W, H = 1080, 1920; im = bg(W, H)
logo(im, 180, 70)
g = crop(GANZ, 700, 1080, 1240, 1550, (640, 800))
cw, ch = card(im, g, (W - 668) // 2 - 6, 235, angle=-2)
d = ImageDraw.Draw(im)
label(d, W // 2, 990, 'תודה', F(130), fill=LB)
b = text(d, (W // 2, 1175), 'ישראל גנץ', F(104), 'white')
b = text(d, (W // 2, b[3] + 22), 'יו״ר מועצת יש״ע וראש מועצת בנימין', F(46), ICE)
y = lines(d, W // 2, b[3] + 40, BODY, F(48), 'white', 16)
d.line([(170, y + 30), (W - 170, y + 30)], fill=(255, 255, 255, 90), width=2)
cy = y + 150
circle(im, crop(ALON, 1420, 640, 900, 900, (300, 300)), W - 260, cy, 100)
d = ImageDraw.Draw(im)
R = W - 400
b = text(d, (R, cy - 92), 'בהצלחה לשי אלון', F(62), 'white', 'ra')
b = text(d, (R, b[3] + 16), 'יו״ר מועצת יש״ע הנכנס', F(42), LB, 'ra')
text(d, (R, b[3] + 12), 'ראש מועצת בית אל', F(42), ICE, 'ra')
im.convert('RGB').save(HERE + '/out/story.jpg', quality=94); print('story', y, cy)

# ---------- post slides 1080x1350 ----------
def slide(photo_crop, top_word, name, role_lines, body, fn, label_fill):
    W, H = 1080, 1350; im = bg(W, H)
    PH = 830; im.paste(photo_crop, (0, 0))
    a = np.asarray(im).astype(np.float32); yy = np.arange(H, dtype=np.float32)[:, None, None]
    t = np.clip((yy - (PH - 300)) / 300, 0, 1); base = np.asarray(bg(W, H)).astype(np.float32)
    im = Image.fromarray((a * (1 - t) + base * t).astype(np.uint8))
    top = np.clip(1 - yy / 230, 0, 1) * .55; a = np.asarray(im).astype(np.float32)
    a[..., :3] = a[..., :3] * (1 - top) + np.array(DEEP, np.float32) * top; im = Image.fromarray(a.astype(np.uint8))
    logo(im, 170, 40); d = ImageDraw.Draw(im)
    label(d, W // 2, PH - 120, top_word, F(120), fill=label_fill)
    b = text(d, (W // 2, PH + 60), name, F(96), 'white')
    for r in role_lines: b = text(d, (W // 2, b[3] + 18), r, F(44), LB if r is role_lines[0] else ICE)
    lines(d, W // 2, b[3] + 40, body, F(46), 'white', 16)
    im.convert('RGB').save(HERE + '/out/' + fn, quality=94)
slide(crop(GANZ, 725, 720, 1450, 1114, (1080, 830)), 'תודה', 'ישראל גנץ', ['יו״ר מועצת יש״ע וראש מועצת בנימין'], BODY, 'post-1-ganz.jpg', LB)
slide(crop(ALON, 1330, 560, 1880, 1445, (1080, 830)), 'בהצלחה', 'שי אלון', ['יו״ר מועצת יש״ע הנכנס', 'ראש מועצת בית אל'],
      ['מאחלים הצלחה רבה בהמשך הדרך', 'בביטחון, בבנייה ובהתיישבות'], 'post-2-alon.jpg', BLUE)
print('ok')
