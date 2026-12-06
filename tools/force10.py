#!/usr/bin/env python3
"""FORCE 10 -- the identity, built around the chosen mark.

The mark is the shirt number with the crystal inside a hexagonal zero. That
creates one problem worth naming: the mark already says "10", so a wordmark
reading "FORCE 10" underneath says it twice. The lockups below solve it by
letting the mark BE the ten -- the type only ever supplies "FORCE".

  python3 tools/force10.py  ->  demo/crest/force10.html
"""
import io, sys
sys.path.insert(0, "tools")
from flake import pol, f, hexagon, arm

CORE_R, ARM_R, BR_AT, BR_LEN = 21, 104, 62, 30
ALL6 = (90, 150, 210, 270, 330, 30)
sk = lambda a: arm(a, CORE_R, ARM_R, [(BR_AT, BR_LEN)])

GOLD, SNOW, INK = "#C9A75C", "#FFFFFF", "#0B1018"


def crystal(sw, colour, scale=1.0):
    d = "".join('<path d="%s"/>' % p for p in
                [hexagon((0, 0), CORE_R)] + [sk(a) for a in ALL6])
    return ('<g fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" '
            'stroke-linejoin="round" transform="scale(%s)">%s</g>'
            % (colour, sw, scale, d))


def hexring(R, t, colour):
    return ('<path fill="%s" fill-rule="evenodd" d="%s %s"/>'
            % (colour, hexagon((0, 0), R), hexagon((0, 0), R - t)))


def zero(ring=GOLD, flake=SNOW, R=86, t=19):
    """the hexagonal zero with the crystal inside it"""
    return '%s<g transform="scale(0.46)">%s</g>' % (
        hexring(R, t, ring), crystal(7, flake))


def mark(ring=GOLD, flake=SNOW, box=118):
    """the mark on its own: a hexagonal zero, nothing else"""
    return ('<svg viewBox="-%d -%d %d %d">%s</svg>'
            % (box, box, box * 2, box * 2, zero(ring, flake)))


def ten(num=GOLD, ring=GOLD, flake=SNOW):
    """the full 1 + hexagonal zero"""
    return """<svg viewBox="-150 -108 300 216">
  <text class="num" fill="%s" x="-78" y="62" text-anchor="middle">1</text>
  <g transform="translate(48,0)">%s</g>
</svg>""" % (num, zero(ring, flake))


def micro(ring=GOLD, flake=SNOW):
    """The favicon mark. Below about 28px the branch pairs fill in and the
    crystal turns to mush, so the small size gets its own drawing: six bare
    arms, a slightly larger core, and a heavier stroke. Same skeleton, fewer
    facts -- which is what every typeface does for small sizes too."""
    d = "".join('<path d="%s"/>' % p for p in
                [hexagon((0, 0), 30)] + [arm(a, 30, ARM_R, []) for a in ALL6])
    inner = ('<g fill="none" stroke="%s" stroke-width="13" stroke-linecap="round" '
             'stroke-linejoin="round" transform="scale(0.44)">%s</g>' % (flake, d))
    return ('<svg viewBox="-118 -118 236 236">%s%s</svg>'
            % (hexring(96, 24, ring), inner))


SUPPORT = """
  <div class="rule"></div>
  <div class="l1">COURCHEVEL &middot; LA TANIA</div>
  <div class="l2">LES 3 VALL&Eacute;ES &middot; 1400 M</div>
  <div class="l3">2027</div>"""


