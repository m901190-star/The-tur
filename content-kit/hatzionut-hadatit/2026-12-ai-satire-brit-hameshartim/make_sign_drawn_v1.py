"""Campaign placard in the look of the Yisrael Beytenu '100% לחיילים! 0% למשתמטים!' ad, slogan only
(no Liberman photo, no ל ballot, no party logo). Waving Israeli flag background in blue tones. Drawn from scratch."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
F = '/home/user/The-tur/content-kit/fonts/Heebo-Black.ttf'
W, H = 1200, 1500
FB, RED, WHITE, DARK = (0, 56, 184), (226, 30, 38), (255, 255, 255), (16, 28, 64)
# --- flag, big, then waved
fw, fh = 2400, 1700
fl = Image.new('RGB', (fw, fh), WHITE); d = ImageDraw.Draw(fl)
s = fh / 11
d.rectangle((0, s * 1.5, fw, s * 3.2), fill=FB); d.rectangle((0, fh - s * 3.2, fw, fh - s * 1.5), fill=FB)
cx, cy, r = fw * 0.58, fh / 2, s * 2.3
for rot in (90, 30):
    pts = [(cx + r * math.cos(math.radians(rot + 120 * i)), cy - r * math.sin(math.radians(rot + 120 * i))) for i in range(3)]
    d.polygon(pts, outline=FB, width=int(s * 0.32))
src = fl.load(); out = Image.new('RGB', (W, H)); o = out.load()
for y in range(H):
    for x in range(W):
        u = x / W; v = y / H
        sx = 300 + u * 1500 + 40 * math.sin(v * 5 + u * 3)
        sy = 100 + v * 1100 + 90 * math.sin(u * 6.5 + v * 2) + 40 * math.sin(u * 13)
        sx, sy = min(fw - 1, max(0, int(sx))), min(fh - 1, max(0, int(sy)))
        o[x, y] = src[sx, sy]
# folds shading
sh = Image.new('L', (W, H)); sd = sh.load()
for y in range(H):
    for x in range(W):
        sd[x, y] = int(128 + 70 * math.cos(x / W * 6.5 + y / H * 2))
out = ImageChops.multiply(out, Image.merge('RGB', [sh] * 3).point(lambda p: min(255, p + 90)))
out = out.filter(ImageFilter.GaussianBlur(5))
# blue grade like the ad
blue = Image.new('RGB', (W, H), (30, 70, 150)); out = Image.blend(out, blue, 0.55)
grad = Image.new('L', (W, H)); gd = ImageDraw.Draw(grad)
for y in range(H): gd.line((0, y, W, y), fill=int(60 + 120 * (y / H)))
out = Image.composite(Image.new('RGB', (W, H), (14, 34, 90)), out, grad)
d = ImageDraw.Draw(out)
def outlined(txt, y, size, fill):
    f = ImageFont.truetype(F, size); w = d.textlength(txt, font=f); x = (W - w) / 2
    d.text((x + 10, y + 12), txt, font=f, fill=(0, 0, 0, 120))
    d.text((x, y), txt, font=f, fill=fill, stroke_width=14, stroke_fill=DARK if fill == WHITE else WHITE)
def slab(txt, y, size, col, ang):
    f = ImageFont.truetype(F, size); tw = d.textlength(txt, font=f, direction='rtl'); h = int(size * 1.3)
    lay = Image.new('RGBA', (int(tw + 160), h + 40), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    lw = lay.width
    ld.polygon([(18, 34), (lw - 6, 14), (lw - 22, h + 18), (6, h + 34)], fill=col)   # rough brush-ish slab
    ld.text((lw / 2, h / 2 + 24), txt, font=f, fill=WHITE, anchor='mm', direction='rtl', stroke_width=5, stroke_fill=DARK)
    lay = lay.rotate(ang, resample=Image.BICUBIC, expand=True)
    out.paste(lay, (int((W - lay.width) / 2), int(y)), lay)
outlined('100%', 110, 330, WHITE)
slab('לחיילים!', 480, 175, (37, 120, 215), 4)
outlined('0%', 760, 330, RED)
slab('למשתמטים!', 1130, 160, RED, 4)
out.save('sign_100_0.png'); out.save('sign_preview.jpg', quality=90)
