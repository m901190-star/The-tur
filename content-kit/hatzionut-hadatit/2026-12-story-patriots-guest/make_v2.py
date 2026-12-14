"""Smotrich IG story (9:16) v2: guest on 'הפטריוטים' (Channel 14). Client: no party backdrop -> Smotrich cut out (cutout.py)
over the show's own blue sunburst; show key art (src/patriots.jpg) + Channel 14 logo (src/logo14.webp) supplied by the client."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__))
KB = HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920; NAVY, GOLD, RED14 = (10, 24, 90), (246, 196, 70), (226, 8, 20)
def F(s): return ImageFont.truetype(KB, s, layout_engine=ImageFont.Layout.RAQM)
art = Image.open(HERE + '/src/patriots.jpg').convert('RGB')
# background: the show's look (blue sunburst, gold rays, small stars), drawn clean - the art's own logo stays only in the card
import math, random
CX, CY = W / 2, 520; im = Image.new('RGBA', (W, H), (18, 52, 190, 255)); d0 = ImageDraw.Draw(im); N = 28
for i in range(N):
    a0, a1 = 2 * math.pi * i / N, 2 * math.pi * (i + 1) / N
    col = (22, 70, 225) if i % 2 else (14, 40, 160)
    d0.polygon([(CX, CY), (CX + 3000 * math.cos(a0), CY + 3000 * math.sin(a0)), (CX + 3000 * math.cos(a1), CY + 3000 * math.sin(a1))], fill=col + (255,))
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
for i in range(N):
    a = 2 * math.pi * i / N; gd.line((CX + 260 * math.cos(a), CY + 260 * math.sin(a), CX + 3000 * math.cos(a), CY + 3000 * math.sin(a)), fill=GOLD + (150,), width=4)
im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(1.2)))
rnd = random.Random(14); st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sdd = ImageDraw.Draw(st)
for _ in range(26):
    x, y, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(8, 16)
    for rot in (90, 270): sdd.polygon([(x + r * math.cos(math.radians(rot + k * 120)), y - r * math.sin(math.radians(rot + k * 120))) for k in range(3)], fill=(190, 200, 255, 110))
im.alpha_composite(st)
vg = Image.new('RGBA', (W, H), (0, 0, 0, 0)); vd = ImageDraw.Draw(vg)
for y in range(H): vd.line((0, y, W, y), fill=NAVY + (int(200 * min(1, max(0, (y - 650) / 450)) ** 1.2),))
im.alpha_composite(vg)
# Smotrich
cut = Image.open(HERE + '/src/smotrich_cut2.png'); s = 800 / cut.width   # client's 2nd photo (cutout2.py)
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
al = np.asarray(cut.getchannel('A')).astype(np.float32); yy = np.arange(cut.height)[:, None]
xx = np.arange(cut.width)[None, :]; fx = 605 * s
al *= np.clip((640 - yy) / 170, 0, 1) * np.clip((1 - np.hypot((xx - fx) / 520, (yy - 300) / 600)) / .3, 0, 1)   # mic below ~560 faded out   # soft oval: no hard shoulder/mic edges
cut.putalpha(Image.fromarray(al.astype(np.uint8)))
cx = round(W / 2 - 605 * s); im.alpha_composite(cut, (cx, 95))
d = ImageDraw.Draw(im); R = W // 2
def ctext(t, y, size, col='white'):
    f = F(size); d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0, 200), anchor='ma', direction='rtl'); d.text((R, y), t, font=f, fill=col, anchor='ma', direction='rtl')
ctext('יו״ר הציונות הדתית', 760, 50, GOLD)
ctext('בצלאל סמוטריץ׳', 822, 118)
ctext('יתארח בתוכנית', 960, 74)
# show key art card
card = art.crop((290, 360, 1790, 1170)); cw = 940; card = card.resize((cw, round(card.height * cw / card.width)), Image.LANCZOS)
m = Image.new('L', card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *card.size), 34, fill=255); card.putalpha(m)
cy = 1075; frame = Image.new('RGBA', (cw + 16, card.height + 16), (0, 0, 0, 0)); ImageDraw.Draw(frame).rounded_rectangle((0, 0, cw + 15, card.height + 15), 40, fill=GOLD + (255,))
shd = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(shd).rounded_rectangle(((W - cw) // 2 - 8 + 10, cy - 8 + 16, (W + cw) // 2 + 8 + 10, cy + card.height + 8 + 16), 40, fill=(0, 0, 0, 160))
im.alpha_composite(shd.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(frame, ((W - cw) // 2 - 8, cy - 8)); im.alpha_composite(card, ((W - cw) // 2, cy))
# bottom: Channel 14 logo + invite pill
y = cy + card.height + 50
lg = Image.open(HERE + '/src/logo14.webp').convert('RGBA'); lg = lg.resize((116, 116), Image.LANCZOS)
pill = 'מוזמנים לצפות'; pf = F(58); tw = d.textlength(pill, font=pf, direction='rtl'); pw = tw + 80
gx = int((W - (pw + 24 + 116)) // 2)
d.rounded_rectangle((gx + 116 + 24, y + 8, gx + 116 + 24 + pw, y + 108), 50, fill=(255, 255, 255))
d.text((gx + 116 + 24 + pw / 2, y + 58), pill, font=pf, fill=NAVY, anchor='mm', direction='rtl')
im.alpha_composite(lg, (gx, y))
print('bottom', y + 116)
im.convert('RGB').save(HERE + '/story_v2.jpg', quality=95)
