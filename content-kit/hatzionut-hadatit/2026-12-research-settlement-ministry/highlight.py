"""Yellow marker over Lapid's 'נבטל 104 מיליון שקלים למשרד ההתיישבות ... של אורית סטרוק.' on lapid_src.jpg"""
import numpy as np, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
random.seed(3)
im = Image.open('lapid_src.jpg').convert('RGB'); W, H = im.size
spans = [(225, 281, 126, 264), (318, 374, 193, 1298), (411, 467, 93, 1294), (504, 560, 854, 1295)]
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
for y0, y1, x0, x1 in spans:
    t, b = y0 - 12, y1 + 10; pts = []
    for x in range(x0, x1 + 1, 30): pts.append((x, t + random.randint(-3, 3)))
    pts.append((x1 + random.randint(2, 8), t + 4))
    for x in range(x1, x0 - 1, -30): pts.append((x, b + random.randint(-3, 3)))
    pts.append((x0 - random.randint(2, 8), b - 4)); d.polygon(pts, fill=235)
m = m.filter(ImageFilter.GaussianBlur(1.6))
yel = Image.new('RGB', (W, H), (255, 226, 40))
mark = ImageChops.multiply(im, yel)
Image.composite(mark, im, m).save('lapid_highlight.jpg', quality=95); print('ok')
