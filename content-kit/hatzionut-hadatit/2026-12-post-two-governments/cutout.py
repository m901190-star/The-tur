"""GrabCut cut-outs (no AI): rect around the person, refined; output RGBA with feathered edge."""
import sys, cv2, numpy as np
from PIL import Image, ImageFilter
def cut(src, crop, rect, out, iters=8):
    im = cv2.imread(src)[crop[1]:crop[3], crop[0]:crop[2]]
    s = 900 / max(im.shape[:2]); small = cv2.resize(im, None, fx=s, fy=s)
    mask = np.zeros(small.shape[:2], np.uint8); r = tuple(int(v * s) for v in rect)
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(small, mask, r, bg, fg, iters, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)                     # keep the biggest blob
    if n > 1: m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    m = cv2.resize(m, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_LINEAR)
    rgba = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA')
    rgba.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(2))); rgba.save(out)
# tibi1: 1280x1848; person spans almost whole width
cut('src/tibi1.jpg', (0, 0, 1280, 1848), (20, 30, 1240, 1800), 'src/tibi-cut.png')
# abbas1: 1280x1705; raised arm at left - start rect right of the arm
cut('src/abbas1.jpg', (0, 0, 1280, 1705), (330, 80, 900, 1690), 'src/abbas-cut.png')
print('ok')
