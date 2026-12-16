"""X (Twitter) header 1500x500 - Israeli flag, stretched to the banner width.
Official proportions on the height (flag law: 160 high, stripes 25 wide 15 from the edges, star lines 5.5), colour #0038B8.
flat.jpg = clean flag; wave.jpg = same flag with a soft fabric wave (light/shade only, no distortion of the star)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, SS = 1500, 500, 4; BLUE = (0, 56, 184); u = H / 160
im = Image.new('RGB', (W * SS, H * SS), 'white'); d = ImageDraw.Draw(im)
for y0 in (15 * u, (160 - 15 - 25) * u):
    d.rectangle((0, y0 * SS, W * SS, (y0 + 25 * u) * SS), fill=BLUE)
cx, cy, R, lw = W / 2 * SS, H / 2 * SS, 32 * u * SS, 5.5 * u * SS   # star centred, between the stripes
def tri(r, rot): return [(cx + r * math.sin(rot + k * 2 * math.pi / 3), cy - r * math.cos(rot + k * 2 * math.pi / 3)) for k in range(3)]
for rot in (0, math.pi):
    d.polygon(tri(R, rot), fill=BLUE); d.polygon(tri(R - 2 * lw, rot), fill='white')
for rot in (0, math.pi):   # re-draw the outlines so the inner whites don't cut the other triangle
    o, i = tri(R, rot), tri(R - 2 * lw, rot)
    for k in range(3):
        a, b, c, e = o[k], o[(k + 1) % 3], i[(k + 1) % 3], i[k]; d.polygon([a, b, c, e], fill=BLUE)
flat = im.resize((W, H), Image.LANCZOS); flat.save(HERE + '/flat.jpg', quality=96)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
wv = np.sin(xx / W * 2 * math.pi * 1.6 + yy / H * .9 + .6) * .6 + np.sin(xx / W * 2 * math.pi * 3.1 - yy / H * .5) * .4
shade = 1 + .09 * wv - .06 * np.cos(xx / W * 2 * math.pi * 1.6 + yy / H * .9 + .6)
a = np.asarray(flat).astype(np.float32) * shade[..., None]
a += np.clip(wv, 0, None)[..., None] ** 3 * 22   # soft highlights on the folds
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(HERE + '/wave.jpg', quality=96)
