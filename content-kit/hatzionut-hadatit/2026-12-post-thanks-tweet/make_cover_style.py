"""IG post with photo (client: add a nice photo of him). Podium photo kept untouched, only its background softened/tinted
(banner unreadable), fading into the teal; tweet card on top, clear of the face. Based on make.py: Smotrich tweet (thanks for 4 years) as a light-mode card on plain party-teal background (same as 2026-12-post-heroes-tweet/make_v3.py).
Client screenshot flipped to light mode (avatar + verified badge kept from the original), white card, teal background."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1350
NIGHT, DEEP, TEAL = (12, 34, 40), (43, 81, 85), (80, 146, 153)

src = Image.open(HERE + '/src/tweet.jpg').convert('RGB'); a = np.array(src).astype(np.int16)
ImageDraw.Draw(src).rectangle((30, 30, 230, 140), fill=(0, 0, 0)); a = np.array(src).astype(np.int16)
light = 255 - a
card = Image.fromarray(np.clip(light, 0, 255).astype(np.uint8))
# avatar: original pixels, soft circular mask (no dark ring)
S = 4; R = 68; cxa, cya = 1222, 90
am = Image.new('L', (W0 := src.width * S, src.height * S), 0)
ImageDraw.Draw(am).ellipse(((cxa - R) * S, (cya - R) * S, (cxa + R) * S, (cya + R) * S), fill=255)
card.paste(src, (0, 0), am.resize(src.size, Image.LANCZOS))
# verified badge redrawn clean (scalloped blue seal + white check), supersampled
bx, by, br = 780.5, 59.5, 21
seal = Image.new('RGBA', (br * 2 * S + 8, br * 2 * S + 8), (0, 0, 0, 0)); sd = ImageDraw.Draw(seal); c0 = seal.width / 2
pts = []
for k in range(64):
    ang = 2 * np.pi * k / 64; rr = br * S * (0.9 + 0.1 * np.cos(8 * ang))
    pts.append((c0 + rr * np.cos(ang), c0 + rr * np.sin(ang)))
sd.polygon(pts, fill=(29, 155, 240, 255))
sd.line([(c0 - 8.5 * S, c0 + 0.5 * S), (c0 - 2.5 * S, c0 + 6.5 * S), (c0 + 9 * S, c0 - 6 * S)], fill='white', width=int(3.4 * S), joint='curve')
seal = seal.resize((seal.width // S, seal.height // S), Image.LANCZOS)
ImageDraw.Draw(card).rectangle((bx - 26, by - 26, bx + 26, by + 26), fill='white')
card.paste(seal, (int(bx - seal.width / 2), int(by - seal.height / 2)), seal)
# Israeli-flag emoji: original blue/white pixels, dark -> white
yy2, xx2 = np.mgrid[0:a.shape[0], 0:a.shape[1]]
mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, 1)
fl = (xx2 > 1234) & (xx2 < 1294) & (yy2 > 618) & (yy2 < 662)
cl = np.array(card).astype(np.float32); al = np.clip(mx / 200., 0, 1)[..., None]  # emoji drawn on black -> re-composite on white
comp = np.clip(a + 255 * (1 - al), 0, 255); cl[fl] = comp[fl]; card = Image.fromarray(cl.astype(np.uint8))
# tighten the empty gap between header and text
card = Image.fromarray(np.vstack([np.array(card)[10:170], np.array(card)[225:690]]))
card = card.crop((20, 0, card.width - 10, card.height))

# background: plain party teal, soft light from the top
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
t = np.clip(np.sqrt(((X - W / 2) / W) ** 2 + ((Y - H * .42) / H) ** 2) / .8, 0, 1)[..., None]
bg = np.array(TEAL, np.float32) * (1 - t) + np.array(NIGHT, np.float32) * t + np.random.default_rng(3).normal(0, 2.5, (H, W, 3))
im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

# photo, background softened portrait-style (GrabCut masks, no AI). VARIANT=podium (pro photo) | farewell (smiling, farewell-day video frame)
import sys
from PIL import ImageEnhance
VAR = sys.argv[1] if len(sys.argv) > 1 else 'podium'
if VAR == 'podium':
    ph = Image.open(HERE + '/src/smotrich_podium.jpg').convert('RGB'); moff = int(.08 * ph.height); mfile = 'smotrich_mask.png'; sy0 = 120
elif VAR == 'client':
    ph = Image.open(HERE + '/src/client_photo.jpg').convert('RGB'); moff = 0; mfile = 'client_mask.png'; sy0 = 0
else:
    ph = Image.open(HERE + '/src/farewell_frame.png').convert('RGB'); moff = 0; mfile = 'farewell_mask.png'; sy0 = 60
    ph = ImageEnhance.Color(ph).enhance(.92)
    r_, g_, b_ = ph.split(); ph = Image.merge('RGB', (r_.point(lambda v: v * .96), g_, b_.point(lambda v: min(255, v * 1.07))))  # cool the yellow cast
mk = Image.new('L', ph.size, 0); mi = Image.open(HERE + '/src/' + mfile); mk.paste(mi.getchannel('A') if mi.mode == 'RGBA' else mi.convert('L'), (0, moff))
mk = mk.filter(ImageFilter.MinFilter(11 if VAR == 'client' else 5)).filter(ImageFilter.GaussianBlur(4))
soft = ImageEnhance.Brightness(ImageEnhance.Color(ph.filter(ImageFilter.GaussianBlur(34))).enhance(.45)).enhance(.6)
soft = Image.blend(soft, Image.new('RGB', ph.size, DEEP), .45)
ph = ph if VAR == 'client' else Image.composite(ph, soft, mk)  # client: keep the original background (no blur)
if VAR == 'client':  # crop out the channel logo + phone UI circle (left), extend the soft background upward
    ph = ph.crop((170, 8, ph.width, ph.height)); P = 0
    top = ph.crop((0, 0, ph.width, 30)).filter(ImageFilter.GaussianBlur(12)).resize((ph.width, P + 40))
    ext = Image.new('RGB', (ph.width, ph.height + P)); ext.paste(top, (0, 0)); ext.paste(ph, (0, P))
    ph = ext
SC = W / ph.width; PT = int(sys.argv[2]) if len(sys.argv) > 2 else 470                      # canvas y of the crop top
sy1 = sy0 + int((H - PT) / SC) + 2
ph = ph.crop((0, sy0, ph.width, sy1)).resize((W, H - PT), Image.LANCZOS)
fm = Image.new('L', ph.size, 255); fd = ImageDraw.Draw(fm)
FD = 100 if VAR == 'client' else 150
for yy_ in range(FD): fd.line([(0, yy_), (W, yy_)], fill=int(255 * (yy_ / FD) ** 1.4))
im.paste(ph, (0, PT), fm)

# --- cover-style typography (client: 'like the covers'), exact tweet text ---
FONT = os.path.abspath(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf')
LT, PALE = (105, 180, 189), (173, 213, 217)
Fh = lambda n: ImageFont.truetype(FONT, n)
# darken the top so text sits on calm teal
g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
for yy_ in range(H): gd.line([(0, yy_), (W, yy_)], fill=int(150 * max(0, min(1, (640 - yy_) / 500))))
im.alpha_composite(Image.composite(Image.new('RGBA', (W, H), NIGHT + (255,)), Image.new('RGBA', (W, H), (0, 0, 0, 0)), g))
d = ImageDraw.Draw(im); RX = W - 60
def txt(y, s, n, fill):
    f = Fh(n); bb = d.textbbox((0, 0), s, font=f, direction='rtl'); d.text((RX - bb[2], y - bb[1]), s, font=f, fill=fill, direction='rtl'); return y + bb[3] - bb[1]
def marker(y, s, n, pad=22):
    f = Fh(n); bb = d.textbbox((0, 0), s, font=f, direction='rtl'); w_, h_ = bb[2] - bb[0], bb[3] - bb[1]
    d.rectangle([RX - w_ - 2 * pad, y - 16, RX + 8, y + h_ + 20], fill=TEAL)
    d.text((RX - pad - bb[2] + 8, y - bb[1]), s, font=f, fill='white', direction='rtl'); return y + h_ + 20
y = 60
txt(y, '״תודה על הזכות לשרת את עם ישראל', 58, 'white'); y += 78
txt(y, 'בארבע השנים האחרונות.', 58, 'white'); y += 108
txt(y, 'אחי ואחיותי,', 54, PALE); y += 92
y = marker(y, 'אל ייאוש!', 128) + 44
txt(y, 'נחזיר בעזרת השם את המדינה', 42, LT); y += 58
y = txt(y, 'לשליטת הרוב היהודי במהרה.״', 42, LT)
im.convert('RGB').save(HERE + f'/post-cover-{VAR}.jpg', quality=95); print('ok text bottom', y)
