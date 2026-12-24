"""Cut Smotrich out of photo2.jpg (client's 2nd photo: closer, gesturing) -> src/smotrich_cut2.png (rows 380..1500)."""
import cv2, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/photo2.jpg'); h, w = im.shape[:2]; k = w / 1126            # coords below are in the 1126-wide preview
P = lambda pts: (np.array(pts) * k).astype(np.int32)
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
cv2.fillPoly(m, [P([(300, 470), (640, 470), (700, 900), (880, 1080), (900, 1500), (0, 1500), (0, 1080), (250, 950), (260, 700)])], cv2.GC_PR_FGD)
cv2.ellipse(m, tuple(P((470, 760))), tuple(P((150, 230))), 0, 0, 360, cv2.GC_FGD, -1)
cv2.fillPoly(m, [P([(330, 1000), (620, 1000), (620, 1180), (330, 1180)])], cv2.GC_FGD)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
teal = (hsv[:, :, 0] > 80) & (hsv[:, :, 0] < 100) & (hsv[:, :, 1] > 60)
flag = (hsv[:, :, 0] >= 100) & (hsv[:, :, 0] < 130) & (hsv[:, :, 1] > 120) & (np.arange(w)[None, :] > 700 * k)
m[(teal | flag) & (m != cv2.GC_FGD)] = cv2.GC_BGD
m[:int(420 * k)] = cv2.GC_BGD; m[:, int(900 * k):] = np.where(m[:, int(900 * k):] == cv2.GC_FGD, cv2.GC_FGD, cv2.GC_BGD)
bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(im, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
cnt, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a = np.zeros_like(a); cv2.drawContours(a, cnt, -1, 255, -1)
a[cv2.dilate(teal.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0
a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
out = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); out[:, :, 3] = a
cv2.imwrite(HERE + '/src/smotrich_cut2.png', out[int(380 * k):int(1500 * k)]); print('ok')
