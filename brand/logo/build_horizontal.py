"""Build the horizontal 'העולם הסרוג' lockup from the stacked profile logo.

Blue box (white word) sits on the RIGHT, red word on the LEFT, baselines aligned
and letter heights matched. The blue rounded rect is REDRAWN at 4x supersample
and the white glyphs composited on top -- sampling the box wholesale leaves a
white ring at the rounded corners.
"""
from PIL import Image, ImageDraw
import numpy as np, sys, os

SRC = os.path.join(os.path.dirname(__file__), 'logo-stacked-source.png')
BLUE, RED = (1, 69, 134), (202, 36, 39)

BOX  = (120, 295, 1134, 691)      # blue rounded rect, measured
REDW = (151, 722, 1096, 1016)     # red word
WHITE_BASE = 644 - BOX[1]         # white baseline, from box top   = 349
RED_BASE   = 1015 - REDW[1]       # red baseline, from red crop top = 293
SCALE      = 236 / 272            # match letter heights (he vs he)
GAP        = 26
SS         = 4                    # supersample factor

a = np.asarray(Image.open(SRC).convert('RGB')).astype(np.int16)
R, G, B = a[:, :, 0], a[:, :, 1], a[:, :, 2]

# ---- white glyph alpha, sampled only INSIDE the rounded rect ----------------
blue_m = (B > 90) & (B - R > 50) & (B - G > 30)
inside = np.zeros_like(blue_m)
for y in range(blue_m.shape[0]):
    xs = np.where(blue_m[y])[0]
    if xs.size:
        inside[y, xs.min():xs.max() + 1] = True
galpha = np.clip((R - 1) / 254.0, 0, 1) * inside
galpha = galpha[BOX[1]:BOX[3] + 1, BOX[0]:BOX[2] + 1]
bw, bh = galpha.shape[1], galpha.shape[0]

# ---- corner radius ---------------------------------------------------------
row = blue_m[BOX[1] + 1, BOX[0]:BOX[2] + 1]
radius = int(np.where(row)[0].min()) if row.any() else 90
radius = max(radius, 1)

# ---- clean rounded rect, 4x supersampled ----------------------------------
big = Image.new('L', (bw * SS, bh * SS), 0)
ImageDraw.Draw(big).rounded_rectangle([0, 0, bw * SS - 1, bh * SS - 1],
                                      radius=radius * SS, fill=255)
box_alpha = np.asarray(big.resize((bw, bh), Image.LANCZOS)).astype(np.float32) / 255.0

# composite: blue plate, white glyphs on top, alpha = plate
plate = np.zeros((bh, bw, 4), np.float32)
for i, v in enumerate(BLUE):
    plate[:, :, i] = v * (1 - galpha) + 255 * galpha
plate[:, :, 3] = box_alpha * 255
box_img = Image.fromarray(np.clip(plate, 0, 255).astype(np.uint8), 'RGBA')

# ---- red word --------------------------------------------------------------
ralpha = np.clip((255 - G) / 219.0, 0, 1)[REDW[1]:REDW[3] + 1, REDW[0]:REDW[2] + 1]
rw, rh = ralpha.shape[1], ralpha.shape[0]
red_rgba = np.zeros((rh, rw, 4), np.float32)
for i, v in enumerate(RED):
    red_rgba[:, :, i] = v
red_rgba[:, :, 3] = ralpha * 255
red_img = Image.fromarray(np.clip(red_rgba, 0, 255).astype(np.uint8), 'RGBA')
nw, nh = round(rw * SCALE), round(rh * SCALE)
red_img = red_img.resize((nw, nh), Image.LANCZOS)
red_base_s = RED_BASE * SCALE

# ---- lay out: blue box RIGHT, red word LEFT, baselines aligned -------------
red_top = WHITE_BASE - red_base_s          # red crop top, relative to box top
top_pad = max(0, -red_top)
box_y   = round(top_pad)
red_y   = round(top_pad + red_top)
W = nw + GAP + bw
H = round(max(box_y + bh, red_y + nh))

out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
out.alpha_composite(box_img, (W - bw, box_y))
out.alpha_composite(red_img, (0, red_y))
out = out.crop(out.getbbox())
out.save(os.path.join(os.path.dirname(__file__), 'logo-horizontal-color.png'))
print('radius', radius, '| lockup', out.size, '| red scaled', (nw, nh))

# ---- mono white variant (for dark photos where colour would clash) ---------
m = np.asarray(out).astype(np.float32)
mono = np.zeros_like(m)
mono[:, :, :3] = 255
mono[:, :, 3] = m[:, :, 3]
Image.fromarray(mono.astype(np.uint8), 'RGBA').save(
    os.path.join(os.path.dirname(__file__), 'logo-horizontal-mono-white.png'))
print('mono written')
