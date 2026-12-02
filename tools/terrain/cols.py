"""Find the real cols from the elevation data alone.

A col between two valleys is the lowest point you can cross at. So: flood the
terrain up to a height h and ask whether the two resorts are in the same
puddle. The smallest h where they connect IS the col's altitude, and the
narrow neck of that puddle is where it sits. Nothing here is remembered or
guessed — it falls out of the ground itself.
"""
import math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geo import ll2px, PLACES

HERE = os.path.dirname(os.path.abspath(__file__))
dem = np.load(os.path.join(HERE, "dem/dem.npy"))
H, W = dem.shape


def px(name):
    la, lo, _ = PLACES[name]
    x, y = ll2px(la, lo)
    return int(round(x)), int(round(y))


def corridor(a, b, halfwidth_px):
    """only the band around the straight line, so the flood cannot sneak
    round through the valley floors instead of over the ridge"""
    yy, xx = np.mgrid[0:H, 0:W]
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    vx, vy = bx - ax, by - ay
    L2 = float(vx * vx + vy * vy)
    t = np.clip(((xx - ax) * vx + (yy - ay) * vy) / L2, 0, 1)
    d = np.hypot(xx - (ax + t * vx), yy - (ay + t * vy))
    return d <= halfwidth_px


def connected(h, a, b, band):
    lab, _ = ndimage.label((dem <= h) & band)
    return lab[a[1], a[0]] != 0 and lab[a[1], a[0]] == lab[b[1], b[0]], lab


def col_between(na, nb, halfwidth_px=42):
    a, b = px(na), px(nb)
    band = corridor(a, b, halfwidth_px)
    lo = max(dem[a[1], a[0]], dem[b[1], b[0]])
    hi = dem.max()
    for _ in range(40):
        mid = (lo + hi) / 2
        ok, _ = connected(mid, a, b, band)
        if ok:
            hi = mid
        else:
            lo = mid
    alt = hi
    ok, lab = connected(alt + 0.5, a, b, band)
    comp = lab == lab[a[1], a[0]]
    # the crossing point: inside the puddle, at the very top of it,
    # and as close as possible to the straight line between the two
    ys, xs = np.nonzero(comp & (dem > alt - 6))
    if not len(xs):
        return alt, None
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy
    t = np.clip(((xs - ax) * vx + (ys - ay) * vy) / L2, 0, 1)
    d = np.hypot(xs - (ax + t * vx), ys - (ay + t * vy))
    i = int(np.argmin(d + np.abs(t - 0.5) * 30))
    return alt, (int(xs[i]), int(ys[i]))


PAIRS = [
    ("Col de la Chambre", "Val Thorens", "Mottaret", 2850),
    ("Col de la Loze",    "Méribel",     "La Tania", 2304),
    ("Tougnète",          "Les Menuires", "Méribel", 2437),
]
if __name__ == "__main__":
    for name, a, b, printed in PAIRS:
        alt, p = col_between(a, b)
        if p is None:
            print("%-20s no crossing found" % name)
            continue
        print("%-20s found %5.0f m   map says %5d m   diff %+4.0f   at dem px (%d,%d)"
              % (name, alt, printed, alt - printed, p[0], p[1]))
