"""Vertical cover 1080x1920 from the clean split-screen frame at 234.75 s (Smotrich top, Noa Spiegel bottom).
His exact words (~235-238 s), no quote marks: 'אנחנו לא חוברים לאויב כדי להכריע את האח שלנו'.
Text sits on the seam over the microphones, off both faces."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__))
F = lambda s: ImageFont.truetype(H + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W, HH = 1080, 1920; NIGHT, RED = (10, 26, 30), (200, 32, 40)
ph = ImageEnhance.Sharpness(Image.open(H + '/cover_frame.png').convert('RGB').resize((W, HH), Image.LANCZOS)).enhance(1.3)
a = np.asarray(ph).astype(np.float32); ys = np.arange(HH)[:, None, None]
m = np.clip(1 - np.abs(ys - 880) / 190, 0, 1) ** 0.8 * .88; a = a * (1 - m) + np.array(NIGHT) * m
im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im); C = W // 2
d.text((C + 3, 790 + 4), 'אנחנו לא חוברים לאויב', font=F(88), fill=(0, 0, 0), anchor='mm', direction='rtl')
d.text((C, 790), 'אנחנו לא חוברים לאויב', font=F(88), fill='white', anchor='mm', direction='rtl')
s = 'כדי להכריע את האח שלנו'; bb = d.textbbox((C, 915), s, font=F(76), anchor='mm', direction='rtl')
d.polygon([(bb[2] + 24, bb[1] - 18), (bb[0] - 28, bb[1] - 12), (bb[0] - 22, bb[3] + 18), (bb[2] + 28, bb[3] + 12)], fill=RED)
d.text((C, 915), s, font=F(76), fill='white', anchor='mm', direction='rtl')
im.save(H + '/cover.jpg', quality=94); print('ok')
