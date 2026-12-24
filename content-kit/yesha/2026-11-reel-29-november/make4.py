"""v2 (archive photos, warmer palette). Yesha Council reel: כ״ט בנובמבר 1947 — narrated explainer (ElevenLabs 'Itamar', 7 segments in vo/).
Scenes: date hook -> UN vote (dot grid 33/13/10) -> partition map (illustrative) -> accepted / rejected -> timeline -> message -> close.
Yesha palette, Haim font, no '!' in text. 1080x1920 @30."""
import os, glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H, FPS = 1080, 1920, 30
NAVY, BLUE, LB, INK = (23, 64, 104), (37, 102, 162), (39, 164, 209), (9, 24, 42)
WHITE, GREY = (255, 255, 255), (150, 168, 188)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def clamp(t): return max(0., min(1., t))
def ease(t): t = clamp(t); return 1 - (1 - t) ** 3
def eio(t): t = clamp(t); return t * t * (3 - 2 * t)

# ---------------- timeline from the narration ----------------
# client's own recording (one continuous take). Line starts found from pauses + transcript.
VOFILE = HERE + '/vo_user/full_fixed.wav'   # 'ההצבעה שקבעה' patched with a clone of his voice (Higgsfield)
LINE_STARTS = [0.68, 6.98, 16.44, 28.80, 41.46, 50.08, 59.60, 67.28]
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
VODUR = dur(VOFILE)
SEG = [(st, (LINE_STARTS[i + 1] if i + 1 < len(LINE_STARTS) else VODUR) - st) for i, st in enumerate(LINE_STARTS)]
TAIL = 2.4
TOTAL = VODUR + TAIL
# scene k spans [SEG[k].start - 0.25, next scene start)
SC = [(max(0, s - .25), (SEG[k + 1][0] - .25) if k + 1 < len(SEG) else TOTAL) for k, (s, d) in enumerate(SEG)]

# ---------------- background ----------------
rng = np.random.default_rng(29)
yy, xx = np.mgrid[0:H, 0:W]
grad = (np.array(NAVY, np.float32) * (1 - yy / H)[..., None] * .9 + np.array(INK, np.float32) * (yy / H)[..., None] * 1.0)
vig = 1 - .45 * (((xx - W / 2) / W) ** 2 + ((yy - H * .45) / H) ** 2) * 2
BG = Image.fromarray(np.clip(grad * vig[..., None], 0, 255).astype(np.uint8))
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
for x in range(-W, W * 2, 90): gd.line((x, 0, x + 300, H), fill=(255, 255, 255, 10), width=1)
GRAIN = [Image.fromarray(rng.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)).resize((W, H)).point(lambda v: int(v * .06)) for _ in range(6)]
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
def logo(h): return LOGO.resize((int(LOGO.width * h / LOGO.height), h), Image.LANCZOS)
LOGO_S, LOGO_L = logo(86), logo(190)

def bg(t, k):
    im = BG.copy().convert('RGBA')
    im.alpha_composite(gl, (int((t * 12) % 90) - 90, 0))
    return im

# ---------------- drawing on layers (ImageDraw on RGBA replaces alpha instead of blending) ----------------
PENDING = []
def DR(im):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); PENDING.append(lay); return ImageDraw.Draw(lay)
def flush(im):
    for lay in PENDING: im.alpha_composite(lay)
    PENDING.clear()
# ---------------- text helpers ----------------
def text(im, xy, s, size, fill=WHITE, a=1., anchor='ra', dy=0, shadow=True):
    if a <= 0: return
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x, y = xy; y += int((1 - a) * dy)
    if shadow: d.text((x + 4, y + 5), s, font=F(size), fill=(0, 0, 0, int(140 * a)), anchor=anchor, direction='rtl')
    d.text((x, y), s, font=F(size), fill=fill + (int(255 * a),), anchor=anchor, direction='rtl')
    im.alpha_composite(lay)
