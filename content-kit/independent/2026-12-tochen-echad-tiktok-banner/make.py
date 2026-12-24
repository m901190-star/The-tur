"""TikTok profile banner 1920x1080 for Tochen Echad (ערוץ הפודקאסט החרדי). Brand: ink/charcoal, yellow #FFE419, white.
Graphic only (no AI): a long yellow audio waveform runs across the middle strip, the logo (with its white tagline)
sits on it left of centre, . Key content inside y 330-750 (TikTok shows the middle)."""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
W, H = 1920, 1080; SS = 2
INK, CHAR, Y, YD = (20, 24, 29), (38, 44, 51), (255, 228, 25), (224, 184, 0)
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(1 - np.hypot((xx - W * .55) / 1100, (yy - H * .5) / 620), 0, 1)[..., None] ** 1.3
bg = np.array(INK, np.float32) * (1 - t) + np.array(CHAR, np.float32) * t
bg += rng.normal(0, 2.2, (H, W, 1))                       # fine grain
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

lg = Image.open(KIT + '/clients/tochen-echad/logo.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
# play-mark (rightmost part of the logo) as a giant faint watermark on the right
a = np.asarray(lg); pm = lg.crop((int(lg.width * .86), 0, lg.width, int(lg.height * .62)))
pm = pm.resize((int(pm.width * 4.2), int(pm.height * 4.2)), Image.LANCZOS)
pa = pm.getchannel('A').point(lambda v: v * 16 // 255); wm = Image.new('RGBA', pm.size, Y + (255,)); wm.putalpha(pa)
pass   # (watermark dropped - read as a blurry block)

# waveform: bars across the whole width, tallest around the logo's edges, quiet under the logo
L = Image.new('RGBA', (W * SS, H * SS)); d = ImageDraw.Draw(L)
cy = 540 * SS; step, bw = 14, 7
LX0, LX1 = 300, 1180                                       # logo zone (quiet)
for i, x in enumerate(range(20, W - 20, step)):
    env = .25 + .75 * (math.sin(x / 210) * .5 + .5) * (math.sin(x / 57 + 1.3) * .35 + .65)
    h = (18 + 230 * env * rng.uniform(.55, 1)) * (0.18 if LX0 < x < LX1 else 1)
    fade = min(1, x / 260, (W - x) / 260)
    col = (Y if (i % 9) else YD) + (int(255 * (.85 if not (LX0 < x < LX1) else .35) * fade),)
    d.rounded_rectangle((x * SS, cy - h * SS / 2, (x + bw) * SS, cy + h * SS / 2), radius=bw * SS // 2, fill=col)
L = L.resize((W, H), Image.LANCZOS)
gl = L.filter(ImageFilter.GaussianBlur(18)); gl.putalpha(gl.getchannel('A').point(lambda v: v * 0.6))
im.alpha_composite(gl); im.alpha_composite(L)

lw = 860; lg2 = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
lx, ly = (LX0 + LX1) // 2 - lw // 2, 540 - lg2.height // 2 + 30
pad = Image.new('RGBA', (W, H)); pd = ImageDraw.Draw(pad)
pd.rounded_rectangle((lx - 60, ly - 50, lx + lw + 60, ly + lg2.height + 40), 40, fill=INK + (235,))
im.alpha_composite(pad.filter(ImageFilter.GaussianBlur(30)))
sh = Image.new('RGBA', lg2.size, (0, 0, 0, 0)); sh.putalpha(lg2.getchannel('A').point(lambda v: v * 150 // 255))
s = Image.new('RGBA', (W, H)); s.alpha_composite(sh, (lx + 6, ly + 10)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(10)))
im.alpha_composite(lg2, (lx, ly))
im.convert('RGB').save(HERE + '/tiktok-banner-1920x1080.jpg', quality=95)
print(lg2.size, lx, ly)
