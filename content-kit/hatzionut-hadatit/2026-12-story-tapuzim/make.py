"""Parody of the Yisrael Beytenu '100% לחיילים! 0% למשתמטים!' story: person removed, text -> '100% תפוזים! 0% סוכרים!'.
Top: original background with the person inpainted (cv2 TELEA) and faded into a clean dark gradient; bottom (ballot+logo) kept.
All text re-rendered at 1080x1920 in Rubik Black."""
import os, math, random
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
FONT = KIT + '/fonts/Rubik-Black-hebrew.ttf'; LATIN = KIT + '/fonts/Rubik-Black-latin.ttf'
W, H = 1080, 1920; K = W / 415
ORANGE, RED, WHITE = (246, 128, 18), (214, 35, 44), (255, 255, 255)

src = cv2.imread(HERE + '/src/orig.jpg')
# --- remove the person (orig coords) ---
m = np.zeros(src.shape[:2], np.uint8)
cv2.ellipse(m, (196, 140), (68, 92), 0, 0, 360, 255, -1)
cv2.fillPoly(m, [np.array([(50, 250), (95, 195), (165, 185), (250, 180), (330, 182), (385, 200), (395, 300), (50, 300)])], 255)
b, g, r = [src[:, :, i].astype(int) for i in range(3)]
skin = (r > b + 10) & (r > 60); skin[300:] = False; m[skin] = 255
m = cv2.dilate(m, np.ones((9, 9), np.uint8))
top = cv2.inpaint(src, m, 25, cv2.INPAINT_TELEA)
# clean gradient: per-row colour of the left edge (no text/person there)
col = np.median(src[:, 2:14].astype(np.float32), axis=1)          # (739,3)
grad = np.repeat(col[:, None, :], src.shape[1], axis=1)
yy = np.arange(src.shape[0])[:, None, None].astype(np.float32)
xx = np.arange(src.shape[1])[None, :, None].astype(np.float32)
a_top = np.clip((225 - yy) / 55, 0, 1) * np.clip((xx - 205) / 70, 0, 1)   # keep only the flag (upper right), fade the inpainted area away
a_bot = np.clip((yy - 545) / 4, 0, 1)                                # original bottom (ballot, logo) from 545
red = cv2.dilate(((r > b + 40) & (r > 90)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0  # old banner leftovers
spk = np.zeros_like(red); spk[540:551, :] = True; spk[551:560, 150:] = True; red |= spk
a_bot = a_bot * (~red)[:, :, None]
bg = top * a_top + grad * (1 - a_top)
bg = bg * (1 - a_bot) + src * a_bot
bg = cv2.cvtColor(np.clip(bg, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)
im = Image.fromarray(bg).resize((W, round(739 * K)), Image.LANCZOS).crop((0, 0, W, H))
im = im.filter(ImageFilter.UnsharpMask(2, 60, 2))

# --- Moshe's bust in place of the removed person (src/me_cut.png from cutout.py) ---
me = Image.open(HERE + '/src/me_cut.png'); SC = 0.66
me = me.resize((round(me.width * SC), round(me.height * SC)), Image.LANCZOS)
mx, my = round(540 - 600 * SC), round(115 - 105 * SC)            # face centre -> x 540, hair top -> y 115
al = np.asarray(me.getchannel('A')).astype(np.float32)
yy_ = (np.arange(me.height)[:, None] + my).astype(np.float32)
al *= np.clip((730 - yy_) / 150, 0, 1)                            # fade the chest out into the dark behind the text
xx_ = np.arange(me.width)[None, :].astype(np.float32)
al *= np.clip(xx_ / 60, 0, 1)                                     # soften the photo's cut left edge
me.putalpha(Image.fromarray(al.astype(np.uint8)))
sh = Image.new('RGBA', me.size, (0, 0, 0, 0)); sh.putalpha(Image.fromarray((al * 0.5).astype(np.uint8)))
im.paste(sh.filter(ImageFilter.GaussianBlur(18)), (mx + 10, my + 14), sh.filter(ImageFilter.GaussianBlur(18)))
im.paste(me, (mx, my), me)

def F(s, p=FONT): return ImageFont.truetype(p, s, layout_engine=ImageFont.Layout.RAQM)
def word(txt, h, fill):
    f = F(400, LATIN if txt[0] in '0123456789' else FONT); bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), txt, font=f, anchor='ls', direction='rtl')
    lay = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), 0)
    ImageDraw.Draw(lay).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255, anchor='ls', direction='rtl')
    lay = lay.crop(lay.getbbox()); k = h / lay.height
    lay = lay.resize((round(lay.width * k), round(h)), Image.LANCZOS)
    c = Image.new('RGBA', lay.size, fill + (255,)); c.putalpha(lay); return c

