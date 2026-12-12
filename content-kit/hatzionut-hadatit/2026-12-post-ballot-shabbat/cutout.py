"""GrabCut cutouts of the three client-supplied portraits -> src/<name>_cut.png (RGBA, full res)."""
import os, sys, numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
# per photo, in fractions of width/height: bg rect (x0,y0,x1,y1), sure-fg ellipses (cx,cy,rx,ry)
CFG = {
 'asher':     dict(rect=(.02, .07, .99, 1.0), fg=[(.54, .40, .14, .22), (.54, .80, .40, .18)]),
 'goldknopf': dict(rect=(.05, .03, .95, 1.0), fg=[(.50, .20, .25, .10), (.50, .55, .22, .20), (.50, .88, .40, .12)]),
 'lapid':     dict(rect=(.0, .07, 1.0, 1.0), fg=[(.50, .30, .12, .17), (.50, .72, .36, .16), (.50, .52, .09, .12), (.505, .19, .15, .085)],
                  bgd=[(0, 0, .32, .42), (.70, 0, 1, .42), (0, .88, 1, 1)]),
}
WW = 700
for n, c in CFG.items():
    im = Image.open(f'{HERE}/src/{n}.jpg').convert('RGB'); W0, H0 = im.size
    s = WW / W0; sm = np.asarray(im.resize((WW, round(H0 * s)), Image.LANCZOS))[:, :, ::-1].copy(); h, w = sm.shape[:2]
    mask = np.full((h, w), cv2.GC_BGD, np.uint8)
    x0, y0, x1, y1 = c['rect']; mask[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)] = cv2.GC_PR_FGD
    for cx, cy, rx, ry in c['fg']:
        cv2.ellipse(mask, (int(cx * w), int(cy * h)), (int(rx * w), int(ry * h)), 0, 0, 360, cv2.GC_FGD, -1)
    for bx0, by0, bx1, by1 in c.get('bgd', []): mask[int(by0 * h):int(by1 * h), int(bx0 * w):int(bx1 * w)] = cv2.GC_BGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    if n == 'asher':   # plain white studio bg: flood from top/sides only (the white shirt reaches the bottom edge)
        g = sm.astype(int); bgl = ((g.min(2) > 215) & (g.max(2) - g.min(2) < 25)).astype(np.uint8)
        nl, lab = cv2.connectedComponents(bgl); seeds = set(lab[0, :]) | set(lab[:, 0]) | set(lab[:, -1]); seeds.discard(0)
        m = np.where(np.isin(lab, list(seeds)), 0, 255).astype(np.uint8)
    else:
        cv2.grabCut(sm, mask, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
        m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    if n == 'goldknopf':   # drop flag-blue / grey-wall pixels around the hat crown
        g = sm.astype(int); top = np.zeros_like(m, bool); top[:int(.30 * h)] = True
        wall = ((g[..., 0] > g[..., 2] + 30) | ((g.min(2) > 120) & (g.max(2) - g.min(2) < 40))) & top
        m[wall] = 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(m); big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = np.where(lab == big, 255, 0).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m = cv2.drawContours(np.zeros_like(m), cs, -1, 255, -1)
    M = Image.fromarray(m).resize((W0, H0), Image.LANCZOS).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(2))
    out = im.convert('RGBA'); out.putalpha(M); out.save(f'{HERE}/src/{n}_cut.png'); print(n, 'ok')
