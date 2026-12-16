"""Animated lower-third titles with the party chevron (the two-tone '<' from the Religious Zionism logo).
Chevron flies in (two arms), party-blue name bar + teal title bar unfold from it to the left (RTL), text wipes in,
hold, then everything folds back. Outputs per title and aspect: ProRes 4444 .mov with alpha + green-screen .mp4 (CapCut chroma key)."""
import os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
LOGO = HERE + '/../2026-12-yt-avatar/src/logo_white.png'
FPS, DUR = 30, 6.0
BLUE0, BLUE1, TEAL, WHITE = (22, 58, 86), (51, 103, 140), (80, 146, 153), (255, 255, 255)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
lg = Image.open(LOGO).convert('RGBA'); a = np.asarray(lg).astype(int)
m = (a[..., 3] > 0) & (a[..., 0] < 200) & (np.arange(lg.height)[:, None] < 790)
ys, xs = np.where(m); co = a.copy(); co[~m] = 0
CHEV = Image.fromarray(co.astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
# split the chevron into its two arms (upper = darker teal, lower = lighter) by row of the point
ca = np.asarray(CHEV).astype(int); al = ca[..., 3] > 0
pt_row = int(np.argmin(np.where(al.any(1), np.argmax(al, 1), 10 ** 6)))   # row where the arm reaches furthest left = the point
def arm(upper):
    c = ca.copy(); rows = np.arange(c.shape[0])[:, None]
    lum = c[..., 0] + c[..., 1] + c[..., 2]; dark = lum < np.median(lum[al])
    keep = al & (dark if upper else ~dark); c[~keep] = 0; return Image.fromarray(c.astype(np.uint8), 'RGBA')
ARM_U, ARM_L = arm(True), arm(False)

def ease(t): t = min(max(t, 0), 1); return 1 - (1 - t) ** 3
def easeio(t): t = min(max(t, 0), 1); return 3 * t * t - 2 * t * t * t
def env(t, t0, t1, out0, out1):
    """0->1 between t0..t1 (ease out), then 1->0 between out0..out1 (ease in)."""
    if t < out0: return ease((t - t0) / (t1 - t0))
    return 1 - easeio((t - out0) / (out1 - out0))

def frame(t, name, title, W, H, right, base, k):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    fN, fT = F(round(66 * k)), F(round(42 * k))
    hN, hT = round(96 * k), round(64 * k); padx = round(34 * k)
    tN = d.textlength(name, font=fN, direction='rtl'); tT = d.textlength(title, font=fT, direction='rtl')
    ch = round(hN + hT + 6 * k)                                                     # chevron spans both bars
    cw = round(CHEV.width * ch / CHEV.height)
    cx1 = W - right; cx0 = cx1 - cw; yN = base - ch; yT = yN + hN + round(6 * k)
    bar_x1 = cx0 + round(cw * .42)                                                   # bars start behind the chevron
    tx1 = cx0 - round(10 * k)                                                        # text area ends left of the chevron tip
    wN = tN + 2 * padx + (bar_x1 - tx1); wT = tT + 2 * padx + (bar_x1 - tx1)
    # timings
    eU = env(t, 0.00, 0.45, DUR - 0.95, DUR - 0.55); eL = env(t, 0.10, 0.55, DUR - 0.90, DUR - 0.50)
    eBN = env(t, 0.35, 0.95, DUR - 1.25, DUR - 0.80); eBT = env(t, 0.55, 1.15, DUR - 1.35, DUR - 0.95)
    eTx = env(t, 0.70, 1.30, DUR - 1.45, DUR - 1.05); eTt = env(t, 0.90, 1.45, DUR - 1.50, DUR - 1.15)
    # bars (grow leftwards)
    def bar(y, h, w, e, fill, grad=None):
        if e <= 0: return None
        x0 = bar_x1 - w * e
        if grad:
            g = np.linspace(0, 1, max(1, round(bar_x1 - x0)))[None, :, None]
            arr = (np.array(grad[0]) * (1 - g) + np.array(grad[1]) * g).astype(np.uint8)
            arr = np.repeat(arr, h, 0); bi = Image.fromarray(arr, 'RGB').convert('RGBA'); im.alpha_composite(bi, (round(x0), y))
        else: d.rectangle((x0, y, bar_x1, y + h - 1), fill=fill)
        return x0
    xN = bar(yN, hN, wN, eBN, None, (BLUE0, BLUE1)); xT = bar(yT, hT, wT, eBT, WHITE)
    # text: slide in from the chevron side, clipped to the bar
    def txt(s_, f, y, h, w, x0, e, col):
        if x0 is None or e <= 0: return
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(L)
        off = (1 - e) * 60 * k; cxx = tx1 - padx - tw_[s_] / 2 + off
        ld.text((cxx, y + h / 2 + 2 * k), s_, font=f, fill=col + (round(255 * e),), anchor='mm', direction='rtl')
        mk = Image.new('L', (W, H), 0); ImageDraw.Draw(mk).rectangle((x0, y, tx1, y + h), fill=255)
        L.putalpha(Image.fromarray((np.asarray(L.getchannel('A')).astype(np.uint16) * np.asarray(mk) // 255).astype(np.uint8)))
        im.alpha_composite(L)
    tw_ = {name: tN, title: tT}
    txt(name, fN, yN, hN, wN, xN, eTx, WHITE); txt(title, fT, yT, hT, wT, xT, eTt, BLUE0)
    # chevron arms fly in: upper from top-right, lower from bottom-right
    for A_, e, sgn in ((ARM_U, eU, -1), (ARM_L, eL, 1)):
        if e <= 0: continue
        a2 = A_.resize((cw, ch), Image.LANCZOS)
        if e < 1: a2.putalpha(a2.getchannel('A').point(lambda v: int(v * min(1, e * 1.6))))
        dx = round((1 - e) * 140 * k); dy = round(sgn * (1 - e) * 140 * k)
        im.alpha_composite(a2, (cx0 + dx, yN + dy))
    return im

def render(tag, name, title, W, H, right, base, k):
    out = f'{HERE}/{tag}'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-alpha_bits', '16', out + '.mov'], stdin=subprocess.PIPE)
    g = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', out + '-greenscreen.mp4'], stdin=subprocess.PIPE)
    green = Image.new('RGBA', (W, H), (0, 255, 0, 255))
    for i in range(int(DUR * FPS)):
        f = frame(i / FPS, name, title, W, H, right, base, k)
        p.stdin.write(f.tobytes()); gg = green.copy(); gg.alpha_composite(f); g.stdin.write(gg.convert('RGB').tobytes())
        if i == int(3 * FPS):
            pv = Image.new('RGBA', (W, H), (40, 40, 40, 255)); pv.alpha_composite(f); pv.convert('RGB').save(out + '-preview.jpg', quality=90)
    for q in (p, g): q.stdin.close(); q.wait()

TITLES = [('smotrich', 'בצלאל סמוטריץ׳', 'חבר כנסת, יו״ר הציונות הדתית'), ('mor', 'צביקה מור', 'חבר כנסת, הציונות הדתית')]   # client wording
if __name__ == '__main__':
    for tag, n, ti in TITLES:
        render(f'title-{tag}-16x9', n, ti, 1920, 1080, 110, 935, 1.0)
        render(f'title-{tag}-9x16', n, ti, 1080, 1920, 60, 1420, 0.95)   # client: the smaller corner version
