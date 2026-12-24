"""Cut out the client's 3rd photo (studio portrait on a flat blue backdrop) -> src/smotrich_cut3.png (rows above the band only).
Colour-key on the flat backdrop, refined by GrabCut, soft 1-2px edge; backdrop tint despilled from the hair edge."""
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/photo3.jpg')[:1212]; h, w = im.shape[:2]
bg = np.array([196, 180, 127], np.float32)  # BGR
dist = np.linalg.norm(im.astype(np.float32) - bg, axis=2)
m = np.full((h, w), cv2.GC_PR_FGD, np.uint8)
m[dist < 14] = cv2.GC_BGD; m[(dist >= 14) & (dist < 40)] = cv2.GC_PR_BGD
cv2.ellipse(m, (810, 620), (230, 330), 0, 0, 360, cv2.GC_FGD, -1)
m[1050:, 400:1250][dist[1050:, 400:1250] > 60] = cv2.GC_FGD
bgd, fgd = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(im, m, None, bgd, fgd, 4, cv2.GC_INIT_WITH_MASK)
fg = np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(fg); fg = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
a = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.1)
# soft hair: where the pixel is close to the backdrop near the edge, lower alpha proportionally
edge = cv2.dilate(fg, np.ones((9, 9), np.uint8)) - cv2.erode(fg, np.ones((9, 9), np.uint8))
a = np.where(edge > 0, np.minimum(a, np.clip((dist - 10) / 50, 0, 1)), a)
# despill: semi-transparent edge pixels to neutral (subtracting the backdrop turned grey hair red)
k = ((1 - a) * (edge > 0))[..., None]; out = im.astype(np.float32)
out = out * (1 - k) + out.mean(2, keepdims=True) * .85 * k   # edge pixels: neutral grey, no backdrop blue
cv2.imwrite(HERE + '/src/smotrich_cut3.png', np.dstack([out.astype(np.uint8), (a * 255).astype(np.uint8)]))
