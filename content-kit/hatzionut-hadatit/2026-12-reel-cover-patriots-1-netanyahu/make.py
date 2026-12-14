"""Reel cover 1080x1920 - Patriots interview reel 1 (Smotrich on Netanyahu + the Likud voters). v3: back to the v1 text (client), red marker on 'לא נכנע', Likud line completed, 14/show logos.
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
RED = (200, 32, 40)
def segline(y, segs, size, fg='white'):   # one line of joined boxes, segments listed right-to-left (RTL), each its own fill
    f = F(size); ws = [d.textlength(t_, font=f, direction='rtl') for t_, _ in segs]; sp = d.textlength(' ', font=f)
    bb = f.getbbox('נכנע', direction='rtl'); h = bb[3] - bb[1] + int(size * .42); pad = 26
    tot = sum(ws) + sp * (len(segs) - 1) + 2 * pad; x = C + tot / 2
    for k, ((t_, fill), w) in enumerate(zip(segs, ws)):
        x0 = x - w - (pad if k == 0 else sp / 2) - (pad if k == len(segs) - 1 else sp / 2)
        d.rectangle((x0, y, x, y + h), fill=fill)
        cx = x - (pad if k == 0 else sp / 2) - w / 2; d.text((cx, y + h / 2 + 2), t_, font=f, fill=fg, anchor='mm', direction='rtl'); x = x0
    return y + h
# client: ONE size for the whole text block; red on 'שלא נכנע', white highlight on 'הליכודניקים'. Own wording, no quote marks.
WHITE = (255, 255, 255)
LINES = [[('נתניהו הוא איש ברזל', TEAL)],
         [('עם יכולת עמידה', TEAL), ('שלא נכנע', RED)],
         ]
SUB = [[('הליכודניקים הוכיחו פעם אחר פעם', WHITE)],    # client: sub-headline smaller, all on white like 'הליכודניקים'
       [('את החושים הפוליטיים המחודדים', WHITE)]]
def lw_(segs, sz):
    f = F(sz); return sum(d.textlength(t_, font=f, direction='rtl') for t_, _ in segs) + d.textlength(' ', font=f) * (len(segs) - 1) + 52
def segline2(y, segs, size):   # like segline, but navy text on white segments
    f = F(size); ws = [d.textlength(t_, font=f, direction='rtl') for t_, _ in segs]; sp = d.textlength(' ', font=f)
    bb = f.getbbox('נכנע', direction='rtl'); h = bb[3] - bb[1] + int(size * .42); pad = 26
    x = C + (sum(ws) + sp * (len(segs) - 1) + 2 * pad) / 2
    for k, ((t_, fill), w) in enumerate(zip(segs, ws)):
        x0 = x - w - (pad if k == 0 else sp / 2) - (pad if k == len(segs) - 1 else sp / 2)
        d.rectangle((x0, y, x, y + h), fill=fill)
        d.text((x - (pad if k == 0 else sp / 2) - w / 2, y + h / 2 + 2), t_, font=f, fill=NIGHT if fill == WHITE else 'white', anchor='mm', direction='rtl'); x = x0
    return y + h
SZ = 96
while max(lw_(l, SZ) for l in LINES) > 1000: SZ -= 2
SB = 64
while max(lw_(l, SB) for l in SUB) > 940: SB -= 2
y = 970
for l in LINES: y = segline2(y, l, SZ) + 8
y += 34
for l in SUB: y = segline2(y, l, SB) + 6
print('size', SZ, SB)
print('bottom', y)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95)
