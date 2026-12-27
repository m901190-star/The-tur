"""YouTube cover (1280x720), Smotrich's speech at the right-wing rally, Tel Aviv, motzaei Shabbat 26.12.2026.
Frame: client's own recording of the broadcast (../2026-12-rally-tlv-live/src/full_speech.mp4 @ 77 s, finger raised).
Headline = his exact words 'גדי, איבדת את המצפן הציוני' (no quote marks). Same layout family as the plenum/faction covers."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
SRC = os.path.join(HERE, '..', '2026-12-rally-tlv-live', 'src', 'full_speech.mp4')
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT, RED = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28), (200, 32, 40)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
fp = HERE + '/frame.png'
if not os.path.exists(fp):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '77', '-i', SRC, '-frames:v', '1', fp], check=True)
src = Image.open(fp).convert('RGB')                      # 1920x1080, face centre ~ (820, 360)
ph = src.crop((0, 40, 1400, 1080)); s = H / ph.height   # wide enough to run under the panel gradient (no seam)
ph = ph.resize((round(ph.width * s), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.0, 60, 2))
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.95)).enhance(1.07)
FACE_X = 975; X0 = FACE_X - round(820 * s)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (X0, 0))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((830 - xs) / 270, 0, 1)[None, :, None] ** .9
panel = np.array(DEEP, np.float32) * .55 + np.array(NIGHT, np.float32) * .45
im = Image.fromarray((a * (1 - m) + panel * m).astype(np.uint8)); d = ImageDraw.Draw(im)
R, L = 690, 50; MAXW = R - L
k = 'סמוטריץ׳ בעצרת בתל אביב'
d.text((R, 78), k, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(40), direction='rtl'), 134, R, 139), fill=LT)
def line(t, y, size, col='white'):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > MAXW: f = F(f.size - 2)
    d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill=col, anchor='ra', direction='rtl'); return f
y = 190
f = line('גדי, איבדת את', y, 124); y += int(f.size * 1.16)
t2 = 'המצפן הציוני'; f = F(124)
while d.textlength(t2, font=f, direction='rtl') > MAXW - 30: f = F(f.size - 2)
bb = d.textbbox((R, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 14), (bb[0] - 18, bb[1] - 6), (bb[0] - 12, bb[3] + 14), (bb[2] + 18, bb[3] + 8)], fill=RED)
d.text((R, y), t2, font=f, fill='white', anchor='ra', direction='rtl'); y = bb[3] + 52
d.text((R, y), 'ט״ז טבת תשפ״ז · 26.12.2026', font=F(32), fill=LT, anchor='ra', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok', y, X0)
