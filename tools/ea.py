#!/usr/bin/env python3
"""The other half of the question: if EA Sports asked for this, not Apple.

Apple's discipline removes until one quiet idea is left. A sports house does
the opposite -- it asserts. Weight over hairlines, a number over a symbol, a
crest over a glyph, and it has to survive on a jersey, a beanie and a
broadcast bug rather than on a product nobody is looking at.

  python3 tools/ea.py  ->  demo/crest/ea.html
"""
import io, sys
sys.path.insert(0, "tools")
from flake import pol, f, hexagon, arm

CORE_R, ARM_R, BR_AT, BR_LEN = 21, 104, 62, 30
ALL6 = (90, 150, 210, 270, 330, 30)
GOLD3 = (90, 210, 330)
sk = lambda a: arm(a, CORE_R, ARM_R, [(BR_AT, BR_LEN)])


def crystal(sw, cls="g", scale=1.0, arms=ALL6):
    d = "".join('<path d="%s"/>' % p for p in
                [hexagon((0, 0), CORE_R)] + [sk(a) for a in arms])
    return ('<g class="%s" stroke-width="%s" transform="scale(%s)">%s</g>'
            % (cls, sw, scale, d))


def hexring(R, t):
    """a thick hexagonal ring, cut with evenodd"""
    return ('<path class="gf" fill-rule="evenodd" d="%s %s"/>'
            % (hexagon((0, 0), R), hexagon((0, 0), R - t)))


def arcpath(R, a1, a2, sweep):
    """sweep 1 runs clockwise on screen (over the top), 0 counter (along the
    bottom). Getting these the wrong way round is what sent the crest's band
    text backwards on the first pass."""
    p1, p2 = pol(R, a1), pol(R, a2)
    large = 1 if (abs(a2 - a1) % 360) > 180 else 0
    return "M %s A %.2f %.2f 0 %d %d %s" % (f(p1), R, R, large, sweep, f(p2))


def e_weight():
    """EA 1 -- the reduced skeleton at three times the stroke.

    Same geometry as the Apple pass, nothing added. Weight alone changes who
    it is talking to: this one reads from across a room.
    """
    return """<svg viewBox="-125 -125 250 250" fill="none">%s%s</svg>""" % (
        crystal(11, "g", arms=GOLD3),
        crystal(11, "w", arms=tuple(a for a in ALL6 if a not in GOLD3)))


def e_maillot(uid):
    """EA 2 -- the shirt number, with the crystal inside a hexagonal zero.

    Ten is the number on the back of the shirt, and it is also how many of
    them there are. The zero is not an oval: it is the crystal's own hexagon,
    so the snow is inside the number rather than beside it.
    """
    return """<svg viewBox="-150 -110 300 220" fill="none">
  <text class="num" x="-78" y="62" text-anchor="middle">1</text>
  <g transform="translate(48,0)">%s<g transform="scale(0.46)">%s</g></g>
</svg>""" % (hexring(86, 19), crystal(7, "w"))


def e_blason(uid):
    """EA 3 -- the club crest. Name, place, year, one roundel.

    Every id has to carry the instance's own suffix: five copies of this SVG
    sit in one page for the size test, and duplicate ids send every textPath
    to the first copy's defs.
    """
    return """<svg viewBox="-128 -128 256 256" fill="none">
  <defs><path id="t%s" d="%s"/><path id="b%s" d="%s"/></defs>
  <circle class="gs" r="123" stroke-width="2"/>
  <circle class="gs" r="117" stroke-width="5"/>
  <circle class="gs" r="88"  stroke-width="2"/>
  <text class="band"><textPath href="#t%s" startOffset="50%%" text-anchor="middle">FORCE 10</textPath></text>
  <text class="band2"><textPath href="#b%s" startOffset="50%%" text-anchor="middle">COURCHEVEL &#183; LA TANIA</textPath></text>
  <g transform="translate(0,-14) scale(0.52)">%s</g>
  <text class="yr2" x="0" y="74" text-anchor="middle">2027</text>
</svg>""" % (uid, arcpath(103, 158, 22, 1),
             uid, arcpath(103, 198, 342, 0),
             uid, uid, crystal(10, "w"))


