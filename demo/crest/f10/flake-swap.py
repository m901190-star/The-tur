import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

im = Image.open("burn-art.png"); W, H = im.size
A = np.asarray(im)[:, :, 3].astype(np.float32) / 255.0

m = A > 0.35
lab, n = ndimage.label(m, structure=np.ones((3, 3)))
sun = np.isin(lab, [29, 13, 18, 19, 24, 26, 32, 34, 53, 56, 81, 82])
sun = ndimage.binary_dilation(sun, np.ones((7, 7)))
A = A * (1.0 - sun.astype(np.float32))

mt = ndimage.binary_fill_holes(lab == 54)
mt = ndimage.binary_dilation(mt, np.ones((11, 11)))
mt[520:, :] = True                                   # nothing of the crystal below the range

S = 4
C, R = (424.0, 344.0), 183.0
cv = Image.new("L", (W * S, H * S), 0); dr = ImageDraw.Draw(cv)

def P(r, deg):
    t = math.radians(deg); return (C[0] + r*math.cos(t), C[1] - r*math.sin(t))
def bar(p0, p1, w):
    dr.line([p0[0]*S, p0[1]*S, p1[0]*S, p1[1]*S], fill=255, width=int(w*S))
    for p in (p0, p1):
        dr.ellipse([(p[0]-w/2)*S,(p[1]-w/2)*S,(p[0]+w/2)*S,(p[1]+w/2)*S], fill=255)
def spur(r, deg, side, length, w, ang=56):
    b = P(r, deg); t = math.radians(deg + side*ang)
    bar(b, (b[0]+length*math.cos(t), b[1]-length*math.sin(t)), w)

HEXR = 30.0
hp = [P(HEXR, 90+60*i) for i in range(6)]
for i in range(6): bar(hp[i], hp[(i+1) % 6], 12.5)
for k in range(6):
    a = 90 + 60*k
    bar(P(HEXR*0.8, a), P(R, a), 15.0)
    for side in (+1, -1):
        spur(0.40*R, a, side, 0.30*R, 12.0, ang=60)
        spur(0.68*R, a, side, 0.235*R, 11.0, ang=60)
        spur(0.955*R, a, side, 0.175*R, 10.5, ang=52)
cry = np.asarray(cv.resize((W, H), Image.LANCZOS), np.float32)/255.0

wood = Image.open("wood-flat.png").convert("L").crop((96,110,96+W,110+H))
wf = np.asarray(wood, np.float32)
g = wf - np.asarray(wood.filter(ImageFilter.GaussianBlur(3.2)), np.float32)
g = g/(np.abs(g).max()+1e-6)
speck = np.asarray(Image.fromarray((np.random.default_rng(10).random((H,W))*255).astype(np.uint8))
                   .filter(ImageFilter.GaussianBlur(1.3)), np.float32)/255.0
tex = np.clip(0.58 + 1.9*g + 0.42*(speck-0.5), 0, 1)
cry = np.clip(cry*1.06, 0, 1)
cry = cry*(0.80 + 0.30*tex)
cry = np.where(cry < 0.08, 0.0, cry)
cry = cry*(1.0 - mt.astype(np.float32))

A = np.clip(np.maximum(A, cry), 0, 1)
out = np.zeros((H, W, 4), np.uint8); out[:, :, :3] = 255
out[:, :, 3] = (A*255).astype(np.uint8)
Image.fromarray(out).save("burn-flake.png"); print("ok")
