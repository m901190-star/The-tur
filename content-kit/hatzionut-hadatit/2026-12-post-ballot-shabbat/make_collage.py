"""COLLAGE version (make_collage.py -> post-collage.jpg): Asher, Goldknopf, Lapid (client-supplied portraits, cut out) behind the ballot.
Smotrich IG post (1080x1350): the UTJ ballot slip 'ג / יהדות התורה והשבת / אגודת ישראל - דגל התורה' (real ballot layout, Arabic removed) with 'והשבת' being rubbed out.
Pure graphic (no AI, no faces). Headline = the client's own line 'שבת מה יהא עליה?'. Party palette, no logo/name."""
import os, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'; HEEBO = KIT + '/fonts/Heebo-Black.ttf'
W, H = 1080, 1350
NIGHT, DEEP, TEAL, LT, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (200, 32, 40)
PAPER = (246, 244, 238)
def F(p, s): return ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
random.seed(7); rng = np.random.default_rng(7)

yy = np.linspace(0, 1, H)[:, None, None]
bg = np.array(NIGHT, np.float32) * (1 - yy) + np.array(DEEP, np.float32) * yy
im = Image.fromarray(np.broadcast_to(bg, (H, W, 3)).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

# --- ballot slip
PW, PH = 600, 800
SER = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'; SERB = '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf'
slip = Image.new('RGBA', (PW, PH), PAPER + (255,)); s = ImageDraw.Draw(slip)
INK = (12, 12, 12)
fg = F(SERB, 640); gb = s.textbbox((0, 0), 'ג', font=fg, anchor='lt')
s.text((PW / 2 - (gb[0] + gb[2]) / 2, 60 - gb[1]), 'ג', font=fg, fill=INK, anchor='lt'); GB = 60 + gb[3] - gb[1]
fl = F(SER, 50)
w1 = s.textlength('יהדות התורה ', font=fl, direction='rtl'); w2 = s.textlength('והשבת', font=fl, direction='rtl')
XR = PW / 2 + (w1 + w2) / 2; L1 = GB + 55
s.text((XR, L1), 'יהדות התורה', font=fl, fill=INK, anchor='ra', direction='rtl')
s.text((PW / 2, L1 + 70), 'אגודת ישראל - דגל התורה', font=fl, fill=INK, anchor='ma', direction='rtl')
word = Image.new('L', (PW, PH), 0); ImageDraw.Draw(word).text((XR - w1, L1), 'והשבת', font=fl, fill=255, anchor='ra', direction='rtl')
wb = word.getbbox(); x0, y0, x1, y1 = wb
rub = Image.new('L', (PW, PH), 0); r = ImageDraw.Draw(rub)
for i in range(60):
    cx = random.uniform(x0 - 6, x0 + (x1 - x0) * .62); cy = random.uniform(y0 - 10, y1 + 10)
    ln = random.uniform(12, 30); ang = random.uniform(-.5, .5); wdt = random.randint(16, 30)
    r.line((cx - ln, cy - ln * ang, cx + ln, cy + ln * ang), fill=random.randint(110, 190), width=max(8, wdt // 2))
rub = rub.filter(ImageFilter.GaussianBlur(5))
ink = np.asarray(word, np.float32) / 255 * (1 - np.asarray(rub, np.float32) / 255 * .985)
grime = np.asarray(rub.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255 * .16   # grey smear left by the eraser
sa = np.asarray(slip).astype(np.float32)
a = np.clip(ink + grime * (1 - ink), 0, 1)[..., None]
col = np.where(ink[..., None] > grime[..., None], 12, 120)
sa[..., :3] = sa[..., :3] * (1 - a) + col * a
slip = Image.fromarray(sa.astype(np.uint8)); s = ImageDraw.Draw(slip)
for i in range(26):   # eraser crumbs
    cx = random.uniform(x0 - 60, x0 + (x1 - x0) * .6); cy = random.uniform(y1 + 4, y1 + 30); rr = random.uniform(2, 5)
    s.ellipse((cx - rr, cy - rr * .7, cx + rr, cy + rr * .7), fill=(222, 196, 192, 255))
# eraser block resting on the word (pink pencil-top eraser shape, simple)
er = Image.new('RGBA', (260, 120), (0, 0, 0, 0)); e = ImageDraw.Draw(er)
e.rounded_rectangle((0, 10, 150, 110), 26, fill=(226, 140, 140)); e.rectangle((130, 6, 200, 114), fill=(190, 190, 196))
for k in range(3): e.line((145 + k * 18, 8, 145 + k * 18, 112), fill=(150, 150, 158), width=4)
e.rectangle((200, 18, 260, 102), fill=(232, 190, 60))
er = er.resize((230, 106), Image.LANCZOS).transpose(Image.FLIP_LEFT_RIGHT).rotate(-35, resample=Image.BICUBIC, expand=True)
tx, ty = x0 + (x1 - x0) * .25, y0 + 25   # eraser tip target (slip coords), drawn on the canvas below

SS = .78; slip = slip.resize((round(PW * SS), round(PH * SS)), Image.LANCZOS); tx, ty, PW, PH = tx * SS, ty * SS, slip.width, slip.height
# --- the three, behind the ballot: (name, eye-y, mouth-y, face-x in source px, canvas eye-x, eye-y)
for n, ey_, my_, fx, cx, cy in (('goldknopf', 1108, 1443, 889, 255, 440), ('asher', 530, 735, 830, 830, 415), ('lapid', 649, 861, 879, 540, 385)):
    p = Image.open(f'{HERE}/src/{n}_cut.png'); k = 85 / (my_ - ey_)
    p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    ps = Image.merge('RGBA', (*Image.new('RGB', p.size, 'black').split(), p.getchannel('A').point(lambda q: q * .55))).filter(ImageFilter.GaussianBlur(14))
    im.alpha_composite(ps, (round(cx - fx * k) + 10, round(cy - ey_ * k) + 14), ) if False else None
    ox, oy = round(cx - fx * k), round(cy - ey_ * k)
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.alpha_composite(ps, (max(ox + 10, 0), oy + 14), (max(-(ox + 10), 0), 0)) if True else None
    tmp = Image.new('RGBA', im.size, (0, 0, 0, 0)); tmp.alpha_composite(p, (max(ox, 0), max(oy, 0)), (max(-ox, 0), max(-oy, 0)))
    fade = (np.clip((min(930, oy + p.height - 12) - np.arange(H)) / 200, 0, 1)[:, None] * np.ones((1, W)))
    tmp.putalpha(Image.fromarray((np.asarray(tmp.getchannel('A'), np.float32) * fade).astype(np.uint8))); im.alpha_composite(tmp)
slip = slip.rotate(4, resample=Image.BICUBIC, expand=True)
sh = Image.new('RGBA', slip.size, (0, 0, 0, 0)); sh.putalpha(slip.getchannel('A').point(lambda v: v * .6))
sh = Image.merge('RGBA', (*Image.new('RGB', slip.size, 'black').split(), sh.getchannel('A'))).filter(ImageFilter.GaussianBlur(18))
px, py = (W - slip.width) // 2, H - slip.height - 25
im.alpha_composite(sh, (px + 10, py + 18)); im.alpha_composite(slip, (px, py))
import math
th = math.radians(4); u, v = tx - PW / 2, ty - PH / 2
cx_, cy_ = px + slip.width / 2 + u * math.cos(th) + v * math.sin(th), py + slip.height / 2 - u * math.sin(th) + v * math.cos(th)
esh = Image.merge('RGBA', (*Image.new('RGB', er.size, 'black').split(), er.getchannel('A').point(lambda q: q * .5))).filter(ImageFilter.GaussianBlur(8))
ex, ey = int(cx_ - er.width + 46), int(cy_ - er.height + 30)
im.alpha_composite(esh, (ex + 8, ey + 12)); im.alpha_composite(er, (ex, ey))

C = W / 2; d = ImageDraw.Draw(im)
f1, f2 = F(HAIM, 104), F(HAIM, 84); w1 = d.textlength('שבת', font=f1, direction='rtl'); w2 = d.textlength('מה יהא עליה?', font=f2, direction='rtl')
X = C + (w1 + 40 + w2) / 2
d.text((X, 34), 'שבת', font=f1, fill='white', anchor='ra', direction='rtl')
bb = d.textbbox((X - w1 - 40, 52), 'מה יהא עליה?', font=f2, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 22, bb[1] - 14 + 5), (bb[2] + 20, bb[1] - 14 - 5), (bb[2] + 22, bb[3] + 16 - 5), (bb[0] - 20, bb[3] + 16 + 5)], fill=RED)
d.text((X - w1 - 40, 52), 'מה יהא עליה?', font=f2, fill='white', anchor='ra', direction='rtl')
for name, x, y in (('גולדקנופף', 230, 770), ('יעקב אשר', 860, 770), ('יאיר לפיד', 540, 655)):
    fb = d.textbbox((x, y), name, font=F(HAIM, 40), anchor='mm', direction='rtl')
    d.rounded_rectangle((fb[0] - 18, fb[1] - 12, fb[2] + 18, fb[3] + 12), 12, fill=TEAL)
    d.text((x, y), name, font=F(HAIM, 40), fill='white', anchor='mm', direction='rtl')
im.convert('RGB').save(HERE + '/post-collage.jpg', quality=95); print('ok', py)
