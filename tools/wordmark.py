#!/usr/bin/env python3
"""FORCE with the ten hidden inside it -- his idea.

The F doubles as the 1 and the O is the crystal, so F-O reads 1-0 and the
word carries the number without printing it twice. That only works if the
F keeps reading as an F: the 1's flag is a wedge on the LEFT of the stem,
which no F has, so the whole thing rests on whether two arms are enough to
hold the letter against it.

  python3 tools/wordmark.py  ->  demo/crest/wordmark.html
"""
import io, sys
sys.path.insert(0, "tools")
from flake import hexagon, arm
from force10 import crystal, hexring, GOLD, SNOW, INK

CAP = 160          # cap height; everything is derived from it
BASE = 200         # baseline
TOP = BASE - CAP   # 40
STEM = 38


def f_one(colour):
    """F and 1 in one glyph. Stem and two arms make the F; the wedge on the
    left of the stem is the 1's flag."""
    x0, x1 = 30, 30 + STEM
    d = ("M 0 %d L %d %d L %d %d L %d %d L %d %d L %d %d L %d %d "
         "L %d %d L %d %d L %d %d L %d %d L %d %d Z") % (
        TOP + 34,                 # flag tip
        x0, TOP,                  # up to cap line
        x0 + 100, TOP,            # along the cap line, top arm
        x0 + 100, TOP + 36,
        x1, TOP + 36,
        x1, TOP + 62,             # down to the middle arm
        x0 + 82, TOP + 62,
        x0 + 82, TOP + 92,
        x1, TOP + 92,
        x1, BASE,                 # stem to baseline
        x0, BASE,
        x0, TOP + 50)             # back up; wedge closes to the tip
    return '<path fill="%s" d="%s"/>' % (colour, d)


def f_split(stem, arms):
    """The F, untouched, in two colours.

    His idea was the F doubling as the 1. Drawing a 1's flag onto the F (see
    f_one) damages the letter without delivering the number -- you read a
    broken F, not a ten. The stem alone IS a 1 when a 0 stands next to it, so
    this leaves the letterform exactly as it should be and splits the colour
    instead: stem and hexagon in gold read "10", the two arms fill it back
    into an F. Both readings are true at once and neither costs the other
    anything."""
    x0, x1 = 0, STEM
    stem_d = "M %d %d L %d %d L %d %d L %d %d Z" % (
        x0, TOP, x1, TOP, x1, BASE, x0, BASE)
    top_d = "M %d %d L %d %d L %d %d L %d %d Z" % (
        x1, TOP, x0 + 100, TOP, x0 + 100, TOP + 36, x1, TOP + 36)
    mid_d = "M %d %d L %d %d L %d %d L %d %d Z" % (
        x1, TOP + 62, x0 + 82, TOP + 62, x0 + 82, TOP + 92, x1, TOP + 92)
    return ('<path fill="%s" d="%s"/><path fill="%s" d="%s"/>'
            '<path fill="%s" d="%s"/>' % (arms, top_d, arms, mid_d,
                                          stem, stem_d))


def f_ghost(stem, outline, w=3.4):
    """stem solid (the 1), the two arms as outline only -- the hardest push:
    the digits are the only filled things in the word."""
    x0, x1 = 0, STEM
    stem_d = "M %d %d L %d %d L %d %d L %d %d Z" % (
        x0, TOP, x1, TOP, x1, BASE, x0, BASE)
    top_d = "M %d %d L %d %d L %d %d L %d %d Z" % (
        x1, TOP, x0 + 100, TOP, x0 + 100, TOP + 36, x1, TOP + 36)
    mid_d = "M %d %d L %d %d L %d %d L %d %d Z" % (
        x1, TOP + 62, x0 + 82, TOP + 62, x0 + 82, TOP + 92, x1, TOP + 92)
    o = ('<path fill="none" stroke="%s" stroke-width="%s" d="%s"/>'
         '<path fill="none" stroke="%s" stroke-width="%s" d="%s"/>'
         % (outline, w, top_d, outline, w, mid_d))
    return o + '<path fill="%s" d="%s"/>' % (stem, stem_d)


