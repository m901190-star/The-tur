#!/usr/bin/env python3
"""FORCE 10 -- the locked identity and its deliverables.

The logo is the word FORCE with the crystal standing in for the O. The F's
stem and the hexagon are gold, so they also read 1-0; the arms and RCE are
white, so the word stays a word. One object, two readings.

  python3 tools/final.py  ->  demo/crest/final.html, avatar.html
"""
import io, sys
sys.path.insert(0, "tools")
from wordmark import word, SUP
from force10 import micro, GOLD, SNOW, INK

SHEET = """<!doctype html>
<html lang="he" dir="rtl"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600&family=Assistant:wght@300;400&display=swap">
<style>
*{box-sizing:border-box}
body{margin:0;background:#06090E;padding:40px;font-family:"Assistant",sans-serif}
.grid{display:grid;grid-template-columns:1.35fr 1.35fr .7fr;gap:26px;align-items:stretch}
.panel{background:#0B1018;border:1px solid rgba(201,167,92,.18);border-radius:4px;
  padding:26px 28px 30px;text-align:center}
.panel.light{background:#EFEBE1;border-color:rgba(11,16,24,.16)}
.lab{font-size:.66rem;color:#6E7B88;letter-spacing:.14em;margin-bottom:26px}
.panel.light .lab{color:#6B6557}
.wm{width:100%;margin:0 auto}
.wm svg,.avi svg{width:100%;height:auto;display:block}
.rce{font-family:"Anton",sans-serif;font-size:220px;letter-spacing:4px;
  direction:ltr;unicode-bidi:bidi-override}
.avi{width:112px;margin:16px auto 0}
.note{margin-top:22px;font-size:.74rem;color:#8A97A4;line-height:1.6}
.rule{width:54px;height:1px;background:#C9A75C;margin:26px auto 18px;opacity:.85}
.panel.light .rule{background:#0B1018;opacity:.5}
.l1{font-family:"Barlow Condensed",sans-serif;font-weight:600;font-size:.9rem;
  letter-spacing:.24em;color:#E6E2D8;direction:ltr;text-indent:.24em}
.l2{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:.82rem;
  letter-spacing:.24em;color:#C9A75C;direction:ltr;text-indent:.24em;margin-top:6px}
.l3{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:.9rem;
  letter-spacing:.38em;color:#8C9AA8;direction:ltr;text-indent:.38em;margin-top:14px}
.panel.light .l1{color:#0B1018}
.panel.light .l2{color:#9A7B33}
.panel.light .l3{color:#5E6873}
.strip{margin-top:26px;background:#0B1018;border:1px solid rgba(255,255,255,.06);
  border-radius:4px;padding:26px}
.striplab{font-size:.66rem;color:#6E7B88;letter-spacing:.12em;margin-bottom:20px;text-align:center}
.srow{display:flex;align-items:center;justify-content:center;gap:30px;flex-wrap:wrap}
</style></head><body>
<div class="grid">
  <div class="panel"><div class="lab">ראשי · רקע כהה</div>
    <div class="wm">@W_DARK@</div>@SUP@</div>
  <div class="panel light"><div class="lab">הפוך · רקע בהיר</div>
    <div class="wm">@W_LIGHT@</div>@SUP@</div>
  <div class="panel"><div class="lab">הסמל לבד</div>
    <div class="avi">@MARK@</div>
    <div class="note">לפאביקון ולכל מקום
      שבו אין מקום למילה</div></div>
</div>
<div class="strip"><div class="striplab">בירידה · 520 עד 90 פיקסל רוחב</div>
<div class="srow">@SIZES@</div></div>
</body></html>"""

AVATAR = """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow+Condensed:wght@500;600&display=swap">
<style>
*{box-sizing:border-box}
html,body{margin:0;width:1000px;height:1000px;background:#06090E;overflow:hidden}
.wrap{width:1000px;height:1000px;display:flex;align-items:center;justify-content:center}
#blk{text-align:center}
.wm{width:764px;margin:0 auto}
.wm svg{width:100%;height:auto;display:block}
.rce{font-family:"Anton",sans-serif;font-size:220px;letter-spacing:4px;
  direction:ltr;unicode-bidi:bidi-override}
.rule{width:92px;height:2px;background:#C9A75C;margin:40px auto 30px;opacity:.9}
.l1{font-family:"Barlow Condensed",sans-serif;font-weight:600;font-size:40px;
  letter-spacing:.24em;color:#E6E2D8;direction:ltr;text-indent:.24em}
.l2{font-family:"Barlow Condensed",sans-serif;font-weight:500;font-size:34px;
  letter-spacing:.26em;color:#C9A75C;direction:ltr;text-indent:.26em;margin-top:12px}
.guide{position:absolute;left:50px;top:50px;width:900px;height:900px;
  border:2px dashed rgba(255,0,0,.55);border-radius:50%;pointer-events:none}
</style></head><body>
<div class="wrap"><div id="blk">
  <div class="wm">@W@</div>
  <div class="rule"></div>
  <div class="l1">COURCHEVEL &middot; LA TANIA</div>
  <div class="l2">2027</div>
</div></div>@GUIDE@</body></html>"""


def build():
    dark = word(mode="split", num=GOLD, rest=SNOW, flake=SNOW)
    # on cream the gold has to darken or it disappears; keeping the
    # split matters more than keeping the exact hue, or the ten is lost
    light = word(mode="split", num="#9A7B33", rest=INK, flake=INK)
    sizes = "".join('<div style="width:%dpx">%s</div>' % (px, dark)
                    for px in (520, 340, 220, 140, 90))
    io.open("demo/crest/final.html", "w", encoding="utf-8").write(
        SHEET.replace("@W_DARK@", dark).replace("@W_LIGHT@", light)
             .replace("@MARK@", micro()).replace("@SUP@", SUP)
             .replace("@SIZES@", sizes))
    io.open("demo/crest/avatar-final.html", "w", encoding="utf-8").write(
        AVATAR.replace("@W@", dark).replace("@GUIDE@", ""))
    io.open("demo/crest/avatar-guide.html", "w", encoding="utf-8").write(
        AVATAR.replace("@W@", dark).replace("@GUIDE@", '<div class="guide"></div>'))
    print("final.html, avatar-final.html, avatar-guide.html")


if __name__ == "__main__":
    build()
