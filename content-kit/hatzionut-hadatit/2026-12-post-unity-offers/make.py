"""Smotrich IG post (4:5): 'יש על השולחן יותר מהצעה אחת לממשלת אחדות'. Two proposal papers on a dark table:
one stamped 'התקבל' (our side), one 'נדחה' (Eisenkot's side). All sentences are his exact words; stamps are design labels."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
INK, PAPER, RED, GREEN = (30, 34, 38), (244, 240, 230), (196, 32, 40), (28, 128, 80)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(12)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
n = np.asarray(Image.fromarray((rng.random((H // 3, W // 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
grain = np.sin(xx / 7 + n * 9) * .5 + .5                          # faint wood-like streaks
v = 1 - .55 * (((xx - W / 2) / W) ** 2 + ((yy - H * .62) / H) ** 2) * 2
bg = (np.array(DEEP, np.float32) * .55 + np.array(NIGHT, np.float32) * .45) * (v * (.92 + .08 * grain))[..., None]
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im); R = W - 70
d.text((R, 70), 'אני אומר מידיעה אישית:', font=F(44), fill=PALE, anchor='ra', direction='rtl')
fh = F(86)
while d.textlength('יש על השולחן יותר מהצעה', font=fh, direction='rtl') > W - 140: fh = F(fh.size - 2)
for i, l in enumerate(['יש על השולחן יותר מהצעה', 'אחת לממשלת אחדות']):
    d.text((R + 4, 140 + i * 96 + 6), l, font=fh, fill=(0, 0, 0, 160), anchor='ra', direction='rtl')
    d.text((R, 140 + i * 96), l, font=fh, fill='white', anchor='ra', direction='rtl')

def paper(title, sub, stamp, col, rot, seed):
    pw, ph = 420, 540; p = Image.new('RGBA', (pw, ph), PAPER + (255,)); pd = ImageDraw.Draw(p)
    pd.rectangle((0, 0, pw, 60), fill=DEEP); pd.text((pw - 26, 30), 'הצעה', font=F(32), fill=PALE, anchor='rm', direction='rtl')
    pd.text((pw - 30, 100), title, font=F(46), fill=INK, anchor='ra', direction='rtl')
    for k in range(9):
        y = 190 + k * 34; pd.rounded_rectangle((40 + (k % 3) * 22, y, pw - 30, y + 10), 5, fill=(205, 200, 188))
    # stamp
    f = F(84); m = Image.new('L', (330, 150), 0); md = ImageDraw.Draw(m)
    md.rounded_rectangle((8, 8, 322, 142), 18, outline=255, width=10); md.text((165, 80), stamp, font=f, fill=255, anchor='mm', direction='rtl')
    r = np.random.default_rng(seed); a = np.asarray(m, np.float32) / 255 * (r.random((150, 330)) > .1) * 230
    st = Image.new('RGBA', (330, 150), col + (0,)); st.putalpha(Image.fromarray(a.astype(np.uint8))); st = st.rotate(-14 if seed % 2 else 12, expand=True, resample=Image.BICUBIC)
    p.alpha_composite(st, ((pw - st.width) // 2, 300))
    p = p.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new('RGBA', (p.width + 60, p.height + 60), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), (30, 44), p.getchannel('A'))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.putalpha(sh.getchannel('A').point(lambda q: int(q * .6))); sh.alpha_composite(p, (30, 30)); return sh
A = paper('ממשלת אחדות', '', 'התקבל', GREEN, 4, 3)
B = paper('ממשלת אחדות', '', 'נדחה', RED, -5, 4)
im.alpha_composite(A, (40, 340)); im.alpha_composite(B, (W - B.width - 30, 360))
d = ImageDraw.Draw(im)
def cap(x_r, y, lines, col):
    for l in lines:
        d.text((x_r, y), l, font=F(36), fill=col, anchor='ra', direction='rtl'); y += 46
cap(490, 980, ['ראש הממשלה נתניהו', 'והצד שלנו קיבלו אותן'], (150, 220, 180))
cap(W - 70, 990, ['איזנקוט ואנשיו מעדיפים', 'במודע ממשלת מיעוט', 'שנשענת על אויבי ישראל'], (240, 150, 150))
# bottom band
d.rectangle((0, 1130, W, H), fill=NIGHT); d.rectangle((0, 1130, W, 1137), fill=RED)
for i, l in enumerate(['מי שיהיה שותף לזה בתמיכה או בהתפטרות', 'יזכר בדפיה השחורים של ההיסטוריה']):
    d.text((W // 2, 1170 + i * 62), l, font=F(46), fill='white', anchor='ma', direction='rtl')
d.text((W // 2, 1294), 'של מדינת ישראל והעם היהודי', font=F(36), fill=PALE, anchor='ma', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok')
