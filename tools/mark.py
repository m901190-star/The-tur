#!/usr/bin/env python3
"""Three candidate marks for FORCE 10.

The brief: one mark that stands for Courchevel (whose own emblem is a snow
crystal) and for Les 3 Vallees. Each direction below answers it a different
way, and each gives something up to do it -- see the notes.

  python3 tools/mark.py  ->  demo/crest/mark.json
"""
import json, math
from flake import pol, f, hexagon, arm, HEX_R

UP   = (150, 90, 30)    # the three arms in the upper half
DOWN = (210, 270, 330)  # the three arms in the lower half -- they converge
DIAG = (30, 150, 210, 330)
VERT = (90, 270)

BRANCH = [(42, 26), (66, 18), (86, 10)]


def _arm(a, r=100, tip=107):
    return [arm(a, HEX_R, r, BRANCH), hexagon(pol(tip, a), 7, phase=a)]


def confluence():
    """A -- the three valleys are the three arms that converge downward.

    Gold on 210/270/330: three strokes running into one point, which is what
    Courchevel, Meribel and Val Thorens actually do on a map. White on the
    upper three: the ridges above them. Still a six-arm crystal, so it reads
    as a snowflake first and gives up nothing of what he already approved.
    """
    g, w = [hexagon((0, 0), HEX_R)], []
    for a in DOWN:
        g += _arm(a)
    for a in UP:
        w += _arm(a)
    return {"g": g, "w": w}


def vallees():
    """B -- three literal valleys inside a crystal cell.

    Three V's, the middle one deepest, inside a hexagon. Unmistakably "3",
    unmistakably valleys. Gives up the snowflake: at a glance this is a
    mountain mark, not Courchevel's emblem.
    """
    hexo = hexagon((0, 0), 104, phase=90)
    vs, span, top = [], 52, -34
    for i, (cx, depth) in enumerate(((-span, 52), (0, 74), (span, 52))):
        half = 30 if i != 1 else 34
        vs.append("M %s L %s L %s" % (f((cx - half, top)),
                                      f((cx, top + depth)),
                                      f((cx + half, top))))
    return {"g": vs, "w": [hexo]}


def dix():
    """C -- the crystal carrying the Roman ten.

    Gold on the four diagonal arms: an X, which is 10, which is the name and
    the number of them. White on the vertical pair. Gives up the three: this
    mark says FORCE 10, it does not say Les 3 Vallees.
    """
    g, w = [hexagon((0, 0), HEX_R)], []
    for a in DIAG:
        g += _arm(a)
    for a in VERT:
        w += _arm(a)
    return {"g": g, "w": w}


TRI = (90, 210, 330)


def trillium():
    """D -- three arms, full stop.

    Three identical elements at 120 degrees read as "three" the instant you
    look, the way a trefoil does; six arms coloured 3+3 do not, because the
    eye counts a snowflake as one object and never gets to the arithmetic.
    Three dendritic arms converging on one cell is also, literally, three
    valleys meeting. Gives up the six-fold silhouette of a real flake.
    """
    g, w = [], [hexagon((0, 0), HEX_R)]
    for a in TRI:
        g += _arm(a, r=104, tip=111)
    return {"g": g, "w": w}


def trois_pointes():
    """F -- the crystal untouched, with three gold tips.

    The six-arm flake he already approved stays white and whole. The three
    is carried by three discrete gold plates, which are countable objects
    rather than a colour split -- you see three gold points, not a flake
    that happens to be half gold. Costs nothing, says both things.
    """
    g = [hexagon((0, 0), HEX_R)]
    w = []
    for a in (90, 210, 330):
        w.append(arm(a, HEX_R, 100, BRANCH))
        g.append(hexagon(pol(108, a), 9, phase=a))
    for a in (30, 150, 270):
        w += _arm(a)
    return {"g": g, "w": w}


if __name__ == "__main__":
    out = {"confluence": confluence(), "vallees": vallees(), "dix": dix(),
           "trillium": trillium(), "trois_pointes": trois_pointes()}
    with open("demo/crest/mark.json", "w") as fh:
        json.dump(out, fh)
    for k, v in out.items():
        print("%-11s gold %2d  white %2d" % (k, len(v["g"]), len(v["w"])))
