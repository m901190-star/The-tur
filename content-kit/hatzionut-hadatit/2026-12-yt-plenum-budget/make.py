"""YouTube cover (1280x720), plenum speech 21.12.2026 / י״א טבת תשפ״ז (Property tax & compensation fund bill, first reading).
Frame from the Knesset channel 99 broadcast at 10 s (above the channel's lower-third band). Same layout as the faction covers.
Headline = his exact words: 'תשמרו על הכלכלה הטובה שהשארנו לכם.' No quote marks (client rule)."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT, RED = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28), (200, 32, 40)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
fp = HERE + '/work/frame.png'
if not os.path.exists(fp):
    os.makedirs(HERE + '/work', exist_ok=True)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '10', '-i', HERE + '/src/speech.mp4', '-frames:v', '1', fp], check=True)
src = Image.open(fp).convert('RGB')
ph = src.crop((345, 0, 1024, 410)); s = H / ph.height
ph = ph.resize((round(ph.width * s), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(.95)).enhance(1.06)
X0 = 1010 - round((565 - 345) * s)
im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (X0, 0))
if X0 > 0: im.paste(ph.crop((0, 0, X0, H)).transpose(Image.FLIP_LEFT_RIGHT), (0, 0))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((860 - xs) / 300, 0, 1)[None, :, None] ** .9
panel = np.array(DEEP, np.float32) * .55 + np.array(NIGHT, np.float32) * .45
im = Image.fromarray((a * (1 - m) + panel * m).astype(np.uint8)); d = ImageDraw.Draw(im)
R, L = 700, 50; MAXW = R - L
k = 'סמוטריץ׳ במליאת הכנסת'
d.text((R, 70), k, font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.rectangle((R - d.textlength(k, font=F(40), direction='rtl'), 126, R, 131), fill=LT)
def line(t, y, size, col='white'):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > MAXW: f = F(f.size - 2)
    d.text((R + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ra', direction='rtl'); d.text((R, y), t, font=f, fill=col, anchor='ra', direction='rtl'); return f
y = 168
f = line('תשמרו על', y, 100); y += int(f.size * 1.06)
f = line('הכלכלה הטובה', y, 100); y += int(f.size * 1.14)
t2 = 'שהשארנו לכם'; f = F(104)
while d.textlength(t2, font=f, direction='rtl') > MAXW - 30: f = F(f.size - 2)
bb = d.textbbox((R, y), t2, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[2] + 14, bb[1] - 14), (bb[0] - 18, bb[1] - 6), (bb[0] - 12, bb[3] + 14), (bb[2] + 18, bb[3] + 8)], fill=RED)
d.text((R, y), t2, font=f, fill='white', anchor='ra', direction='rtl'); y = bb[3] + 46
d.text((R, y), 'י״א טבת תשפ״ז · 21.12.2026', font=F(32), fill=LT, anchor='ra', direction='rtl')
im.save(HERE + '/cover.jpg', quality=95); print('ok', y, X0)
