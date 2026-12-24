"""Satirical cartoon for Smotrich/RZ Instagram: Eisenkot leaning on Tibi and Abbas, who hold committee-chair nameplates.
Base: AI cartoon (Higgsfield, user approved AI + cartoon style). Hebrew bubbles and nameplate text drawn here (RTL)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
im = Image.open(HERE + '/work/d.png').convert('RGB'); W, H = im.size
d = ImageDraw.Draw(im)
INK = (35, 30, 28)

def bubble(cx, cy, text, size, tail):
    f = F(size); tw = d.textlength(text, font=f, direction='rtl'); w, h = tw + size * 1.4, size * 1.9
    box = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    bx = max(box[0] + 40, min(box[2] - 40, tail[0]))
    d.polygon([(bx - 40, cy + h / 2 - 8), (bx + 40, cy + h / 2 - 8), tail], fill='white', outline=INK, width=7)
    d.ellipse(box, fill='white', outline=INK, width=7)
    d.polygon([(bx - 34, cy + h / 2 - 14), (bx + 34, cy + h / 2 - 14), (tail[0] + (bx - tail[0]) * .1, tail[1] - 14)], fill='white')
    d.text((cx, cy + 4), text, font=f, fill=INK, anchor='mm', direction='rtl')

def coeffs(dst, src):
    """PIL perspective coeffs mapping output quad dst -> input rect src"""
    A = []; B = []
    for (x, y), (u, v) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

def plate(quad, lines):
    """text burned into the wooden plate face: drawn flat, then warped onto the face quad (TL, TR, BR, BL)"""
    PW, PH = 1000, 520
    t = Image.new('RGBA', (PW, PH)); td = ImageDraw.Draw(t)
    sizes = [150, 180]
    for i, (ln, sz) in enumerate(zip(lines, sizes)):
        f = F(sz)
        while td.textlength(ln, font=f, direction='rtl') > PW * .9: sz -= 4; f = F(sz)
        y = PH * (.3 if i == 0 else .68)
        td.text((PW / 2 + 3, y + 4), ln, font=f, fill=(255, 225, 170, 150), anchor='mm', direction='rtl')   # lower lip highlight
        td.text((PW / 2, y), ln, font=f, fill=(62, 34, 14, 235), anchor='mm', direction='rtl')             # burned-in dark
    src = [(0, 0), (PW, 0), (PW, PH), (0, PH)]
    w = t.transform(im.size, Image.PERSPECTIVE, coeffs(quad, src), Image.BICUBIC)
    im.paste(w, (0, 0), w)

bubble(1060, 330, 'אפשר להישען עליכם?', 92, (900, 800))
bubble(430, 590, 'בוודאי', 92, (470, 860))
bubble(1400, 590, 'דיאלנא', 92, (1360, 860))
plate([(275, 1355), (632, 1328), (685, 1515), (308, 1558)], ['יו״ר', 'ועדת הבריאות'])
plate([(1158, 1350), (1510, 1362), (1472, 1560), (1098, 1530)], ['יו״ר', 'ועדת הכלכלה'])
os.makedirs(HERE + '/out', exist_ok=True)
im.save(HERE + '/out/eisenkot-leaning.jpg', quality=93)
im.resize((1080, int(1080 * H / W)), Image.LANCZOS).save(HERE + '/out/eisenkot-leaning-1080.jpg', quality=93)
