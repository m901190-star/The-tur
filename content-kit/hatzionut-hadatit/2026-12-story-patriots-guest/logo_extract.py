"""Cut the show logo (star + 'הפטריוטים' + navy outline) out of the client's key art -> src/patriots_logo.png.
The logo is enclosed by a dark-navy outline: flood the background from the border over non-dark pixels; the rest is the logo."""
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
im = cv2.imread(HERE + '/src/patriots.jpg'); h, w = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
dark = (hsv[..., 2] < int(os.environ.get('VT', 110))).astype(np.uint8)
dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
free = (1 - dark).astype(np.uint8) * 255
ff = free.copy(); mask = np.zeros((h + 2, w + 2), np.uint8)
for x, y in [(5, 5), (w - 6, 5), (5, h - 6), (w - 6, h - 6), (w // 2, 5), (w // 2, h - 6), (5, h // 2), (w - 6, h // 2)]:
    if ff[y, x] == 255: cv2.floodFill(ff, mask, (x, y), 128)
logo = (ff != 128).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(logo); k = 1 + np.argmax(st[1:, 4]); logo = (lab == k).astype(np.uint8)
logo = cv2.morphologyEx(logo, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
a = cv2.GaussianBlur(logo * 255, (0, 0), 1.2)
x, y, bw, bh = cv2.boundingRect(logo); print('bbox', x, y, bw, bh)
out = np.dstack([im, a])[y:y + bh, x:x + bw]; cv2.imwrite(HERE + '/src/patriots_logo.png', out)
