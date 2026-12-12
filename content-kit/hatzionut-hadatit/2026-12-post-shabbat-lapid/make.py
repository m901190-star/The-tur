"""Smotrich IG post (1080x1350): Goldknopf/Asher vs. Lapid's Shabbat posts. Text = the client's own copy (exact words);
the Maariv clipping is the client's screenshot (ad strip + breadcrumb removed). Party palette, no logo/name."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
RED = (200, 32, 40)
NIGHT, DEEP, TEAL, LT = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)

yy = np.linspace(0, 1, H)[:, None, None]
bg = np.array(NIGHT, np.float32) * (1 - yy) + np.array(DEEP, np.float32) * yy
im = Image.fromarray(np.broadcast_to(bg, (H, W, 3)).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)

# clipping: logo bar + headline/subhead
sc = Image.open(HERE + '/src/maariv.jpg').convert('RGB')
clip = Image.new('RGB', (sc.width, 125 + (sc.height - 300)), 'white')
clip.paste(sc.crop((0, 0, sc.width, 125)), (0, 0)); clip.paste(sc.crop((0, 300, sc.width, sc.height)), (0, 125))
cw = 880; clip = clip.resize((cw, round(clip.height * cw / clip.width)), Image.LANCZOS)
pad = 40; card = Image.new('RGBA', (cw + 2 * pad, clip.height + 2 * pad), (0, 0, 0, 0))
sh = Image.new('RGBA', card.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((pad, pad + 10, pad + cw, pad + clip.height + 10), fill=(0, 0, 0, 150))
card = Image.alpha_composite(card, sh.filter(ImageFilter.GaussianBlur(16))); card.paste(clip, (pad, pad))
card = card.rotate(-2, resample=Image.BICUBIC, expand=True)
im.alpha_composite(card, ((W - card.width) // 2, H - card.height - 10))

C = W / 2; y = 70
d.text((C, y), 'אשר וגולדקנופף', font=F(76), fill='white', anchor='ma', direction='rtl'); y += 118
for s, sk in (('חרדים רק', 1), ('לג׳ובים שלהם.', -1)):
    f = F(128); bb = d.textbbox((C, y), s, font=f, anchor='ma', direction='rtl'); k = 7 * sk
    d.polygon([(bb[0] - 32, bb[1] - 18 + k), (bb[2] + 28, bb[1] - 18 - k), (bb[2] + 32, bb[3] + 22 - k), (bb[0] - 28, bb[3] + 22 + k)], fill=RED)
    d.text((C, y), s, font=f, fill='white', anchor='ma', direction='rtl'); y = bb[3] + 48
y += 6
d.text((C, y), 'שבת מה יהא עליה?', font=F(60), fill=LT, anchor='ma', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', y + 70, H - card.height - 10)
