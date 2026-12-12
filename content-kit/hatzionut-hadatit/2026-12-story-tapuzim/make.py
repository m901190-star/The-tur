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
