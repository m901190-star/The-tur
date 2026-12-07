# -*- coding: utf-8 -*-
"""FORCE 10 - the wood-burn badge, rebuilt as one clean vector."""
import io, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = "/tmp/claude-0/-home-user-The-tur/59221518-5b65-5048-877a-713c1f646d3d/scratchpad/mark/"
F = TTFont(HERE + "Anton.ttf")
GS, CMAP, HMTX = F.getGlyphSet(), F.getBestCmap(), F["hmtx"]
CAP = F["OS/2"].sCapHeight

def gname(c): return CMAP[ord(c)]
def adv(c):   return HMTX[gname(c)][0]
def gpath(c):
    p = SVGPathPen(GS); GS[gname(c)].draw(p); return p.getCommands()

def straight(text, cx, baseline, cap, track=0.0):
    k = cap / CAP
    w = sum(adv(c) * k for c in text) + track * (len(text) - 1)
    x, out = cx - w / 2, []
    for c in text:
        d = gpath(c)
        if d.strip():
            out.append('<path transform="translate(%.3f,%.3f) scale(%.6f,%.6f)" d="%s"/>'
                       % (x, baseline, k, -k, d))
        x += adv(c) * k + track
    return "\n".join(out)

def arched(text, cx, cy, R, cap, centre_deg=-90.0, track=0.0):
    k = cap / CAP
    ws = [adv(c) * k for c in text]
    a = math.radians(centre_deg) - (sum(ws) + track * (len(text) - 1)) / R / 2
    out = []
    for c, w in zip(text, ws):
        mid = a + (w / 2) / R
        px, py = cx + R * math.cos(mid), cy + R * math.sin(mid)
        d = gpath(c)
        if d.strip():
            out.append('<path transform="translate(%.3f,%.3f) rotate(%.4f) scale(%.6f,%.6f) '
                       'translate(%.3f,0)" d="%s"/>'
                       % (px, py, math.degrees(mid) + 90, k, -k, -w / (2 * k), d))
        a += (w + track) / R
    return "\n".join(out)

def poly(pts):
    return "M" + " L".join("%.2f %.2f" % p for p in pts) + " Z"

CX = CY = 500.0

# ----- the range: three peaks, two valleys between them ---------------------
BASE_Y = 688.0
L0, R0 = 150.0, 860.0
PK_L, PK_C, PK_R = (272.0, 508.0), (505.0, 360.0), (757.0, 495.0)
SD_L, SD_R = (380.0, 604.0), (655.0, 596.0)
RIDGE = [(L0, BASE_Y), PK_L, SD_L, PK_C, SD_R, PK_R, (R0, BASE_Y)]
MOUNTAIN = poly(RIDGE)

def on_edge(apex, foot, y):
    t = (y - apex[1]) / (foot[1] - apex[1])
    return apex[0] + (foot[0] - apex[0]) * t

def snowline(apex, lfoot, rfoot, y, th, teeth=5, amp=16.0, over=22.0):
    """A jagged slot cut right across a peak: the snow cap floats above it."""
    xl = on_edge(apex, lfoot, y) - over
    xr = on_edge(apex, rfoot, y) + over
    top = []
    for i in range(teeth + 1):
        x = xl + (xr - xl) * i / teeth
        top.append((x, y + (-amp / 2 if i % 2 == 0 else amp / 2)))
    bot = [(x, yy + th) for x, yy in reversed(top)]
    return poly(top + bot)

SNOW = " ".join([
    snowline(PK_C, SD_L, SD_R, 440, 13, teeth=6, amp=15, over=7),
    snowline(PK_L, (L0, BASE_Y), SD_L, 558, 10, teeth=5, amp=10, over=5),
    snowline(PK_R, SD_R, (R0, BASE_Y), 550, 10, teeth=5, amp=10, over=5),
])

SUN, SUN_R = (505.0, 472.0), 150.0

