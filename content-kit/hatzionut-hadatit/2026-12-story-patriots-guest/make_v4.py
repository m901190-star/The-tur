"""Smotrich IG story (9:16) v4 - broadcast-promo look for 'הפטריוטים' (Channel 14), tonight 21:50.
Big studio portrait (cutout3.py) over the show's vivid sunburst with zoom energy, tilted lower-third (matches the logo's tilt),
show logo + 3D gold '21:50' side by side. Earlier versions: make_v2.py / make_v3.py."""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920; GOLD, GOLD2, GOLDD, NAVY = (246, 196, 70), (255, 236, 170), (150, 95, 20), (8, 22, 80)
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)
def blank(w=W, h=H): return Image.new('RGBA', (w, h), (0, 0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# ---------- background: the show's sunburst, vivid, zoom-blurred toward the edges, dark floor
CX, CY = 540, 560
im = Image.new('RGBA', (W, H), (20, 60, 215, 255)); d0 = ImageDraw.Draw(im); N = 32
for i in range(N):
    a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
    d0.polygon([(CX, CY), (CX + 3000 * math.cos(a0), CY + 3000 * math.sin(a0)), (CX + 3000 * math.cos(a1), CY + 3000 * math.sin(a1))], fill=((30, 95, 250) if i % 2 else (12, 42, 175)) + (255,))
gr = blank(); gd = ImageDraw.Draw(gr)
for i in range(N):
    a = 2 * math.pi * i / N; gd.line((CX + 200 * math.cos(a), CY + 200 * math.sin(a), CX + 3000 * math.cos(a), CY + 3000 * math.sin(a)), fill=GOLD + (170,), width=5)
im.alpha_composite(gr.filter(ImageFilter.GaussianBlur(1.5)))
# zoom blur: blend progressively scaled copies (energy toward the edges)
acc = np.asarray(im.convert('RGB')).astype(np.float32); z = acc.copy(); n = 1
for k in range(1, 9):
    sc = 1 + .022 * k; t = im.resize((round(W * sc), round(H * sc)), Image.BILINEAR)
    ox, oy = round(CX * sc - CX), round(CY * sc - CY); z += np.asarray(t.crop((ox, oy, ox + W, oy + H)).convert('RGB')).astype(np.float32); n += 1
z /= n; rr = np.clip(np.hypot(xx - CX, yy - CY) / 900, 0, 1)[..., None]
bg = acc * (1 - rr) + z * rr
core = np.exp(-(np.hypot(xx - CX, yy - CY) / 330) ** 2)[..., None]; bg = bg + core * np.array([120, 170, 255]) * .55
floor = np.clip((yy - 1000) / 420, 0, 1)[..., None] ** 1.1; bg = bg * (1 - .86 * floor) + np.array([4, 10, 40]) * .86 * floor
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
# gold sparkle glints + bokeh
def glint(d, x, y, r, a):
    d.polygon([(x, y - r), (x + r * .13, y - r * .13), (x + r, y), (x + r * .13, y + r * .13), (x, y + r), (x - r * .13, y + r * .13), (x - r, y), (x - r * .13, y - r * .13)], fill=(255, 235, 170, a))
rnd = random.Random(2150); sp = blank(); sd = ImageDraw.Draw(sp)
for _ in range(60):
    x, y, r = rnd.uniform(0, W), rnd.uniform(0, 1250), rnd.choice([3, 4, 5, 7, 10, 16])
    sd.ellipse((x - r, y - r, x + r, y + r), fill=(GOLD if rnd.random() < .5 else (170, 210, 255)) + (rnd.randint(60, 160),))
im.alpha_composite(sp.filter(ImageFilter.GaussianBlur(2.5)))
# ---------- Smotrich, big (client's studio portrait)
cut = Image.open(HERE + '/src/smotrich_cut3.png'); s = .86
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS); px, py = round(540 - 810 * s), 80
rgb = np.asarray(cut.convert('RGB')).astype(np.float32) / 255; rgb = np.clip((rgb - .5) * 1.1 + .5, 0, 1)
a = np.asarray(cut.getchannel('A')).astype(np.float32); lay = blank()
lay.alpha_composite(Image.fromarray(np.clip(np.dstack([rgb * 255, a]), 0, 255).astype(np.uint8), 'RGBA'), (px, py))
A = lay.getchannel('A')
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(15)), A).filter(ImageFilter.GaussianBlur(14))
rl = Image.new('RGBA', (W, H), (200, 225, 255, 255)); rl.putalpha(ring); im.alpha_composite(rl)
sh = Image.new('RGBA', (W, H), (0, 0, 20, 255)); sh.putalpha(A.point(lambda v: int(v * .55))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)), (0, 0))
im.alpha_composite(lay)
inner = ImageChops.subtract(A, A.filter(ImageFilter.MinFilter(9))).filter(ImageFilter.GaussianBlur(4))
hl = Image.new('RGBA', (W, H), (225, 238, 255, 255)); hl.putalpha(inner.point(lambda v: int(v * .5))); im.alpha_composite(hl)
# horizontal anamorphic light streak across the shoulders
st = np.exp(-((yy - 985) / 5) ** 2) * np.exp(-((xx - 540) / 520) ** 2) * 255 + np.exp(-((yy - 985) / 26) ** 2) * np.exp(-((xx - 540) / 380) ** 2) * 90
so = Image.new('RGBA', (W, H), (170, 215, 255, 255)); so.putalpha(Image.fromarray(np.clip(st, 0, 255).astype(np.uint8)))
# ---------- tilted lower third (tilt matches the show logo)
ANG = -5.5
L3 = blank(); l3 = ImageDraw.Draw(L3); Y0 = 1000
l3.polygon([(30, Y0 + 40), (1050, Y0 + 40), (1030, Y0 + 190), (50, Y0 + 190)], fill=(255, 255, 255, 255))           # white panel
for i in range(150):
    t = i / 149; c = tuple(int(GOLD2[j] * (1 - t) + GOLD[j] * t) for j in range(3)); l3.line((50 + 20 * (1 - t), Y0 + 40 + i, 1030 + 20 * (1 - t), Y0 + 40 + i), fill=(255, 255, 255, 255))
