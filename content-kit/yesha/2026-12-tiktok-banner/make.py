"""TikTok profile banner 1920x1080 for Yesha Council (מועצת יש״ע). TikTok publishes no official spec; 1920x1080 (16:9) is the
common recommendation and the profile shows the middle strip, so the logo sits inside y 330-750.
Background: AI-generated dawn over the hills of Judea & Samaria with an Israeli flag (src/bg1.png, Higgsfield),
graded toward the Yesha blues. Logo left, flag right, centre kept calm for the avatar/name overlay."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080
NIGHT, DEEP, TEAL = np.array((10, 24, 42)), np.array((23, 64, 104)), np.array((37, 102, 162))
SY0, SY1 = 330, 750

bg = Image.open(HERE + '/src/bg1.png').convert('RGB')
bg = bg.resize((W, round(bg.height * W / bg.width)), Image.LANCZOS)
oy = (bg.height - H) // 2; bg = bg.crop((0, oy, W, oy + H))
bg = ImageEnhance.Contrast(ImageEnhance.Color(bg).enhance(.95)).enhance(1.05)
a = np.asarray(bg).astype(np.float32)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
# split-tone: shadows toward party night/teal, keep the warm sunrise in the highlights
lum = (a @ np.array([.3, .59, .11]))[..., None] / 255
tone = NIGHT * (1 - lum) + TEAL * lum
a = a * .78 + tone * .22
# left vignette for the logo + soft top/bottom fall-off
left = np.clip(1 - xx / (W * .62), 0, 1)[..., None] ** 1.4
a = a * (1 - left * .62) + NIGHT * left * .62
edge = (np.clip((np.abs(yy - H / 2) - 330) / 210, 0, 1) ** 1.5)[..., None]
a = a * (1 - edge * .55) + NIGHT * edge * .55
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

lg = Image.open(HERE + '/src/logo_white.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
lw = 520; lg = lg.resize((lw, round(lg.height * lw / lg.width)), Image.LANCZOS)
lx, ly = 190, (SY0 + SY1) // 2 - lg.height // 2 - 10
sh = Image.new('RGBA', lg.size, (0, 8, 14, 0)); sh.putalpha(lg.getchannel('A').point(lambda v: v * 170 // 255))
lay = Image.new('RGBA', (W, H)); lay.alpha_composite(sh, (lx + 8, ly + 14)); im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(16)))
im.alpha_composite(lg, (lx, ly))
im.convert('RGB').save(HERE + '/tiktok-banner-1920x1080.jpg', quality=95)

pv = im.convert('RGB'); d = ImageDraw.Draw(pv)
d.rectangle((0, SY0, W - 1, SY1), outline=(255, 220, 0), width=4)
d.text((20, SY0 + 10), 'safe strip', fill=(255, 220, 0))
pv.resize((960, 540)).save(HERE + '/preview-safe-strip.jpg', quality=88)
print(lg.size)
