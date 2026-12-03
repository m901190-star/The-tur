"""Concept mockups (4:5) for 'the campaign that painted Smotrich black & white was wrong'. DRAFTS for the client to choose.
Anything not yet supplied (the original campaign creative, the proving fact, reservists' words) is a visible placeholder."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
RED = (204, 34, 46); PAPER = (244, 239, 226)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
SM = Image.open(HERE + '/smotrich.jpg').convert('RGB')
def portrait(w, h, cy=.2): return ImageOps.fit(SM, (w, h), Image.LANCZOS, centering=(.6, cy))
def bw(im): g = ImageOps.grayscale(im); return ImageEnhance.Contrast(Image.merge('RGB', (g, g, g))).enhance(1.25)
def T(d, xy, t, s, fill='white', anchor='ra', shadow=True):
    f = F(s)
    if shadow: d.text((xy[0] + 4, xy[1] + 5), t, font=f, fill=(0, 0, 0, 160), anchor=anchor, direction='rtl')
    d.text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')
def draft(im, label):
    d = ImageDraw.Draw(im); d.rounded_rectangle((24, 24, 24 + 22 + d.textlength(label, font=F(30), direction='rtl') + 22, 76), 12, fill=(255, 210, 0))
    d.text((46 + d.textlength(label, font=F(30), direction='rtl'), 34), label, font=F(30), fill=NIGHT, anchor='ra', direction='rtl')
def placeholder(im, box, lines, dark=True):
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    d.rectangle(box, fill=(60, 60, 60) if dark else (225, 225, 225))
    for k in range(x0 - (y1 - y0), x1, 40): d.line((k, y1, k + (y1 - y0), y0), fill=(80, 80, 80) if dark else (205, 205, 205), width=10)
    im.paste(Image.new('RGB', (x1 - x0, y1 - y0)), (x0, y0), Image.new('L', (x1 - x0, y1 - y0), 0))
    d.rectangle(box, outline=(150, 150, 150), width=4)
    y = (y0 + y1) // 2 - len(lines) * 30
    for l in lines: d.text(((x0 + x1) // 2, y), l, font=F(44), fill=(200, 200, 200) if dark else (90, 90, 90), anchor='ma', direction='rtl'); y += 60
def stamp(text, size=110, color=RED, rot=-12):
    f = F(size); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = int(d0.textlength(text, font=f, direction='rtl'))
    m = Image.new('L', (tw + 120, size + 110), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle((10, 10, m.width - 10, m.height - 10), 22, outline=255, width=12)
    d.text((m.width // 2, m.height // 2 + 6), text, font=f, fill=255, anchor='mm', direction='rtl')
    rng = np.random.default_rng(3); a = np.asarray(m, np.float32) / 255 * (rng.random((m.height, m.width)) > .1) * 235
    s = Image.new('RGBA', m.size, color + (0,)); s.putalpha(Image.fromarray(a.astype(np.uint8))); return s.rotate(rot, expand=True, resample=Image.BICUBIC)

# ---- A: 'הקמפיין שהתברר' - their creative in B&W with a stamp, Smotrich back in colour below ----
im = Image.new('RGBA', (W, H), NIGHT + (255,)); d = ImageDraw.Draw(im)
placeholder(im, (60, 110, 1020, 600), ['[כאן: המודעה המקורית', 'של הקמפיין, בשחור־לבן]'])
st = stamp('התברר: לא נכון', 80, rot=-8); im.alpha_composite(st, ((W - st.width) // 2, 390))
p = portrait(W, 760, .18); im.paste(p, (0, 620))
g = Image.new('RGBA', (W, 760), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(760): gd.line((0, y, W, y), fill=NIGHT + (int(235 * max(0, (y - 330) / 430) ** 1.3),))
im.alpha_composite(g, (0, 620)); d = ImageDraw.Draw(im)
T(d, (W - 70, 1090), 'צבעו אותו בשחור.', 74); T(d, (W - 70, 1175), 'המציאות החזירה את הצבע.', 62, LT)
d.text((W - 70, 1270), '[העובדה: מה נעשה בפועל למשרתים + מקור]', font=F(34), fill=(255, 210, 0), anchor='ra', direction='rtl')
draft(im, 'כיוון א · טיוטה'); im.convert('RGB').save(HERE + '/A.jpg', quality=92)

# ---- B: colour reveal (frame from a reel): diagonal wipe B&W -> colour ----
p = portrait(W, H, .12); pb = bw(p)
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon([(W * .55, 0), (W, 0), (W, H), (W * .25, H)], fill=255)
im = Image.composite(p, pb, mask).convert('RGBA')
ImageDraw.Draw(im).line((W * .55, 0, W * .25, H), fill=LT + (255,), width=10)
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H): gd.line((0, y, W, y), fill=NIGHT + (int(230 * max(0, (y - 820) / 530) ** 1.2),))
im.alpha_composite(g); d = ImageDraw.Draw(im)
T(d, (W - 70, 1000), 'הם צבעו אותו בשחור.', 80); T(d, (W - 70, 1095), 'המשרתים יודעים את האמת.', 64, LT)
d.text((W - 70, 1200), '[עובדה 1] → [עובדה 2] → [עובדה 3]', font=F(36), fill=(255, 210, 0), anchor='ra', direction='rtl')
d.text((W - 70, 1255), 'ברילס: עם כל עובדה התמונה נצבעת עוד', font=F(30), fill=PALE, anchor='ra', direction='rtl')
draft(im, 'כיוון ב · פריים מרילס · טיוטה'); im.convert('RGB').save(HERE + '/B.jpg', quality=92)

# ---- C: 'תיקון' - newspaper-style correction notice ----
im = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(im)
p = bw(portrait(W, 560, .16)); im.paste(p, (0, 0)); pc = portrait(W, 560, .16)
cm = Image.new('L', (W, 560), 0); ImageDraw.Draw(cm).rectangle((W // 2, 0, W, 560), fill=255); im.paste(pc, (0, 0), cm)
d.line((W // 2, 0, W // 2, 560), fill=PAPER, width=8)
d.text((W * 3 // 4, 590), 'אחרי', font=F(34), fill=DEEP, anchor='ma', direction='rtl'); d.text((W // 4, 590), 'בקמפיין', font=F(34), fill=(110, 110, 110), anchor='ma', direction='rtl')
d.rectangle((60, 660, W - 60, 666), fill=NIGHT)
d.text((W - 70, 690), 'תיקון', font=F(120), fill=NIGHT, anchor='ra', direction='rtl')
d.text((W - 70, 840), 'לפני הבחירות נטען שהציונות הדתית', font=F(44), fill=(70, 70, 70), anchor='ra', direction='rtl')
d.text((W - 70, 896), 'נגד ברית המשרתים. הטענה אינה נכונה.', font=F(44), fill=(70, 70, 70), anchor='ra', direction='rtl')
placeholder(im, (70, 980, W - 70, 1160), ['[העובדה + מקור]'], dark=False)
d.rectangle((60, 1190, W - 60, 1196), fill=NIGHT)
T(d, (W - 70, 1220), 'בצלאל, תודה שחיזקת את המשרתים.', 54, DEEP, shadow=False)
draft(im, 'כיוון ג · טיוטה'); im.convert('RGB').save(HERE + '/C.jpg', quality=92)

# ---- D: reservist testimonial card (real person + real words), Smotrich small in colour ----
im = Image.new('RGBA', (W, H), DEEP + (255,)); d = ImageDraw.Draw(im)
placeholder(im, (60, 120, W - 60, 760), ['[תמונה של משרת/ת מילואים', 'אמיתי/ת, במדים]'])
d.text((W - 70, 800), '״', font=F(160), fill=LT, anchor='ra')
d.text((W - 70, 850), '[הציטוט שלו/שלה, מילה במילה:', font=F(52), fill='white', anchor='ra', direction='rtl')
d.text((W - 70, 915), 'אמרו לי שהוא נגדנו. בפועל...]', font=F(52), fill='white', anchor='ra', direction='rtl')
d.text((W - 70, 1000), '[שם], [יחידה / תפקיד במילואים]', font=F(38), fill=PALE, anchor='ra', direction='rtl')
pc = portrait(240, 240, .16); cm = Image.new('L', (240, 240), 0); ImageDraw.Draw(cm).ellipse((0, 0, 239, 239), fill=255)
im.paste(pc, (70, 1060), cm); ImageDraw.Draw(im).ellipse((70, 1060, 310, 1300), outline=LT, width=8)
T(d, (W - 70, 1120), 'בצלאל, תודה.', 84); T(d, (W - 70, 1220), 'וסליחה שהאמנו לקמפיין.', 52, LT)
draft(im, 'כיוון ד · סדרת עדויות · טיוטה'); im.convert('RGB').save(HERE + '/D.jpg', quality=92)

sheet = Image.new('RGB', (4 * 540 + 60, 675 + 40), (30, 30, 30))
for k, n in enumerate('ABCD'): sheet.paste(Image.open(HERE + f'/{n}.jpg').resize((540, 675)), (20 + k * 550, 20))
sheet.save(HERE + '/concepts.jpg', quality=90); print('ok')