def pill(im, xy, s, size, bgc=LB, fg=WHITE, a=1., anchor='r', pad=(30, 18), dy=0):
    if a <= 0: return 0
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    bb = d0.textbbox((0, 0), s, font=F(size), anchor='ls', direction='rtl'); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    x, y = xy; y += int((1 - a) * dy)
    x1 = x if anchor == 'r' else x + (tw + 2 * pad[0]) // 2
    x0 = x1 - tw - 2 * pad[0]
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x0, y, x1, y + th + 2 * pad[1]), 16, fill=bgc + (int(255 * a),))
    d.text((x1 - pad[0], y + pad[1] - bb[1]), s, font=F(size), fill=fg + (int(255 * a),), anchor='rs', direction='rtl')
    im.alpha_composite(lay); return th + 2 * pad[1]

def star(im, c, r, p, col=LB, w=10, a=1.):
    """Star of David drawn progressively (p 0..1)"""
    if p <= 0 or a <= 0: return
    d = DR(im)
    for k, rot in enumerate([-90, 90]):
        pts = [(c[0] + r * np.cos(np.radians(rot + 120 * i)), c[1] + r * np.sin(np.radians(rot + 120 * i))) for i in range(4)]
        q = clamp(p * 2 - k * .5) * 3
        for i in range(3):
            f = clamp(q - i)
            if f <= 0: continue
            x0, y0 = pts[i]; x1, y1 = pts[i + 1]
            d.line((x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), fill=col + (int(255 * a),), width=w)

# ---------------- map (illustrative) ----------------
def P(lon, lat, ox=360, oy=330, k=250):
    return (ox + (lon - 34.2) * k, oy + (33.35 - lat) * k * 1.18)
