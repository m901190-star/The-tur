"""Satirical cartoon for Smotrich/RZ Instagram: Eisenkot leaning on Tibi and Abbas, who hold committee-chair nameplates.
Base: AI cartoon (Higgsfield, user approved AI + cartoon style). Hebrew bubbles and nameplate text drawn here (RTL)."""
import os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
im = Image.open(HERE + '/work/b.png').convert('RGB'); W, H = im.size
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

def plate(x0, x1, y0, y1, lines):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    for s in range(130, 30, -2):
        f = F(s)
        if max(d.textlength(t, font=f, direction='rtl') for t in lines) < (x1 - x0) * .95: break
    lh = s * 1.15
    for i, t in enumerate(lines):
        d.text((cx, cy + (i - (len(lines) - 1) / 2) * lh), t, font=f, fill=(250, 240, 215), anchor='mm', direction='rtl',
               stroke_width=3, stroke_fill=(90, 55, 25))

bubble(1060, 330, 'אפשר להישען עליכם?', 92, (900, 800))
bubble(430, 590, 'בוודאי', 92, (470, 860))
plate(*PL1, ['יו״ר', 'ועדת הבריאות']) if (PL1 := (285, 680, 1380, 1580)) else None
plate(*PL2, ['יו״ר', 'ועדת הכלכלה']) if (PL2 := (1110, 1505, 1380, 1580)) else None
os.makedirs(HERE + '/out', exist_ok=True)
im.save(HERE + '/out/eisenkot-leaning.jpg', quality=93)
im.resize((1080, int(1080 * H / W)), Image.LANCZOS).save(HERE + '/out/eisenkot-leaning-1080.jpg', quality=93)
