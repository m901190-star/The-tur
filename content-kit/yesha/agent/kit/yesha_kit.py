# Yesha "Signature" design system — fixed premium look for every agent post.
# Elements: topographic contour texture (the hills of J&S), cinematic photo grade,
# glass panels, 3D-extruded headline, ghost outline word, light glow, film grain,
# fixed frame (logo top-right, kicker chip top-left, signature footer bar).
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

ROOT = os.path.abspath(os.path.dirname(__file__) + '/../../..')
FONT = ROOT + '/fonts/HaimClassicv2FM-Bold.ttf'
NAVY, BLUE, MID, LB, ICE, DEEP, WHITE = (23,64,104), (37,102,162), (37,135,190), (39,164,209), (232,242,248), (14,42,71), (255,255,255)
M = 64  # outer margin

def font(s): return ImageFont.truetype(FONT, s)

def tw(s, size):
    return ImageDraw.Draw(Image.new('L', (1, 1))).textlength(s, font=font(size), direction='rtl')

def text_mask(size_wh, xy, s, size, anchor='ra', stroke=0):
    m = Image.new('L', size_wh, 0)
    ImageDraw.Draw(m).text(xy, s, font=font(size), fill=255, anchor=anchor, direction='rtl',
                           stroke_width=stroke, stroke_fill=255)
    return m

def put(im, mask, color, alpha=1.0):
    if alpha < 1: mask = mask.point(lambda a: int(a * alpha))
    im.paste(Image.new('RGB', im.size, color), (0, 0), mask)

def text(im, xy, s, size, color, anchor='ra', alpha=1.0):
    put(im, text_mask(im.size, xy, s, size, anchor), color, alpha)

# ---------- textures ----------
def contours(W, H, seed=7, levels=22, scale=1.0):
    """Topographic contour lines (0..255 mask), antialiased."""
    rng = np.random.default_rng(seed)
    S = 2
    field = np.zeros((H * S // 8, W * S // 8))
    for k, amp in [(3, 1.0), (6, 0.5), (12, 0.22)]:
        n = rng.standard_normal((max(2, int(k * scale * H / W)) + 1, int(k * scale) + 1))
        im = Image.fromarray(((n - n.min()) / (np.ptp(n) + 1e-9) * 255).astype('uint8')).resize(
            (field.shape[1], field.shape[0]), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
        field += amp * np.asarray(im, float) / 255
    big = Image.fromarray((field / field.max() * 65535).astype('uint16').astype('int32')).resize((W * S, H * S), Image.BICUBIC)
    f = np.asarray(big, float) / 65535 * levels
    frac = np.abs((f % 1) - 0.5)
    lines = np.clip((frac - 0.47) / 0.03, 0, 1)
    m = Image.fromarray((lines * 255).astype('uint8')).resize((W, H), Image.LANCZOS)
    return m

def grain(im, amount=7, seed=1):
    a = np.asarray(im, np.int16)
    n = np.random.default_rng(seed).normal(0, amount, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a + n, 0, 255).astype('uint8'))

def glow(W, H, cx, cy, r, color, strength=0.55):
    y, x = np.ogrid[:H, :W]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    return Image.new('RGB', (W, H), color), Image.fromarray((a * 255).astype('uint8'))

def vgrad(W, H, stops):
    """stops: list of (y_frac, alpha 0..1) -> L mask"""
    ys = np.linspace(0, 1, H)
    xs = [s[0] for s in stops]; vs = [s[1] for s in stops]
    col = np.interp(ys, xs, vs)
    return Image.fromarray((np.repeat(col[:, None], W, 1) * 255).astype('uint8'))

# ---------- backgrounds ----------
def bg_type(W, H, seed=7):
    """Deep navy with contour lines and a light-blue glow (no photo)."""
    im = Image.new('RGB', (W, H), DEEP)
    c, m = glow(W, H, W * 0.85, H * 0.18, W * 0.95, BLUE, 0.85); im.paste(c, (0, 0), m)
    c, m = glow(W, H, W * 0.05, H * 0.95, W * 0.8, NAVY, 0.9); im.paste(c, (0, 0), m)
    put(im, contours(W, H, seed), LB, 0.22)
    return im

def grade_photo(ph, W, H, focus_y=0.5):
    """Cover-crop + cinematic navy grade (lifted blacks, cool shadows)."""
    sc = max(W / ph.width, H / ph.height)
    ph = ph.convert('RGB').resize((int(ph.width * sc + 0.5), int(ph.height * sc + 0.5)), Image.LANCZOS)
    top = int((ph.height - H) * focus_y); left = (ph.width - W) // 2
    ph = ph.crop((left, top, left + W, top + H)).filter(ImageFilter.UnsharpMask(2, 70, 2))
    a = np.asarray(ph, float) / 255
    lum = a.mean(2, keepdims=True)
    shadow = np.array(DEEP) / 255
    a = a * 0.86 + shadow * (1 - lum) * 0.22           # cool, lifted shadows
    a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1)          # contrast
    return Image.fromarray((a * 255).astype('uint8'))

# ---------- components ----------
def logo(im, x_right=None, y=M - 8, w=150, white=True):
    lg = Image.open(ROOT + '/clients/yesha/' + ('logo_white.png' if white else 'logo.png')).convert('RGBA')
    lg = lg.resize((w, int(lg.height * w / lg.width)), Image.LANCZOS)
    x = (x_right or im.width - M) - w
    sh = lg.split()[3].point(lambda a: int(a * 0.5)).filter(ImageFilter.GaussianBlur(8))
    im.paste((0, 0, 0), (x + 2, y + 4), sh); im.paste(lg, (x, y), lg)

def glass(im, box, radius=22, tint=WHITE, tint_a=0.10, blur=22, border_a=0.35):
    x0, y0, x1, y1 = [int(v) for v in box]
    reg = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(blur))
    reg = Image.blend(reg, Image.new('RGB', reg.size, tint), tint_a)
    m = Image.new('L', reg.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, reg.width - 1, reg.height - 1], radius, fill=255)
    im.paste(reg, (x0, y0), m)
    b = Image.new('L', im.size, 0); ImageDraw.Draw(b).rounded_rectangle([x0, y0, x1, y1], radius, outline=255, width=2)
    put(im, b, WHITE, border_a)

