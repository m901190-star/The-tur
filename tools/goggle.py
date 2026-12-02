#!/usr/bin/env python3
"""Put a photo inside the goggle lens, baked into one PNG.

  python3 tools/goggle.py <photo> [y_shift] [x_shift]

CSS masks are blocked over file:// , and baking it also means the logo is
one flat image that works anywhere. Reads the chroma-key lens shape from
demo/crest/parts/lensmask.png and writes demo/crest/parts/goggles.png.
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
P = os.path.join(ROOT, "demo", "crest", "parts")


def main():
    photo_path = sys.argv[1]
    ys = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    xs = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5

    mask = Image.open(os.path.join(P, "lensmask.png")).convert("RGBA").split()[3]
    m = np.array(mask)
    ys_i, xs_i = np.nonzero(m > 128)
    x0, x1, y0, y1 = xs_i.min(), xs_i.max(), ys_i.min(), ys_i.max()
    lw, lh = x1 - x0 + 1, y1 - y0 + 1
    W, H = mask.size

    photo = Image.open(photo_path).convert("RGB")
    # cover the lens box
    s = max(lw / photo.width, lh / photo.height) * 1.06
    nw, nh = int(photo.width * s), int(photo.height * s)
    photo = photo.resize((nw, nh), Image.LANCZOS)
    ox = int(x0 - (nw - lw) * xs)
    oy = int(y0 - (nh - lh) * ys)

    lens = Image.new("RGB", (W, H), (12, 30, 54))
    lens.paste(photo, (ox, oy))

    a = np.array(lens).astype(np.float32) / 255.0
    gy = np.linspace(0, 1, H)[:, None, None]
    gx = np.linspace(0, 1, W)[None, :, None]
    # a cold lens tint, darker at the bottom of the glass
    tint = np.array([0.34, 0.58, 0.86])
    a = a * (1 - 0.15) + tint * 0.15
    a = a * (1.10 - 0.40 * gy)
    # the sheen across the top-left of the glass
    sheen = np.clip(1.35 - (gx * 0.9 + gy * 1.5), 0, 1) ** 1.9
    a = a + sheen * 0.20
    a = np.clip(a, 0, 1)

    out = Image.fromarray((a * 255).astype(np.uint8)).convert("RGBA")
    soft = mask.filter(ImageFilter.GaussianBlur(1.2))
    out.putalpha(soft)

    frame = Image.open(os.path.join(P, "gog-cut.png")).convert("RGBA")
    full = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    full.alpha_composite(out)
    full.alpha_composite(frame)
    full.save(os.path.join(P, "goggles.png"))
    print("lens box x %d..%d y %d..%d   photo %dx%d at (%d,%d)   wrote goggles.png"
          % (x0, x1, y0, y1, nw, nh, ox, oy))


main()
