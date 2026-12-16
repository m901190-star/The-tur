"""Cut Smotrich out of photo.jpg (party backdrop removed) -> src/smotrich_cut.png. GrabCut seeded: face/shirt FG, teal backdrop BG."""
import cv2, numpy as np, os
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/photo.jpg'); h, w = im.shape[:2]
m = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
cv2.fillPoly(m, [np.array([(480, 760), (780, 740), (800, 1000), (1000, 1150), (1150, 1300), (1200, 1720), (160, 1720), (180, 1240), (420, 1110), (470, 950)])], cv2.GC_PR_FGD)
cv2.ellipse(m, (640, 980), (150, 200), 0, 0, 360, cv2.GC_FGD, -1)
cv2.rectangle(m, (560, 1150), (760, 1650), cv2.GC_FGD, -1)
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
teal = (hsv[:, :, 0] > 80) & (hsv[:, :, 0] < 100) & (hsv[:, :, 1] > 60); m[teal & (m != cv2.GC_FGD)] = cv2.GC_BGD
m[:700] = cv2.GC_BGD; m[1720:] = cv2.GC_BGD
wh = (hsv[:, :, 1] < 50) & (hsv[:, :, 2] > 100); reg = np.zeros_like(wh); reg[880:1180, 420:545] = True; reg[1030:1210, 480:575] = True
m[wh & reg] = cv2.GC_BGD                           # white backdrop letters behind the ear/neck
m[1330:1720, 1080:] = cv2.GC_BGD                   # chopped mic stands on the right
bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(im, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(a); a = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
cnt, _ = cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); a = np.zeros_like(a); cv2.drawContours(a, cnt, -1, 255, -1)
a[cv2.dilate(teal.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0   # no backdrop teal left at the edges
a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (0, 0), 1.5)
out = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA); out[:, :, 3] = a
cv2.imwrite(HERE + '/src/smotrich_cut.png', out[650:1730]); print('ok')
