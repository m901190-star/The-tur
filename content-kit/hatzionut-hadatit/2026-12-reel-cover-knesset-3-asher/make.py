"""Smotrich reel cover (1080x1920), reel 3 of the Knesset speech (Eisenkot-Abbas government swearing-in): Yaakov Asher.
(unity government talks). Photo: faction-meeting press photo (client library, 2026-11-story-faction-meeting-30). Text = exact quotes from the speech (client transcript): 'לא אוכלים חזיר כשהריר נוזל על הזקן' + 'לא ניתן לך לקרוע את הברית של המחנה האמוני'. Party palette,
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
t = np.maximum(np.clip((yy - 700) / 420, 0, 1) ** 1.2 * .97, np.clip((yy - 1480) / 60, 0, 1))  # bottom fully covers the channel lower third
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

C = W / 2; y = 870
def line(s_, n, fill, adv):
    global y; d.text((C, y), s_, font=F(n), fill=fill, anchor='ma', direction='rtl'); y += adv
f = F(84); bb = d.textbbox((C, y), 'ולך יעקב אשר:', font=f, anchor='ma', direction='rtl')
d.rounded_rectangle((bb[0] - 36, bb[1] - 22, bb[2] + 36, bb[3] + 26), 18, fill=PALE)
d.text((C, y), 'ולך יעקב אשר:', font=f, fill=NIGHT, anchor='ma', direction='rtl'); y = bb[3] + 62
line('״לא אוכלים חזיר', 72, 'white', 120)
for s, sk in (('כשהריר נוזל', 1), ('על הזקן״', -1)):
    f = F(150); bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl'); k = 8 * sk
    d.polygon([(bb[0] - 34, bb[1] - 20 + k), (bb[2] + 30, bb[1] - 20 - k), (bb[2] + 34, bb[3] + 24 - k), (bb[0] - 30, bb[3] + 24 + k)], fill=TEAL)
    d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 54
y += 10
line('״לא ניתן לך לקרוע את הברית', 54, LT, 70)
line('של המחנה האמוני״', 54, LT, 70)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y)
