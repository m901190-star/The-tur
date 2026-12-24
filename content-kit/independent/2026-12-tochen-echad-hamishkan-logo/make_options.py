"""Option sheet for the client (one file per suggestion, in options/):
 1 Knesset background (AI, Higgsfield) on the episode thumbnail and the YouTube template
 2 simplified logo for small sizes (+ square icon)   3/4/6 refined logo (light on letters, downlights, spacing)
 5 navy logo with a stronger ש on light blue          8 2-second logo sting (mp4)"""
import os, numpy as np, cv2, subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont
import make_covers as mc
from make_logo import letters_mask, FS, KEY
HERE = os.path.dirname(os.path.abspath(__file__)); O = HERE + '/options/'; os.makedirs(O, exist_ok=True)
PANEL_BLUE = (111, 176, 226); NAVY = (19, 42, 74)
KB = Image.open(HERE + '/ai/knesset-bg-1.png').convert('RGB')

def knesset(w, h, tint=.38):
    im = KB.copy(); s = max(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = im.height - h; im = im.crop((x, y, x + w, y + h))
    return Image.blend(im, Image.new('RGB', (w, h), PANEL_BLUE), tint)

def keep_mask(img, box, thr=232):
    """white pill + guest circles: white pixels, holes filled"""
    a = np.array(img.convert('RGB'))[box[1]:box[3], box[0]:box[2]]
    m = (a.min(axis=2) > thr).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    ff = m.copy(); h, w = m.shape; cv2.floodFill(ff, np.zeros((h + 2, w + 2), np.uint8), (0, 0), 255)
    return Image.fromarray(m | cv2.bitwise_not(ff))

# ---------- 1a. episode thumbnail with Knesset background
def thumb_bg(logo_path):
    src = mc.erase(Image.open(HERE + '/src/yt-episode12-thumb.jpg').convert('RGB'), (1590, 235, 2470, 530)); W, H = src.size
    X0 = 1660; new = knesset(W - X0, H)
    fade = Image.new('L', new.size); d = ImageDraw.Draw(fade)
    for x in range(new.width): d.line((x, 0, x, H), fill=int(255 * min(1, x / 260)))
    out = src.copy(); out.paste(Image.composite(new, Image.new('RGB', new.size, PANEL_BLUE), fade), (X0, 0))
    pill = (1540, 640, 2520, 880); m = keep_mask(src, pill)
    out.paste(src.crop(pill), pill[:2], m)
    o = out.convert('RGBA'); lg = mc.fit(Image.open(logo_path), 800); o.alpha_composite(lg, (2440 - lg.width, 520 - lg.height))
    return o.convert('RGB')

# ---------- 1b. YouTube template (upright) with Knesset background in the photo panel
def yt_bg(logo_path):
    yt = Image.open(HERE + '/src/yt-template.png').convert('RGBA').rotate(90, expand=True)
    yt = mc.erase(yt, (1120, 1640, 2760, 2250), grow=19, mode='colour')
    sub_box = (1100, 2250, 2800, 2560); sub = yt.crop(sub_box); sm = keep_mask(yt, sub_box, 225)   # white subtitle
    X0, Y0 = 755, 1150; W, H = yt.width - X0, yt.height - Y0
    new = knesset(W, H, .30).convert('RGBA'); fade = Image.new('L', new.size); d = ImageDraw.Draw(fade)
    for y in range(H): d.line((0, y, W, y), fill=int(255 * min(1, y / 700)))
    a = yt.split()[3]; base = yt.crop((X0, Y0, yt.width, yt.height))
    blended = Image.composite(new, base, fade); yt.paste(blended, (X0, Y0)); yt.putalpha(a)
    yt.paste(sub, sub_box[:2], sm)
    lg = mc.fit(Image.open(logo_path), 1560); yt.alpha_composite(lg, (2742 - lg.width, 2236 - lg.height))
    return yt

# ---------- 2. simplified logo: flat roof bar, blue ש, no flag / lights
def simple(letter_col, shin_col=(102, 175, 234), roof_col=(200, 207, 216), edge=NAVY):
    size, ms = letters_mask(); W, H = size; up = int(FS * .3); im = Image.new('RGBA', (W, H + up))
    allb = Image.new('L', (W, H))
    for m in ms: allb = ImageChops.lighter(allb, m)
    bb = allb.getbbox(); mb = ms[1].getbbox(); top = mb[1] + up
    for i, m in enumerate(ms):
        col = shin_col if i == KEY else letter_col
        lay = Image.new('RGBA', (W, H + up), col + (255,)); mm = Image.new('L', (W, H + up)); mm.paste(m, (0, up)); lay.putalpha(mm); im.alpha_composite(lay)
    d = ImageDraw.Draw(im); g = int(FS * .06); th = int(FS * .11); x0, x1 = bb[0] - int(FS * .08), bb[2] + int(FS * .08)
    d.rounded_rectangle((x0, top - g - th, x1, top - g), radius=int(th * .25), fill=roof_col + (255,), outline=edge + (255,), width=int(FS * .02))
    return im.crop(im.getbbox())

def icon(bg=NAVY):
    """square mark: the ש under its roof"""
    size, ms = letters_mask(); m = ms[KEY]; b = m.getbbox(); S = 1080; im = Image.new('RGBA', (S, S), bg + (255,))
    sh = m.crop(b); k = 560 / sh.width; sh = sh.resize((560, round(sh.height * k)), Image.LANCZOS)
    lay = Image.new('RGBA', sh.size, (102, 175, 234, 255)); lay.putalpha(sh); y = 300; im.alpha_composite(lay, ((S - 560) // 2, y + 70))
    d = ImageDraw.Draw(im); d.rounded_rectangle((200, y, S - 200, y + 58), radius=14, fill=(214, 220, 228), outline=(255, 255, 255), width=6)
    return im

# ---------- 5. navy logo with the ש lifted off a light background (white halo + darker outline)
def navy_strong():
    lg = Image.open(HERE + '/hamishkan-logo-navy.png'); a = lg.split()[3]
    halo = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 2))
    out = Image.new('RGBA', lg.size, (255, 255, 255, 0)); out.putalpha(halo.point(lambda v: v * 200 // 255)); out.alpha_composite(lg)
    return out

def sheet(path, items, bg, label_col='white'):
    W = 2400; rows = []
    for t, im in items:
        im = im.copy(); im.thumbnail((W - 200, 900)); r = Image.new('RGB', (W, im.height + 200), bg); r.paste(im, ((W - im.width) // 2, 140), im)
        ImageDraw.Draw(r).text((W - 60, 40), t, font=ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', 60, layout_engine=ImageFont.Layout.RAQM), fill=label_col, anchor='ra', direction='rtl')
        rows.append(r)
    out = Image.new('RGB', (W, sum(r.height for r in rows)), bg); y = 0
    for r in rows: out.paste(r, (0, y)); y += r.height
    out.save(path, quality=90)

if __name__ == '__main__':
    thumb_bg(HERE + '/hamishkan-logo-white.png').save(O + '1-knesset-bg-episode12-thumb.jpg', quality=93)
    y = yt_bg(HERE + '/hamishkan-logo-navy.png'); y.rotate(-90, expand=True).save(O + '1-knesset-bg-youtube-template.png')
    y.convert('RGB').resize((y.width // 4, y.height // 4)).save(O + '1-knesset-bg-youtube-template-preview.jpg', quality=88)
    sw, sn = simple((255, 255, 255)), simple(NAVY); ic = icon()
    for n, im in [('white', sw), ('navy', sn)]: im.resize((2400, round(im.height * 2400 / im.width)), Image.LANCZOS).save(O + f'2-simple-logo-{n}.png')
    ic.save(O + '2-simple-icon-1080.png')
    # small-size test: same width (220px) for the full and the simple logo, plus the icon at avatar size
    full = Image.open(HERE + '/hamishkan-logo-white.png'); t = Image.new('RGB', (900, 420), (40, 70, 105)); d = ImageDraw.Draw(t)
    for i, im in enumerate([full, sw]):
        s = im.copy(); s = s.resize((220, round(s.height * 220 / s.width)), Image.LANCZOS); t.paste(s, (60 + i * 300, 120), s)
    av = ic.resize((160, 160), Image.LANCZOS); m = Image.new('L', (160, 160)); ImageDraw.Draw(m).ellipse((0, 0, 159, 159), fill=255); t.paste(av, (680, 110), m)
    f = ImageFont.truetype(HERE + '/../../fonts/HaimClassicv2FM-Bold.ttf', 30, layout_engine=ImageFont.Layout.RAQM)
    for x, s_ in [(170, 'מלא'), (470, 'מפושט'), (760, 'אייקון')]: d.text((x, 330), s_, font=f, fill='white', anchor='ma', direction='rtl')
    t.save(O + '2-small-size-test.png')
    sheet(O + '3-4-6-refined-vs-current.jpg', [('נוכחי', full), ('משופר: אור על האותיות, תאורה מעל כל אות, ריווח', Image.open(O + 'refined-logo-white.png'))], (60, 100, 140))
    sheet(O + '5-navy-current-vs-strong.jpg', [('נוכחי', Image.open(HERE + '/hamishkan-logo-navy.png')), ('ש מודגשת: הילה לבנה', navy_strong())], PANEL_BLUE, NAVY)
    navy_strong().save(O + '5-navy-strong-logo.png')
    print('ok')
