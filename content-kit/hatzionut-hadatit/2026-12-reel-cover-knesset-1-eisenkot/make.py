"""Smotrich reel cover (1080x1920), reel 1 of the Knesset speech (Eisenkot-Abbas government swearing-in): address to Gadi
Eisenkot. Client-supplied frame. Text = the client's own topic wording (not a quote, no quote marks). Party palette,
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
t = np.clip((yy - 940) / 480, 0, 1) ** 1.2 * .92
a = a * (1 - t) + np.array(NIGHT, np.float32) * t
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

C = W / 2; y = 1150
d.text((C, y), 'פנייה', font=F(84), fill='white', anchor='ma', direction='rtl'); y += 118
f = F(146); s = 'לגדי איזנקוט'
bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl')
d.polygon([(bb[0] - 34, bb[1] - 22), (bb[2] + 26, bb[1] - 30), (bb[2] + 34, bb[3] + 22), (bb[0] - 26, bb[3] + 30)], fill=TEAL)
d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 62
d.text((C, y), 'היחס שלו לחרדים', font=F(70), fill='white', anchor='ma', direction='rtl'); y += 88
d.text((C, y), 'והיחס של האויב אליו', font=F(70), fill=LT, anchor='ma', direction='rtl'); y += 88
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y)
