"""Smotrich cutout (head to chest) from the podium photo, OpenCV GrabCut, no AI. -> src/cut.png"""
import os, numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/src/smotrich_podium.jpg'); H0, W0 = im.shape[:2]
im = im[int(.08 * H0):int(.75 * H0)]; h, w = im.shape[:2]
s = 1.; sm = cv2.resize(im, None, fx=s, fy=s); H2, W2 = sm.shape[:2]
mask = np.full((H2, W2), cv2.GC_PR_FGD, np.uint8)
R = lambda x0, y0, x1, y1, v: cv2.rectangle(mask, (int(x0 * W2), int(y0 * H2)), (int(x1 * W2), int(y1 * H2)), v, -1)
for b in [(0, 0, 1, .04), (0, 0, .14, .48), (.64, 0, 1, .36), (.90, 0, 1, .62)]: R(*b, cv2.GC_BGD)
for b in [(.14, .36, .64, .50), (.60, .36, .90, .52)]: R(*b, cv2.GC_PR_BGD)
for b in [(.26, .14, .52, .44), (.20, .58, .85, 1.0), (.33, .44, .60, .60)]: R(*b, cv2.GC_FGD)
bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
cv2.ellipse(mask, (int(.37 * W2), int(.30 * H2)), (int(.165 * W2), int(.20 * H2)), 0, 0, 360, cv2.GC_FGD, -1)
cv2.ellipse(mask, (int(.37 * W2), int(.29 * H2)), (int(.215 * W2), int(.25 * H2)), 0, 0, 360, cv2.GC_PR_FGD, 0)
cv2.grabCut(sm, mask, None, bg, fg, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8); m = cv2.resize(m, (w, h))
rgba = Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGR2RGB)).convert('RGBA'); rgba.putalpha(Image.fromarray(m).filter(ImageFilter.GaussianBlur(2.2)))
rgba.save(HERE + '/src/cut.png'); print('ok', rgba.size)
