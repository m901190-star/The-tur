"""Cut Smotrich out of frame 13.5s (light wall behind him) with OpenCV GrabCut (no AI). Writes cover_src/cut.png."""
import os, numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/cover_src/f_13.5.png'); h, w = im.shape[:2]
s = .5; sm = cv2.resize(im, None, fx=s, fy=s)
mask = np.full(sm.shape[:2], cv2.GC_PR_BGD, np.uint8)
H2, W2 = sm.shape[:2]
cv2.rectangle(mask, (int(.07 * W2), int(.08 * H2)), (W2 - 1, H2 - 1), cv2.GC_PR_FGD, -1)
for bx in [(0, 0, .50, .32), (0, .32, .17, .48), (.92, 0, 1, .30), (0, .48, .08, .80)]:                                   # office/doorway + wall: sure BG
    cv2.rectangle(mask, (int(bx[0] * W2), int(bx[1] * H2)), (int(bx[2] * W2), int(bx[3] * H2)), cv2.GC_BGD, -1)
for x0, y0, x1, y1 in [(.58, .17, .80, .35), (.55, .40, .85, .95), (.22, .50, .95, .99), (.58, .35, .82, .45)]:   # face, torso: sure FG
    cv2.rectangle(mask, (int(x0 * W2), int(y0 * H2)), (int(x1 * W2), int(y1 * H2)), cv2.GC_FGD, -1)
cv2.rectangle(mask, (0, 0), (W2 - 1, int(.06 * H2)), cv2.GC_BGD, -1)
cv2.rectangle(mask, (0, 0), (int(.06 * W2), H2 - 1), cv2.GC_BGD, -1)
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(sm, mask, None, bg, fg, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
rgba = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA'); rgba.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(2)))
rgba.save(HERE + '/cover_src/cut.png'); print('ok')
