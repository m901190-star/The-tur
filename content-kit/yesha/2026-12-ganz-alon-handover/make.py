"""Yesha Council - handover. v2, following the user's reference (src/reference-story.jpg):
full-bleed real photo, navy gradient from the bottom, role on top, gold rule, 'תודה,' + big name, body, logo at the bottom.
Ganz = src/IMG_3827.jpg (outgoing chair, Binyamin), Alon = src/IMG_3795.jpg (incoming chair, Beit El).
Stories 9:16 + 2-slide 4:5 post. Haim font, white logo, no '!'."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA')
NAVY = np.array((12, 26, 61), np.float32); GOLD = (233, 194, 91); ICE = (0xE8, 0xF2, 0xF8)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
GANZ = Image.open(HERE + '/src/IMG_3827.jpg').convert('RGB')
ALON = Image.open(HERE + '/src/IMG_3795.jpg').convert('RGB')

def base(photo, box, W, H, fade_from, top_dark=.55):
    ph = round(W * (box[3] - box[1]) / (box[2] - box[0]))                            # photo height (may stop short of H)
    p = photo.crop(box).resize((W, ph), Image.LANCZOS)
    im = Image.new('RGB', (W, H), tuple(int(c) for c in NAVY)); im.paste(p, (0, 0))
    a = np.asarray(im).astype(np.float32); yy = np.arange(H, dtype=np.float32)[:, None, None]
    end = min(ph, H)
    t = np.clip((yy - fade_from) / (end - fade_from), 0, 1); t = np.minimum(1, t * 1.25) ** 1.1 * .93 + .07 * t ** 3   # navy rising from the bottom, reaches full navy at the photo's edge
    t = np.where(yy >= end, 1.0, t)
    a = a * (1 - t) + NAVY * t
    top = np.clip(1 - yy / (H * .2), 0, 1) * top_dark                             # soft dark at the top for the role line
    a = a * (1 - top) + NAVY * top
    return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert('RGBA')
def text(d, y, s, f, fill='white', x=None):
    x = x if x is not None else d.im.size[0] // 2
    d.text((x, y), s, font=f, fill=fill, anchor='ma', direction='rtl'); return d.textbbox((x, y), s, font=f, anchor='ma', direction='rtl')
def logo(im, w, y):
    l = LOGO.resize((w, round(w * LOGO.height / LOGO.width)), Image.LANCZOS); im.alpha_composite(l, ((im.width - w) // 2, y))

def make(photo, box, W, H, fade, role, hello, name, body, fn, sc=1.0, top_y=150, rule_y=None, logo_w=230):
    im = base(photo, box, W, H, fade); d = ImageDraw.Draw(im)
    y = top_y
    for r in role: b = text(d, y, r, F(round(54 * sc))); y = b[3] + round(26 * sc)
    y = rule_y
    d.rounded_rectangle([W // 2 - round(150 * sc), y, W // 2 + round(150 * sc), y + round(9 * sc)], 5, fill=GOLD)
    b = text(d, y + round(70 * sc), hello, F(round(82 * sc)))
    b = text(d, b[3] + round(40 * sc), name, F(round(150 * sc)))
    y = b[3] + round(64 * sc)
    for s in body: b = text(d, y, s, F(round(50 * sc)), ICE); y = b[3] + round(22 * sc)
    logo(im, logo_w, H - round(logo_w * LOGO.height / LOGO.width) - round(70 * sc))
    im.convert('RGB').save(HERE + '/out/' + fn, quality=94); return y

G_ROLE = ['יו״ר מועצת יש״ע', 'וראש המועצה האזורית בנימין']
G_BODY = ['על למעלה משנתיים וחצי של מסירות', 'וביטחון למען עם ישראל, ארץ ישראל,', 'תנופת הבנייה וההתיישבות']
A_ROLE = ['יו״ר מועצת יש״ע הנכנס', 'וראש מועצת בית אל']
A_BODY = ['מאחלים הצלחה רבה בהמשך הדרך,', 'בביטחון, בבנייה ובהתיישבות']
os.makedirs(HERE + '/out', exist_ok=True)
for f in os.listdir(HERE + '/out'): os.remove(HERE + '/out/' + f)

# stories 1080x1920
print(make(GANZ, (0, 0, 1450, 2576), 1080, 1920, 840, G_ROLE, 'תודה,', 'ישראל גנץ', G_BODY, 'story-1-ganz.jpg', rule_y=1030))
print(make(ALON, (800, 0, 1990, 1450), 1080, 1920, 760, A_ROLE, 'בהצלחה,', 'שי אלון', A_BODY, 'story-2-alon.jpg', rule_y=1030))
# post slides 1080x1350
print(make(GANZ, (0, 190, 1450, 2003), 1080, 1350, 500, G_ROLE, 'תודה,', 'ישראל גנץ', G_BODY, 'post-1-ganz.jpg', sc=.78, top_y=60, rule_y=640, logo_w=170))
print(make(ALON, (500, 0, 2140, 1450), 1080, 1350, 470, A_ROLE, 'בהצלחה,', 'שי אלון', A_BODY, 'post-2-alon.jpg', sc=.78, top_y=60, rule_y=640, logo_w=170))
