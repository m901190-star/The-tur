"""Smotrich IG story (9:16) v3 - 'designer' promo for his guest spot on 'הפטריוטים' (Channel 14), tonight 21:50.
Cinematic navy/electric-blue scene, gold hexagram halo behind him, rim light, the show logo cut from the client's key art
(logo_extract.py), Channel 14 logo, time as the hero element. v2 kept in make_v2.py."""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920; GOLD, GOLD2, ICE = (246, 196, 70), (255, 232, 160), (150, 195, 255)
def F(name, s): return ImageFont.truetype(FD + name, s, layout_engine=ImageFont.Layout.RAQM)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# --- background: deep navy, electric-blue core glow behind the head, soft volumetric rays (the show's sunburst, muted)
CX, CY = 540, 470
base = np.zeros((H, W, 3), np.float32)
t = yy / H; base[:] = (np.array([8, 18, 66]) * (1 - t)[..., None] + np.array([3, 7, 28]) * t[..., None])
r = np.hypot(xx - CX, (yy - CY) * .85); glow = np.exp(-(r / 520) ** 2)[..., None]
base = base + glow * np.array([20, 80, 235]) * .95 + np.exp(-(r / 190) ** 2)[..., None] * np.array([60, 120, 255]) * .5
im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
rays = blank(); rd = ImageDraw.Draw(rays); N = 30
for i in range(0, N, 2):
    a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
    rd.polygon([(CX, CY), (CX + 2600 * math.cos(a0), CY + 2600 * math.sin(a0)), (CX + 2600 * math.cos(a1), CY + 2600 * math.sin(a1))], fill=(90, 150, 255, 255))
ra = np.asarray(rays.getchannel('A')).astype(np.float32) * .16 * np.clip(1 - r / 1300, 0, 1)
rays.putalpha(Image.fromarray(ra.astype(np.uint8))); im.alpha_composite(rays.filter(ImageFilter.GaussianBlur(6)))
# bokeh / dust
rnd = random.Random(2150); bk = blank(); bd = ImageDraw.Draw(bk)
for _ in range(70):
    x, y, rr = rnd.uniform(0, W), rnd.uniform(0, 1500), rnd.choice([3, 4, 6, 9, 14, 22])
    c = GOLD if rnd.random() < .45 else ICE; bd.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (rnd.randint(40, 120),))
im.alpha_composite(bk.filter(ImageFilter.GaussianBlur(3)))
# gold hexagram halo behind the head (nod to the show's star)
im0 = im.copy()
def hexagram(d, cx, cy, R, rot, **kw):
    for k in (0, 1):
        pts = [(cx + R * math.cos(math.radians(rot + 180 * k + 120 * j - 90)), cy + R * math.sin(math.radians(rot + 180 * k + 120 * j - 90))) for j in range(3)]
        d.polygon(pts, **kw)
