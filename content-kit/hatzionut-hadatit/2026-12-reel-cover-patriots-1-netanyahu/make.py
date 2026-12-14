"""Reel cover 1080x1920 - Patriots interview reel 1 (Smotrich on Netanyahu + the Likud voters). v2: first-person lines + 14/show logos.
Same structure as the Knesset reel covers (tag / small quote / teal hero boxes / closing quote, grid-safe band 285-1635),
over the Patriots sunburst with the client's studio portrait (story cutout3). Text = exact words from the reel
(vidIQ word-timed transcript, ../2026-12-reels-patriots-interview)."""
import os, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'; SRC = HERE + '/../2026-12-story-patriots-guest/src/'
W, H = 1080, 1920; NIGHT, TEAL, PALE = (8, 18, 52), (80, 146, 153), (190, 215, 240)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = 540, 520; N = 34; rnd = random.Random(14)
im = Image.new('RGBA', (W, H)); d0 = ImageDraw.Draw(im)
for i in range(N):
    a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
    d0.polygon([(CX, CY), (CX + 3000 * math.cos(a0), CY + 3000 * math.sin(a0)), (CX + 3000 * math.cos(a1), CY + 3000 * math.sin(a1))], fill=((28, 92, 248) if i % 2 else (14, 52, 200)) + (255,))
ln = blank(); ld = ImageDraw.Draw(ln)
for i in range(N):
    a = 2 * math.pi * (i + rnd.uniform(-.15, .15)) / N; r0 = rnd.uniform(380, 560)
    ld.line((CX + r0 * math.cos(a), CY + r0 * math.sin(a), CX + 3000 * math.cos(a), CY + 3000 * math.sin(a)), fill=(255, 225, 140, 190), width=rnd.choice([3, 4, 5]))
im.alpha_composite(ln.filter(ImageFilter.GaussianBlur(1.3)))
bg = np.asarray(im.convert('RGB')).astype(np.float32); r = np.hypot(xx - CX, yy - CY)
bg += np.exp(-(r / 400) ** 2)[..., None] * np.array([90, 150, 255]) * .5
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
cut = Image.open(SRC + 'smotrich_cut3.png'); s = .9
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS); px, py = round(540 - 810 * s), 30
lay = blank(); lay.alpha_composite(cut.crop((max(0, -px), 0, cut.width, cut.height)), (max(0, px), py))
lay.putalpha(Image.fromarray((np.asarray(lay.getchannel('A')).astype(np.float32) * np.clip((py + cut.height - 12 - yy) / 160, 0, 1)).astype(np.uint8)))   # soft bottom, no hard crop line
A = lay.getchannel('A')
sh = Image.new('RGBA', (W, H), (0, 5, 40, 255)); sh.putalpha(A.point(lambda v: int(v * .6))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(11)), A).filter(ImageFilter.GaussianBlur(10))
rl = Image.new('RGBA', (W, H), (220, 235, 255, 255)); rl.putalpha(ring.point(lambda v: int(v * .8))); im.alpha_composite(rl); im.alpha_composite(lay)
t = np.clip((yy - 740) / 380, 0, 1) ** 1.1 * 250                                   # night floor under the text (hides the cut-off chest)
fo = Image.new('RGBA', (W, H), NIGHT + (255,)); fo.putalpha(Image.fromarray(t.astype(np.uint8))); im.alpha_composite(fo)
d = ImageDraw.Draw(im); C = W / 2
def text(y, s_, size, fill):
    d.text((C, y), s_, font=F(size), fill=fill, anchor='ma', direction='rtl'); return y + int(size * 1.12)
def boxline(y, s_, size, fill, fg):
    f = F(size); tw = d.textlength(s_, font=f, direction='rtl'); bb = f.getbbox('נכנע', direction='rtl'); h = bb[3] - bb[1] + int(size * .42)
    d.rectangle((C - tw / 2 - 26, y, C + tw / 2 + 26, y + h), fill=fill); d.text((C, y + h / 2 + 2), s_, font=f, fill=fg, anchor='mm', direction='rtl'); return y + h
# client: first person (Smotrich's own 'I' lines), + Channel 14 / show logos
L14 = 130; l14 = Image.open(SRC + 'logo14.webp').convert('RGBA').resize((L14, L14), Image.LANCZOS)
lg = Image.open(SRC + 'patriots_logo.png'); lw = 255; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
LY = 300   # inside the 4:5 grid crop (285-1635)
for img, x, y0 in ((l14, 46, LY + (lg.height - L14) // 2), (lg, W - lw - 22, LY)):
    sd = blank(); s0 = Image.new('RGBA', img.size, (0, 0, 30, 190)); s0.putalpha(img.getchannel('A')); sd.alpha_composite(s0, (x + 5, y0 + 12))
    im.alpha_composite(sd.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(img, (x, y0))
d = ImageDraw.Draw(im)
y = 1000
y = boxline(y, 'לנתניהו:', 54, (255, 255, 255), NIGHT) + 26
y = text(y, '״אני רוצה לשלוח חיזוק גדול...', 56, 'white') + 14
y = boxline(y, 'למנהיג', 104, TEAL, 'white') + 10
y = boxline(y, 'המחנה הלאומי״', 104, TEAL, 'white') + 34
y = text(y, '״אני גם רוצה לפרגן', 50, PALE)
y = text(y, 'לליכודניקים״', 50, PALE)
print('bottom', y)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95)