def chip(im, x_left, y, label, size=34, color=LB):
    """Kicker: glass pill with a colored dot."""
    w = tw(label, size) + 86; h = size + 34
    glass(im, (x_left, y, x_left + w, y + h), radius=h // 2, tint_a=0.08)
    d = ImageDraw.Draw(im); r = 8
    d.ellipse([x_left + w - 34 - r, y + h / 2 - r, x_left + w - 34 + r, y + h / 2 + r], fill=color)
    text(im, (x_left + w - 58, y + h / 2), label, size, WHITE, 'rm')
    return w, h

def headline3d(im, xy, s, size, depth=14, face_top=WHITE, face_bot=ICE, side=BLUE, side_end=DEEP, anchor='ra', shadow=True):
    """Extruded 3D headline with gradient face and soft cast shadow."""
    W, H = im.size
    base = text_mask((W, H), xy, s, size, anchor)
    if shadow:
        sh = ImageChops.offset(base, depth + 10, depth + 18).filter(ImageFilter.GaussianBlur(18))
        put(im, sh, (0, 0, 0), 0.45)
    for i in range(depth, 0, -1):
        t = i / depth
        c = tuple(int(side[k] * (1 - t) + side_end[k] * t) for k in range(3))
        put(im, ImageChops.offset(base, i, i), c)
    bb = base.getbbox() or (0, 0, W, H)
    g = Image.new('RGB', (W, H), face_top)
    gm = vgrad(W, bb[3] - bb[1], [(0, 0), (1, 1)])
    g.paste(face_bot, (0, bb[1]), gm)
    im.paste(g, (0, 0), base)
    return bb

def ghost(im, xy, s, size, color=WHITE, alpha=0.10, stroke=3, anchor='ra'):
    full = text_mask(im.size, xy, s, size, anchor, stroke)
    inner = text_mask(im.size, xy, s, size, anchor)
    put(im, ImageChops.subtract(full, inner), color, alpha)

def shard(im, pts, color, alpha=1.0, shadow=True):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    if shadow:
        put(im, ImageChops.offset(m, 0, 16).filter(ImageFilter.GaussianBlur(24)), (0, 0, 0), 0.35)
    put(im, m, color, alpha)

def frame_marks(im, inset=34, L=46, color=WHITE, alpha=0.55):
    W, H = im.size; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); w = 3
    for (x, y, sx, sy) in [(inset, inset, 1, 1), (W - inset, inset, -1, 1), (inset, H - inset, 1, -1), (W - inset, H - inset, -1, -1)]:
        d.line([(x, y), (x + sx * L, y)], fill=255, width=w); d.line([(x, y), (x, y + sy * L)], fill=255, width=w)
    put(im, m, color, alpha)

def footer(im, left_text='', y=None, color=WHITE):
    """Signature bar: hairline + 'מועצת יש״ע | יהודה ושומרון' right, meta left."""
    W, H = im.size; y = y or H - 128
    d = ImageDraw.Draw(im)
    d.line([(M, y), (W - M, y)], fill=tuple(int(c * 0.55 + 255 * 0.0) for c in LB), width=2)
    d.rectangle([W - M - 90, y - 2, W - M, y + 2], fill=LB)
    text(im, (W - M, y + 22), 'מועצת יש״ע  |  יהודה ושומרון', 28, color, alpha=0.9)
    if left_text: text(im, (M, y + 22), left_text, 26, color, 'la', alpha=0.7)

def finish(im, path, g=6):
    grain(im, g).save(path, quality=95)
