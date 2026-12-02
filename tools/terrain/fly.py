"""A flight over the three valleys, on the real mountain.

Elevation is real (AWS terrarium, zoom 12). The resorts sit at coordinates
checked against the official map's own altitudes — Val Thorens +3 m,
Les Menuires -2 m, Meribel -4 m. The camera flies the chain of valleys;
it does not claim to trace a piste.
"""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from render import Cam, render, sample, MPP
from geo import ll2px, PLACES

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "frames")
os.makedirs(OUT, exist_ok=True)

W, H = 608, 1080
FPS = 30
SECONDS = float(sys.argv[1]) if len(sys.argv) > 1 else 22.0
NF = int(FPS * SECONDS)

LEG = ["Val Thorens", "Mottaret", "Méribel", "La Tania"]
KNOTS = [ll2px(*PLACES[n][:2]) for n in LEG]
# a little run-up before Val Thorens and a little run-out past La Tania
KNOTS = [(KNOTS[0][0] + (KNOTS[0][0]-KNOTS[1][0]) * .35,
          KNOTS[0][1] + (KNOTS[0][1]-KNOTS[1][1]) * .35)] + KNOTS
KNOTS = KNOTS + [(KNOTS[-1][0] + (KNOTS[-1][0]-KNOTS[-2][0]) * .25,
                  KNOTS[-1][1] + (KNOTS[-1][1]-KNOTS[-2][1]) * .25)]


def spline(ks, t):
    """catmull-rom through the knots, t in 0..1"""
    n = len(ks) - 1
    u = max(0.0, min(0.999999, t)) * n
    i = int(u)
    f = u - i
    p0 = ks[max(i - 1, 0)]; p1 = ks[i]; p2 = ks[min(i + 1, n)]; p3 = ks[min(i + 2, n)]
    def c(a, b, cc, d):
        return 0.5 * ((2*b) + (-a + cc)*f + (2*a - 5*b + 4*cc - d)*f*f + (-a + 3*b - 3*cc + d)*f**3)
    return c(p0[0], p1[0], p2[0], p3[0]), c(p0[1], p1[1], p2[1], p3[1])


def ground(x, y):
    return float(sample(np.array([x]), np.array([y]))[0])


def ridge_ahead(x, y, ax, ay):
    """highest ground in the next couple of kilometres, so we clear it"""
    hs = []
    for d in range(6, 110, 6):
        hs.append(ground(x + ax * d, y + ay * d))
    return max(hs)


def font(sz, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if bold else "")
    try:
        return ImageFont.truetype(p, sz)
    except Exception:
        return ImageFont.load_default()


F_TTL, F_SUB, F_BIG, F_SML = font(26), font(15), font(40), font(16)


def hud(im, t, cam, pos):
    d = ImageDraw.Draw(im, "RGBA")
    pad = 22
    d.text((pad, pad), "LES 3 VALLÉES", font=F_TTL, fill=(255, 255, 255, 255),
           stroke_width=4, stroke_fill=(8, 16, 26, 170))
    d.text((pad, pad + 32), "VAL THORENS  →  LA TANIA", font=F_SUB, fill=(255, 197, 61, 255),
           stroke_width=4, stroke_fill=(8, 16, 26, 170))

    # altitude of the ground right under the camera
    g = ground(*pos)
    d.text((pad, H - 150), "ALTITUDE", font=F_SML, fill=(200, 215, 230, 210),
           stroke_width=3, stroke_fill=(8, 16, 26, 150))
    d.text((pad, H - 132), "%,d m".replace("%,d", "{:,}").format(int(round(g))),
           font=F_BIG, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(8, 16, 26, 170))

    # whichever resort we are passing
    best, bd = None, 1e9
    for name, (la, lo, alt) in PLACES.items():
        if name not in LEG:
            continue
        p = ll2px(la, lo)
        dd = math.hypot(p[0] - pos[0], p[1] - pos[1])
        if dd < bd:
            bd, best = dd, (name, alt)
    if best and bd < 95:
        a = int(255 * max(0.0, min(1.0, (95 - bd) / 35.0)))
        name, alt = best
        tw = d.textlength(name.upper(), font=F_TTL)
        bx = (W - tw) / 2
        d.rectangle([bx - 18, H - 86, bx + tw + 18, H - 34], fill=(10, 20, 32, int(a * .62)))
        d.text((W / 2, H - 72), name.upper(), font=F_TTL, anchor="mm",
               fill=(255, 255, 255, a))
        d.text((W / 2, H - 48), "{:,} m".format(alt), font=F_SML, anchor="mm",
               fill=(255, 197, 61, a))

    # progress
    d.rectangle([pad, H - 22, W - pad, H - 19], fill=(255, 255, 255, 60))
    d.rectangle([pad, H - 22, pad + (W - 2 * pad) * t, H - 19], fill=(255, 197, 61, 230))


def main():
    for i in range(NF):
        t = i / (NF - 1.0)
        # ease in and out so it does not start or stop with a jerk
        te = t * t * (3 - 2 * t)
        pos = spline(KNOTS, te)
        nxt = spline(KNOTS, min(te + 0.012, 1.0))
        ax, ay = nxt[0] - pos[0], nxt[1] - pos[1]
        n = math.hypot(ax, ay) or 1.0
        ax, ay = ax / n, ay / n
        look = (pos[0] + ax * 30, pos[1] + ay * 30)
        clear = max(ground(*pos) + 700, ridge_ahead(pos[0], pos[1], ax, ay) + 430)
        cam = Cam(pos, look, camh=clear - ground(*pos), w=W, h=H, fov=70)
        cam.horizon = H * 0.34          # tilt the nose down a little
        img, _ = render(cam, zmax=760)
        im = Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8))
        hud(im, t, cam, pos)
        im.save(os.path.join(OUT, "f%04d.png" % i))
        if i % 30 == 0:
            print("frame %d/%d" % (i, NF), flush=True)
    print("done", NF)


main()
