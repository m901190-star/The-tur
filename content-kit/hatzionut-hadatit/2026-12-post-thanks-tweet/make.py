"""IG post: Smotrich tweet (thanks for 4 years) as a light-mode card on plain party-teal background (same as 2026-12-post-heroes-tweet/make_v3.py).
Client screenshot flipped to light mode (avatar + verified badge kept from the original), white card, teal background."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1350
NIGHT, DEEP, TEAL = (12, 34, 40), (43, 81, 85), (80, 146, 153)

src = Image.open(HERE + '/src/tweet.jpg').convert('RGB'); a = np.array(src).astype(np.int16)
ImageDraw.Draw(src).rectangle((30, 30, 230, 140), fill=(0, 0, 0)); a = np.array(src).astype(np.int16)
light = 255 - a
card = Image.fromarray(np.clip(light, 0, 255).astype(np.uint8))
# avatar: original pixels, soft circular mask (no dark ring)
S = 4; R = 68; cxa, cya = 1222, 90
am = Image.new('L', (W0 := src.width * S, src.height * S), 0)
ImageDraw.Draw(am).ellipse(((cxa - R) * S, (cya - R) * S, (cxa + R) * S, (cya + R) * S), fill=255)
card.paste(src, (0, 0), am.resize(src.size, Image.LANCZOS))
# verified badge redrawn clean (scalloped blue seal + white check), supersampled
bx, by, br = 780.5, 59.5, 21
seal = Image.new('RGBA', (br * 2 * S + 8, br * 2 * S + 8), (0, 0, 0, 0)); sd = ImageDraw.Draw(seal); c0 = seal.width / 2
pts = []
for k in range(64):
    ang = 2 * np.pi * k / 64; rr = br * S * (0.9 + 0.1 * np.cos(8 * ang))
    pts.append((c0 + rr * np.cos(ang), c0 + rr * np.sin(ang)))
sd.polygon(pts, fill=(29, 155, 240, 255))
sd.line([(c0 - 8.5 * S, c0 + 0.5 * S), (c0 - 2.5 * S, c0 + 6.5 * S), (c0 + 9 * S, c0 - 6 * S)], fill='white', width=int(3.4 * S), joint='curve')
seal = seal.resize((seal.width // S, seal.height // S), Image.LANCZOS)
ImageDraw.Draw(card).rectangle((bx - 26, by - 26, bx + 26, by + 26), fill='white')
card.paste(seal, (int(bx - seal.width / 2), int(by - seal.height / 2)), seal)
# Israeli-flag emoji: original blue/white pixels, dark -> white
yy2, xx2 = np.mgrid[0:a.shape[0], 0:a.shape[1]]
mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
fl = (xx2 > 1234) & (xx2 < 1294) & (yy2 > 618) & (yy2 < 662)
cl = np.array(card).astype(np.float32); al = np.clip(mx / 200., 0, 1)[..., None]  # emoji drawn on black -> re-composite on white
comp = np.clip(a + 255 * (1 - al), 0, 255); cl[fl] = comp[fl]; card = Image.fromarray(cl.astype(np.uint8))
# tighten the empty gap between header and text
card = Image.fromarray(np.vstack([np.array(card)[10:170], np.array(card)[225:690]]))
card = card.crop((20, 0, card.width - 10, card.height))

# background: plain party teal, soft light from the top
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((X - W / 2) / W) ** 2 + ((Y - H * .42) / H) ** 2) / .8, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t + np.random.default_rng(3).normal(0, 2.5, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

CW = 980; card = card.resize((CW, int(card.height * CW / card.width)), Image.LANCZOS)
x, y = (W - CW) // 2, (H - card.height) // 2 - 10
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ImageDraw.Draw(sh).rounded_rectangle((x, y + 24, x + CW, y + card.height + 24), 34, fill=(0, 0, 0, 120))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(30)))
m = Image.new('L', card.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, card.height - 1), 34, fill=255)
im.paste(card, (x, y), m)
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', card.size)
