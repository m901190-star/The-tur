"""Cut the person out of src/me.jpg -> src/me_cut.png (GrabCut seeded with face/shirt/hair)."""
import cv2, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/src/me.jpg'); h, w = im.shape[:2]
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
cv2.fillPoly(m, [np.array([(250, 140), (420, 70), (650, 80), (780, 250), (820, 600), (800, 760), (1000, 900), (1060, 1100), (1060, h), (0, h), (0, 950), (300, 760), (250, 400)])], cv2.GC_PR_FGD)
cv2.ellipse(m, (620, 520), (150, 260), 0, 0, 360, cv2.GC_FGD, -1)          # face + beard
cv2.ellipse(m, (480, 260), (170, 120), 0, 0, 360, cv2.GC_FGD, -1)          # hair top
cv2.rectangle(m, (150, 950), (950, h), cv2.GC_FGD, -1)                     # shirt
m[:, 1150:] = cv2.GC_BGD; m[:60, :] = cv2.GC_BGD; m[:500, :200] = cv2.GC_BGD; m[:700, 880:] = cv2.GC_BGD
bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(im, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
cnt, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a = np.zeros_like(a); cv2.drawContours(a, cnt, -1, 255, -1)
a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.6)
out = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); out[:, :, 3] = a
cv2.imwrite(HERE + '/src/me_cut.png', out); print('ok', w, h)
