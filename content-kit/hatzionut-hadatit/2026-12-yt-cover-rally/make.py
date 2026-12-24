"""YouTube cover (1280x720): Smotrich at the right-wing rally (shot from behind, facing the crowd).
Title 'באנו חושך לגרש' (the rally's slogan, per the client). He is moved to the right, text on the left over the crowd."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
HAIM = os.path.abspath(os.path.join(HERE, '..', '..', 'fonts', 'HaimClassicv2FM-Bold.ttf'))
W, H = 1280, 720
DEEP, TEAL, LT, PALE, NIGHT = (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (14, 26, 28)
WARM = (255, 214, 140)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
src = Image.open(HERE + '/photo.jpg').convert('RGB')
s = 0.56; ph = src.resize((int(src.width * s), int(src.height * s)), Image.LANCZOS)
ph = ImageEnhance.Contrast(ph).enhance(1.06)
X0, Y0 = 210, -50
# backdrop for the strip left of the photo: the crowd edge, stretched + blurred
bg = ph.crop((0, 0, 200, ph.height)).resize((W, ph.height)).filter(ImageFilter.GaussianBlur(18))
im = Image.new('RGB', (W, H)); im.paste(bg, (0, Y0))
mask = Image.new('L', ph.size, 255); md = np.asarray(mask).copy().astype(np.float32)
md[:, :120] *= np.linspace(0, 1, 120)[None, :]           # soft seam
im.paste(ph, (X0, Y0), Image.fromarray(md.astype(np.uint8)))
a = np.asarray(im).astype(np.float32); xs = np.arange(W)
m = np.clip((660 - xs) / 360, 0, 1)[None, :, None] ** 1.1
dark = np.array(NIGHT, np.float32) * .7 + np.array(DEEP, np.float32) * .3
a = a * (1 - .88 * m) + dark * (.88 * m)
yy = np.arange(H)[:, None, None]; a = a * (1 - .35 * np.clip((yy - 470) / 250, 0, 1))      # bottom vignette
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
# title with a warm glow ('light against darkness')
R = 585
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
y = 120
for line, size in (('באנו חושך', 150), ('לגרש', 150)):
    f = F(size)
    while td.textlength(line, font=f, direction='rtl') > 540: f = F(f.size - 4)
    gd.text((R, y), line, font=f, fill=WARM + (255,), anchor='ra', direction='rtl')
    td.text((R + 5, y + 7), line, font=f, fill=(0, 0, 0, 200), anchor='ra', direction='rtl')
    td.text((R, y), line, font=f, fill=(255, 255, 255, 255), anchor='ra', direction='rtl')
    y += int(f.size * 1.0)
glow = glow.filter(ImageFilter.GaussianBlur(26)); glow.putalpha(glow.getchannel('A').point(lambda v: int(v * .55)))
im.alpha_composite(glow); im.alpha_composite(txt)
d = ImageDraw.Draw(im)
y += 22; d.rectangle((R - 150, y, R, y + 7), fill=WARM)
y += 32
for t, size, col in (('דברי שר האוצר ויו״ר הציונות הדתית', 40, PALE), ('בצלאל סמוטריץ׳ בהפגנת הימין', 48, (255, 255, 255))):
    f = F(size)
    while d.textlength(t, font=f, direction='rtl') > 545: f = F(f.size - 2)
    d.text((R, y), t, font=f, fill=col, anchor='ra', direction='rtl'); y += int(f.size * 1.3)
im.convert('RGB').save(HERE + '/cover.jpg', quality=95); print('ok', y)
