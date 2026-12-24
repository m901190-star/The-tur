"""YouTube cover 1280x720 - Smotrich full interview on 'הפטריוטים' (Channel 14). Same language as the approved story
(../2026-12-story-patriots-guest): show sunburst, studio-portrait cutout, red caption boxes + party-teal boxes, Haim font."""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'; SRC = HERE + '/../2026-12-story-patriots-guest/src/'
W, H = 1280, 720; RED, TEAL = (228, 24, 30), (80, 146, 153); HAIM = 'HaimClassicv2FM-Bold.ttf'
def F(s): return ImageFont.truetype(FD + HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = 950, 300; N = 34; rnd = random.Random(14)   # v2: photo right, text left (client convention); v1 in make_v1.py
im = Image.new('RGBA', (W, H)); d0 = ImageDraw.Draw(im)
for i in range(N):
    a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
    d0.polygon([(CX, CY), (CX + 3000 * math.cos(a0), CY + 3000 * math.sin(a0)), (CX + 3000 * math.cos(a1), CY + 3000 * math.sin(a1))], fill=((28, 92, 248) if i % 2 else (14, 52, 200)) + (255,))
ln = blank(); ld = ImageDraw.Draw(ln)
for i in range(N):
    a = 2 * math.pi * (i + rnd.uniform(-.15, .15)) / N; r0 = rnd.uniform(300, 420)
    ld.line((CX + r0 * math.cos(a), CY + r0 * math.sin(a), CX + 3000 * math.cos(a), CY + 3000 * math.sin(a)), fill=(255, 225, 140, 200), width=rnd.choice([2, 3, 4]))
im.alpha_composite(ln.filter(ImageFilter.GaussianBlur(1)))
bg = np.asarray(im.convert('RGB')).astype(np.float32); r = np.hypot(xx - CX, yy - CY)
bg += np.exp(-(r / 330) ** 2)[..., None] * np.array([90, 150, 255]) * .5
bg *= (1 - .4 * np.clip((r - 400) / 900, 0, 1))[..., None]
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
# Smotrich (client's studio portrait), jacket extended to the frame bottom
cut = Image.open(SRC + 'smotrich_cut3.png'); s = .63
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS); px, py = round(CX - 810 * s), round(36 - 150 * s)
strip = cut.crop((0, cut.height - 10, cut.width, cut.height - 3)); eh = max(10, H - (py + cut.height) + 10)
ext = strip.resize((cut.width, eh), Image.BILINEAR)
ext = Image.merge('RGBA', (*ext.convert('RGB').filter(ImageFilter.BoxBlur(8)).split(), ext.getchannel('A')))
body = Image.new('RGBA', (cut.width, cut.height + eh)); body.alpha_composite(ext, (0, cut.height - 10)); body.alpha_composite(cut, (0, 0))
lay = blank(); lay.alpha_composite(body.crop((max(0, -px), max(0, -py), body.width, body.height)), (max(0, px), max(0, py)))
A = lay.getchannel('A')
sh = Image.new('RGBA', (W, H), (0, 5, 40, 255)); sh.putalpha(A.point(lambda v: int(v * .6))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(9)), A).filter(ImageFilter.GaussianBlur(8))
rl = Image.new('RGBA', (W, H), (220, 235, 255, 255)); rl.putalpha(ring.point(lambda v: int(v * .8))); im.alpha_composite(rl); im.alpha_composite(lay)
# logos top-right: show logo + 14
TXC = 330   # text column centre
lg = Image.open(SRC + 'patriots_logo.png'); lw = 300; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
L14 = 92; l14 = Image.open(SRC + 'logo14.webp').convert('RGBA').resize((L14, L14), Image.LANCZOS)
gx = TXC - (lw + 24 + L14) // 2
s2 = blank(); s3 = Image.new('RGBA', lg.size, (0, 0, 30, 200)); s3.putalpha(lg.getchannel('A')); s2.alpha_composite(s3, (gx + L14 + 24 + 5, 24 + 10))
im.alpha_composite(s2.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(lg, (gx + L14 + 24, 24)); im.alpha_composite(l14, (gx, 24 + (lg.height - L14) // 2))
# caption boxes (auto-fit to the column)
def box(y, text, size, fill, maxw=620, padx=24):
    d = ImageDraw.Draw(im)
    while d.textlength(text, font=F(size), direction='rtl') > maxw - 2 * padx: size -= 2
    f = F(size); tw = d.textlength(text, font=f, direction='rtl'); bb = f.getbbox('בצלאל', direction='rtl'); h = bb[3] - bb[1] + int(size * .45)
    x0, x1 = TXC - tw / 2 - padx, TXC + tw / 2 + padx
    shd = blank(); ImageDraw.Draw(shd).rectangle((x0 + 6, y + 9, x1 + 6, y + h + 9), fill=(0, 0, 25, 150)); im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rectangle((x0, y, x1, y + h), fill=fill); d.text((TXC, y + h / 2 + 2), text, font=f, fill='white', anchor='mm', direction='rtl'); return y + h
y = 24 + lg.height + 40
y = box(y, 'יו״ר הציונות הדתית', 44, TEAL, maxw=440)
y = box(y + 4, 'בצלאל סמוטריץ׳', 92, RED)
y = box(y + 10, 'בפטריוטים', 92, RED)
y = box(y + 10, 'הראיון המלא', 54, TEAL, maxw=440)
print('bottom', y)
arr = np.asarray(im.convert('RGB')).astype(np.float32) + np.random.default_rng(7).normal(0, 2.5, (H, W, 1))
Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(HERE + '/cover.jpg', quality=95)
