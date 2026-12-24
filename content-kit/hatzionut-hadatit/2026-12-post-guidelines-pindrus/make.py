"""Smotrich IG post (4:5): the coalition guidelines clause (יח) as sent by the client (source-clause.jpg), with the two phrases
highlighted, + Smotrich's own lines (exact). No logo, no name (client)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (12, 26, 29)
RED, HL = (204, 34, 46), (255, 222, 60)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(3)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((xx - 540) / W) ** 2 + ((yy - 560) / H) ** 2) / .8, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) * .85 + np.array(NIGHT, np.float32) * (1 - (1 - t) * .85)
bg += rng.normal(0, 3, bg.shape)
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(im); R = W - 60

# ---- headline ----
d.text((R, 60), 'יצא המרצע', font=F(120), fill='white', anchor='ra', direction='rtl')
f = F(120); s = 'מן השק.'
bb = d.textbbox((R - 18, 200), s, font=f, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 26, bb[1] - 18), (bb[2] + 20, bb[1] - 26), (bb[2] + 28, bb[3] + 18), (bb[0] - 18, bb[3] + 26)], fill=RED)
d.text((R - 18, 200), s, font=f, fill='white', anchor='ra', direction='rtl')
d.text((R, 372), 'קווי היסוד של ממשלת השמאל-חרדים-תומכי טרור', font=F(40), fill=PALE, anchor='ra', direction='rtl')
d.text((R, 422), 'מדברים במפורש על:', font=F(40), fill=PALE, anchor='ra', direction='rtl')

# ---- document card with highlighter ----
src = Image.open(HERE + '/source-clause.jpg').convert('RGB')
hl = Image.new('RGB', src.size, (255, 255, 255)); hd = ImageDraw.Draw(hl)
for x0, x1 in [(606, 882), (76, 372)]: hd.rectangle((x0, 113, x1, 144), fill=HL)
doc = ImageChops.multiply(src, hl).crop((0, 0, src.width, 182))
DW = 960; doc = doc.resize((DW, int(doc.height * DW / doc.width)), Image.LANCZOS)
pad = 34; card = Image.new('RGBA', (DW + 2 * pad, doc.height + 2 * pad), (255, 255, 255, 255)); card.paste(doc, (pad, pad))
card = card.rotate(-1.2, expand=True, resample=Image.BICUBIC)
cx, cy = (W - card.width) // 2, 500
sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 150), (cx + 10, cy + 16), card.getchannel('A'))
im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); im.alpha_composite(card, (cx, cy))
d = ImageDraw.Draw(im)
cb = cy + card.height

# ---- the two phrases, big ----
y = cb + 46
for s in ['״מניעת מדינה דו-לאומית״', '״שימור מרחב תמרון מדיני״']:
    f = F(54); bb = d.textbbox((R, y), s, font=f, anchor='ra', direction='rtl')
    d.rectangle((bb[0] - 22, bb[1] - 14, R + 22, bb[3] + 16), fill=HL)
    d.text((R, y), s, font=f, fill=NIGHT, anchor='ra', direction='rtl'); y += 88
# ---- = ----
y += 18
d.text((R, y), 'מכבסת מילים להקמת מדינת טרור ערבית', font=F(52), fill='white', anchor='ra', direction='rtl'); y += 66
d.text((R, y), 'שתסכן את קיומה של ישראל', font=F(52), fill='white', anchor='ra', direction='rtl')

# ---- bottom ----
BY = 1236
d.rectangle((0, BY, W, H), fill=RED)
d.text((W // 2, (BY + H) // 2), 'יצחק פינדרוס, זה עליך!', font=F(66), fill='white', anchor='mm', direction='rtl')
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok', cb, y)
