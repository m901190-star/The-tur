"""Cut-out of the client photo (plain beige wall) -> src/stark-cut.png. Wall colour key seeds GrabCut. No AI."""
import os, cv2, numpy as np
from PIL import Image, ImageFilter
H = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(H + '/src/stark.jpg'); h, w = im.shape[:2]
s = 1000 / max(h, w); small = cv2.resize(im, None, fx=s, fy=s)
lab = cv2.cvtColor(small, cv2.COLOR_BGR2LAB).astype(np.float32)
wall = np.median(lab[5:60, 5:60].reshape(-1, 3), 0)
dab = np.linalg.norm(lab[..., 1:] - wall[1:], axis=2)
dist = np.where(lab[..., 0] > 120, dab * 2.2, 99)
mask = np.full(small.shape[:2], cv2.GC_PR_FGD, np.uint8)
mask[dist < 34] = cv2.GC_PR_BGD
mask[dist < 18] = cv2.GC_BGD
k = small.shape[1] / 572                                   # core boxes measured on a 572px-wide preview
for x0, y0, x1, y1 in [(240, 25, 385, 125), (170, 160, 450, 200), (215, 225, 380, 440), (265, 430, 405, 600), (120, 560, 500, 858), (60, 680, 530, 858)]:
    mask[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = cv2.GC_FGD
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(small, mask, None, bg, fg, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
if n > 1: m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
rgba = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); top = int(h * .15)
m[:top][g[:top] > 120] = 0                                  # crown only (above brim): anything bright is wall
rgba.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(1.8))); rgba.save(H + '/src/stark-cut.png'); print('ok', wall)
