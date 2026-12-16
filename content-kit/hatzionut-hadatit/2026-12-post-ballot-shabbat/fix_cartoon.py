"""Local fixes on the caricature: centre the ג on the slip, remove 'מעטפת הצבעה' from the envelope."""
import os, numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
a = np.asarray(Image.open(HERE + '/gen/cartoon-c-erased.png').convert('RGB')).copy()
L = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY).astype(np.float32)
# --- ג: bbox, ink alpha, inpaint, re-stamp shifted left (only onto paper, so the eraser stays on top)
gx0, gy0, gx1, gy1 = 368, 856, 486, 984; DX = -42
sub = L[gy0:gy1, gx0:gx1]; rgb = a[gy0:gy1, gx0:gx1].astype(int)
notpink = (rgb[..., 0] - rgb[..., 1] < 25)
alpha = np.clip((215 - sub) / 170, 0, 1) * notpink
ink = ((sub < 170) & notpink).astype(np.uint8) * 255; ink = cv2.dilate(ink, np.ones((5, 5), np.uint8)) * notpink.astype(np.uint8)
mask = np.zeros(L.shape, np.uint8); mask[gy0:gy1, gx0:gx1] = ink
glyph = a[gy0:gy1, gx0:gx1].astype(np.float32)
a = cv2.inpaint(a, mask, 5, cv2.INPAINT_TELEA)
tx0 = gx0 + DX; tgt = a[gy0:gy1, tx0:tx0 + (gx1 - gx0)].astype(np.float32)
hsv = cv2.cvtColor(a[gy0:gy1, tx0:tx0 + (gx1 - gx0)], cv2.COLOR_RGB2HSV)
paper = ((hsv[..., 2] > 200) & (hsv[..., 1] < 60)).astype(np.float32)
paper = cv2.GaussianBlur(paper, (0, 0), 1.2)
al = (alpha * paper)[..., None]
a[gy0:gy1, tx0:tx0 + (gx1 - gx0)] = (tgt * (1 - al) + glyph * al).clip(0, 255).astype(np.uint8)
# --- envelope: remove the 'מעטפת הצבעה' label (text + its rule lines)
ex0, ey0, ex1, ey1 = 615, 1000, 752, 1066   # envelope label: navy text + rules on the blue paper only
reg = a[ey0:ey1, ex0:ex1]; hsv = cv2.cvtColor(reg, cv2.COLOR_RGB2HSV)
yy, xx = np.mgrid[ey0:ey1, ex0:ex1]; above = (yy < 1035 + (xx - 570) * 55 / 190 - 3) & (yy > 1004 + (xx - 620) * 22 / 120)
m = ((hsv[..., 2] < 185) & above).astype(np.uint8) * 255; m = cv2.dilate(m, np.ones((3, 3), np.uint8)) * above.astype(np.uint8)
mask = np.zeros(L.shape, np.uint8); mask[ey0:ey1, ex0:ex1] = m
a = cv2.inpaint(a, mask, 5, cv2.INPAINT_TELEA)
Image.fromarray(a).save(HERE + '/gen/cartoon-c-fixed.png')
Image.fromarray(a).convert('RGB').resize((1080, 1350), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2)).save(HERE + '/post-cartoon-v2.jpg', quality=95)
print('ok')
