#!/usr/bin/env python3
"""Three candidate marks for FORCE 10.

The brief: one mark that stands for Courchevel (whose own emblem is a snow
crystal) and for Les 3 Vallees. Each direction below answers it a different
way, and each gives something up to do it -- see the notes.

  python3 tools/mark.py  ->  demo/crest/mark.json
"""
import json, math
from flake import pol, f, hexagon, arm, chevron, HEX_R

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




# ---------------------------------------------------------------------------
# Refinements of A. He picked A for its looks and said the one thing it is
# missing is the three. So: keep the six-arm flake and the gold lower half
# exactly as they are, and add a three the eye can count.
# ---------------------------------------------------------------------------

def _base():
    g, w = [hexagon((0, 0), HEX_R)], []
    for a in DOWN:
        g += _arm(a)
    for a in UP:
        w += _arm(a)
    return g, w


def a_cimes():
    """A1 -- the three gold arms end in a peak instead of a hexagonal plate.

    The three gold terminals stop being generic crystal tips and become
    mountains, so the gold is counted as three summits, not seen as a half.
    """
    g, w = [hexagon((0, 0), HEX_R)], []
    for a in DOWN:
        g.append(arm(a, HEX_R, 98, BRANCH))
        g.append(chevron(a, 118, 99, 16))
    for a in UP:
        w += _arm(a)
    return {"g": g, "w": w}


def a_cellules():
    """A2 -- three gold cells in the empty wedges, at 0/120/240.

    They touch no arm, so they are read as three separate objects floating
    in the crystal's negative space. Countable at a glance.
    """
    g, w = _base()
    for a in (0, 120, 240):
        g.append(hexagon(pol(62, a), 11, phase=a + 30))
    return {"g": g, "w": w}


def arc(R, a1, a2):
    """gold arc from a1 to a2, counter-clockwise in map degrees"""
    p1, p2 = pol(R, a1), pol(R, a2)
    large = 1 if (a2 - a1) % 360 > 180 else 0
    return "M %s A %.2f %.2f 0 %d 0 %s" % (f(p1), R, R, large, f(p2))


def a_sceau():
    """A3 -- the crystal inside a ring broken into three equal gold arcs.

    Three arcs enclosing one centre: three valleys around one mountain, and
    a seal, which is the most luxurious object a crest can be. The gaps sit
    in the empty wedges so no arm is cut. Also the only variant that fills a
    circular crop properly, which is what WhatsApp gives us.
    """
    g, w = _base()
    for c in (60, 180, 300):
        g.append(arc(116, c - 50, c + 50))
    return {"g": g, "w": w, "scale": 0.86}

def a_sceau_pur():
    """A4 -- the seal, made coherent.

    A3 puts a three-fold ring around a flake whose gold is a lower half, so
    the two symmetries disagree. Here the gold moves to 90/210/330 -- three
    arms exactly 120 degrees apart -- and the three gaps sit on them, so the
    gold arms are what break through the ring. Three gold arms, three gaps,
    three arcs: the whole mark is three-fold, and nothing has to be counted
    twice to see it.
    """
    g, w = [hexagon((0, 0), HEX_R)], []
    for a in (90, 210, 330):
        g += _arm(a)
    for a in (30, 150, 270):
        w += _arm(a)
    for c in (30, 150, 270):
        g.append(arc(116, c - 47, c + 47))
    return {"g": g, "w": w, "scale": 0.86}




# ---------------------------------------------------------------------------
# The reduction pass. Every variant above adds something. This one removes.
#
# The dendrites are three branch pairs per arm plus a hexagonal plate at each
# tip: 36 extra elements carrying no meaning. They are what dies at 24px, and
# they are why the 3+3 colour split could not be read -- not the idea, the
# noise around it. Strip them and the count comes back for free.
#
# What is left is the crystal's actual skeleton: a hexagonal core, six arms
# off its six vertices, one branch pair each at 60 degrees, one stroke weight
# throughout. The core is the signature -- it is how a real crystal grows, and
# it is the part no generic snowflake glyph has.
# ---------------------------------------------------------------------------

CORE_R = 21
ARM_R = 104
BR_AT, BR_LEN = 62, 30
ALL6 = (90, 150, 210, 270, 330, 30)
GOLD3 = (90, 210, 330)


def _skeleton(a):
    return arm(a, CORE_R, ARM_R, [(BR_AT, BR_LEN)])


def reduced_mono():
    """One colour. If a mark needs two to work, it is not a mark yet."""
    return {"g": [hexagon((0, 0), CORE_R)] + [_skeleton(a) for a in ALL6],
            "w": [], "sw": 3.4}


def reduced_three():
    """The same skeleton, three arms gold. Now there is nothing to count past."""
    return {"g": [hexagon((0, 0), CORE_R)] + [_skeleton(a) for a in GOLD3],
            "w": [_skeleton(a) for a in ALL6 if a not in GOLD3], "sw": 3.4}


def reduced_white():
    """Proof it holds with no colour at all."""
    return {"g": [], "w": [hexagon((0, 0), CORE_R)] + [_skeleton(a) for a in ALL6],
            "sw": 3.4}

if __name__ == "__main__":
    out = {"confluence": confluence(), "vallees": vallees(), "dix": dix(),
           "trillium": trillium(), "trois_pointes": trois_pointes(),
           "a_cimes": a_cimes(), "a_cellules": a_cellules(),
           "a_sceau": a_sceau(), "a_sceau_pur": a_sceau_pur(),
           "reduced_mono": reduced_mono(),
           "reduced_three": reduced_three(),
           "reduced_white": reduced_white()}
    with open("demo/crest/mark.json", "w") as fh:
        json.dump(out, fh)
    for k, v in out.items():
        print("%-14s gold %2d  white %2d" % (k, len(v["g"]), len(v["w"])))
