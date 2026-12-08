"""Tochen Echad 'פרק לכל נר' - animated story (1080x1920, ~9s), built on the channel's own episode frame (covers/<ep>.png).
Motion: photo push-in from soft focus, header wipes in, gold menorah draws in, shamash then the night's candles ignite
(flicker + glow + rising sparks), light sweep over the episode logo, teaser types in word by word, guest tag pops.
Music: licensed Splice bed already in the kit (guitar_neptune_F). No AI imagery.
usage: python3 make_anim.py <ep> <night> "<guest>" "<teaser line1|line2>" "<words to colour yellow, space separated>" """
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
MUSIC = KIT + '/hatzionut-hadatit/2026-11-reel-hadassah-wounded/music/guitar_neptune_F.wav'
YEL, INK = (255, 228, 25), (14, 17, 21)
W, H, FPS, DUR = 1080, 1920, 30, 9.0
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
HEEBO = KIT + '/fonts/Heebo-Black.ttf'   # Latin glyphs (Haim has none), e.g. 'VS'
def FL(s): return ImageFont.truetype(HEEBO, s)
def cl(t): return max(0., min(1., t))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return t * t * (3 - 2 * t)
def back(t): t = cl(t); c = 1.6; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
NIGHTS = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שביעי', 'שמיני']
ep, n, guest = sys.argv[1], int(sys.argv[2]), sys.argv[3]
teaser = sys.argv[4].split('|') if len(sys.argv) > 4 else []
yel_words = set(sys.argv[5].split()) if len(sys.argv) > 5 else set()
rng = np.random.default_rng(n)