OUT = [(35.105,33.09),(35.25,33.10),(35.40,33.07),(35.50,33.12),(35.57,33.28),(35.65,33.24),(35.62,33.0),(35.62,32.90),(35.65,32.75),(35.57,32.64),(35.57,32.40),(35.55,32.10),(35.53,31.90),(35.55,31.75),(35.50,31.50),(35.45,31.25),(35.40,31.05),(35.30,30.80),(35.20,30.50),(35.15,30.20),(35.05,29.90),(34.98,29.55),(34.90,29.49),(34.75,29.95),(34.60,30.35),(34.48,30.70),(34.35,31.05),(34.27,31.22),(34.24,31.32),(34.35,31.42),(34.45,31.53),(34.55,31.67),(34.64,31.80),(34.73,31.98),(34.77,32.08),(34.82,32.25),(34.86,32.40),(34.90,32.55),(34.95,32.75),(34.98,32.83),(35.07,32.92),(35.09,33.00)]
AR = [
    [(35.06,32.86),(35.10,33.12),(35.42,33.10),(35.43,32.95),(35.38,32.80),(35.30,32.68),(35.20,32.66),(35.12,32.76)],                         # western Galilee
    [(35.28,32.52),(35.45,32.53),(35.60,32.42),(35.58,32.10),(35.56,31.90),(35.58,31.72),(35.50,31.48),(35.40,31.33),(35.10,31.28),(34.88,31.22),
     (34.80,31.32),(34.86,31.55),(34.93,31.76),(34.86,31.90),(34.90,32.02),(35.00,32.06),(34.99,32.22),(35.06,32.40),(35.16,32.50)],           # Judea & Samaria + Lydda + Hebron/Beersheba
    [(34.22,31.32),(34.35,31.44),(34.45,31.55),(34.55,31.69),(34.65,31.83),(34.72,31.72),(34.62,31.52),(34.52,31.32),(34.47,31.08),(34.47,30.85),
     (34.53,30.64),(34.47,30.68),(34.34,31.05),(34.26,31.22)],                                                                                 # Gaza + Egyptian border strip
]
JS = AR[1]
JLM = (35.20, 31.745)
def map_layers():
    S = 2
    def poly(pts): return [(x * S, y * S) for x, y in (P(*p) for p in pts)]
    out_m = Image.new('L', (W * S, H * S), 0); ImageDraw.Draw(out_m).polygon(poly(OUT), fill=255)
    ar_m = Image.new('L', (W * S, H * S), 0); ad = ImageDraw.Draw(ar_m)
    for a in AR: ad.polygon(poly(a), fill=255)
    jx, jy = P(*JLM); jr = 22
    jl_m = Image.new('L', (W * S, H * S), 0); ImageDraw.Draw(jl_m).ellipse(((jx - jr) * S, (jy - jr * 1.1) * S, (jx + jr) * S, (jy + jr * 1.1) * S), fill=255)
    js_m = Image.new('L', (W * S, H * S), 0); ImageDraw.Draw(js_m).polygon(poly(JS), fill=255)
    o, a_, j, s_ = [np.asarray(m.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255 for m in (out_m, ar_m, jl_m, js_m)]
    arab = np.minimum(o, a_) * (1 - j); jew = np.clip(o - np.maximum(a_, j), 0, 1); js = np.minimum(np.minimum(o, s_), 1 - j)
    edge = Image.fromarray((o * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
    return jew, arab, np.minimum(o, j), js, edge
JEW, ARAB, JLMM, JSM, EDGE = map_layers()
def fill(im, mask, col, a):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), col + (0,)); lay.putalpha(Image.fromarray((mask * 255 * a).astype(np.uint8))); im.alpha_composite(lay)

# ---------------- scenes (t = time since segment start) ----------------
R = W - 80

# ================= v2: archive photos, warmer palette =================
GOLD, SAND, ORANGE, CREAM, RED = (236, 178, 62), (218, 192, 146), (226, 120, 40), (241, 231, 208), (205, 60, 50)
A = HERE + '/archive/'
def load_photo(n):
    p = A + n
    if not os.path.exists(p) or open(p, 'rb').read(3) != b'\xff\xd8\xff': return None
    im = Image.open(p).convert('RGB')
    from PIL import ImageEnhance
    im = ImageEnhance.Contrast(im).enhance(1.08); im = ImageEnhance.Color(im).enhance(1.15)
    return im
PH = {k: load_photo(v) for k, v in dict(flags='jlm_celebr_205.jpg', truck='jlm_celebr_405.jpg', crowd='jlm_celebr_605.jpg',
                                          bg='bengurion_declaration.jpg', etzion='kfar_etzion_1947.jpg').items()}
CREDIT_NLI = 'צילום: משה מרלין לוין · אוסף מיתר, הספרייה הלאומית'
def kb(img, w, h, t, dur, z0=1.0, z1=1.08, fx=.5, fy=.5, dx=0.):
    """Ken Burns crop of a photo into w x h"""
    z = z0 + (z1 - z0) * eio(t / dur)
    ar = w / h; iw, ih = img.size
    cw = min(iw, ih * ar) / z; ch = cw / ar
    cx = fx * iw + dx * iw * eio(t / dur); cy = fy * ih
    x0 = min(max(0, cx - cw / 2), iw - cw); y0 = min(max(0, cy - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((w, h), Image.LANCZOS)
FADE = {}
def panel(im, img, t, dur, y0, h, a=1., fade=260, **k):
    if img is None or a <= 0: return
    p = kb(img, W, h, t, dur, **k).convert('RGBA')
    key = (h, fade)
    if key not in FADE:
        m = np.ones(h, np.float32); m[-fade:] = np.linspace(1, 0, fade) ** 1.4
        FADE[key] = Image.fromarray((m[:, None] * 255).repeat(W, 1).astype(np.uint8))
    p.putalpha(FADE[key].point(lambda v: int(v * a))); im.alpha_composite(p, (0, y0))
def full_bg(im, img, t, dur, dim=.72, blur=0, tint=INK, **k):
    if img is None: return
    p = kb(img, W, H, t, dur, **k)
    if blur: p = p.filter(ImageFilter.GaussianBlur(blur))
    p = Image.blend(p, Image.new('RGB', (W, H), tint), dim).convert('RGBA'); im.alpha_composite(p)
def credit(im, s, a=1., col=(230, 230, 230)):
    text(im, (W - 40, H - 70), s, 26, col, a * .85, shadow=False)
CREAM_BG = None
def cream(im):
    global CREAM_BG
    if CREAM_BG is None:
        n = np.asarray(Image.fromarray(rng.integers(0, 255, (H // 8, W // 8), dtype=np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
        base = np.array(CREAM, np.float32)[None, None] * (0.94 + .08 * n[..., None])
        v = 1 - .25 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2
        CREAM_BG = Image.fromarray(np.clip(base * v[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
    im.alpha_composite(CREAM_BG)

def s0(im, t):
    """hook: 'ב-1947 העולם הציע להם מדינה. הם אמרו: לא.' — the partition map, the Arab state lights up, then a red 'לא' stamp"""
    z = 1.0 + .05 * eio(t / 6.6)
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    eo = ease(t / .8); e = Image.new('RGBA', (W, H), (255, 255, 255, 0)); e.putalpha(EDGE.point(lambda v: int(v * .55 * eo))); lay.alpha_composite(e)
    a_ar = ease((t - 2.05) / .6)
    if a_ar > 0:
        f = Image.new('RGBA', (W, H), SAND + (0,)); f.putalpha(Image.fromarray((ARAB * 255 * .9 * a_ar).astype(np.uint8))); lay.alpha_composite(f)
    if z > 1.001:
        cw, ch = int(W / z), int(H / z); lay = lay.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.LANCZOS)
    im.alpha_composite(lay)
    text(im, (W // 2, 200), '1947', 130, GOLD, ease(t / .4), anchor='ma', dy=30)
    text(im, (W // 2, 1560), 'העולם הציע להם מדינה.', 74, WHITE, ease((t - 2.05) / .3), anchor='ma', dy=24)
    text(im, (W // 2, 1680), 'הם אמרו:', 80, WHITE, ease((t - 3.9) / .3), anchor='ma', dy=24)
    s_ = ease((t - 4.88) / .15)
    if s_ > 0:
        sz = int(330 * (1.6 - .6 * s_))
        st = Image.new('RGBA', (900, 520), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
        sd.rounded_rectangle((40, 40, 860, 480), 40, outline=RED + (255,), width=22)
        sd.text((450, 260), 'לא.', font=F(300), fill=RED + (255,), anchor='mm', direction='rtl')
        st = st.rotate(-8, resample=Image.BICUBIC, expand=True)
        k = sz / 330; st = st.resize((int(st.width * k * .8), int(st.height * k * .8)), Image.LANCZOS)
        st.putalpha(st.getchannel('A').point(lambda v: int(v * min(1, s_ * 1.4))))
        im.alpha_composite(st, ((W - st.width) // 2, 1000 - st.height // 2))

R = W - 80
def s1(im, t):
    panel(im, PH['flags'], t, 9.0, 0, 1180, 1., 340, z0=1.02, z1=1.12, fx=.45, fy=.5)
    text(im, (W // 2, 1050), 'כ״ט בנובמבר', 70, GOLD, ease(t / .5), anchor='ma', dy=30)
    date = '29.11.1947'; n = int(clamp(t / 3.1) * len(date) + .999) if t > 0 else 0
    d0 = ImageDraw.Draw(Image.new('RGB', (1, 1))); full = d0.textlength(date, font=F(196)); x0 = W // 2 - full / 2
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((x0 + 6, 1140 + 8), date[:n], font=F(196), fill=(0, 0, 0, 160), anchor='la'); d.text((x0, 1140), date[:n], font=F(196), fill=WHITE + (255,), anchor='la')
    im.alpha_composite(lay)
    text(im, (W // 2, 1420), 'ההצבעה שקבעה:', 70, WHITE, ease((t - 3.55) / .35), anchor='ma', dy=30)
    pill(im, (W // 2, 1525), 'תהיה מדינה יהודית בארץ ישראל', 66, LB, WHITE, ease((t - 5.65) / .35), anchor='c', dy=30)
    credit(im, CREDIT_NLI, ease(t / .8))

def s2(im, t):
    full_bg(im, PH['crowd'], t, 13.5, dim=.78, blur=6, tint=INK, z0=1.0, z1=1.1)
    text(im, (R, 300), 'עצרת האו״ם', 58, GOLD, ease(t / .5), dy=24)
    text(im, (R, 380), 'החלטה 181', 140, WHITE, ease((t - 2.8) / .35), dy=30)
    pill(im, (R, 560), 'תוכנית החלוקה', 64, LB, WHITE, ease((t - 4.9) / .35), dy=24)
    T_FOR, T_AG, T_AB = 6.05, 8.55, 10.05
    cols, r, gx, gy = 8, 34, 104, 104; X0, Y0 = R - 40, 790
    d = DR(im)
    for i in range(56):
        cx = X0 - (i % cols) * gx; cy = Y0 + (i // cols) * gy
        if i < 33: t0, col = T_FOR + i * .045, LB
        elif i < 46: t0, col = T_AG + (i - 33) * .06, RED
        else: t0, col = T_AB + (i - 46) * .07, GREY
        e = ease((t - t0) / .25)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 70), width=2)
        if e > 0: rr = r * (.4 + .6 * e); d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=col + (int(255 * e),))
    yb = Y0 + 7 * gy + 20
    for k, (lbl, n, col, t0) in enumerate([('בעד', 33, LB, T_FOR), ('נגד', 13, RED, T_AG), ('נמנעו', 10, GREY, T_AB)]):
        a = ease((t - t0) / .3); cnt = int(round(n * ease((t - t0) / 1.0))) if t > t0 else 0
        x = R - k * 300
        text(im, (x, yb), str(cnt), 110, col, a, dy=20); text(im, (x, yb + 120), lbl, 54, WHITE, a, dy=20)

def s3(im, t):
    cream(im)
    text(im, (R, 200), 'תוכנית החלוקה', 76, INK, ease(t / .5), dy=24, shadow=False)
    eo = ease(t / 1.2)
    if eo > 0:
        lay = Image.new('RGBA', (W, H), NAVY + (0,)); lay.putalpha(EDGE.point(lambda v: int(v * eo))); im.alpha_composite(lay)
    fill(im, JEW, LB, .95 * ease((t - 2.5) / .45))
    fill(im, ARAB, SAND, .95 * ease((t - 3.25) / .45))
    fill(im, JLMM, GOLD, ease((t - 4.4) / .4))
    jx, jy = P(*JLM); a = ease((t - 4.5) / .45)
    if a > 0:
        DR(im).line((jx - 26, jy, jx - 120, jy - 40), fill=INK + (int(255 * a),), width=4)
        text(im, (jx - 130, jy - 92), 'ירושלים', 50, INK, a, anchor='ra', shadow=False)
        text(im, (jx - 130, jy - 38), 'משטר בינלאומי', 36, (176, 112, 10), a, anchor='ra', shadow=False)
    hs = ease((t - 7.65) / .45)
    if hs > 0:
        pulse = .55 + .45 * np.sin((t - 7.65) * 5) ** 2
        fill(im, JSM, ORANGE, .35 * hs * pulse)
        glow = Image.fromarray((JSM * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))
        lay = Image.new('RGBA', (W, H), ORANGE + (0,)); lay.putalpha(glow.point(lambda v: int(min(255, v * 3) * hs))); im.alpha_composite(lay)
        sx, sy = P(35.30, 32.10)
        DR(im).line((sx + 20, sy, sx + 170, sy - 60), fill=INK + (int(255 * hs),), width=4)
        text(im, (W - 60, sy - 150), 'יהודה ושומרון', 66, INK, hs, shadow=False)
        pill(im, (W - 60, sy - 70), 'הוקצו למדינה הערבית', 42, ORANGE, WHITE, hs)
    a = ease((t - 3.2) / .5)
    if a > 0:
        d = DR(im); y = 1610
        for lbl, col, x in [('מדינה יהודית', LB, R), ('מדינה ערבית', SAND, R - 360)]:
            d.rectangle((x - 40, y + 10, x, y + 50), fill=col + (int(255 * a),), outline=INK + (int(120 * a),)); text(im, (x - 56, y), lbl, 46, INK, a, shadow=False)
        text(im, (W // 2, 1700), 'המחשה של מפת החלוקה (1947)', 30, (90, 90, 90), a, anchor='ma', shadow=False)

def check(im, c, r, p, col):
    d = DR(im); d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col + (int(255 * clamp(p * 2)),))
    pts = [(c[0] - r * .45, c[1] + r * .02), (c[0] - r * .1, c[1] + r * .35), (c[0] + r * .5, c[1] - r * .35)]
    q = clamp(p * 2 - .6) * 2
    for i in range(2):
        f = clamp(q - i)
        if f > 0: (x0, y0), (x1, y1) = pts[i], pts[i + 1]; d.line((x0, y0, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), fill=WHITE + (255,), width=12)
def cross(im, c, r, p, col):
    d = DR(im); d.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), fill=col + (int(255 * clamp(p * 2)),))
    q = clamp(p * 2 - .6) * 2; k = r * .38
    for i, (a, b) in enumerate([((-k, -k), (k, k)), ((k, -k), (-k, k))]):
        f = clamp(q - i)
        if f > 0: d.line((c[0] + a[0], c[1] + a[1], c[0] + a[0] + (b[0] - a[0]) * f, c[1] + a[1] + (b[1] - a[1]) * f), fill=WHITE + (255,), width=12)
def card(im, box, col, a):
    if a <= 0: return
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle(box, 30, fill=col + (int(225 * a),)); im.alpha_composite(lay)
def s4(im, t):
    panel(im, PH['truck'], t, 9.2, 0, 1000, 1., 300, z0=1.04, z1=1.12, fx=.4)
    a = ease(t / .5); card(im, (60, 620, W - 60, 1020), BLUE, a)
    check(im, (180, 760), 70, (t - .3) / .8, LB)
    text(im, (R - 20, 660), 'הנהגת היישוב היהודי', 64, WHITE, a, dy=20)
    pill(im, (R - 20, 765), 'קיבלה את התוכנית', 60, LB, WHITE, ease((t - 1.55) / .35), dy=20)
    text(im, (R - 20, 915), 'למרות הוויתורים הכואבים', 46, (215, 232, 246), ease((t - 2.55) / .35), dy=16)
    b = ease((t - 4.7) / .35); card(im, (60, 1120, W - 60, 1520), (70, 24, 24), b)
    cross(im, (180, 1260), 70, (t - 4.85) / .8, RED)
    text(im, (R - 20, 1160), 'ההנהגה הערבית', 64, WHITE, b, dy=20)
    text(im, (R - 20, 1240), 'ומדינות ערב', 64, WHITE, b, dy=20)
    pill(im, (R - 20, 1350), 'דחו אותה', 60, RED, WHITE, ease((t - 6.65) / .3), dy=20)
    credit(im, CREDIT_NLI, a)

def polaroid(img, w, h, rot):
    if img is None: return None
    p = kb(img, w, h, 0, 1, z0=1.0, z1=1.0)
    fr = Image.new('RGBA', (w + 28, h + 28), (250, 247, 240, 255)); fr.paste(p, (14, 14))
    sh = Image.new('RGBA', (fr.width + 40, fr.height + 40), (0, 0, 0, 0)); sh.paste((0, 0, 0, 120), (24, 30, 24 + fr.width, 30 + fr.height))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(fr, (20, 20))
    return sh.rotate(rot, resample=Image.BICUBIC, expand=True)
POL = {}
def s5(im, t):
    text(im, (R, 260), 'מה קרה אחר כך', 76, WHITE, ease(t / .5), dy=24)
    LX = R - 10; ys = [560, 960, 1360]
    nodes = [(.15, '30.11.1947', 'למחרת ההצבעה:', 'התקפות על היישוב', None, RED),
             (2.7, '13.5.1948', 'נפילת', 'גוש עציון', 'etzion', GOLD),
             (5.8, '15.5.1948', 'עם הכרזת המדינה:', 'פלישת צבאות ערב', 'bg', LB)]
    d = DR(im); prog = ys[0] + (ys[-1] - ys[0]) * eio((t - .2) / 5.7)
    d.line((LX, ys[0], LX, ys[-1]), fill=(255, 255, 255, 50), width=6); d.line((LX, ys[0], LX, prog), fill=GOLD + (255,), width=6)
    for k, ((t0, dt, l1, l2, ph, col), y) in enumerate(zip(nodes, ys)):
        e = ease((t - t0) / .45)
        if e <= 0: continue
        rr = 22 + 10 * e; DR(im).ellipse((LX - rr, y - rr, LX + rr, y + rr), fill=col + (255,), outline=WHITE + (255,), width=4)
        text(im, (LX - 60, y - 90), dt, 70, WHITE, e, dy=18)
        text(im, (LX - 60, y - 5), l1, 46, (215, 232, 246), e, dy=18)
        text(im, (LX - 60, y + 50), l2, 46, col, e, dy=18)
        if ph and PH.get(ph) is not None:
            if ph not in POL: POL[ph] = polaroid(PH[ph], 300, 230, 4 if k % 2 else -4)
            pp = POL[ph].copy(); pp.putalpha(pp.getchannel('A').point(lambda v: int(v * e)))
            im.alpha_composite(pp, (40, int(y - pp.height / 2 + (1 - e) * 40)))
            cap = {'etzion': 'כפר עציון, 1947', 'bg': 'הכרזת המדינה, 14.5.1948'}[ph]   # honest photo captions
            text(im, (40 + pp.width // 2, int(y + pp.height / 2 - 6)), cap, 28, (200, 210, 225), e, anchor='ma', shadow=False)
    if t > 2.7: credit(im, 'צילומים: לע״מ', ease((t - 2.7) / .5))

GOLDBG = None
def s6(im, t):
    global GOLDBG
    if GOLDBG is None:
        g = (np.array(GOLD, np.float32) * (1 - yy / H)[..., None] + np.array((196, 128, 34), np.float32) * (yy / H)[..., None])
        GOLDBG = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
    im.alpha_composite(GOLDBG)
    text(im, (W // 2, 560), 'הם דחו מדינה אז,', 96, INK, ease((t + .35) / .35), anchor='ma', dy=30, shadow=False)
    text(im, (W // 2, 720), 'ומאז הם דוחים', 86, INK, ease((t - 1.75) / .3), anchor='ma', dy=30, shadow=False)
    text(im, (W // 2, 830), 'כל הצעה.', 86, INK, ease((t - 2.85) / .3), anchor='ma', dy=30, shadow=False)
    text(im, (W // 2, 1060), 'הבעיה מעולם לא הייתה', 80, (70, 40, 10), ease((t - 3.75) / .3), anchor='ma', dy=30, shadow=False)
    pill(im, (W // 2, 1180), 'הגבולות', 120, NAVY, WHITE, ease((t - 6.35) / .3), anchor='c', dy=30, pad=(46, 22))

def s7(im, t):
    panel(im, PH['crowd'], t, 5.2, 0, 1250, 1., 420, z0=1.0, z1=1.07, fx=.5)
    text(im, (W // 2, 1050), 'ארץ ישראל.', 140, WHITE, ease(t / .5), anchor='ma', dy=30)
    pill(im, (W // 2, 1245), 'שלנו.', 130, LB, WHITE, ease((t - 1.25) / .3), anchor='c', dy=30, pad=(50, 20))
    a = ease((t - 2.2) / .6)
    if a > 0:
        g = LOGO_L.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * a))); im.alpha_composite(g, ((W - g.width) // 2, 1530))
    credit(im, CREDIT_NLI, ease(t / .8))
SCENES = [s0, s1, s2, s3, s4, s5, s6, s7]

if os.environ.get('MAPDBG'):
    im = Image.new('RGB', (W, H), (20, 30, 50)); a = (np.stack([JEW, ARAB, JLMM], -1) * 255).astype(np.uint8); Image.fromarray(a).save('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/mapdbg.png'); raise SystemExit
# ---------------- render ----------------
if os.environ.get('PREVIEW'):
    ts = [float(x) for x in os.environ['PREVIEW'].split(',')]; ims = []
    for t in ts:
        k = max(j for j in range(len(SCENES)) if SC[j][0] <= t) if t >= SC[0][0] else 0
        im = bg(t, k); SCENES[k](im, t - SEG[k][0]); flush(im)
        if k < len(SCENES) - 1: im.alpha_composite(LOGO_S, ((W - LOGO_S.width) // 2, 90))
        ims.append(im.convert('RGB').resize((360, 640)))
    o = Image.new('RGB', (360 * len(ims), 640)); [o.paste(m, (i * 360, 0)) for i, m in enumerate(ims)]
    o.save(os.environ.get('PREVIEW_OUT', HERE + '/_preview.jpg')); print('SEG', [(round(a, 2), round(b, 2)) for a, b in SEG]); raise SystemExit
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '22', '-preset', 'slow', '-pix_fmt', 'yuv420p', HERE + '/_v.mp4'], stdin=subprocess.PIPE)
N = int(TOTAL * FPS)
def frame_scene(k, t):
    im = bg(t, k); SCENES[k](im, t - SEG[k][0]); flush(im); return im
for i in range(N):
    t = i / FPS
    k = max(j for j in range(len(SCENES)) if SC[j][0] <= t) if t >= SC[0][0] else 0
    im = frame_scene(k, t)
    # crossfade into the next scene during the last .3 s
    if k + 1 < len(SCENES) and t > SC[k][1] - .3:
        nxt = frame_scene(k + 1, t); im = Image.blend(im, nxt, eio((t - (SC[k][1] - .3)) / .3))
    im.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, 0)))
    g = GRAIN[i % len(GRAIN)]; im = Image.composite(Image.new('RGBA', (W, H), (255, 255, 255, 255)), im, g)
    if k < len(SCENES) - 1:
        im.alpha_composite(LOGO_S, ((W - LOGO_S.width) // 2, 90))
    if t < .4: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / .4)
    if t > TOTAL - .8: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - (TOTAL - .8)) / .8)
    enc.stdin.write(im.convert('RGB').tobytes())
enc.stdin.close(); enc.wait()

# ---------------- audio ----------------
sr = 48000; NA = int(TOTAL * sr); out = np.zeros((NA, 2), np.float32)
def ld(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
vmask = np.zeros(NA, np.float32)
x = ld(VOFILE)                                                     # his take, untouched apart from a static gain + rumble cut
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', VOFILE, '-af', 'highpass=f=70', '-ac', '2', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy()
x *= 10 ** ((-17 - 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)) / 20)
m = min(len(x), NA); out[:m] += x[:m]
env = np.abs(x[:m, 0]); k2 = int(.05 * sr); env = np.convolve(env, np.ones(k2) / k2, 'same'); vmask[:m] = (env > .01).astype(np.float32)
mu = ld(HERE + '/music/ensemble_am.wav'); mu /= np.abs(mu).max() + 1e-9
xf = int(.08 * sr); bed = mu.copy()
while len(bed) < NA + sr:
    rr = np.linspace(0, 1, xf)[:, None]; bed = np.concatenate([bed[:-xf], bed[-xf:] * (1 - rr) + mu[:xf] * rr, mu[xf:]])
bed = bed[:NA]
k = int(.4 * sr); duck = np.convolve(vmask, np.ones(k) / k, 'same')
tt = np.arange(NA) / sr
lvl = (.34 - .24 * duck) * np.clip(tt / 1.2, 0, 1) * np.clip((TOTAL - tt) / 2.0, 0, 1)
out += bed * lvl[:, None]
out *= 10 ** ((-16 - 20 * np.log10(np.sqrt((out ** 2).mean()) + 1e-9)) / 20)
pk = np.abs(out); ov = pk > .9; out[ov] = np.sign(out[ov]) * (.9 + .09 * np.tanh((pk[ov] - .9) / .09))
out.tofile(HERE + '/_a.raw')
final = HERE + '/yesha-29-november-reel-v4-own-voice.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + '/_v.mp4', '-f', 'f32le', '-ar', str(sr), '-ac', '2', '-i', HERE + '/_a.raw',
                '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', final], check=True)
os.remove(HERE + '/_v.mp4'); os.remove(HERE + '/_a.raw')
print('done', round(TOTAL, 2), [(round(s, 2), round(d, 2)) for s, d in SEG])