def arc_band(c, r, w, a0, a1):
    ro, ri = r + w / 2, r - w / 2
    P = lambda rr, a: (c[0] + rr * math.cos(math.radians(a)), c[1] + rr * math.sin(math.radians(a)))
    big = 1 if abs(a1 - a0) > 180 else 0
    return ("M%.2f %.2f A%.2f %.2f 0 %d 1 %.2f %.2f L%.2f %.2f A%.2f %.2f 0 %d 0 %.2f %.2f Z"
            % (*P(ro, a0), ro, ro, big, *P(ro, a1), *P(ri, a1), ri, ri, big, *P(ri, a0)))

def rays(c, r_in, r_out, n, a0, a1, w):
    out = []
    for i in range(n):
        t = math.radians(a0 + (a1 - a0) * i / (n - 1))
        ca, sa = math.cos(t), math.sin(t)
        nx, ny = -sa, ca
        hi, ho = w / 2, w * 0.30
        out.append(poly([
            (c[0] + ca * r_in + nx * hi, c[1] + sa * r_in + ny * hi),
            (c[0] + ca * r_out + nx * ho, c[1] + sa * r_out + ny * ho),
            (c[0] + ca * r_out - nx * ho, c[1] + sa * r_out - ny * ho),
            (c[0] + ca * r_in - nx * hi, c[1] + sa * r_in - ny * hi)]))
    return " ".join(out)


# ---- the crystal: Courchevel's snowflake, drawn on our own hexagon ----
CRY_C, CRY_R = (505.0, 398.0), 172.0

def _cap(p0, p1, w):
    """a bar with round ends, as rect + two discs (nonzero fill unions them)"""
    r = w / 2.0
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    q = [(p0[0] + nx * r, p0[1] + ny * r), (p1[0] + nx * r, p1[1] + ny * r),
         (p1[0] - nx * r, p1[1] - ny * r), (p0[0] - nx * r, p0[1] - ny * r)]
    out = [poly(q)]
    for c in (p0, p1):
        out.append("M%.2f %.2f a%.2f %.2f 0 1 0 %.2f 0 a%.2f %.2f 0 1 0 %.2f 0 Z"
                   % (c[0] - r, c[1], r, r, 2 * r, r, r, -2 * r))
    return " ".join(out)

def crystal(c=None, R=None, heavy=False, spurs=3):
    c = c or CRY_C
    R = R or CRY_R
    k = 1.55 if heavy else 1.0
    P = lambda rr, a: (c[0] + rr * math.cos(math.radians(a)), c[1] - rr * math.sin(math.radians(a)))
    d = []
    hr = R * 0.165
    hx = [P(hr, 90 + 60 * i) for i in range(6)]
    for i in range(6):
        d.append(_cap(hx[i], hx[(i + 1) % 6], 14.0 * k))
    plan = [(0.40, 0.30, 13.5, 60), (0.68, 0.235, 12.5, 60), (0.955, 0.175, 12.0, 52)][:spurs]
    for j in range(6):
        a = 90 + 60 * j
        d.append(_cap(P(hr * 0.8, a), P(R, a), 17.0 * k))
        for at, ln, w, ang in plan:
            base = P(at * R, a)
            for side in (+1, -1):
                t = math.radians(a + side * ang)
                d.append(_cap(base, (base[0] + ln * R * math.cos(t),
                                     base[1] - ln * R * math.sin(t)), w * k))
    return " ".join(d)

def build(with_ring=True, bottom="COURCHEVEL · LA TANIA", year="2027"):
    p = []
    if with_ring:
        p.append('<circle cx="500" cy="500" r="466" fill="none" stroke-width="11" stroke="currentColor"/>')
        p.append('<circle cx="500" cy="500" r="444" fill="none" stroke-width="3.5" stroke="currentColor"/>')
    p.append(arched("FORCE 10", CX, CY, 344, 92, track=5))
    p.append('<g clip-path="url(#above)">')
    p.append('<path d="%s"/>' % crystal())
    p.append('</g>')
    p.append('<path fill-rule="evenodd" d="%s %s"/>' % (MOUNTAIN, SNOW))
    p.append(straight(bottom, CX, 790, 46, track=4))
    if year:
        p.append(straight(year, CX, 862, 31, track=11))
    return "\n".join(p)