def f_plain(colour):
    """the control: an ordinary F, no flag"""
    x0, x1 = 0, STEM
    d = ("M %d %d L %d %d L %d %d L %d %d L %d %d L %d %d "
         "L %d %d L %d %d L %d %d L %d %d Z") % (
        x0, TOP, x0 + 100, TOP, x0 + 100, TOP + 36, x1, TOP + 36,
        x1, TOP + 62, x0 + 82, TOP + 62, x0 + 82, TOP + 92, x1, TOP + 92,
        x1, BASE, x0, BASE)
    return '<path fill="%s" d="%s"/>' % (colour, d)


def o_hex(ring, flake, cy=None):
    """the O: the crystal's hexagon, sized to the cap height"""
    R = CAP / 2.0
    cy = cy if cy is not None else BASE - R
    return ('<g transform="translate(0,%.1f) scale(%.4f)">%s'
            '<g transform="scale(0.44)">%s</g></g>'
            % (cy, R / 86.0, hexring(86, 21, ring), crystal(8, flake)))


def word(num=GOLD, rest=SNOW, flake=SNOW, mode="split", gap=26):
    """FORCE, laid out by hand: the F, the hexagon O, then RCE in Anton.

    mode: "split" -- gold stem, white arms (the ten reads in the gold)
          "flag"  -- the F carrying a 1's flag (his idea, drawn literally)
          "plain" -- an ordinary F, one colour (the control)
    """
    fw = 130 if mode == "flag" else 100
    ow = CAP * 0.8661                      # hexagon width = cos(30)*2R
    x_o = fw + gap + ow / 2.0
    x_r = fw + gap + ow + gap
    f = {"flag": lambda: f_one(num),
         "plain": lambda: f_plain(rest),
         "split": lambda: f_split(num, rest),
         "ghost": lambda: f_ghost(num, rest)}[mode]()
    o = ('<g transform="translate(%.1f,0)">%s</g>'
         % (x_o, o_hex(rest if mode == "plain" else num, flake)))
    if mode == "ghost":
        rce = ('<text class="rce" direction="ltr" unicode-bidi="bidi-override"'
               ' fill="none" stroke="%s" stroke-width="3.4" x="%.1f" y="%d">RCE</text>'
               % (rest, x_r, BASE))
    else:
        rce = ('<text class="rce" direction="ltr" unicode-bidi="bidi-override"'
               ' fill="%s" x="%.1f" y="%d">RCE</text>'
               % (rest, x_r, BASE))
    return ('<svg viewBox="-6 %d %d %d" direction="ltr">%s%s%s</svg>'
            % (TOP - 14, x_r + 396, CAP + 34, f, o, rce))


SUP = """
  <div class="rule"></div>
  <div class="l1">COURCHEVEL &middot; LA TANIA</div>
  <div class="l2">LES 3 VALL&Eacute;ES &middot; 1400 M</div>
  <div class="l3">2027</div>"""