def torn(w, h, fill, seed):
    """Brush/tape banner with jagged ends and slightly ragged long edges."""
    rnd = random.Random(seed); pts = []
    for x in np.linspace(0, w, 40): pts.append((x, rnd.uniform(0, 5)))
    for y in np.linspace(0, h, 9)[1:-1]: pts.append((w - rnd.uniform(0, 26), y))
    for x in np.linspace(w, 0, 40): pts.append((x, h - rnd.uniform(0, 5)))
    for y in np.linspace(h, 0, 9)[1:-1]: pts.append((rnd.uniform(0, 26), y))
    lay = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(pts, fill=fill + (255,)); return lay

def place(layer, cx, cy, angle=0):
    if angle: layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    im.paste(layer, (round(cx - layer.width / 2), round(cy - layer.height / 2)), layer)

def banner(txt, cx, cy, fill, seed, angle):
    t = word(txt, 104, WHITE)
    bang = Image.new('L', (1, 1)); f = F(400, LATIN); bb = ImageDraw.Draw(bang).textbbox((0, 0), '!', font=f, anchor='ls')
    bang = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20)); ImageDraw.Draw(bang).text((10 - bb[0], 10 - bb[1]), '!', font=f, fill=255, anchor='ls')
    bang = bang.crop(bang.getbbox()); k = 104 / bang.height; bang = bang.resize((round(bang.width * k), 104), Image.LANCZOS)
    bc = Image.new('RGBA', bang.size, WHITE + (255,)); bc.putalpha(bang); gap = 14
    bw, bh = t.width + gap + bc.width + 100, 146
    lay = torn(bw, bh, fill, seed); x0 = (bw - (t.width + gap + bc.width)) // 2; y0 = (bh - 104) // 2
    lay.paste(bc, (x0, y0), bc); lay.paste(t, (x0 + bc.width + gap, y0), t)
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel('A').point(lambda v: v * 0.45))
    place(sh.filter(ImageFilter.GaussianBlur(10)), cx + 6, cy + 10, angle); place(lay, cx, cy, angle)

CX = 540
place(word('100%', 150, WHITE), CX, 700)
banner('תפוזים', CX, 878, ORANGE, 3, 3)
place(word('0%', 170, RED), CX, 1060)
banner('סוכרים', CX, 1240, RED, 7, 2.5)
im.save(HERE + '/story.jpg', quality=94)
print('ok')

