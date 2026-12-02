"""The real ground profile from Val Thorens home to La Tania,
as an SVG path — so the line in the logo is their own mountain,
not a decorative zigzag."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render import sample, MPP
from geo import ll2px, PLACES

LEG = ["Val Thorens", "Col de la Chambre", "Mottaret", "Méribel", "La Tania"]
pts = [ll2px(*PLACES[n][:2]) for n in LEG]

xs, ys, dist = [], [], 0.0
prev = None
for i in range(len(pts) - 1):
    a, b = pts[i], pts[i + 1]
    steps = 90
    for k in range(steps + 1):
        if i and k == 0:
            continue
        t = k / steps
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        h = float(sample(np.array([x]), np.array([y]))[0])
        if prev is not None:
            dist += math.hypot(x - prev[0], y - prev[1]) * MPP
        prev = (x, y)
        xs.append(dist)
        ys.append(h)

xs = np.array(xs); ys = np.array(ys)
# smooth a little so 27 m pixels do not look like noise
k = np.ones(9) / 9.0
ys = np.convolve(ys, k, mode="same")
ys[:5] = ys[5]; ys[-5:] = ys[-6]

W, H = 300.0, 58.0
px = xs / xs.max() * W
lo, hi = ys.min(), ys.max()
py = H - (ys - lo) / (hi - lo) * (H - 6) - 2

d = "M0 %.1f" % H
for i in range(0, len(px), 3):
    d += " L%.1f %.1f" % (px[i], py[i])
d += " L%.1f %.1f L%.1f %.1f Z" % (W, py[-1], W, H)

print("length %.1f km   low %.0f m   high %.0f m   points %d"
      % (xs.max() / 1000, lo, hi, len(px)))
print()
print(d)