def build_mark(micro=False):
    """The symbol alone - crystal and range - for small sizes and square crops."""
    p = []
    p.append('<g clip-path="url(#above)">')
    if micro:
        p.append('<path d="%s"/>' % crystal(R=152.0, heavy=True, spurs=0))
    else:
        p.append('<path d="%s"/>' % crystal())
    p.append('</g>')
    p.append('<path%s d="%s"/>' % ("" if micro else ' fill-rule="evenodd"',
                                   MOUNTAIN if micro else MOUNTAIN + " " + SNOW))
    return "\n".join(p)

def build_nano():
    """16-24px: the range and a six-spoke star. Anything finer fills in."""
    c, R = (505.0, 398.0), 150.0
    P = lambda a: (c[0] + R * math.cos(math.radians(a)), c[1] - R * math.sin(math.radians(a)))
    d = [_cap(P(a), P(a + 180), 42.0) for a in (90, 30, 150)]
    return ('<g clip-path="url(#above)"><path d="%s"/></g>\n<path d="%s"/>'
            % (" ".join(d), MOUNTAIN))

MARK_BOX = "110 49 790 790"

def svg(body, fg="#C9A961", bg=None, size=1000, box="0 0 1000 1000"):
    rect = ('<rect x="-500" y="-500" width="2000" height="2000" fill="%s"/>' % bg) if bg else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" width="%d" height="%d">\n'
            '<defs><clipPath id="above"><path d="M0 0 H1000 V%.1f %s Z"/></clipPath></defs>\n%s'
            '<g fill="%s" color="%s" stroke="none">\n%s\n</g>\n</svg>'
            % (box, size, size, BASE_Y, " ".join("L%.2f %.2f" % q for q in reversed(RIDGE)),
               rect, fg, fg, body))

if __name__ == "__main__":
    out = (("badge-gold",  "#C9A961", "#0E1A28", build, {}, None),
           ("badge-ink",   "#14263C", "#EFE7D8", build, {}, None),
           ("badge-plain", "#C9A961", "#0E1A28", build, {"with_ring": False}, None),
           ("badge-noyear","#C9A961", "#0E1A28", build, {"year": None}, None),
           ("mark",        "#C9A961", "#0E1A28", build_mark, {}, MARK_BOX),
           ("mark-ink",    "#14263C", "#EFE7D8", build_mark, {}, MARK_BOX),
           ("micro",       "#C9A961", "#0E1A28", build_mark, {"micro": True}, MARK_BOX),
           ("badge-flat",  "#C9A961", None,      build, {}, None),
           ("mark-flat",   "#C9A961", None,      build_mark, {}, MARK_BOX),
           ("nano",        "#C9A961", "#0E1A28", build_nano, {}, MARK_BOX),
           ("nano-flat",   "#C9A961", None,      build_nano, {}, MARK_BOX),
           ("badge-bw",    "#000000", "#FFFFFF", build, {}, None),
           ("badge-bw-inv","#FFFFFF", "#000000", build, {}, None),
           ("mark-bw",     "#000000", "#FFFFFF", build_mark, {}, MARK_BOX),
           ("mark-bw-inv", "#FFFFFF", "#000000", build_mark, {}, MARK_BOX))
    for name, fg, bg, fn, kw, box in out:
        io.open(HERE + name + ".svg", "w", encoding="utf-8").write(
            svg(fn(**kw), fg, bg, box=box or "0 0 1000 1000"))
    print("wrote", len(out), "svg")