SR, SY = 455, 470
st = blank(); hexagram(ImageDraw.Draw(st), CX, SY, SR, 0, outline=GOLD + (255,), width=6)
stg = blank(); hexagram(ImageDraw.Draw(stg), CX, SY, SR, 0, outline=(255, 200, 90, 255), width=26)
im.alpha_composite(stg.filter(ImageFilter.GaussianBlur(26)))
# gold gradient on the stroke
sa = st.getchannel('A'); grad = np.zeros((H, W, 3), np.float32); k = np.clip((yy - (SY - SR)) / (2 * SR), 0, 1)[..., None]
grad[:] = np.array(GOLD2) * (1 - k) + np.array([200, 140, 40]) * k
gs = Image.fromarray(grad.astype(np.uint8)).convert('RGBA'); gs.putalpha(sa); im.alpha_composite(gs)
st2 = blank(); hexagram(ImageDraw.Draw(st2), CX, SY, SR + 46, 0, outline=GOLD + (90,), width=2); im.alpha_composite(st2)
im = Image.composite(im, im0, Image.fromarray((np.clip((800 - yy) / 140, 0, 1) * 255).astype(np.uint8)))
# --- Smotrich (client's 3rd photo, cutout3.py): graded, rim light, faded at the chest
cut = Image.open(HERE + '/src/smotrich_cut3.png'); s = .68   # client's 3rd photo (cutout3.py)
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS); px, py = round(545 - 810 * s), 105
rgb = np.asarray(cut.convert('RGB')).astype(np.float32) / 255
rgb = np.clip((rgb - .5) * 1.12 + .5, 0, 1); lum = rgb.mean(2, keepdims=True)
rgb = rgb + (1 - lum) ** 2 * np.array([-.03, 0, .06]) * .8                       # cool shadows, skin kept
a = np.asarray(cut.getchannel('A')).astype(np.float32)
cy_ = np.arange(cut.height)[:, None]; cx_ = np.arange(cut.width)[None, :]
fade = np.clip((890 - py - cy_) / 160, 0, 1)
fade = np.maximum(fade, np.clip((720 - py - cy_) / 1, 0, 1) * 0)                  # head/shoulders untouched
a = a * fade
cut = Image.fromarray(np.clip(np.dstack([rgb * 255, a]), 0, 255).astype(np.uint8), 'RGBA')   # clip: dark hair went <0 and wrapped to red
lay = blank(); lay.alpha_composite(cut, (px, py))
A = lay.getchannel('A'); rim = A.filter(ImageFilter.MaxFilter(9)); rim = ImageChops.subtract(rim, A.filter(ImageFilter.MinFilter(3)))
rim = rim.filter(ImageFilter.GaussianBlur(10)); rl = Image.new('RGBA', (W, H), (170, 210, 255, 255)); rl.putalpha(rim.point(lambda v: int(v * .75)))
im.alpha_composite(rl)
im.alpha_composite(lay)
# edge highlight inside the silhouette (top-light from the halo)
inner = ImageChops.subtract(A, A.filter(ImageFilter.MinFilter(7))).filter(ImageFilter.GaussianBlur(3))
ia = np.asarray(inner).astype(np.float32) * np.clip((700 - yy) / 400, 0, 1) * .45
hl = Image.new('RGBA', (W, H), (215, 230, 255, 255)); hl.putalpha(Image.fromarray(ia.astype(np.uint8))); im.alpha_composite(hl)
# dark floor for the type
fl = np.clip((yy - 720) / 300, 0, 1) ** 1.3 * 235
flo = Image.new('RGBA', (W, H), (4, 9, 34, 255)); flo.putalpha(Image.fromarray(fl.astype(np.uint8))); im.alpha_composite(flo)
# --- type
d = ImageDraw.Draw(im)
def shadow_text(xy, txt, font, fill, anchor='ma', blur=10, off=(0, 6), sh=(0, 0, 0, 190)):
    L = blank(); ImageDraw.Draw(L).text((xy[0] + off[0], xy[1] + off[1]), txt, font=font, fill=sh, anchor=anchor, direction='rtl')
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur))); ImageDraw.Draw(im).text(xy, txt, font=font, fill=fill, anchor=anchor, direction='rtl')
def grad_text(xy, txt, font, c1, c2, anchor='ma'):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text(xy, txt, font=font, fill=255, anchor=anchor, direction='rtl')
    bb = m.getbbox(); g = np.zeros((H, W, 3), np.float32); k = np.clip((yy - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[..., None]
    g[:] = np.array(c1) * (1 - k) + np.array(c2) * k; L = Image.fromarray(g.astype(np.uint8)).convert('RGBA'); L.putalpha(m)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 255)); sh.putalpha(m.point(lambda v: int(v * .8))); sh = sh.filter(ImageFilter.GaussianBlur(12))
    im.alpha_composite(sh, (0, 8)); im.alpha_composite(L); return bb
# eyebrow with hairlines
ef = F('HaimClassicv2FM-Bold.ttf', 46); et = 'יו״ר הציונות הדתית'; ew = d.textlength(et, font=ef, direction='rtl'); EY = 840
shadow_text((540, EY), et, ef, GOLD, blur=6, off=(0, 3))
HL = blank(); hl_ = ImageDraw.Draw(HL)
for sgn in (-1, 1):
    x0 = 540 + sgn * (ew / 2 + 26); x1 = 540 + sgn * (ew / 2 + 150)
    for i in range(124):
        tt = i / 123; xa = x0 + (x1 - x0) * tt; hl_.line((xa, EY + 29, xa + 1, EY + 29), fill=GOLD + (int(255 * (1 - tt)),), width=3)
