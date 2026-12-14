"""Smotrich IG story (9:16) v5 - in the Channel 14 'הפטריוטים' promo language (client's reference): the show's blue sunburst,
big cutout (studio portrait, cutout3.py) whose jacket runs to the frame bottom, 14 logo top-left, show logo top-right,
stacked red caption boxes, time line. Earlier versions: make_v2..v4.py."""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920; GOLD, RED, NAVY = (246, 196, 70), (228, 24, 30), (10, 24, 86)
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# --- sunburst from behind the head (the show's look)
CX, CY = 540, 760; N = 34
im = Image.new('RGBA', (W, H)); d0 = ImageDraw.Draw(im)
for i in range(N):
    a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
    d0.polygon([(CX, CY), (CX + 3000 * math.cos(a0), CY + 3000 * math.sin(a0)), (CX + 3000 * math.cos(a1), CY + 3000 * math.sin(a1))], fill=((28, 92, 248) if i % 2 else (14, 52, 200)) + (255,))
ln = blank(); ld = ImageDraw.Draw(ln); rnd = random.Random(14)
for i in range(N):
    a = 2 * math.pi * (i + rnd.uniform(-.15, .15)) / N; r0 = rnd.uniform(380, 600)
    ld.line((CX + r0 * math.cos(a), CY + r0 * math.sin(a), CX + 3000 * math.cos(a), CY + 3000 * math.sin(a)), fill=(255, 225, 140, 200), width=rnd.choice([3, 4, 6]))
im.alpha_composite(ln.filter(ImageFilter.GaussianBlur(1.3)))
bg = np.asarray(im.convert('RGB')).astype(np.float32); r = np.hypot(xx - CX, yy - CY)
bg += np.exp(-(r / 420) ** 2)[..., None] * np.array([90, 150, 255]) * .5
bg *= (1 - .45 * np.clip((r - 500) / 900, 0, 1))[..., None]
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
st = blank(); sd = ImageDraw.Draw(st)
for _ in range(30):
    x, y, rr = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(7, 15)
    for rot in (90, 270): sd.polygon([(x + rr * math.cos(math.radians(rot + k * 120)), y - rr * math.sin(math.radians(rot + k * 120))) for k in range(3)], fill=(200, 215, 255, 120))
im.alpha_composite(st)
# --- Smotrich: big, jacket extended to the bottom (stretch of the last rows of the cutout)
cut = Image.open(HERE + '/src/smotrich_cut3.png'); s = .95
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS); px, py = round(540 - 810 * s), 258
strip = cut.crop((0, cut.height - 14, cut.width, cut.height - 4))
ext_h = H - (py + cut.height) + 10; ext = strip.resize((cut.width, ext_h), Image.BILINEAR)
e = np.asarray(ext).astype(np.float32); e[..., :3] *= np.linspace(1, .45, ext_h)[:, None, None]; ext = Image.fromarray(e.astype(np.uint8), 'RGBA')
ext = Image.merge('RGBA', (*ext.convert('RGB').filter(ImageFilter.BoxBlur(10)).split(), ext.getchannel('A')))   # soften stretched shirt/tie streaks
body = Image.new('RGBA', (cut.width, cut.height + ext_h - 10)); body.alpha_composite(ext, (0, cut.height - 10)); body.alpha_composite(cut, (0, 0))
lay = blank(); lay.alpha_composite(body, (px, py)) if px >= 0 else lay.alpha_composite(body.crop((-px, 0, body.width, body.height)), (0, py))
A = lay.getchannel('A')
sh = Image.new('RGBA', (W, H), (0, 5, 40, 255)); sh.putalpha(A.point(lambda v: int(v * .6))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)), (0, 0))
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(11)), A).filter(ImageFilter.GaussianBlur(10))
rl = Image.new('RGBA', (W, H), (220, 235, 255, 255)); rl.putalpha(ring.point(lambda v: int(v * .8))); im.alpha_composite(rl)
im.alpha_composite(lay)
fl = np.clip((yy - 1480) / 440, 0, 1) * 200; fo = Image.new('RGBA', (W, H), (4, 12, 48, 255)); fo.putalpha(Image.fromarray(fl.astype(np.uint8))); im.alpha_composite(fo)
# --- logos: 14 top-left, show logo top-right
L14 = 150; l14 = Image.open(HERE + '/src/logo14.webp').convert('RGBA').resize((L14, L14), Image.LANCZOS)
s1 = blank(); s0 = Image.new('RGBA', l14.size, (0, 0, 0, 170)); s0.putalpha(l14.getchannel('A')); s1.alpha_composite(s0, (64, 222))
im.alpha_composite(s1.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(l14, (60, 214))
lg = Image.open(HERE + '/src/patriots_logo.png'); lw = 400; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
s2 = blank(); s3 = Image.new('RGBA', lg.size, (0, 0, 30, 200)); s3.putalpha(lg.getchannel('A')); s2.alpha_composite(s3, (W - lw - 50 + 6, 178 + 14))
im.alpha_composite(s2.filter(ImageFilter.GaussianBlur(12))); im.alpha_composite(lg, (W - lw - 50, 178))
# --- stacked caption boxes
def box(y, text, font, fill, fg, padx=34, h=None):
    dd = ImageDraw.Draw(im); tw = dd.textlength(text, font=font, direction='rtl'); bb = font.getbbox('בצלאל', direction='rtl'); th = bb[3] - bb[1]
    h = h or th + 46; x0 = (W - tw) / 2 - padx; x1 = (W + tw) / 2 + padx
    shd = blank(); ImageDraw.Draw(shd).rectangle((x0 + 8, y + 12, x1 + 8, y + h + 12), fill=(0, 0, 25, 150)); im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(10)))
    dd = ImageDraw.Draw(im); dd.rectangle((x0, y, x1, y + h), fill=fill)
    dd.text((W / 2, y + h / 2 + 2), text, font=font, fill=fg, anchor='mm', direction='rtl'); return y + h
y = box(1262, 'יו״ר הציונות הדתית', F('HaimClassicv2FM-Bold.ttf', 50), NAVY, GOLD, padx=26)
y = box(y + 4, 'בצלאל סמוטריץ׳', F('Heebo-Black.ttf', 112), RED, 'white')
y = box(y + 14, 'יתארח בפטריוטים', F('Heebo-Black.ttf', 104), RED, 'white')
# time line
tf = F('Heebo-Black.ttf', 72); tt = 'הערב ב-21:50'
L = blank(); ImageDraw.Draw(L).text((W / 2, y + 36 + 4), tt, font=tf, fill=(0, 0, 0, 230), anchor='ma', direction='rtl'); im.alpha_composite(L.filter(ImageFilter.GaussianBlur(7)))
ImageDraw.Draw(im).text((W / 2, y + 36), tt, font=tf, fill='white', anchor='ma', direction='rtl')
print('time line top', y + 36)
arr = np.asarray(im.convert('RGB')).astype(np.float32) + np.random.default_rng(7).normal(0, 3, (H, W, 1))
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(HERE + '/story.jpg', quality=95)
