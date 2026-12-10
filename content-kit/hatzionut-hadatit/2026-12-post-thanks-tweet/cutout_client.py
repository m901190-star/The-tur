"""GrabCut mask (no AI) of Smotrich + mics in the client's screenshot -> src/client_mask.png"""
import os, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/src/client_photo.jpg'); h, w = im.shape[:2]
mask = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
def R(x0, y0, x1, y1, v): cv2.rectangle(mask, (int(x0 * w / 1320), int(y0 * h / 886)), (int(x1 * w / 1320), int(y1 * h / 886)), v, -1)
R(560, 100, 880, 880, cv2.GC_PR_FGD); R(240, 370, 1110, 880, cv2.GC_PR_FGD); R(870, 350, 1100, 640, cv2.GC_PR_FGD)
for b in [(0, 0, 1320, 95), (0, 0, 560, 360), (870, 0, 1320, 340), (0, 0, 230, 886), (1120, 0, 1320, 886)]: R(*b, cv2.GC_BGD)
cv2.ellipse(mask, (int(720 * w / 1320), int(140 * h / 886)), (int(68 * w / 1320), int(26 * h / 886)), 0, 180, 360, cv2.GC_FGD, -1)
for b in [(640, 140, 800, 400), (600, 420, 780, 800), (420, 430, 580, 800), (900, 420, 1000, 620)]: R(*b, cv2.GC_FGD)
bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
cv2.grabCut(im, mask, None, bg, fg, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.where(lab == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8)
cv2.imwrite(HERE + '/src/client_mask.png', m); print('ok')