l3.polygon([(50, Y0 + 190), (1030, Y0 + 190), (1027, Y0 + 204), (53, Y0 + 204)], fill=GOLD + (255,))                  # gold underline
TG = 'יו״ר הציונות הדתית'; tf = F('HaimClassicv2FM-Bold.ttf', 44); tw = l3.textlength(TG, font=tf, direction='rtl')
l3.polygon([(1010 - tw - 56, Y0 - 24), (1010, Y0 - 24), (1004, Y0 + 40), (1004 - tw - 56, Y0 + 40)], fill=NAVY + (255,))  # navy tag, right
l3.polygon([(1010, Y0 - 24), (1024, Y0 - 24), (1018, Y0 + 40), (1004, Y0 + 40)], fill=GOLD + (255,))
l3.text((1004 - 28, Y0 + 8), TG, font=tf, fill=GOLD, anchor='rm', direction='rtl')
nf = F('Heebo-Black.ttf', 122); l3.text((540, Y0 + 117), 'בצלאל סמוטריץ׳', font=nf, fill=NAVY, anchor='mm', direction='rtl')
for k, x in enumerate((60, 92, 124)): l3.polygon([(x - 40, Y0 + 210 + 0), (x - 26, Y0 + 210), (x - 40, Y0 + 250), (x - 54, Y0 + 250)], fill=GOLD + (255 - 70 * k,))
L3 = L3.rotate(ANG, resample=Image.BICUBIC, center=(540, Y0 + 110))
shd = Image.new('RGBA', (W, H), (0, 0, 15, 255)); shd.putalpha(L3.getchannel('A').point(lambda v: int(v * .7)))
im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(18)), (8, 22)); im.alpha_composite(L3); im.alpha_composite(so)
# ---------- 'יתארח בתוכנית' + logo (right) | 'הערב' + 3D 21:50 (left)
d = ImageDraw.Draw(im)
def stext(xy, t, f, fill, anchor, blur=8):
    Lr = blank(); ImageDraw.Draw(Lr).text((xy[0], xy[1] + 5), t, font=f, fill=(0, 0, 0, 220), anchor=anchor, direction='rtl')
    im.alpha_composite(Lr.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')
lg = Image.open(HERE + '/src/patriots_logo.png'); lw = 460; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
LX, LY = W - lw - 40, 1330
stext((LX + lw / 2, 1262), 'יתארח בתוכנית', F('HaimClassicv2FM-Bold.ttf', 56), 'white', 'ma')
g = blank(); g0 = Image.new('RGBA', lg.size, (70, 140, 255, 255)); g0.putalpha(lg.getchannel('A')); g.alpha_composite(g0, (LX, LY))
im.alpha_composite(g.filter(ImageFilter.GaussianBlur(36))); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)))
im.alpha_composite(lg, (LX, LY))
rnd2 = random.Random(5); gl2 = blank(); g2 = ImageDraw.Draw(gl2)
for (x, y, r) in [(LX + 30, LY + 40, 30), (LX + 75, LY + 105, 22), (LX + 455, LY + 330, 26)]: glint(g2, x, y, r, 255)
im.alpha_composite(gl2.filter(ImageFilter.GaussianBlur(4))); im.alpha_composite(gl2)
# time block
TX = 270
stext((TX, 1222), 'הערב', F('Heebo-Black.ttf', 80), 'white', 'ma')
tf = F('Oswald-Medium.ttf', 200); tm = Image.new('L', (W, H), 0); ImageDraw.Draw(tm).text((TX, 1498), '21:50', font=tf, fill=255, anchor='ms')
ext = blank()
for k in range(14, 0, -1):
    e = Image.new('RGBA', (W, H), tuple(int(c * (.55 + .03 * (14 - k))) for c in GOLDD) + (255,)); e.putalpha(tm); ext.alpha_composite(ImageChops.offset(e, k, k))
