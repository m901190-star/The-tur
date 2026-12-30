"""Vertical cover 1080x1920. Frame 63.6 s (clean, no captions). His exact words (62.3-64.4 s), no quote marks:
'שלא תעיזי לפגוע במשרתים'. The torn sticker of her (same as in the video) bottom-left, off his face."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
H = os.path.dirname(os.path.abspath(__file__))
src = open(H + '/make.py').read().split('# ---------- per-frame fx ----------')[0]; exec(src)   # STICKER_S
F = lambda s: ImageFont.truetype(H + '/../../fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
W_, H_ = 1080, 1920
ph = ImageEnhance.Sharpness(Image.open(H + '/cover_frame.png').convert('RGB').resize((W_, H_), Image.LANCZOS)).enhance(1.3)
a = np.asarray(ph).astype(np.float32); ys = np.arange(H_)[:, None, None]
m = np.clip((ys - 1000) / 520, 0, 1) ** 1.2 * .9; a = a * (1 - m) + np.array(NIGHT) * m
im = Image.fromarray(a.astype(np.uint8)).convert('RGBA')
st = STICKER_S.resize((int(STICKER_S.width * 0.62), int(STICKER_S.height * 0.62)), Image.LANCZOS).rotate(-8, expand=True, resample=Image.BICUBIC)
im.alpha_composite(st, (-10, H_ - st.height + 70))
d = ImageDraw.Draw(im); R = W_ - 60
d.text((R + 3, 1180 + 4), 'שלא תעיזי', font=F(150), fill=(0, 0, 0), anchor='ra', direction='rtl')
d.text((R, 1180), 'שלא תעיזי', font=F(150), fill='white', anchor='ra', direction='rtl')
s = 'לפגוע במשרתים'; bb = d.textbbox((R, 1360), s, font=F(104), anchor='ra', direction='rtl')
d.polygon([(bb[2] + 22, bb[1] - 18), (bb[0] - 26, bb[1] - 12), (bb[0] - 20, bb[3] + 18), (bb[2] + 26, bb[3] + 12)], fill=RED)
d.text((R, 1360), s, font=F(104), fill='white', anchor='ra', direction='rtl')
im.convert('RGB').save(H + '/cover.jpg', quality=94); print('ok')
