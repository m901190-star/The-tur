"""GENERAL=1 -> general version without Chanukah (story-general.jpg).
Yesha story (1080x1920): 'follow the Telegram channel - all the details are there' for the Chanukah events.
Background = the Chanukah carousel art (ai/1.png). Telegram-style channel card with real items from telegram-events.md.
Yesha palette, white logo, no '!'. Leaves room for the IG link sticker under the CTA."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
GEN = os.environ.get('GENERAL') == '1'      # general version: no Chanukah
NAVY, BLUE, LB, GOLD, NIGHT, TG = (23, 64, 104), (37, 102, 162), (39, 164, 209), (246, 190, 90), (10, 24, 42), (42, 171, 238)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
bg = Image.open(HERE + '/../2026-12-post-chanukah-happened-here/ai/1.png').convert('RGB')
if GEN: bg = bg.crop((int(bg.width * .35), 0, bg.width, int(bg.height * .62)))   # hills only, no oil lamp
bg = ImageEnhance.Color(ImageOps.fit(bg, (W, H), Image.LANCZOS, centering=((.5, .5) if GEN else (.3, .5)))).enhance(1.05).convert('RGBA')
g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
for y in range(H): gd.line((0, y, W, y), fill=NIGHT + (int(min(235, 225 * max(0, 1 - y / 700) ** 1.2 + 70 + 150 * min(1, max(0, (y - 1300) / 500)))),))
im = Image.alpha_composite(bg, g); d = ImageDraw.Draw(im)
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((int(LOGO.width * 120 / LOGO.height), 120), Image.LANCZOS); im.alpha_composite(LOGO, ((W - LOGO.width) // 2, 80))
def ctext(t, y, f, fill, sh=True):
    if sh: d.text((W // 2 + 4, y + 5), t, font=f, fill=(0, 0, 0), anchor='ma', direction='rtl')
    d.text((W // 2, y), t, font=f, fill=fill, anchor='ma', direction='rtl')
if GEN:
    ctext('כל העדכונים', 290, F(124), (255, 255, 255)); ctext('כל הפרטים', 430, F(124), (255, 255, 255))
    t = 'במקום אחד'; f = F(124); tw = d.textlength(t, font=f, direction='rtl')
    d.rectangle((W // 2 - tw / 2 - 30, 590, W // 2 + tw / 2 + 30, 728), fill=BLUE); ctext(t, 583, f, (255, 255, 255), False)
    cx, cy, r = W // 2, 1040, 190                                     # big Telegram-style badge
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).ellipse((cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40), fill=TG + (110,))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40))); d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TG)
    s = r / 64; ox, oy = cx - 42 * s, cy - 2 * s
    d.polygon([(ox, oy + 2 * s), (ox + 76 * s, oy - 30 * s), (ox + 60 * s, oy + 34 * s), (ox + 32 * s, oy + 16 * s)], fill='white')
    d.polygon([(ox + 32 * s, oy + 16 * s), (ox + 36 * s, oy + 34 * s), (ox + 44 * s, oy + 22 * s)], fill=(215, 235, 250))
else:
    ctext('יהודה ושומרון' if GEN else 'חנוכה ביהודה ושומרון', 250, F(48), LB, False)
    ctext('כל העדכונים' if GEN else 'כל האירועים', 320, F(128), (255, 255, 255))
    t = 'במקום אחד'; f = F(128); tw = d.textlength(t, font=f, direction='rtl')
    d.rectangle((W // 2 - tw / 2 - 30, 470, W // 2 + tw / 2 + 30, 610), fill=BLUE); ctext(t, 462, f, (255, 255, 255), False)
    # Telegram-style channel card
    cx0, cy0, cx1 = 90, 690, W - 90
    card = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((cx0, cy0, cx1, cy0 + 640), 40, fill=(16, 33, 54, 235))
    im.alpha_composite(card.filter(ImageFilter.GaussianBlur(0))); d = ImageDraw.Draw(im)
    # header: avatar + channel name
    ax = cx1 - 60 - 90; d.ellipse((ax, cy0 + 34, ax + 90, cy0 + 124), fill=BLUE)
    av = LOGO.resize((int(LOGO.width * 44 / LOGO.height), 44), Image.LANCZOS); im.alpha_composite(av, (ax + 45 - av.width // 2, cy0 + 57)); d = ImageDraw.Draw(im)
    d.text((ax - 26, cy0 + 40), 'מועצת יש״ע', font=F(46), fill='white', anchor='ra', direction='rtl')
    d.text((ax - 26, cy0 + 96), 'ערוץ טלגרם', font=F(32), fill=(150, 180, 210), anchor='ra', direction='rtl')
    d.line((cx0 + 30, cy0 + 150, cx1 - 30, cy0 + 150), fill=(255, 255, 255, 40), width=2)
    # message bubbles (real items)
    msgs = [('חוות הל״ה, גוש עציון', '16:00 ״שוליית האור״ והדלקת נרות'),
            ('אריאל – פסטיבל האורות והגבורה', '17:00 עד 21:00 | פארק הנחל'),
            ('יריחו – ארמונות החשמונאים', '08:45 עד 13:00 | הרשמה מראש')]
    if GEN: msgs = [('אירועים וסיורים', 'בכל רחבי יהודה ושומרון'), ('עדכונים מהשטח', 'מה שקורה ביישובים, בזמן אמת'),
                    ('הזמנות והרשמה', 'כל הפרטים והקישורים')]
    y = cy0 + 180
    for i, (a, b) in enumerate(msgs):
        fa, fb = F(40), F(32)
        w = max(d.textlength(a, font=fa, direction='rtl'), d.textlength(b, font=fb, direction='rtl')) + 160
        bx1 = cx1 - 40; bx0 = bx1 - w
        d.rounded_rectangle((bx0, y, bx1, y + 122), 24, fill=(33, 62, 94))
        d.polygon([(bx1 - 4, y + 96), (bx1 + 16, y + 122), (bx1 - 30, y + 122)], fill=(33, 62, 94))
        d.text((bx1 - 32, y + 18), a, font=fa, fill='white', anchor='ra', direction='rtl')
        d.text((bx1 - 32, y + 72), b, font=fb, fill=(160, 205, 235), anchor='ra', direction='rtl')
        d.text((bx0 + 24, y + 86), ['16:02', '16:05', '16:09'][i], font=F(24), fill=(130, 160, 190), anchor='la')
        y += 148
# CTA pill with paper plane
cta = 'הצטרפו לערוץ הטלגרם'; f = F(66); tw = d.textlength(cta, font=f, direction='rtl'); pw = tw + 200
px0 = (W - pw) / 2; py = 1395
d.rounded_rectangle((px0, py, px0 + pw, py + 124), 62, fill=TG)
d.text((px0 + pw - 50, py + 62), cta, font=f, fill='white', anchor='rm', direction='rtl')
ix, iy = px0 + 46, py + 62                                           # paper plane icon
d.ellipse((ix - 6, iy - 42, ix + 78, iy + 42), fill='white')
pl = [(ix + 14, iy + 2), (ix + 62, iy - 20), (ix + 50, iy + 24), (ix + 36, iy + 12)]
d.polygon(pl, fill=TG); d.polygon([(ix + 36, iy + 12), (ix + 40, iy + 26), (ix + 46, iy + 16)], fill=(30, 140, 200))
if not GEN: ctext('אירועים, עדכונים והזמנות' if GEN else 'כל הפרטים, השעות וההרשמה', 1555, F(50), (255, 255, 255))
# link sticker hint
ctext('לחצו על הקישור', 1650, F(40), GOLD, False)
d.polygon([(W // 2 - 22, 1712), (W // 2 + 22, 1712), (W // 2, 1742)], fill=GOLD)
im.convert('RGB').save(HERE + ('/story-general.jpg' if GEN else '/story.jpg'), quality=95)
