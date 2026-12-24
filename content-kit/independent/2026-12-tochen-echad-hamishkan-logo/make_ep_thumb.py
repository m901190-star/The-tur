"""Episode YouTube cover for המשכן: the ep-12 cover (final/hamishkan-ep12-thumb.jpg) with a new title in the same
white boxes / light-blue condensed text, and a new episode number. Font: Noto Sans Hebrew SemiBold at its narrowest
width, squeezed to 80% (closest free match to the original condensed face). Usage: python3 make_ep_thumb.py 13 "line 1" "line 2" [photo.jpg]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = HERE + '/../../fonts/NotoSansHebrew-VF.ttf'
BLUE = (112, 175, 222); SX = .8; AXES = [600, 62]   # Noto Sans Hebrew SemiBold, narrowest width, squeezed

def text_img(s, size, font=FONT, sx=SX):
    ft = ImageFont.truetype(font, size, layout_engine=ImageFont.Layout.RAQM)
    if font == FONT: ft.set_variation_by_axes(AXES)
    bb = ft.getbbox(s, direction='rtl')
    im = Image.new('L', (bb[2] - bb[0] + 4, bb[3] - bb[1] + 4)); ImageDraw.Draw(im).text((2 - bb[0], 2 - bb[1]), s, font=ft, fill=255, direction='rtl')
    return im.resize((round(im.width * sx), im.height), Image.LANCZOS)

def build(num, lines, base=HERE + '/final/hamishkan-ep12-thumb.jpg'):
    out = Image.open(base).convert('RGB'); d = ImageDraw.Draw(out)
    CX, BOXH, PADX = 762, 146, 30; tops = (979, 1156)                # photo area is x 115..1410
    from glyph_title import library, render, BASE, DESC
    G = library()
    if all(ch in G or ch == ' ' for l in lines for ch in l):          # original cover typeface, letter by letter
        for top, l in zip(tops, lines):
            m, rows = render(l, G); h = BOXH + (12 if m.getbbox()[3] > BASE + 4 else 0)
            w = max(m.width + 60, 800); d.rectangle((CX - w // 2, top, CX + w // 2, top + h), fill='white')
            out.paste(Image.new('RGB', m.size, BLUE), (CX - m.width // 2, top + 6), m)
        return badge(out, d, num)
    size = 176; ims = [text_img(l, size) for l in lines]
    while max(i.width for i in ims) + 2 * PADX > 1250 or max(i.height for i in ims) > 138: size -= 4; ims = [text_img(l, size) for l in lines]
    ims = [i.resize((i.width, i.height)) for i in ims]
    for top, m in zip(tops, ims):
        w = max(m.width + 2 * PADX, 800)                               # always wide enough to cover the old boxes (350..1132)
        d.rectangle((CX - w // 2, top, CX + w // 2, top + BOXH), fill='white')
        out.paste(Image.new('RGB', m.size, BLUE), (CX - m.width // 2, top + (BOXH - m.height) // 2), m)
    return badge(out, d, num)

def badge(out, d, num):
    # episode badge: white disc (49..191, 149..290) with the number
    d.ellipse((49, 149, 191, 290), fill='white'); n = text_img(str(num), 118, HERE + '/../../fonts/Heebo-Black.ttf', .72)
    out.paste(Image.new('RGB', n.size, BLUE), (120 - n.width // 2, 219 - n.height // 2), n)
    return out

if __name__ == '__main__':
    num, l1, l2 = sys.argv[1], sys.argv[2], sys.argv[3]
    build(num, (l1, l2)).save(HERE + f'/final/hamishkan-ep{num}-thumb.jpg', quality=93); print('ok')
