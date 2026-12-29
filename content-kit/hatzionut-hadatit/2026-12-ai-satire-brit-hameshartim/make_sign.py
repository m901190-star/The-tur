"""Clean campaign placard: only the slogan text '100% לחיילים! 0% למשתמטים!' (no photo, no logo, no ל).
Transparent PNG, to be held by the characters / composited in edit."""
from PIL import Image, ImageDraw, ImageFont
F = '/home/user/The-tur/content-kit/fonts/Heebo-Black.ttf'
W, H = 1200, 1500
NAVY, BLUE, RED, WHITE = (18, 32, 72), (38, 110, 200), (215, 30, 40), (255, 255, 255)
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((20, 20, W - 20, H - 20), 28, fill=WHITE, outline=(205, 210, 220), width=6)
def big(txt, y, size, col):
    f = ImageFont.truetype(F, size); w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=col)
def slab(txt, y, size, col, tilt):
    f = ImageFont.truetype(F, size); w = d.textlength(txt, font=f, direction='rtl')
    x0, x1 = (W - w) / 2 - 50, (W + w) / 2 + 50; h = size * 1.25
    d.polygon([(x0, y + tilt), (x1, y), (x1, y + h - tilt), (x0, y + h)], fill=col)
    d.text((W / 2, y + h / 2), txt, font=f, fill=WHITE, anchor='mm', direction='rtl')
big('100%', 90, 330, NAVY)
slab('לחיילים!', 470, 190, BLUE, 22)
big('0%', 760, 330, RED)
slab('למשתמטים!', 1140, 170, RED, 22)
im.save('sign_100_0.png'); im.convert('RGB').save('/tmp/claude-0/s/576054156777/scratchpad/sign_prev.jpg')
