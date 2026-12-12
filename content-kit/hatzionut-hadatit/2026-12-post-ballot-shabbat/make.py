"""Smotrich IG post (1080x1350): the UTJ ballot slip 'ג / יהדות התורה והשבת' with 'והשבת' being rubbed out.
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
PW, PH = 640, 780
slip = Image.new('RGBA', (PW, PH), PAPER + (255,)); s = ImageDraw.Draw(slip)
s.rectangle((18, 18, PW - 19, PH - 19), outline=(40, 40, 40), width=4)
s.text((PW / 2, 60), 'ג', font=F(HEEBO, 400), fill=(15, 15, 15), anchor='ma')
s.text((PW / 2, 520), 'יהדות התורה', font=F(HEEBO, 78), fill=(15, 15, 15), anchor='ma', direction='rtl')
word = Image.new('L', (PW, PH), 0); ImageDraw.Draw(word).text((PW / 2, 625), 'והשבת', font=F(HEEBO, 96), fill=255, anchor='ma', direction='rtl')
# eraser: rub out the word with streaky partial coverage, right side cleaner than left (erasing in progress)
wb = word.getbbox(); x0, y0, x1, y1 = wb
rub = Image.new('L', (PW, PH), 0); r = ImageDraw.Draw(rub)
for i in range(70):
    cx = random.uniform(x0 - 10, x0 + (x1 - x0) * .55); cy = random.uniform(y0 - 10, y1 + 10)
    ln = random.uniform(25, 60); ang = random.uniform(-.5, .5); wdt = random.randint(16, 30)
    r.line((cx - ln, cy - ln * ang, cx + ln, cy + ln * ang), fill=random.randint(110, 190), width=wdt)
rub = rub.filter(ImageFilter.GaussianBlur(5))
ink = np.asarray(word, np.float32) / 255 * (1 - np.asarray(rub, np.float32) / 255 * .93)
grime = np.asarray(rub.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255 * .10   # grey smear left by the eraser
sa = np.asarray(slip).astype(np.float32)
a = np.clip(ink + grime * (1 - ink), 0, 1)[..., None]
col = np.where(ink[..., None] > grime[..., None], 15, 120)
sa[..., :3] = sa[..., :3] * (1 - a) + col * a
slip = Image.fromarray(sa.astype(np.uint8)); s = ImageDraw.Draw(slip)
for i in range(26):   # eraser crumbs
    cx = random.uniform(x0 - 60, x0 + (x1 - x0) * .6); cy = random.uniform(y1 + 6, y1 + 50); rr = random.uniform(3, 8)
    s.ellipse((cx - rr, cy - rr * .7, cx + rr, cy + rr * .7), fill=(222, 196, 192, 255))
# eraser block resting on the word (pink pencil-top eraser shape, simple)
er = Image.new('RGBA', (260, 120), (0, 0, 0, 0)); e = ImageDraw.Draw(er)
e.rounded_rectangle((0, 10, 150, 110), 26, fill=(226, 140, 140)); e.rectangle((130, 6, 200, 114), fill=(190, 190, 196))
for k in range(3): e.line((145 + k * 18, 8, 145 + k * 18, 112), fill=(150, 150, 158), width=4)
e.rectangle((200, 18, 260, 102), fill=(232, 190, 60))
er = er.transpose(Image.FLIP_LEFT_RIGHT).rotate(30, resample=Image.BICUBIC, expand=True)
tx, ty = x0 + (x1 - x0) * .25, y0 + 40   # eraser tip target (slip coords), drawn on the canvas below

slip = slip.rotate(4, resample=Image.BICUBIC, expand=True)
sh = Image.new('RGBA', slip.size, (0, 0, 0, 0)); sh.putalpha(slip.getchannel('A').point(lambda v: v * .6))
sh = Image.merge('RGBA', (*Image.new('RGB', slip.size, 'black').split(), sh.getchannel('A'))).filter(ImageFilter.GaussianBlur(18))
px, py = (W - slip.width) // 2, H - slip.height - 60
im.alpha_composite(sh, (px + 10, py + 18)); im.alpha_composite(slip, (px, py))
import math
th = math.radians(4); u, v = tx - PW / 2, ty - PH / 2
cx_, cy_ = px + slip.width / 2 + u * math.cos(th) + v * math.sin(th), py + slip.height / 2 - u * math.sin(th) + v * math.cos(th)
esh = Image.merge('RGBA', (*Image.new('RGB', er.size, 'black').split(), er.getchannel('A').point(lambda q: q * .5))).filter(ImageFilter.GaussianBlur(8))
ex, ey = int(cx_ - er.width + 25), int(cy_ - 20)
im.alpha_composite(esh, (ex + 8, ey + 12)); im.alpha_composite(er, (ex, ey))

C = W / 2
d.text((C, 70), 'שבת', font=F(HAIM, 200), fill='white', anchor='ma', direction='rtl')
f = F(HAIM, 96); bb = d.textbbox((C, 300), 'מה יהא עליה?', font=f, anchor='ma', direction='rtl')
d.polygon([(bb[0] - 30, bb[1] - 16 + 6), (bb[2] + 26, bb[1] - 16 - 6), (bb[2] + 30, bb[3] + 20 - 6), (bb[0] - 26, bb[3] + 20 + 6)], fill=RED)
d.text((C, 300), 'מה יהא עליה?', font=f, fill='white', anchor='ma', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', bb[3], py)
