#!/usr/bin/env python3
"""Generate the snow-crystal mark on exact hexagonal geometry.

Six arms on a 60 degree grid. Three primary arms at 120 degrees apart are
long; the three between them are short. That ratio is the only place the
"three valleys" is stated -- it is in the construction, not written down.

  python3 tools/flake.py  ->  prints the <g> for each variant
"""
import math

P = []  # primary arm angles: up, lower-left, lower-right
for a in (90, 210, 330):
    P.append(a)
S = [30, 150, 270]

def pol(r, deg):
    t = math.radians(deg)
    return (r * math.cos(t), -r * math.sin(t))

def f(p):
    return "%.2f %.2f" % p

def hexagon(centre, R, phase=90):
    pts = []
    for i in range(6):
        a = phase + 60 * i
        t = math.radians(a)
        pts.append((centre[0] + R * math.cos(t), centre[1] - R * math.sin(t)))
    return "M " + " L ".join(f(p) for p in pts) + " Z"

def arm(deg, r0, r1, branches):
    """shaft plus symmetric branch pairs at +/-60 deg from the shaft"""
    d = ["M %s L %s" % (f(pol(r0, deg)), f(pol(r1, deg)))]
    for r, L in branches:
        base = pol(r, deg)
        for side in (+60, -60):
            t = math.radians(deg + side)
            tip = (base[0] + L * math.cos(t), base[1] - L * math.sin(t))
            d.append("M %s L %s" % (f(base), f(tip)))
    return " ".join(d)

def chevron(deg, r_apex, r_foot, half):
    """a peak pointing outward along `deg`"""
    apex = pol(r_apex, deg)
    out = []
    for side in (+90, -90):
        t = math.radians(deg + side)
        foot = pol(r_foot, deg)
        out.append((foot[0] + half * math.cos(t), foot[1] - half * math.sin(t)))
    return "M %s L %s L %s" % (f(out[0]), f(apex), f(out[1]))

HEX_R = 13

def variant_a():
    """dendrite crystal -- primary arms tipped with a hexagonal plate"""
    d = [hexagon((0, 0), HEX_R)]
    for a in P:
        d.append(arm(a, HEX_R, 100, [(44, 28), (68, 19), (86, 11)]))
        d.append(hexagon(pol(108, a), 8, phase=a))
    for a in S:
        d.append(arm(a, HEX_R, 62, [(40, 16)]))
    return d

def variant_c():
    """same crystal, primary arms tipped with a peak instead of a plate"""
    d = [hexagon((0, 0), HEX_R)]
    for a in P:
        d.append(arm(a, HEX_R, 96, [(44, 28), (70, 17)]))
        d.append(chevron(a, 118, 98, 17))
    for a in S:
        d.append(arm(a, HEX_R, 62, [(40, 16)]))
    return d

def variant_b():
    """reduced -- no dendrites, length alone carries the three"""
    d = [hexagon((0, 0), HEX_R)]
    for a in P:
        d.append(arm(a, HEX_R, 104, []))
        d.append(chevron(a, 104, 88, 14))
    for a in S:
        d.append(arm(a, HEX_R, 58, []))
    return d

if __name__ == "__main__":
    import io, json
    out = {k: v() for k, v in
           (("a", variant_a), ("b", variant_b), ("c", variant_c))}
    io.open("demo/crest/flake.json", "w").write(json.dumps(out))
    for k, v in out.items():
        print(k, len(v), "paths")


def crystal_arms():
    """Six equal arms. Returns [(angle, [paths])] so each can be coloured.

    Equal lengths keep the hexagonal silhouette, so it still reads as a
    snowflake. The three-ness moves into the colour: three arms gold,
    three white, alternating.
    """
    out = []
    for a in (90, 150, 210, 270, 330, 30):
        d = [arm(a, HEX_R, 100, [(42, 26), (66, 18), (86, 10)]),
             hexagon(pol(107, a), 7, phase=a)]
        out.append((a, d))
    return out
