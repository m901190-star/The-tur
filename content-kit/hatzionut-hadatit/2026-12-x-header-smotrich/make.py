"""X header 1500x500 for Smotrich's personal account. Two options; both keep the bottom corners light (the avatar sits
bottom-right in the Hebrew app, bottom-left in English) and nothing important near the top/bottom 40px (mobile crop).
A: a real waving Israeli flag (stripes and star displaced by the wave, fabric light/shade), deep-blue sky edges.
B: party look matching the YouTube banner/avatar - blue field, big faint chevron, full white logo; no face (the avatar has it)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1500, 500; SS = 2
# ---- A: waving flag (render flat flag big, then remap with a wave) ----
FW, FH = 1700 * SS, 540 * SS; u = FH / 160; BLUE = (0, 56, 184)
fl = Image.new('RGB', (FW, FH), 'white'); d = ImageDraw.Draw(fl)
for y0 in (15 * u, 120 * u): d.rectangle((0, y0, FW, y0 + 25 * u), fill=BLUE)
cx, cy, R, lw = FW * .46, FH / 2, 32 * u, 5.5 * u
def tri(r, rot): return [(cx + r * math.sin(rot + k * 2 * math.pi / 3), cy - r * math.cos(rot + k * 2 * math.pi / 3)) for k in range(3)]
for rot in (0, math.pi): d.polygon(tri(R, rot), fill=BLUE); d.polygon(tri(R - 2 * lw, rot), fill='white')
for rot in (0, math.pi):
    o, i = tri(R, rot), tri(R - 2 * lw, rot)
    for k in range(3): d.polygon([o[k], o[(k + 1) % 3], i[(k + 1) % 3], i[k]], fill=BLUE)
F = np.asarray(fl).astype(np.float32)
yy, xx = np.mgrid[0:H * SS, 0:W * SS].astype(np.float32); X, Y = xx / SS, yy / SS
ph = X / W * 2 * math.pi * 1.35 + .4 - Y / H * .5
wave = np.sin(ph) * .65 + np.sin(X / W * 2 * math.pi * 2.7 + 1.3) * .35
dy = wave * 22 * (0.4 + .6 * X / W)                       # more flutter toward the free end
sx = (X + 100) * SS; sy = (Y + 20 + dy) * SS
sxi = np.clip(sx.astype(int), 0, FW - 1); syi = np.clip(sy.astype(int), 0, FH - 1)
A = F[syi, sxi]
dwave = np.cos(ph) * .65 + np.cos(X / W * 2 * math.pi * 2.7 + 1.3) * .35
shade = 1 + .13 * dwave; A *= shade[..., None]; A += np.clip(dwave, 0, None)[..., None] ** 4 * 30
Ai = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS)
Ai.save(HERE + '/header_A_flag.jpg', quality=95)
# ---- B: party look ----
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
c0, c1 = np.array([22, 58, 86]), np.array([51, 103, 140])
t = np.clip(1 - np.hypot((xx - 760) / 900, (yy - 220) / 420), 0, 1)[..., None] ** 1.2
im = Image.fromarray((c0 * (1 - t) + c1 * t).astype(np.uint8)).convert('RGBA')
lg = Image.open(HERE + '/../2026-12-yt-avatar/src/logo_white.png').convert('RGBA'); a = np.asarray(lg).astype(int)
cm = (a[..., 3] > 0) & (a[..., 0] < 200) & (np.arange(lg.height)[:, None] < 790); co = a.copy(); co[~cm] = 0
ys, xs = np.where(cm); chev = Image.fromarray(co.astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
wm = chev.resize((620, round(chev.height * 620 / chev.width)), Image.LANCZOS)
wl = Image.new('RGBA', wm.size, (140, 200, 210, 255)); wl.putalpha(wm.getchannel('A').point(lambda v: v * 38 // 255)); im.alpha_composite(wl, (520, 230 - wm.height // 2))
full = lg.crop(lg.getbbox()); fw = 520; full = full.resize((fw, round(full.height * fw / full.width)), Image.LANCZOS)
fx, fy = (W - fw) // 2, 225 - full.height // 2
s0 = Image.new('RGBA', full.size, (0, 0, 20, 150)); s0.putalpha(full.getchannel('A').point(lambda v: v * 150 // 255))
sd = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd.alpha_composite(s0, (fx + 6, fy + 9)); im.alpha_composite(sd.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(full, (fx, fy))
im.convert('RGB').save(HERE + '/header_B_party.jpg', quality=95)
