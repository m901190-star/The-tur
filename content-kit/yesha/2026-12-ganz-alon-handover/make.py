"""Yesha Council - handover. v3 = v1 text order + Yesha colours, on v2's full-bleed photo.
Ganz = src/IMG_3827.jpg (outgoing chair, Binyamin), Alon = src/IMG_3795.jpg (incoming chair, Beit El).
Logo on top, 'תודה'/'בהצלחה' in a light-blue box, big name, role, body; story 1 also carries the Alon row.
Haim font, white logo, no '!'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA')
NAVY, BLUE, LB, ICE, DEEP = (0x17,0x40,0x68), (0x25,0x66,0xA2), (0x27,0xA4,0xD1), (0xE8,0xF2,0xF8), (0x0E,0x2A,0x47)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
GANZ = Image.open(HERE + '/src/IMG_3827.jpg').convert('RGB')
ALON = Image.open(HERE + '/src/IMG_3795.jpg').convert('RGB')

def yesha_bg(W, H):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = (yy / H)[..., None]
    a = np.array(DEEP, np.float32) * (1 - v) + np.array(NAVY, np.float32) * v
    g = np.exp(-(((xx - W * .5) / (W * .7)) ** 2 + ((yy - H * .75) / (H * .35)) ** 2))[..., None]
    return a * (1 - .35 * g) + np.array(BLUE, np.float32) * (.35 * g)
def base(photo, box, W, H, fade_from):
    ph = round(W * (box[3] - box[1]) / (box[2] - box[0]))
    p = photo.crop(box).resize((W, ph), Image.LANCZOS)
    im = Image.new('RGB', (W, H), NAVY); im.paste(p, (0, 0))
    a = np.asarray(im).astype(np.float32); bg = yesha_bg(W, H)
    yy = np.arange(H, dtype=np.float32)[:, None, None]; end = min(ph, H)
    t = np.clip((yy - fade_from) / (end - fade_from), 0, 1); t = np.minimum(1, t * 1.7) ** 1.15 * .95 + .05 * t ** 3
    t = np.where(yy >= end, 1.0, t)
    a = a * (1 - t) + bg * t
    top = np.clip(1 - yy / (H * .14), 0, 1) * .6                       # behind the logo
    a = a * (1 - top) + np.array(DEEP, np.float32) * top
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
def logo(im, w, y):
    l = LOGO.resize((w, round(w * LOGO.height / LOGO.width)), Image.LANCZOS); im.alpha_composite(l, ((im.width - w) // 2, y))
def text(d, xy, s, f, fill='white', anchor='ma'):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, direction='rtl'); return d.textbbox(xy, s, font=f, anchor=anchor, direction='rtl')
def label(d, cx, y, s, f, fill=LB, pad=(34, 14)):
    b = d.textbbox((cx, y), s, font=f, anchor='ma', direction='rtl')
    d.rectangle([b[0] - pad[0], b[1] - pad[1], b[2] + pad[0], b[3] + pad[1] + 4], fill=fill)
    d.text((cx, y), s, font=f, fill='white', anchor='ma', direction='rtl'); return b[3] + pad[1]
def circle(im, photo, cx, cy, r, ring=LB):
    p = photo.resize((2 * r, 2 * r), Image.LANCZOS); m = Image.new('L', (8 * r, 8 * r)); ImageDraw.Draw(m).ellipse([0, 0, 8 * r, 8 * r], fill=255)
    ImageDraw.Draw(im).ellipse([cx - r - 10, cy - r - 10, cx + r + 10, cy + r + 10], fill=ring)
    im.paste(p, (cx - r, cy - r), m.resize((2 * r, 2 * r), Image.LANCZOS))

def card(photo, box, W, H, fade, word, word_fill, name, roles, body, label_y, sc=1.0, logo_w=180, logo_y=70):
    im = base(photo, box, W, H, fade); logo(im, logo_w, logo_y); d = ImageDraw.Draw(im); c = W // 2
    label(d, c, label_y, word, F(round(130 * sc)), fill=word_fill)
    b = text(d, (c, label_y + round(185 * sc)), name, F(round(104 * sc)))
    for i, r in enumerate(roles): b = text(d, (c, b[3] + round(20 * sc)), r, F(round(46 * sc)), LB if i == 0 else ICE)
    y = b[3] + round(42 * sc)
    for s in body: b = text(d, (c, y), s, F(round(48 * sc))); y = b[3] + round(16 * sc)
    return im, d, y

G_ROLE = ['יו״ר מועצת יש״ע וראש מועצת בנימין']
G_BODY = ['על למעלה משנתיים וחצי של מסירות', 'וביטחון למען עם ישראל, ארץ ישראל,', 'תנופת הבנייה וההתיישבות']
A_ROLE = ['יו״ר מועצת יש״ע הנכנס', 'ראש מועצת בית אל']
A_BODY = ['מאחלים הצלחה רבה בהמשך הדרך,', 'בביטחון, בבנייה ובהתיישבות']
os.makedirs(HERE + '/out', exist_ok=True)
for f in os.listdir(HERE + '/out'): os.remove(HERE + '/out/' + f)

# story 1 (Ganz + Alon row)
im, d, y = card(GANZ, (0, 0, 1450, 2576), 1080, 1920, 740, 'תודה', LB, 'ישראל גנץ', G_ROLE, G_BODY, 960)
d.line([(170, y + 28), (910, y + 28)], fill=(255, 255, 255), width=2)
cy = y + 150; circle(im, ALON.crop((970, 190, 1870, 1090)), 1080 - 260, cy, 100); d = ImageDraw.Draw(im); R = 1080 - 400
b = text(d, (R, cy - 92), 'בהצלחה לשי אלון', F(62), 'white', 'ra')
b = text(d, (R, b[3] + 16), 'יו״ר מועצת יש״ע הנכנס', F(42), LB, 'ra')
text(d, (R, b[3] + 12), 'ראש מועצת בית אל', F(42), ICE, 'ra')
im.convert('RGB').save(HERE + '/out/story-1-ganz.jpg', quality=94); print('story1', cy + 110)
# story 2 (Alon)
im, d, y = card(ALON, (800, 0, 1990, 1450), 1080, 1920, 740, 'בהצלחה', BLUE, 'שי אלון', A_ROLE, A_BODY, 1040)
im.convert('RGB').save(HERE + '/out/story-2-alon.jpg', quality=94); print('story2', y)
# post slides 1080x1350
im, d, y = card(GANZ, (0, 190, 1450, 2003), 1080, 1350, 430, 'תודה', LB, 'ישראל גנץ', G_ROLE, G_BODY, 690, sc=.9, logo_w=160, logo_y=40)
im.convert('RGB').save(HERE + '/out/post-1-ganz.jpg', quality=94); print('post1', y)
im, d, y = card(ALON, (500, 0, 2140, 1450), 1080, 1350, 470, 'בהצלחה', BLUE, 'שי אלון', A_ROLE, A_BODY, 690, sc=.9, logo_w=160, logo_y=40)
im.convert('RGB').save(HERE + '/out/post-2-alon.jpg', quality=94); print('post2', y)