# ---------------- static layers ----------------
FRAME = Image.open(HERE + f'/covers/{ep}.png').convert('RGBA').resize((W, H), Image.LANCZOS)
src = Image.open(HERE + f'/frames/{ep}.jpg').convert('RGB')
src = ImageEnhance.Contrast(ImageEnhance.Color(src).enhance(1.12)).enhance(1.06)
BLUR = ImageOps.fit(src, (W // 5, H // 5), Image.LANCZOS).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BICUBIC)
BLUR = Image.blend(BLUR, Image.new('RGB', (W, H), INK), .55)
fx = float(os.environ.get('FX', .49)); ch = src.height; cw = int(ch * .92)
x0 = int(min(max(fx * src.width - cw / 2, 0), src.width - cw)); PANEL = src.crop((x0, 0, x0 + cw, ch))
PW = 1000; PANEL = PANEL.resize((PW, int(PANEL.height * PW / PANEL.width)), Image.LANCZOS)
PY = int(os.environ.get('PY', 560))
pm = np.ones((PANEL.height, PANEL.width), np.float32); r = 160
pm[:r] *= np.linspace(0, 1, r)[:, None] ** 1.5; pm[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5
rr = 60; pm[:, :rr] *= np.linspace(0, 1, rr)[None, :]; pm[:, -rr:] *= np.linspace(1, 0, rr)[None, :]
PMASK = Image.fromarray((pm * 255).astype(np.uint8))
# cinematic grade: dark top & bottom, warm candle tint up top
GRADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(GRADE)
for y in range(H):
    a = 230 * max(0, 1 - y / 640) ** 1.3 + 250 * min(1, max(0, (y - 1330) / 300)) ** 1.1
    gd.line((0, y, W, y), fill=INK + (int(min(245, a)),))
WARM = Image.new('RGBA', (W, H), (0, 0, 0, 0)); wd = ImageDraw.Draw(WARM)
wd.ellipse((W / 2 - 520, 220, W / 2 + 520, 860), fill=(255, 170, 60, 70)); WARM = WARM.filter(ImageFilter.GaussianBlur(120))
GRAIN = [Image.fromarray(np.clip(rng.normal(128, 18, (H // 2, W // 2)), 0, 255).astype(np.uint8)).resize((W, H)) for _ in range(4)]

# header text pieces
def text_img(t, f, fill, shadow=True):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); bb = d0.textbbox((0, 0), t, font=f, anchor='ls', direction='rtl')
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.text((w - 20 + 3, 20 - bb[1] + 5), t, font=f, fill=(0, 0, 0, 160), anchor='rs', direction='rtl')
    d.text((w - 20, 20 - bb[1]), t, font=f, fill=fill, anchor='rs', direction='rtl'); return im
TAG = text_img('פרק לכל נר', F(40), YEL, False)
NR = text_img('נר', F(150), (255, 255, 255)); NIGHT = text_img(NIGHTS[n - 1], F(150), YEL)
SHEL = text_img('של חנוכה', F(56), (230, 232, 236))
GUEST = text_img(guest, F(54), (255, 255, 255))
TWORDS = []   # (line, [(img, w)])
for line in teaser:
    TWORDS.append([text_img(w, FL(64) if w.isascii() else F(60), YEL if w.strip('?,.') in yel_words else (255, 255, 255)) for w in line.split()])

# ---- versus mode (VERSUS="right side|left side"): two slanted blocks in the episode's colours collide around a VS badge ----
VS = os.environ.get('VERSUS')
if VS:
    R_TXT, L_TXT = VS.split('|')
    def vblock(txt, col):
        f = F(46); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = int(d0.textlength(txt, font=f, direction='rtl'))
        w, h, sl = tw + 84, 96, 20
        b = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        sh = Image.new('L', b.size, 0); ImageDraw.Draw(sh).polygon([(sl + 10, 18), (w + 10, 18), (w - sl + 10, h + 18), (10, h + 18)], fill=170)
        b.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(8)))
        bd.polygon([(sl, 0), (w, 0), (w - sl, h), (0, h)], fill=col + (255,))
        bd.polygon([(sl, 0), (w, 0), (w - 3, 8), (sl - 3, 8)], fill=tuple(min(255, c + 60) for c in col) + (255,))   # top highlight
        bd.text((w / 2, h / 2 + 3), txt, font=f, fill='white', anchor='mm', direction='rtl'); return b
    VR, VL = vblock(R_TXT, (24, 62, 214)), vblock(L_TXT, (214, 28, 38))
    VSB = Image.new('RGBA', (150, 150), (0, 0, 0, 0)); vd = ImageDraw.Draw(VSB)
    vd.ellipse((6, 6, 144, 144), fill=INK + (255,)); vd.ellipse((14, 14, 136, 136), fill=YEL + (255,))
    vd.text((75, 78), 'VS', font=FL(58), fill=INK, anchor='mm')

# menorah geometry (gold), candles rightmost n lit
MCX, MBASE, STEP = W // 2, 575, 58
XS = sorted([MCX + (k - 3.5) * STEP + (34 if k >= 4 else -34) for k in range(8)], reverse=True)
def gold_rect(d, box, rad):
    x0, y0, x1, y1 = box
    for i in range(int(y1 - y0)):
        t = i / max(1, (y1 - y0)); c = (int(255 - 40 * t), int(214 - 70 * t), int(70 - 40 * t))
        d.line((x0 + (rad if i < rad else 0), y0 + i, x1 - (rad if i < rad else 0), y0 + i), fill=c)
def flame(d, x, y, s, t, seed):
    fl = 1 + .10 * math.sin(t * 17 + seed) + .06 * math.sin(t * 29 + seed * 2.1); sway = 2.5 * math.sin(t * 11 + seed)
    h = 46 * s * fl; w = 15 * s
    d.polygon([(x + sway, y - h), (x + w, y - h * .25), (x, y + w * .7), (x - w, y - h * .25)], fill=(255, 150, 40, 235))
    d.ellipse((x - w, y - h * .45, x + w, y + w * .7), fill=(255, 150, 40, 235))
    d.polygon([(x + sway * .7, y - h * .7), (x + w * .6, y - h * .15), (x - w * .6, y - h * .15)], fill=(255, 220, 110, 255))
    d.ellipse((x - w * .6, y - h * .3, x + w * .6, y + w * .45), fill=(255, 220, 110, 255))
    d.ellipse((x - w * .3, y - h * .15, x + w * .3, y + w * .25), fill=(255, 252, 235, 255))
SPARKS = [dict(x=rng.uniform(-30, 30), t0=rng.uniform(0, 6), sp=rng.uniform(30, 60), sz=rng.uniform(1.5, 3.2), c=rng.integers(0, 9)) for _ in range(28)]

# light sweep target: episode logo region in the frame (opaque pixels between y 1380-1600)
fa = np.asarray(FRAME.getchannel('A')); band = fa[1380:1620, 120:960] > 200; ys_, xs_ = np.nonzero(band)
LOGO_BOX = (120 + xs_.min(), 1380 + ys_.min(), 120 + xs_.max(), 1380 + ys_.max()) if len(xs_) else (300, 1430, 780, 1540)
LOGO_MASK = Image.fromarray(np.where(np.asarray(FRAME.getchannel('A')) > 200, 255, 0).astype(np.uint8)).crop(LOGO_BOX)

T_TAG, T_HEAD, T_MEN, T_SHAMASH = .45, .7, 1.25, 2.0
T_CANDLE = [2.45 + k * .32 for k in range(n)]
T_SWEEP, T_TEASE, T_GUEST = 3.0, 3.6, 5.6

def frame(t):
    # photo: push-in + focus pull
    z = 1.14 - .14 * eio(t / 1.4) - .03 * (t / DUR)
    im = BLUR.copy().convert('RGBA')
    pw, ph = int(PANEL.width * z), int(PANEL.height * z)
    p = PANEL.resize((pw, ph), Image.BICUBIC)
    if t < .9: p = p.filter(ImageFilter.GaussianBlur(10 * (1 - eo(t / .9))))
    p = p.convert('RGBA'); p.putalpha(PMASK.resize((pw, ph)))
    im.alpha_composite(p, ((W - pw) // 2, PY - (ph - PANEL.height) // 2))
    im.alpha_composite(GRADE)
    w = WARM.copy(); w.putalpha(w.getchannel('A').point(lambda v: int(v * eo((t - T_SHAMASH) / .6)))); im.alpha_composite(w)
    d = ImageDraw.Draw(im)
    # header
    e = eo((t - T_TAG) / .4)
    if e > 0:
        g = TAG.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e))); x = (W - g.width) // 2; im.alpha_composite(g, (x, 118 + int((1 - e) * 16)))
        lw = int(120 * e); d.line((x - 18 - lw, 152, x - 18, 152), fill=YEL, width=3); d.line((x + g.width + 18, 152, x + g.width + 18 + lw, 152), fill=YEL, width=3)
    e = eo((t - T_HEAD) / .55)
    if e > 0:   # wipe reveal right-to-left
        head = Image.new('RGBA', (NIGHT.width + NR.width - 10, NR.height), (0, 0, 0, 0)); head.alpha_composite(NIGHT, (0, 0)); head.alpha_composite(NR, (NIGHT.width - 10, 0))
        m = Image.new('L', head.size, 0); ImageDraw.Draw(m).rectangle((int(head.width * (1 - e)), 0, head.width, head.height), fill=255)
        head.putalpha(Image.fromarray(np.minimum(np.asarray(head.getchannel('A')), np.asarray(m))))
        im.alpha_composite(head, ((W - head.width) // 2, 170))
        e2 = eo((t - T_HEAD - .25) / .4); s = SHEL.copy(); s.putalpha(s.getchannel('A').point(lambda v: int(v * e2)))
        im.alpha_composite(s, ((W - s.width) // 2, 330))
    # menorah
    e = eo((t - T_MEN) / .6)
    if e > 0:
        arm = (XS[0] - XS[-1] + 40) * e
        gold_rect(d, (MCX - arm / 2, MBASE, MCX + arm / 2, MBASE + 12), 0)
        gold_rect(d, (MCX - 6, MBASE, MCX + 6, MBASE + 70 * e), 0)
        for k, x in enumerate(XS):
            ek = eo((t - T_MEN - .1 - abs(x - MCX) / 900) / .35)
            if ek <= 0: continue
            ch_ = 62 * ek; lit_soon = k < n
            col = (250, 244, 228) if lit_soon else (120, 126, 134)
            d.rounded_rectangle((x - 9, MBASE - ch_, x + 9, MBASE), 4, fill=col)
            d.line((x, MBASE - ch_ - 7, x, MBASE - ch_), fill=(60, 60, 60), width=2)
        es = eo((t - T_MEN - .2) / .4)
        if es > 0:   # shamash: brand play-triangle on a raised stem
            d.polygon([(MCX - 20, MBASE - 118), (MCX - 20, MBASE - 80), (MCX + 22, MBASE - 99)], fill=YEL)
            d.rectangle((MCX - 5, MBASE - 84, MCX + 5, MBASE), fill=YEL)
    # flames + glow + sparks
    lit = []
    if t >= T_SHAMASH: lit.append((MCX + 2, MBASE - 126, eo((t - T_SHAMASH) / .35), 0))
    for k in range(n):
        if t >= T_CANDLE[k]: lit.append((XS[k], MBASE - 72, eo((t - T_CANDLE[k]) / .35), k + 1))
    if lit:
        glow = Image.new('RGBA', (W, 700), (0, 0, 0, 0)); gl = ImageDraw.Draw(glow)
        for x, y, s, sd in lit:
            r_ = (44 + 6 * math.sin(t * 13 + sd)) * s; gl.ellipse((x - r_, y - r_ * 1.4, x + r_, y + r_ * .6), fill=(255, 175, 60, int(170 * s)))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(20)), (0, 0)); d = ImageDraw.Draw(im)
        for x, y, s, sd in lit: flame(d, x, y, max(.05, s), t, sd)
        for sp in SPARKS:
            src_ = lit[sp['c'] % len(lit)]; tt = (t - sp['t0']) % 1.4
            if t < T_SHAMASH + .3: continue
            yy = src_[1] - 40 - sp['sp'] * tt; xx = src_[0] + sp['x'] * tt * .6 + 6 * math.sin(tt * 5 + sp['x'])
            a = int(200 * (1 - tt / 1.4)); s = sp['sz']
            d.ellipse((xx - s, yy - s, xx + s, yy + s), fill=(255, 210, 120, a))
    # frame (their template) + light sweep over the episode logo
    fr = FRAME
    if T_SWEEP <= t <= T_SWEEP + .9:
        fr = FRAME.copy(); x0, y0, x1, y1 = LOGO_BOX; p = (t - T_SWEEP) / .9
        sw = Image.new('L', (x1 - x0, y1 - y0), 0); sd = ImageDraw.Draw(sw); cx = -80 + p * (x1 - x0 + 160)
        sd.polygon([(cx - 40, 0), (cx + 20, 0), (cx - 20, y1 - y0), (cx - 80, y1 - y0)], fill=210)
        sw = Image.fromarray(np.minimum(np.asarray(sw.filter(ImageFilter.GaussianBlur(6))), np.asarray(LOGO_MASK)))
        fr.paste((255, 255, 255, 255), (x0, y0), sw)
    im.alpha_composite(fr)
    # teaser words + guest (after the frame so they sit above the dark bottom)
    d = ImageDraw.Draw(im); y = int(os.environ.get('TY', 1585)); k = 0
    if VS:
        cy = 1600; ti = T_TEASE + .35
        shake = 7 * math.sin((t - ti) * 70) * max(0, 1 - (t - ti) / .35) if t > ti else 0
        er, el = back((t - T_TEASE) / .38), back((t - T_TEASE - .05) / .38)
        if er > 0: im.alpha_composite(VR, (int(W / 2 + 44 + (1 - er) * 650 + shake), cy - VR.height // 2))
        if el > 0: im.alpha_composite(VL, (int(W / 2 - 44 - VL.width + 30 - (1 - el) * 650 - shake), cy - VL.height // 2))
        if t > ti:
            p = cl((t - ti) / .45)
            ring = Image.new('RGBA', (W, 400), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring); rr = 60 + 260 * eo(p)
            rd.ellipse((W / 2 - rr, 200 - rr, W / 2 + rr, 200 + rr), outline=(255, 255, 255, int(230 * (1 - p))), width=int(10 * (1 - p)) + 1)
            im.alpha_composite(ring.filter(ImageFilter.GaussianBlur(1.5)), (0, cy - 200))
            sc = 1 + 1.2 * (1 - eo((t - ti) / .22)); vb = VSB.resize((int(150 * sc), int(150 * sc)), Image.BICUBIC)
            im.alpha_composite(vb, (W // 2 - vb.width // 2, cy - vb.height // 2 + 4))
        y = cy + 82
    for line in ([] if VS else TWORDS):
        tot = sum(w.width - 22 for w in line); x = (W + tot) // 2
        for wimg in line:
            e = eo((t - T_TEASE - k * .16) / .3); k += 1
            if e > 0:
                g = wimg.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e)))
                im.alpha_composite(g, (x - wimg.width + 10, y + int((1 - e) * 22)))
            x -= wimg.width - 22
        y += int(os.environ.get('LH', 74))
    e = back((t - T_GUEST) / .4)
    if e > 0:
        gw = GUEST.width + 50; gimg = Image.new('RGBA', (gw, 84), (0, 0, 0, 0)); gg = ImageDraw.Draw(gimg)
        gg.polygon([(gw - 6, 42), (gw - 34, 22), (gw - 34, 62)], fill=YEL)      # brand play-mark before the name
        gimg.alpha_composite(GUEST, (gw - 44 - GUEST.width, 84 // 2 - GUEST.height // 2 + 4))
        s = max(.01, e); gimg = gimg.resize((max(1, int(gimg.width * s)), max(1, int(gimg.height * s))), Image.BICUBIC)
        im.alpha_composite(gimg, ((W - gimg.width) // 2, y + 6 + (84 - gimg.height) // 2))
    # grain + fades
    g = GRAIN[int(t * 12) % 4]; im = Image.composite(im, Image.blend(im.convert('RGB'), Image.merge('RGB', (g, g, g)), .05).convert('RGBA'), Image.new('L', (W, H), 255 - 0))
    if t < .25: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, t / .25)
    if t > DUR - .5: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - (DUR - .5)) / .5)
    return im.convert('RGB')

OUT = HERE + f'/story-{n}-{ep}-anim.mp4'
if os.environ.get('PREVIEW'):
    ts = [float(x) for x in os.environ['PREVIEW'].split(',')]
    o = Image.new('RGB', (360 * len(ts), 640))
    for i, tt in enumerate(ts): o.paste(frame(tt).resize((360, 640)), (i * 360, 0))
    o.save(os.environ['PREVIEW_OUT']); frame(6.5).save(HERE + f'/story-{n}-{ep}.jpg', quality=93); raise SystemExit
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-ss', '1.2', '-t', str(DUR), '-i', MUSIC, '-map', '0:v', '-map', '1:a',
                        '-af', f'afade=t=in:d=0.6,afade=t=out:st={DUR - 1.2}:d=1.2,volume=-3dB',
                        '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                        '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): enc.stdin.write(frame(i / FPS).tobytes())
enc.stdin.close(); enc.wait(); frame(6.5).save(HERE + f'/story-{n}-{ep}.jpg', quality=93); print('done', OUT)