# --- ballot: replace the ל with a drawn orange ---
def orange_icon(R):
    s = 4; n = R * 2 * s + 80 * s; lay = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    c = n // 2; r = R * s
    d.ellipse((c - r, c - r + 10 * s, c + r, c + r + 10 * s), fill=(226, 104, 10, 255))           # body
    d.ellipse((c - r * .86, c - r * .80 + 10 * s, c + r * .70, c + r * .74 + 10 * s), fill=(247, 140, 26, 255))
    d.ellipse((c - r * .55, c - r * .55 + 10 * s, c - r * .05, c - r * .15 + 10 * s), fill=(255, 196, 110, 255))  # highlight
    rnd = random.Random(5)
    for _ in range(70):                                                                             # peel dimples
        a_ = rnd.uniform(0, 6.283); q = r * math.sqrt(rnd.uniform(0, .8)); x, y = c + q * math.cos(a_), c + 10 * s + q * math.sin(a_)
        d.ellipse((x - 2 * s, y - 2 * s, x + 2 * s, y + 2 * s), fill=(214, 96, 8, 255))
    d.line((c, c - r + 14 * s, c + 3 * s, c - r - 4 * s), fill=(92, 64, 30, 255), width=5 * s)       # stem
    d.polygon([(c + 2 * s, c - r - 2 * s), (c + r * .55, c - r * 1.15), (c + r * .95, c - r * .8),
               (c + r * .45, c - r * .7)], fill=(46, 140, 52, 255))                                  # leaf
    d.line((c + 2 * s, c - r - 2 * s, c + r * .9, c - r * .82), fill=(30, 105, 40, 255), width=2 * s)
    return lay.resize((n // s, n // s), Image.LANCZOS)

arr = np.asarray(im).copy()
box = (arr[1470:1625, 205:285].mean(2) < 150).astype(np.uint8)
n_, lab_, st_, _ = cv2.connectedComponentsWithStats(box); big = 1 + np.argmax(st_[1:, 4])   # the ל glyph only
lam = np.zeros(arr.shape[:2], np.uint8); lam[1470:1625, 205:285][lab_ == big] = 255
lam = cv2.dilate(lam, np.ones((7, 7), np.uint8))
im = Image.fromarray(cv2.inpaint(arr, lam, 9, cv2.INPAINT_TELEA))
place(orange_icon(48).rotate(-13.6, resample=Image.BICUBIC, expand=True), 248, 1550)
im.save(HERE + '/story.jpg', quality=94)
print('ballot ok')

# --- logo + ballot wording -> 'תפוזים בביתנו' ---
arr = np.asarray(im).copy()
mk = np.zeros(arr.shape[:2], np.uint8)
band = np.zeros_like(mk); cv2.fillPoly(band, [cv2.boxPoints(((200, 1676), (170, 72), 13.6)).astype(np.int32)], 1)
mk[(band > 0) & (arr.mean(2) < 160)] = 255                                                       # ballot small print (dark)
mk = cv2.dilate(mk, np.ones((7, 7), np.uint8))
arr = cv2.inpaint(arr, mk, 7, cv2.INPAINT_TELEA)
# logo words: rebuild rows 1586..1676 by interpolating the clean background on both sides
x0, x1 = 352, 700; L = arr[1586:1676, x0 - 6:x0].mean(1); Rr = arr[1586:1676, x1:x1 + 6].mean(1)
t = np.linspace(0, 1, x1 - x0)[None, :, None]
arr[1586:1676, x0:x1] = (L[:, None, :] * (1 - t) + Rr[:, None, :] * t).astype(np.uint8)
im = Image.fromarray(arr)
def fit(txt, font, w, h, fill):
    f = ImageFont.truetype(font, 300, layout_engine=ImageFont.Layout.RAQM)
    bb = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox((0, 0), txt, font=f, anchor='ls', direction='rtl')
    lay = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20)); ImageDraw.Draw(lay).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255, anchor='ls', direction='rtl')
    lay = lay.crop(lay.getbbox()); k = min(w / lay.width, h / lay.height)
    lay = lay.resize((round(lay.width * k), round(lay.height * k)), Image.LANCZOS)
    c = Image.new('RGBA', lay.size, fill + (255,)); c.putalpha(lay); return c
place(fit('תפוזים בביתנו', FONT, 300, 64, WHITE), 526, 1626)
place(fit('תפוזים בביתנו', '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 120, 26, (25, 25, 25)).rotate(-13.6, resample=Image.BICUBIC, expand=True), 205, 1670)
im.save(HERE + '/story.jpg', quality=94)
print('text ok')

# --- roof: turquoise (left slope) -> orange ---
arr = np.asarray(im).astype(np.float32)
reg = arr[1545:1595, 365:700]; Gc, Bc = reg[:, :, 1], reg[:, :, 2]
cy = (Gc > 60) & (Gc > 0.72 * Bc); cy[:, 512 - 365:] = False             # left slope only (apex at x~511)
ys, xs = np.nonzero(cy); print('turq x', xs.min() + 365, xs.max() + 365)
w = np.clip((Gc - 30) / 170, 0, 1) * cy
bgc = np.array([10, 20, 40], np.float32)
a_ = np.clip(w * 1.15, 0, 1)[..., None]
reg[:] = np.where(cy[..., None], bgc * (1 - a_) + np.array(ORANGE, np.float32) * a_, reg)
im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
im.save(HERE + '/story.jpg', quality=94)
print('roof ok')