HE = {
    "w": ("EA 1 · משקל",
          "אותו שלד מהזיקוק, פי שלושה עובי קו.<br>"
          "לא הוספתי כלום — רק משקל"),
    "m": ("EA 2 · LE MAILLOT",
          "המספר הוא הגיבור.<br>"
          "<b>והאפס הוא הגביש</b>"),
    "b": ("EA 3 · LE BLASON",
          "סמל קבוצה מלא.<br>"
          "שם, מקום, שנה — הכול בעיגול אחד"),
}
SIZES = (96, 48, 28, 16)


def build():
    makers = [("w", lambda u: e_weight()), ("m", e_maillot), ("b", e_blason)]
    cards, tests = [], []
    for key, make in makers:
        title, note = HE[key]
        cards.append('<div class="card"><div class="mk">%s</div>'
                     '<div class="he"><b>%s</b><br>%s</div></div>'
                     % (make(key + "c"), title, note))
        row = "".join('<div class="s s%d">%s</div>' % (px, make("%s%d" % (key, px)))
                      for px in SIZES)
        tests.append('<div class="scell"><div class="slab">%s</div>'
                     '<div class="srow">%s</div></div>' % (title, row))
    html = TPL.replace("@CARDS@", "".join(cards)).replace("@TESTS@", "".join(tests))
    io.open("demo/crest/ea.html", "w", encoding="utf-8").write(html)
    print("demo/crest/ea.html")


TPL = """<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@600;700&family=Assistant:wght@300;400&display=swap">
<style>
*{box-sizing:border-box}
body{margin:0;background:#06090E;padding:44px;font-family:"Assistant",sans-serif}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.card{background:#0B1018;border:1px solid rgba(201,167,92,.18);border-radius:4px;
  padding:34px 20px 20px;text-align:center}
.mk{width:232px;margin:0 auto}
.mk svg{width:100%;height:auto;display:block}
.g{stroke:#C9A75C;stroke-linecap:round;stroke-linejoin:round}
.w{stroke:#fff;stroke-linecap:round;stroke-linejoin:round}
.gf{fill:#C9A75C}
.gs{stroke:#C9A75C;fill:none}
.num{font-family:"Anton",sans-serif;font-size:196px;fill:#C9A75C}
.band{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:25px;
  fill:#E6E2D8;letter-spacing:.14em}
.band2{font-family:"Barlow Condensed",sans-serif;font-weight:700;font-size:20px;
  fill:#E6E2D8;letter-spacing:.12em}
.yr2{font-family:"Barlow Condensed",sans-serif;font-weight:600;font-size:20px;
  fill:#C9A75C;letter-spacing:.26em}
.he{margin-top:26px;padding-top:14px;border-top:1px solid rgba(255,255,255,.07);
  font-size:.78rem;color:#8A97A4;line-height:1.6}
.he b{color:#C9A75C;font-weight:400;letter-spacing:.06em}
.tests{margin-top:30px;display:grid;grid-template-columns:repeat(3,1fr);gap:28px}
.scell{background:#0B1018;border:1px solid rgba(255,255,255,.06);border-radius:4px;padding:20px}
.slab{font-size:.68rem;color:#6E7B88;letter-spacing:.1em;margin-bottom:16px;text-align:center}
.srow{display:flex;align-items:center;justify-content:center;gap:22px}
.s svg{width:100%;height:auto;display:block}
.s96{width:96px}.s48{width:48px}.s28{width:28px}.s16{width:16px}
</style></head><body>
<div class="grid">@CARDS@</div>
<div class="tests">@TESTS@</div>
</body></html>"""

if __name__ == "__main__":
    build()
