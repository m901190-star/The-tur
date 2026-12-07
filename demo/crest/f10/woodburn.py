import numpy as np
from PIL import Image, ImageFilter

wood = Image.open("wood-flat.png").convert("RGB")
W, H = wood.size
art = Image.open("badge-flat.png").convert("RGBA")
frac = 0.70
s = int(min(W, H) * frac)
art = art.resize((s, s), Image.LANCZOS)
lay = Image.new("L", (W, H), 0)
lay.paste(art.split()[3], ((W - s) // 2, (H - s) // 2 - int(H * 0.012)))

a_core = np.asarray(lay.filter(ImageFilter.GaussianBlur(1.0)), np.float32) / 255
a_halo = np.asarray(lay.filter(ImageFilter.GaussianBlur(10.0)), np.float32) / 255

w = np.asarray(wood, np.float32) / 255
w = w * (1 - a_halo[..., None] * 0.55) + np.array([0.28, 0.17, 0.08]) * (a_halo[..., None] * 0.55)
w = w * (1 - a_core[..., None]) + w * np.array([0.33, 0.21, 0.12]) * a_core[..., None]
Image.fromarray(np.clip(w * 255, 0, 255).astype(np.uint8)).save("wood-final.png")
print("ok")
