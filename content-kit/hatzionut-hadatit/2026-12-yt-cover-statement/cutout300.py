"""Cut Smotrich out of the 5:00 speech frame (frame300.png) -> cut300.png, GrabCut from a rect + face/torso seeds."""
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/frame300.png'); h, w = im.shape[:2]
m = np.full((h, w), cv2.GC_BGD, np.uint8)
m[110:1080, 720:1290] = cv2.GC_PR_FGD
poster = np.zeros((h, w), np.uint8); poster[0:340, 740:1230] = 1
cv2.ellipse(poster, (1003, 292), (100, 152), 0, 0, 360, 0, -1); m[poster > 0] = cv2.GC_BGD     # the poster behind his head is background
cv2.ellipse(m, (1003, 305), (78, 115), 0, 0, 360, cv2.GC_FGD, -1)
m[470:900, 860:1150] = cv2.GC_FGD
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(im, m, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
fg = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg); fg = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
a = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.6)
cv2.imwrite(HERE + '/cut300.png', np.dstack([im, (a * 255).astype(np.uint8)]))
prev = (im * a[..., None] + np.array([0, 255, 0]) * (1 - a[..., None])).astype(np.uint8)
cv2.imwrite('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/cut300_prev.jpg', cv2.resize(prev[60:1080, 600:1400], (560, 714)))