shx = Image.new('RGBA', (W, H), (0, 0, 0, 255)); shx.putalpha(tm); im.alpha_composite(ImageChops.offset(shx, 22, 26).filter(ImageFilter.GaussianBlur(14)))
im.alpha_composite(ext)
bb = tm.getbbox(); gg = np.zeros((H, W, 3), np.float32); k = np.clip((yy - bb[1]) / (bb[3] - bb[1]), 0, 1)[..., None]
gg[:] = np.where(k < .5, np.array(GOLD2) * (1 - k * 2) + np.array([255, 210, 90]) * k * 2, np.array([255, 210, 90]) * (2 - k * 2) + np.array([220, 140, 30]) * (k * 2 - 1))
T = Image.fromarray(gg.astype(np.uint8)).convert('RGBA'); T.putalpha(tm); im.alpha_composite(T)
edge = ImageChops.subtract(tm, ImageChops.offset(tm, 0, 3)).point(lambda v: int(v * .9)); E = Image.new('RGBA', (W, H), (255, 252, 230, 255)); E.putalpha(edge); im.alpha_composite(E)
# 14 logo + invite under the time
L14 = 96; l14 = Image.open(HERE + '/src/logo14.webp').convert('RGBA').resize((L14, L14), Image.LANCZOS)
pf = F('HaimClassicv2FM-Bold.ttf', 44); pt = 'מוזמנים לצפות'; d = ImageDraw.Draw(im); pw = d.textlength(pt, font=pf, direction='rtl') + 56
gx = int(TX - (pw + 16 + L14) / 2); PY = 1540
d.rounded_rectangle((gx + L14 + 16, PY + 12, gx + L14 + 16 + pw, PY + 84), 36, fill=(255, 255, 255))
d.text((gx + L14 + 16 + pw / 2, PY + 48), pt, font=pf, fill=NAVY, anchor='mm', direction='rtl')
im.alpha_composite(l14, (gx, PY))
print('logo', LY, LY + lg.height, 'pill', PY + 96)
# ---------- finish: vignette + grain
arr = np.asarray(im.convert('RGB')).astype(np.float32)
arr *= (1 - .35 * np.clip(np.hypot((xx - 540) / 780, (yy - 850) / 1200) - .5, 0, 1) ** 1.3)[..., None]
arr += np.random.default_rng(7).normal(0, 4, (H, W, 1))
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(HERE + '/story_v4.jpg', quality=95)
