"""X profile picture 1000x1000 (shown as a circle): the client's studio portrait (story cutout3) on the party-blue field
of the YouTube avatar/banner, soft rim light. Face centred a little above the middle so the circle crop keeps the chin + collar."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); S = 1000
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
c0, c1 = np.array([22, 58, 86]), np.array([60, 118, 158])
t = np.clip(1 - np.hypot(xx - S * .5, yy - S * .36) / (S * .7), 0, 1)[..., None] ** 1.3
im = Image.fromarray((c0 * (1 - t) + c1 * t).astype(np.uint8)).convert('RGBA')
cut = Image.open(HERE + '/../2026-12-story-patriots-guest/src/smotrich_cut3.png'); s = .82
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
px, py = round(S / 2 - 810 * s), round(150 - 148 * s)
lay = Image.new('RGBA', (S, S)); lay.alpha_composite(cut.crop((-px, -py, -px + S, -py + S)) if px < 0 else cut, (0, 0) if px < 0 else (px, py))
A = lay.getchannel('A')
sh = Image.new('RGBA', (S, S), (0, 10, 30, 255)); sh.putalpha(A.point(lambda v: int(v * .5))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(11)), A).filter(ImageFilter.GaussianBlur(10))
rl = Image.new('RGBA', (S, S), (200, 230, 240, 255)); rl.putalpha(ring.point(lambda v: int(v * .55))); im.alpha_composite(rl); im.alpha_composite(lay)
im.convert('RGB').save(HERE + '/avatar_x.jpg', quality=95)
# preview: current (from the client's screenshot) vs new, as circles
cur = Image.open(HERE + '/ref_current.png').convert('RGB').crop((1056, 492, 1291, 727)).resize((S, S), Image.LANCZOS)
pv = Image.new('RGB', (760, 380), (0, 0, 0))
for i, img in enumerate((cur, im.convert('RGB'))):
    n = 340; m = Image.new('L', (n * 4, n * 4)); ImageDraw.Draw(m).ellipse((0, 0, n * 4, n * 4), fill=255)
    pv.paste(img.resize((n, n), Image.LANCZOS), (20 + i * 380, 20), m.resize((n, n), Image.LANCZOS))
pv.save(HERE + '/avatar_compare.jpg', quality=92)
