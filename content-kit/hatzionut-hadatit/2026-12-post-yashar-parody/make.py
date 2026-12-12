"""Parody of the 'ישר! עם איזנקוט.' logo: big word swapped (לך! / סע! / רמאי!), bottom line 'גדי איזנקוט.'.
Rebuilt as vector-style at 1080x1080 from the logo's measured geometry (src/logo.png, 420x292). Font: Heebo Black."""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HEEBO = KIT + '/fonts/Heebo-Black.ttf'
BLUE, LB, WHITE = (24, 77, 218), (84, 182, 241), (246, 248, 250)
W = H = 1080; S = 2.9; OX, OY = (W - 333 * S) / 2 - 45 * S, (H - 248 * S) / 2 - 23 * S
def P(x, y): return (OX + x * S, OY + y * S)
def F(s): return ImageFont.truetype(HEEBO, s, layout_engine=ImageFont.Layout.RAQM)

def star(d, cx, cy, r, fill):
    for rot in (90, 270):
        d.polygon([(cx + r * math.cos(math.radians(rot + k * 120)), cy - r * math.sin(math.radians(rot + k * 120))) for k in range(3)], fill=fill)

def text_box(txt, box_w, box_h, fill, stretch_max=1.15):
    """Render txt (RTL) so its ink fits box_h exactly; width natural, clamped to box_w (condense) ."""
    f = F(400); tmp = ImageDraw.Draw(Image.new('L', (1, 1)))
    bb = tmp.textbbox((0, 0), txt, font=f, anchor='ls', direction='rtl'); w, h = bb[2] - bb[0], bb[3] - bb[1]
    lay = Image.new('L', (w + 8, h + 8), 0); ImageDraw.Draw(lay).text((4 - bb[0], 4 - bb[1]), txt, font=f, fill=255, anchor='ls', direction='rtl')
    lay = lay.crop(lay.getbbox()); k = box_h / lay.height; nw = round(lay.width * k)
    if box_w and nw > box_w: nw = round(box_w)
    lay = lay.resize((nw, round(box_h)), Image.LANCZOS)
    col = Image.new('RGBA', lay.size, fill + (255,)); col.putalpha(lay); return col

def make(word, out):
    im = Image.new('RGB', (W, H), BLUE); d = ImageDraw.Draw(im)
    for y0, y1 in ((23, 33), (261, 271)): d.rectangle((*P(45, y0), *P(378, y1)), fill=LB)
    # big word + '!' group, centred between x 45..378
    wl = text_box(word, 286 * S, 122 * S, LB)
    gap, bang_w = 14 * S, 26 * S; gw = wl.width + gap + bang_w
    gx0 = P(45, 0)[0] + (333 * S - gw) / 2
    im.paste(wl, (round(gx0 + bang_w + gap), round(P(0, 56)[1])), wl)
    bx0, by0 = gx0, P(0, 56)[1]
    d.polygon([(bx0, by0), (bx0 + bang_w, by0), (bx0 + bang_w * .88, by0 + 84 * S), (bx0 + bang_w * .12, by0 + 84 * S)], fill=WHITE)
    star(d, bx0 + bang_w / 2, P(0, 165)[1], 15 * S, LB)
    bl = text_box('גדי איזנקוט.', 333 * S, 52 * S, WHITE)
    im.paste(bl, (round(P(45, 0)[0] + (333 * S - bl.width) / 2), round(P(0, 195)[1])), bl)
    im.save(out, quality=95)

for i, wd in enumerate(['לך', 'סע', 'רמאי', 'עוף'], 1):
    make(wd, f'{HERE}/post-{i}.jpg')
print('ok')