def build():
    LV = [
        ("1 \u00b7 \u05dc\u05d1\u05df \u05de\u05dc\u05d0", "split", SNOW,
         "\u05de\u05d4 \u05e9\u05d4\u05e8\u05d0\u05d9\u05ea\u05d9 \u05e7\u05d5\u05d3\u05dd. "
         "\u05d4\u05dc\u05d1\u05df \u05d7\u05d6\u05e7 \u05db\u05de\u05d5 \u05d4\u05d6\u05d4\u05d1, "
         "\u05d0\u05d6 \u05d4-10 \u05dc\u05d0 \u05e7\u05d5\u05e4\u05e5"),
        ("2 \u00b7 \u05d0\u05e4\u05d5\u05e8 \u05d1\u05d4\u05d9\u05e8", "split", "#8B97A3",
         "\u05d4\u05e9\u05d0\u05e8 \u05e0\u05e1\u05d5\u05d2 \u05e6\u05e2\u05d3 \u05d0\u05d7\u05d3. "
         "\u05d4-10 \u05de\u05ea\u05d7\u05d9\u05dc \u05dc\u05d4\u05d5\u05d1\u05d9\u05dc"),
        ("3 \u00b7 \u05d0\u05e4\u05d5\u05e8 \u05db\u05d4\u05d4", "split", "#44505E",
         "<b>\u05e2\u05db\u05e9\u05d9\u05d5 \u05e8\u05d5\u05d0\u05d9\u05dd 10 \u05dc\u05e4\u05e0\u05d9 "
         "\u05e9\u05e8\u05d5\u05d0\u05d9\u05dd FORCE</b>"),
        ("4 \u00b7 \u05e7\u05d5\u05d5\u05d9 \u05de\u05ea\u05d0\u05e8 \u05d1\u05dc\u05d1\u05d3", "ghost", "#C9A75C",
         "\u05d4\u05d3\u05d7\u05d9\u05e4\u05d4 \u05d4\u05db\u05d9 \u05d7\u05d6\u05e7\u05d4 \u2014 "
         "\u05d4\u05e1\u05e4\u05e8\u05d5\u05ea \u05d4\u05df \u05d4\u05d3\u05d1\u05e8 "
         "\u05d4\u05d9\u05d7\u05d9\u05d3 \u05e9\u05de\u05dc\u05d0 \u05d1\u05de\u05d9\u05dc\u05d4"),
    ]
    panels = [(lab, word(mode=m, rest=c), "", n) for lab, m, c, n in LV]
    cards = "".join(
        '<div class="panel"><div class="lab">%s</div><div class="wm">%s</div>%s'
        '%s</div>' % (lab, svg, sup,
                      ('<div class="note">%s</div>' % n) if n else "")
        for lab, svg, sup, n in panels)
    sizes = "".join('<div style="width:%dpx">%s</div>' % (px, word(rest="#44505E"))
                    for px in (460, 300, 190, 120, 76))
    html = TPL.replace("@CARDS@", cards).replace("@SIZES@", sizes)
    io.open("demo/crest/wordmark.html", "w", encoding="utf-8").write(html)
    print("demo/crest/wordmark.html")


TPL = """<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600&family=Assistant:wght@300;400&display=swap">
<style>
*{box-sizing:border-box}
body{margin:0;background:#06090E;padding:40px;font-family:"Assistant",sans-serif}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:26px}
.panel{background:#0B1018;border:1px solid rgba(201,167,92,.18);border-radius:4px;
  padding:24px 30px 28px;text-align:center}
.lab{font-size:.66rem;color:#6E7B88;letter-spacing:.14em;margin-bottom:24px}
.wm{width:100%;max-width:440px;margin:0 auto}
.wm svg,.srow div svg{width:100%;height:auto;display:block}
.rce{font-family:"Anton",sans-serif;font-size:220px;letter-spacing:4px;
  direction:ltr;unicode-bidi:bidi-override}
.note{margin-top:24px;font-size:.76rem;color:#8A97A4;line-height:1.6}
.rule{width:54px;height:1px;background:#C9A75C;margin:24px auto 18px;opacity:.85}
.l1{font-family:"Barlow Condensed",sans-serif;font-weight:600;font-size:.9rem;
  letter-spacing:.24em;color:#E6E2D8;direction:ltr;text-indent:.24em}
.l2{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:.82rem;
  letter-spacing:.24em;color:#C9A75C;direction:ltr;text-indent:.24em;margin-top:6px}
.l3{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:.9rem;
  letter-spacing:.38em;color:#8C9AA8;direction:ltr;text-indent:.38em;margin-top:14px}
.strip{margin-top:26px;background:#0B1018;border:1px solid rgba(255,255,255,.06);
  border-radius:4px;padding:26px}
.striplab{font-size:.66rem;color:#6E7B88;letter-spacing:.12em;margin-bottom:20px;text-align:center}
.srow{display:flex;align-items:center;justify-content:center;gap:28px;flex-wrap:wrap}
</style></head><body>
<div class="grid">@CARDS@</div>
<div class="strip"><div class="striplab">בירידה · 420 עד 64 פיקסל רוחב</div><div class="srow">@SIZES@</div></div>
</body></html>"""

if __name__ == "__main__":
    build()
