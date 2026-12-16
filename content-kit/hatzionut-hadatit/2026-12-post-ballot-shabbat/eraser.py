"""A realistic-looking block eraser (pink rubber, worn grey tip, paper sleeve) + rolled eraser shavings."""
import math, random, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter

def build(L=300, T=110, angle=-28, seed=3):
    """Return (RGBA eraser image, (tip_x, tip_y)) - tip = middle of the worn end, after rotation."""
    S = 3; w, h = L * S, T * S; pad = 20 * S
    m = Image.new('L', (w + 2 * pad, h + 2 * pad), 0); md = ImageDraw.Draw(m)
    md.rounded_rectangle((pad, pad, pad + w, pad + h), 16 * S, fill=255)
    md.ellipse((pad + w - 60 * S, pad - 6 * S, pad + w + 10 * S, pad + h + 6 * S), fill=0)          # worn, rounded tip
    md.rounded_rectangle((pad + w - 90 * S, pad, pad + w - 4 * S, pad + h), 46 * S, fill=255)
    M = np.asarray(m, np.float32) / 255
    dist = cv2.distanceTransform((M > .5).astype(np.uint8), cv2.DIST_L2, 5)
    yy, xx = np.mgrid[0:M.shape[0], 0:M.shape[1]].astype(np.float32)
    base = np.array([232, 146, 150], np.float32)
    shade = 1 + .10 * (1 - (yy - pad) / h) - .06                                                     # lighter top, darker bottom
    bevel = np.clip(dist / (7 * S), 0, 1)
    edge_hi = (1 - bevel) * np.where(yy < pad + h * .5, .18, -.22)                                    # rim light top, shadow bottom
    rng = np.random.default_rng(seed); noise = cv2.GaussianBlur(rng.normal(0, 1, M.shape).astype(np.float32), (0, 0), 1.2 * S) * .05
    col = base[None, None] * (shade + edge_hi + noise)[..., None]
    tip = np.clip((xx - (pad + w - 75 * S)) / (60 * S), 0, 1)[..., None]                               # graphite-grey worn tip
    col = col * (1 - .45 * tip) + np.array([120, 112, 118], np.float32) * .45 * tip
    # paper sleeve over the back 55%
    sx1 = pad + int(w * .55); sl = (xx < sx1) & (M > .5)
    sleeve = np.array([238, 240, 244], np.float32)[None, None] * (shade + edge_hi * .8)[..., None]
    band = (yy > pad + h * .30) & (yy < pad + h * .62)
    sleeve[band] = np.array([34, 96, 170], np.float32) * (shade[band] + edge_hi[band] * .6)[:, None]
    col[sl] = sleeve[sl]
    col[(np.abs(xx - sx1) < 2 * S) & (M > .5)] *= .80                                                 # sleeve edge
    rgba = np.dstack([np.clip(col, 0, 255), M * 255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA').resize(((w + 2 * pad) // S, (h + 2 * pad) // S), Image.LANCZOS)
    tx, ty = (pad + w - 8 * S) / S, (pad + h / 2) / S
    cx, cy = im.width / 2, im.height / 2
    rot = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    a = math.radians(angle); u, v = tx - cx, ty - cy
    rx, ry = rot.width / 2 + u * math.cos(a) + v * math.sin(a), rot.height / 2 - u * math.sin(a) + v * math.cos(a)
    return rot, (rx, ry)

def shadow(img, blur=10, alpha=.45):
    a = img.getchannel('A').point(lambda q: q * alpha)
    return Image.merge('RGBA', (*Image.new('RGB', img.size, 'black').split(), a)).filter(ImageFilter.GaussianBlur(blur))

def shavings(draw, x0, x1, y0, y1, n=18, seed=5):
    rnd = random.Random(seed)
    for _ in range(n):
        cx, cy = rnd.uniform(x0, x1), rnd.uniform(y0, y1); ln = rnd.uniform(10, 22); ang = rnd.uniform(0, math.pi)
        g = rnd.randint(0, 25); c = (226 - g, 160 - g, 162 - g, 255)
        pts = [(cx + math.cos(ang) * t + rnd.uniform(-1.5, 1.5), cy + math.sin(ang) * t + rnd.uniform(-1.5, 1.5)) for t in np.linspace(-ln / 2, ln / 2, 5)]
        draw.line([(x + 1, y + 2) for x, y in pts], fill=(150, 130, 130, 255), width=6, joint='curve')
        draw.line(pts, fill=c, width=5, joint='curve')
