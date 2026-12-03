"""RZ post (4:5), comparison in the style of the client's reference: right = Smotrich in colour, 'ממשלה יהודית ציונית';
left = Tibi, Jabareen, Mansour Abbas in black & white on red, 'ממשלת מיעוט בתמיכת אויבי ישראל' (Smotrich's own wording).
Photos: Tibi - 102fm (Wikimedia Commons, CC BY-SA 4.0), GrabCut cut-out; Mansour Abbas - studio portrait from the kit (abbas-taqiyya); Jabareen & Smotrich cut-outs from the kit."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1350; HALF = W // 2
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
RED, RED_D = (196, 30, 40), (92, 10, 16)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
rng = np.random.default_rng(5)

def gradient(w, h, top, bot):
    t = np.linspace(0, 1, h)[:, None, None]; a = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    a = np.repeat(a, w, 1); a += rng.normal(0, 4, a.shape); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
im = Image.new('RGBA', (W, H)); im.paste(gradient(HALF, H, RED, RED_D), (0, 0)); im.paste(gradient(HALF, H, TEAL, DEEP), (HALF, 0))

def bw(img, contrast=1.35):
    g = ImageOps.grayscale(img); g = ImageEnhance.Contrast(g).enhance(contrast); return Image.merge('RGBA', (g, g, g, img.getchannel('A')) if img.mode == 'RGBA' else (g, g, g, Image.new('L', g.size, 255)))
def feather_oval(img, inset=.08, blur=40):
    w, h = img.size; m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).ellipse((w * inset, h * inset * .4, w * (1 - inset), h * 1.35), fill=255)
    img = img.convert('RGBA'); img.putalpha(m.filter(ImageFilter.GaussianBlur(blur))); return img

# ---- left: B&W trio on red ----
L = Image.new('RGBA', (HALF, H), (0, 0, 0, 0))
def load_cut(p, h):
    c = Image.open(p).convert('RGBA'); c = c.crop(c.getbbox()); return bw(c.resize((int(c.width * h / c.height), h), Image.LANCZOS))
abbas = load_cut(HERE + '/src/abbas-cut.png', 520)
jab = load_cut(KIT + '/hatzionut-hadatit/2026-11-reel-kahana-names/photos/jabareen-cut.png', 540)
tibi = load_cut(HERE + '/src/tibi-cut.png', 560)
L.alpha_composite(abbas, (-90, 440)); L.alpha_composite(jab, (HALF - jab.width + 90, 420))
sh = Image.new('RGBA', (HALF, H), (0, 0, 0, 0)); sh.paste((0, 0, 0, 255), (HALF // 2 - tibi.width // 2 + 14, 650), tibi.getchannel('A').point(lambda v: int(v * .6)))
L.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); L.alpha_composite(tibi, (HALF // 2 - tibi.width // 2, 630))
fade = Image.new('L', (HALF, H), 0); fd = ImageDraw.Draw(fade)
for y in range(H): fd.line((0, y, HALF, y), fill=255 if y < 1120 else 0)
L.putalpha(Image.fromarray(np.minimum(np.asarray(L.getchannel('A')), np.asarray(fade))))
im.alpha_composite(L)

# ---- right: Smotrich in colour on teal ----
sm = Image.open(KIT + '/hatzionut-hadatit/2026-11-reel-e1-explainer/src/smotrich-cut.png').convert('RGBA'); sm = sm.crop(sm.getbbox())
sm = sm.resize((int(sm.width * 720 / sm.height), 720), Image.LANCZOS)
R = Image.new('RGBA', (HALF, H), (0, 0, 0, 0)); R.alpha_composite(sm, ((HALF - sm.width) // 2 + 20, 1120 - sm.height + 40))
R.putalpha(Image.fromarray(np.minimum(np.asarray(R.getchannel('A')), np.asarray(fade))))
im.alpha_composite(R, (HALF, 0))
# black gradient from the bottom up to transparent (hides the cut-out edges), both panels
gr = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gr)
for y in range(780, 1120): gd.line((0, y, W, y), fill=(0, 0, 0, int(255 * min(1, (y - 780) / 300) ** 1.3)))
im.alpha_composite(gr)
d = ImageDraw.Draw(im); d.rectangle((HALF - 3, 0, HALF + 3, 1120), fill=(255, 255, 255))

# ---- headlines ----
def head(cx, small, box_lines, box_fill, box_text):
    fs = F(76)
    while d.textlength(small, font=fs, direction='rtl') > HALF - 70: fs = F(fs.size - 2)
    y = 70; d.text((cx + 3, y + 4), small, font=fs, fill=(0, 0, 0, 140), anchor='ma', direction='rtl'); d.text((cx, y), small, font=fs, fill='white', anchor='ma', direction='rtl')
    y += 92
    for l in box_lines:
        f = F(66)
        while d.textlength(l, font=f, direction='rtl') > HALF - 110: f = F(f.size - 2)
        bb = d.textbbox((cx, y), l, font=f, anchor='ma', direction='rtl'); d.rectangle((bb[0] - 18, bb[1] - 12, bb[2] + 18, bb[3] + 14), fill=box_fill)
        d.text((cx, y), l, font=f, fill=box_text, anchor='ma', direction='rtl'); y += f.size + 26
head(HALF + HALF // 2, 'ממשלה', ['יהודית ציונית'], (255, 255, 255), DEEP)
head(HALF // 2, 'ממשלת מיעוט', ['בתמיכת', 'אויבי ישראל'], (255, 255, 255), RED)

# ---- bottom band: party logo ----
d.rectangle((0, 1120, W, H), fill=DEEP); d.rectangle((0, 1120, W, 1128), fill=LT)
fb = F(56); tb = 'בצלאל, סליחה שנפלנו לקמפיין השמאל'
while d.textlength(tb, font=fb, direction='rtl') > W - 180: fb = F(fb.size - 2)
a_, b_ = 'בצלאל, סליחה', ' שנפלנו לקמפיין השמאל'                     # red marker behind 'בצלאל, סליחה'
wa, wb = d.textlength(a_, font=fb, direction='rtl'), d.textlength(b_, font=fb, direction='rtl'); xr = (W + wa + wb) / 2 + 10; yb = 1150
bb = d.textbbox((xr, yb), a_, font=fb, anchor='ra', direction='rtl')
d.polygon([(bb[0] - 10, bb[1] - 10), (bb[2] + 14, bb[1] - 16), (bb[2] + 18, bb[3] + 12), (bb[0] - 6, bb[3] + 16)], fill=RED)
d.text((xr, yb), a_, font=fb, fill='white', anchor='ra', direction='rtl')
d.text((xr - wa - 14 + 3, yb + 4), b_, font=fb, fill=(0, 0, 0, 150), anchor='ra', direction='rtl'); d.text((xr - wa - 14, yb), b_, font=fb, fill='white', anchor='ra', direction='rtl')
logo = Image.open(KIT + '/clients/hatzionut-hadatit/logo.png').convert('RGBA'); logo = logo.crop(logo.getbbox())
logo = logo.resize((int(logo.width * 96 / logo.height), 96), Image.LANCZOS); im.alpha_composite(logo, ((W - logo.width) // 2, 1242))
cr = 'Photo Tibi: 102fm, CC BY-SA 4.0, Wikimedia Commons'
c = Image.new('RGBA', (560, 30), (0, 0, 0, 0)); ImageDraw.Draw(c).text((0, 15), cr, font=ImageFont.truetype(KIT + '/fonts/Heebo-Black.ttf', 16), fill=(255, 255, 255, 150), anchor='lm')
im.alpha_composite(c.rotate(90, expand=True), (8, 540))
im.convert('RGB').save(HERE + '/post.jpg', quality=95); print('ok')
