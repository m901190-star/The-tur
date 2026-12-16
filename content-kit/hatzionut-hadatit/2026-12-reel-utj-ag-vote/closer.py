"""Parody of UTJ's 'הזכות להיות חרדי!!' end card -> 'הזכות לשמור על היועמ״שית!!' (9:16 still, used by the reel)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
RED = (226, 30, 36)
def bg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = np.hypot((xx - W / 2) / W, (yy - H * .45) / H)
    c0, c1 = np.array([24, 70, 128]), np.array([6, 22, 52]); t = np.clip(r / .75, 0, 1)[..., None]
    a = c0 * (1 - t) + c1 * t + np.random.default_rng(3).normal(0, 2.2, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
def slant_box(im, cy, text, size, pad=46, skew=34):
    d = ImageDraw.Draw(im); f = F(size); tw = d.textlength(text, font=f, direction='rtl')
    bb = f.getbbox(text, direction='rtl'); th = bb[3] - bb[1]; h = th + 70; w = tw + 2 * pad
    x0, y0 = W / 2 - w / 2, cy - h / 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x0 + skew, y0 + 14), (x0 + w + skew + 14, y0 + 14), (x0 + w - skew + 14, y0 + h + 14), (x0 - skew, y0 + h + 14)], fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d.polygon([(x0 + skew, y0), (x0 + w + skew, y0), (x0 + w - skew, y0 + h), (x0 - skew, y0 + h)], fill=RED)
    d.text((W / 2, cy + 4), text, font=f, fill='white', anchor='mm', direction='rtl')
    return y0 + h
def white(im, y, text, size):
    d = ImageDraw.Draw(im); f = F(size)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((W / 2 + 6, y + 10), text, font=f, fill=(0, 0, 0, 140), anchor='ma', direction='rtl')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d.text((W / 2, y), text, font=f, fill='white', anchor='ma', direction='rtl')
    bb = f.getbbox(text, direction='rtl'); return y + bb[3]
def card(lines):
    im = bg(); y = slant_box(im, 690, 'הזכות', 190) + 30
    for t, s in lines: y = white(im, y, t, s) + 26
    return im
if __name__ == '__main__':
    card([('לשמור על', 170), ('היועמ״שית!!', 170)]).convert('RGB').save(HERE + '/closer_still.jpg', quality=94)
    card([('להיות', 190), ('חרדי!!', 190)]).convert('RGB').save(HERE + '/opener_still.jpg', quality=94)
