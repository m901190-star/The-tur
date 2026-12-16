"""YouTube channel banner 2560x1440, matching avatar_A (party-blue field). Safe area for all devices: 1546x423 centred
(x 507-2053, y 508-931) - everything that matters sits inside it. Photo right (client's studio portrait), full logo left."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 2560, 1440
SX0, SX1, SY0, SY1 = 507, 2053, 508, 931
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
c0, c1 = np.array([22, 58, 86]), np.array([51, 103, 140])
t = np.clip(1 - np.hypot((xx - 1650) / 1500, (yy - 640) / 700), 0, 1)[..., None] ** 1.2
im = Image.fromarray((c0 * (1 - t) + c1 * t).astype(np.uint8)).convert('RGBA')
lg = Image.open(HERE + '/src/logo_white.png').convert('RGBA'); a = np.asarray(lg).astype(int)
cm = (a[..., 3] > 0) & (a[..., 0] < 200) & (np.arange(lg.height)[:, None] < 790); co = a.copy(); co[~cm] = 0
ys, xs = np.where(cm); chev = Image.fromarray(co.astype(np.uint8), 'RGBA').crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
# big faint chevron behind the portrait (brand motif, not a generic shape)
wm = chev.resize((900, round(chev.height * 900 / chev.width)), Image.LANCZOS); wa = wm.getchannel('A').point(lambda v: v * 40 // 255)
wl = Image.new('RGBA', wm.size, (140, 200, 210, 255)); wl.putalpha(wa); im.alpha_composite(wl, (1380, 720 - wm.height // 2))
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))
cut = Image.open(HERE + '/../2026-12-story-patriots-guest/src/smotrich_cut3.png'); s = .46
cut = cut.resize((round(cut.width * s), round(cut.height * s)), Image.LANCZOS)
px, py = round(1800 - 810 * s), SY0 + 4 - round(148 * s)
lay = blank(); lay.alpha_composite(cut, (px, py))
A = lay.getchannel('A'); A = Image.fromarray((np.asarray(A).astype(np.float32) * np.clip((py + cut.height - 6 - yy) / 90, 0, 1)).astype(np.uint8)); lay.putalpha(A)
sh = Image.new('RGBA', (W, H), (0, 10, 30, 255)); sh.putalpha(A.point(lambda v: int(v * .55))); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24)))
ring = ImageChops.subtract(A.filter(ImageFilter.MaxFilter(9)), A).filter(ImageFilter.GaussianBlur(8))
rl = Image.new('RGBA', (W, H), (200, 230, 240, 255)); rl.putalpha(ring.point(lambda v: int(v * .6))); im.alpha_composite(rl); im.alpha_composite(lay)
full = lg.crop(lg.getbbox()); fw = 760; full = full.resize((fw, round(full.height * fw / full.width)), Image.LANCZOS)
fx, fy = 640, (SY0 + SY1) // 2 - full.height // 2
s0 = Image.new('RGBA', full.size, (0, 0, 20, 150)); s0.putalpha(full.getchannel('A').point(lambda v: v * 150 // 255))
sd = blank(); sd.alpha_composite(s0, (fx + 8, fy + 12)); im.alpha_composite(sd.filter(ImageFilter.GaussianBlur(14))); im.alpha_composite(full, (fx, fy))
im.convert('RGB').save(HERE + '/banner.jpg', quality=95)
pv = im.convert('RGB').copy(); d = ImageDraw.Draw(pv); d.rectangle((SX0, SY0, SX1, SY1), outline=(255, 80, 80), width=4); d.rectangle((0, SY0, W, SY1), outline=(255, 220, 0), width=3)
pv.resize((1280, 720)).save('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/banner_guides.jpg')
