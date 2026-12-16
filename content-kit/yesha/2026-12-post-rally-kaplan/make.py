"""Rally 12.12 (Kaplan junction, TLV) - 4:5 feed post (1080x1350) re-packed from the organisers' 9:16 story.
No new design: the original elements are kept 1:1; only empty background rows are removed (soft cross-fades),
the dark area is scaled to fit and the side edges are mirrored, and the partner-logo strip is kept on white."""
import os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
src = np.asarray(Image.open(HERE + '/src/story.jpg').convert('RGB')).astype(np.float32)
W, H, STRIP = 1080, 1350, 150
SEGS = [(30, 195), (240, 515), (528, 905), (935, 1100), (1220, 1595), (1655, 1705)]
OV = 24
out = src[SEGS[0][0]:SEGS[0][1]]
for a, b in SEGS[1:]:
    seg = src[a:b]; t = np.linspace(0, 1, OV)[:, None, None]
    blend = out[-OV:] * (1 - t) + seg[:OV] * t
    out = np.concatenate([out[:-OV], blend, seg[OV:]])
dark = Image.fromarray(out.clip(0, 255).astype(np.uint8))
DH = H - STRIP; s = DH / dark.height; dw = round(W * s)
dark = dark.resize((dw, DH), Image.LANCZOS)
canvas = Image.new('RGB', (W, H), 'white')
side = (W - dw + 1) // 2
canvas.paste(dark, (side, 0))
canvas.paste(dark.crop((0, 0, side, DH)).transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
canvas.paste(dark.crop((dw - side, 0, dw, DH)).transpose(Image.FLIP_LEFT_RIGHT), (W - side, 0))
logos = Image.fromarray(src[1728:1832].astype(np.uint8))
canvas.paste(logos, (0, DH + (STRIP - logos.height) // 2))
canvas.save(HERE + '/post.jpg', quality=95); print('ok', s, dw)
