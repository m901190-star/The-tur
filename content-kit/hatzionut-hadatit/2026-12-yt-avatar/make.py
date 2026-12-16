"""YouTube channel avatar options (800x800, shown in a circle). Built from the party's own white logo (src/logo_white.png).
A: white wordmark + chevron, no subtitle (illegible at avatar size), on a deep party-blue field with a soft light.
B: chevron mark only, large - an icon that still reads at 40px.
C: wordmark + teal 'בראשות בצלאל סמוטריץ׳' bar, for comparison."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); S = 800
lg = Image.open(HERE + '/src/logo_white.png').convert('RGBA')
word = lg.crop(lg.crop((0, 0, lg.width, 790)).getbbox())                      # letters + chevron, no subtitle bar
full = lg.crop(lg.getbbox())
a = np.asarray(lg).astype(int); chev_mask = (a[..., 3] > 0) & (a[..., 0] < 200) & (np.arange(lg.height)[:, None] < 790)
ys, xs = np.where(chev_mask); co = a.copy(); co[~chev_mask] = 0; chev = Image.fromarray(co.astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))   # colour pixels only
def field(c0=(22, 58, 86), c1=(51, 103, 140)):
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - S * .5, yy - S * .38) / S
    t = np.clip(1 - r * 1.5, 0, 1)[..., None]
    return Image.fromarray((np.array(c0) * (1 - t) + np.array(c1) * t).astype(np.uint8)).convert('RGBA')
def place(bg, mark, w, cy=S / 2):
    m = mark.resize((w, round(mark.height * w / mark.width)), Image.LANCZOS)
    sh = Image.new('RGBA', bg.size, (0, 0, 0, 0)); s0 = Image.new('RGBA', m.size, (0, 0, 20, 150)); s0.putalpha(m.getchannel('A').point(lambda v: v * 150 // 255))
    x, y = (S - m.width) // 2, round(cy - m.height / 2); sh.alpha_composite(s0, (x + 6, y + 10)); bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); bg.alpha_composite(m, (x, y)); return bg
opts = {'A': place(field(), word, 640), 'B': place(field(), chev, 330, S * .5), 'C': place(field(), full, 640)}
for k, im in opts.items(): im.convert('RGB').save(HERE + f'/avatar_{k}.png')
# preview sheet: each option as a circle at 300 / 98 / 40 px (YouTube sizes), plus the current logo
cur = Image.open(HERE + '/src/logo_current.png').convert('RGB'); side = max(cur.size); sq = Image.new('RGB', (side, side), 'white'); sq.paste(cur, ((side - cur.width) // 2, (side - cur.height) // 2))
row = [('נוכחי', sq.resize((S, S)))] + [(k, v.convert('RGB')) for k, v in opts.items()]
sheet = Image.new('RGB', (len(row) * 340, 470), (24, 24, 24)); d = ImageDraw.Draw(sheet)
def circ(im, n):
    im = im.resize((n, n), Image.LANCZOS); m = Image.new('L', (n * 4, n * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, n * 4, n * 4), fill=255)
    out = Image.new('RGB', (n, n), (24, 24, 24)); out.paste(im, (0, 0), m.resize((n, n), Image.LANCZOS)); return out
for i, (k, im) in enumerate(row):
    x = i * 340 + 20; sheet.paste(circ(im, 300), (x, 20)); sheet.paste(circ(im, 98), (x + 20, 345)); sheet.paste(circ(im, 40), (x + 160, 374))
sheet.save(HERE + '/preview.png')