im.alpha_composite(HL)
nb = grad_text((540, 877), 'בצלאל סמוטריץ׳', F('Heebo-Black.ttf', 128), (255, 255, 255), (190, 210, 255))
shadow_text((540, nb[3] + 26), 'יתארח בתוכנית', F('HaimClassicv2FM-Bold.ttf', 62), (225, 235, 255), blur=8)
# show logo (cut from the client's key art) with glow
lg = Image.open(HERE + '/src/patriots_logo.png'); lw = 500; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
LY = nb[3] + 104; lx = (W - lw) // 2
gl = blank(); g0 = Image.new('RGBA', lg.size, (60, 130, 255, 255)); g0.putalpha(lg.getchannel('A')); gl.alpha_composite(g0, (lx, LY))
im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(40))); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14)))
sh = blank(); s0 = Image.new('RGBA', lg.size, (0, 0, 0, 200)); s0.putalpha(lg.getchannel('A').point(lambda v: int(v * .8))); sh.alpha_composite(s0, (lx + 6, LY + 18))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(lg, (lx, LY))
# --- time bar: glass panel  [ 14 | 21:50 | מוזמנים לצפות / הערב ]
BY = LY + lg.height + 30; BH = 140; BX0, BX1 = 90, 990
pan = blank(); pd = ImageDraw.Draw(pan)
pd.rounded_rectangle((BX0, BY, BX1, BY + BH), 34, fill=(20, 45, 130, 150), outline=GOLD + (200,), width=3)
pg = blank(); ImageDraw.Draw(pg).rounded_rectangle((BX0, BY, BX1, BY + BH), 34, outline=GOLD + (255,), width=8)
im.alpha_composite(pg.filter(ImageFilter.GaussianBlur(10))); 
hi = blank(); ImageDraw.Draw(hi).rounded_rectangle((BX0 + 6, BY + 6, BX1 - 6, BY + BH * .48), 30, fill=(255, 255, 255, 22)); pan.alpha_composite(hi)
im.alpha_composite(pan); d = ImageDraw.Draw(im)
# right: text
rx = BX1 - 44
d.text((rx, BY + 24), 'מוזמנים לצפות', font=F('HaimClassicv2FM-Bold.ttf', 40), fill=(200, 215, 255), anchor='ra', direction='rtl')
d.text((rx, BY + 66), 'הערב', font=F('Heebo-Black.ttf', 66), fill='white', anchor='ra', direction='rtl')
dv = rx - max(d.textlength('מוזמנים לצפות', font=F('HaimClassicv2FM-Bold.ttf', 40), direction='rtl'), d.textlength('הערב', font=F('Heebo-Black.ttf', 66), direction='rtl')) - 40
d.line((dv, BY + 28, dv, BY + BH - 28), fill=GOLD + (220,), width=3)
# time (Oswald, gold gradient), centred between divider and logo
L14 = 112; lgx = BX0 + 26; tf = F('Oswald-Medium.ttf', 112)
tm = Image.new('L', (W, H), 0); tc = (dv + lgx + L14) / 2; ImageDraw.Draw(tm).text((tc, BY + BH / 2 + 4), '21:50', font=tf, fill=255, anchor='mm')
bb = tm.getbbox(); g = np.zeros((H, W, 3), np.float32); k = np.clip((yy - bb[1]) / (bb[3] - bb[1]), 0, 1)[..., None]
g[:] = np.array(GOLD2) * (1 - k) + np.array([222, 150, 40]) * k; T = Image.fromarray(g.astype(np.uint8)).convert('RGBA'); T.putalpha(tm)
tg = Image.new('RGBA', (W, H), (255, 190, 70, 255)); tg.putalpha(tm.point(lambda v: v // 2)); im.alpha_composite(tg.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(T)
l14 = Image.open(HERE + '/src/logo14.webp').convert('RGBA').resize((L14, L14), Image.LANCZOS)
lsh = blank(); s1 = Image.new('RGBA', l14.size, (0, 0, 0, 160)); s1.putalpha(l14.getchannel('A')); lsh.alpha_composite(s1, (lgx + 3, BY + (BH - L14) // 2 + 6))
im.alpha_composite(lsh.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(l14, (lgx, BY + (BH - L14) // 2))
print('bar', BY, BY + BH, 'logo', LY, LY + lg.height)
# --- finish: gold light leak top-left, vignette, grain
lk = np.exp(-(np.hypot(xx - 40, yy - 120) / 420) ** 2) * 70
lo = Image.new('RGBA', (W, H), (255, 170, 60, 255)); lo.putalpha(Image.fromarray(lk.astype(np.uint8))); im = Image.alpha_composite(im, lo)
arr = np.asarray(im.convert('RGB')).astype(np.float32)
vig = 1 - .38 * np.clip(np.hypot((xx - 540) / 760, (yy - 900) / 1250) - .45, 0, 1) ** 1.4
arr *= vig[..., None]; arr += np.random.default_rng(7).normal(0, 4.5, (H, W, 1))
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(HERE + '/story_v3.jpg', quality=95)
