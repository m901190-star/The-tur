"""Smotrich reel cover (1080x1920), reel 1 of the Knesset speech (Eisenkot-Abbas government swearing-in): address to Gadi
Eisenkot. Client-supplied frame. Text = exact quotes from the speech (client transcript): hero 'ממשלת הבוז הגדול' + the line before it + the closing line of the reel. Party palette,
no logo/name. Text in the grid-safe band (y 285-1635), below his face."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NIGHT, TEAL, LT, PALE = (10, 26, 30), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

ph = Image.open(HERE + '/src/photo.jpg').convert('RGB')
ph = ph.resize((round(ph.width * H / ph.height), H), Image.LANCZOS); x0 = (ph.width - W) // 2; ph = ph.crop((x0, 0, x0 + W, H))
a = np.asarray(ph).astype(np.float32); yy = np.arange(H)[:, None, None]
t = np.clip((yy - 800) / 440, 0, 1) ** 1.2 * .92
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

C = W / 2; y = 990
def line(s_, n, fill, adv):
    global y; d.text((C, y), s_, font=F(n), fill=fill, anchor='ma', direction='rtl'); y += adv
line('״ממשלה שכולה שקרים,', 66, 'white', 86)
line('הונאה ובגידות.', 66, 'white', 112)
for s, sk in (('ממשלת הבוז', 1), ('הגדול״', -1)):
    f = F(150); bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl'); k = 8 * sk
    d.polygon([(bb[0] - 34, bb[1] - 20 + k), (bb[2] + 30, bb[1] - 20 - k), (bb[2] + 34, bb[3] + 24 - k), (bb[0] - 30, bb[3] + 24 + k)], fill=TEAL)
    d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 54
y += 10
line('״תמררו אחד לשני את החיים ותיפלו״', 54, LT, 70)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y)