def build():
    panels = [
        ('<div class="panel"><div class="lab">ראשי · מוערם</div>'
         '<div class="word">FORCE</div><div class="ten">%s</div>%s</div>'
         % (ten(), SUPPORT)),
        ('<div class="panel"><div class="lab">משני · שורה אחת</div>'
         '<div class="row"><span class="wordh">FORCE</span>'
         '<span class="tenh">%s</span></div>%s</div>' % (ten(), SUPPORT)),
        ('<div class="panel"><div class="lab">הסמל לבד · אווטר</div>'
         '<div class="avi">%s</div>'
         '<div class="note">לוואטסאפ, פאביקון,'
         ' איקון — המשושה ממלא'
         ' חיתוך עגול</div></div>' % mark()),
        ('<div class="panel light"><div class="lab">הפוך · רקע בהיר</div>'
         '<div class="word">FORCE</div><div class="ten">%s</div>%s</div>'
         % (ten(num=INK, ring=INK, flake=GOLD), SUPPORT)),
    ]
    sizes = "".join(
        '<div class="s" style="width:%dpx">%s</div>' % (px, ten())
        for px in (240, 150, 96, 58, 34))
    marks = "".join(
        '<div class="s" style="width:%dpx">%s</div>' % (px, mark())
        for px in (112, 64, 40, 28, 18))
    html = (TPL.replace("@PANELS@", "".join(panels))
               .replace("@SIZES@", sizes).replace("@MARKS@", marks))
    io.open("demo/crest/force10.html", "w", encoding="utf-8").write(html)
    print("demo/crest/force10.html")


TPL = """<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600;700&family=Assistant:wght@300;400&display=swap">
<style>
*{box-sizing:border-box}
body{margin:0;background:#06090E;padding:40px;font-family:"Assistant",sans-serif}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:24px}
.panel{background:#0B1018;border:1px solid rgba(201,167,92,.18);border-radius:4px;
  padding:22px 20px 26px;text-align:center}
.panel.light{background:#EFEBE1;border-color:rgba(11,16,24,.16)}
.lab{font-size:.64rem;color:#6E7B88;letter-spacing:.14em;margin-bottom:20px}
.panel.light .lab{color:#6B6557}
.word{font-family:"Anton",sans-serif;font-size:1.44rem;color:#fff;
  letter-spacing:.42em;text-indent:.42em;direction:ltr;line-height:1}
.panel.light .word{color:#0B1018}
.ten{width:188px;margin:10px auto 0}
.ten svg,.tenh svg,.avi svg{width:100%;height:auto;display:block}
.num{font-family:"Anton",sans-serif;font-size:196px}
.row{display:flex;align-items:center;justify-content:center;gap:18px;direction:ltr;margin-top:26px}
.wordh{font-family:"Anton",sans-serif;font-size:2.5rem;color:#fff;letter-spacing:.1em}
.tenh{width:142px;display:block}
.avi{width:150px;margin:26px auto 0}
.note{margin-top:26px;font-size:.74rem;color:#8A97A4;line-height:1.6}
.rule{width:54px;height:1px;background:#C9A75C;margin:22px auto 18px;opacity:.85}
.panel.light .rule{background:#0B1018;opacity:.5}
.l1{font-family:"Barlow Condensed",sans-serif;font-weight:600;font-size:.88rem;
  letter-spacing:.24em;color:#E6E2D8;direction:ltr;text-indent:.24em}
.l2{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:.8rem;
  letter-spacing:.24em;color:#C9A75C;direction:ltr;text-indent:.24em;margin-top:6px}
.l3{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:.88rem;
  letter-spacing:.38em;color:#8C9AA8;direction:ltr;text-indent:.38em;margin-top:14px}
.panel.light .l1{color:#0B1018}
.panel.light .l2{color:#9A7B33}
.panel.light .l3{color:#5E6873}
.strip{margin-top:26px;background:#0B1018;border:1px solid rgba(255,255,255,.06);
  border-radius:4px;padding:24px}
.striplab{font-size:.66rem;color:#6E7B88;letter-spacing:.12em;margin-bottom:18px;text-align:center}
.srow{display:flex;align-items:center;justify-content:center;gap:30px}
</style></head><body>
<div class="grid">@PANELS@</div>
<div class="strip"><div class="striplab">הלוקאפ בירידה · 240 עד 34 פיקסל</div><div class="srow">@SIZES@</div></div>
<div class="strip"><div class="striplab">הסמל לבד · 112 עד 18 פיקסל</div><div class="srow">@MARKS@</div></div>
</body></html>"""

if __name__ == "__main__":
    build()
