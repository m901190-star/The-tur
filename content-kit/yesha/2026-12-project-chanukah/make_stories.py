"""Yesha Chanukah: 6 stories (1080x1920) from the Telegram events list - 'all holiday' + one per day.
Backgrounds: the client's own footage/promo art where it exists, else the realistic Chanukah art made for the carousel.
Yesha palette, white logo, no '!'. Event data = telegram-events.md (verified against the Hebrew calendar)."""
import os, re, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NAVY, BLUE, LB, GOLD, NIGHT = (23, 64, 104), (37, 102, 162), (39, 164, 209), (246, 190, 90), (10, 24, 42)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
ART = HERE + '/../2026-12-post-chanukah-happened-here/ai/'
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((int(LOGO.width * 110 / LOGO.height), 110), Image.LANCZOS)

DAYS = [
 ('week', 'לאורך כל החג', 'מ־6.12 עד 11.12', None, ART + '6.png', (.6, .6), [
   ('בקעת הירדן – מדליקים את האור', 'הדלקות נרות וחגיגות ביישובים, חפירה באמה החשמונאית, סיורי עששיות, הצגות ומופעים'),
   ('גבעת זאב – כל אירועי החנוכה', 'בחוברות: לציבור הכללי ולציבור החרדי')]),
 ('d06', 'יום ראשון | 6.12', 'כ״ו כסלו', 3, ART + '1.png', (.6, .6), [
   ('חוות אבן דרך, גוש עציון', '14:00 יצירה ופיתות | 14:45 שיחה עם בעלי החווה | 15:00 הצגה ״שוליית האור״ | כניסה חופשית')]),
 ('d07', 'יום שני | 7.12', 'כ״ז כסלו', 4, HERE + '/src/11-jericho/menorah.jpg', (.5, .5), [
   ('בחנוכה מאירים את יריחו', '08:45–12:00 | מעברות הירדן, גלגל המקראית ומרכז המבקרים בבית חגלה | 40 ₪, הרשמה חובה: יוני 052-3527313')]),
 ('d08', 'יום שלישי | 8.12', 'כ״ח כסלו', 5, HERE + '/build/rujum.jpg', (.5, .5), [
   ('חוות רוג׳ום א־נאקה, גוש עציון', '15:00 יצירה | 16:00 מוזיקה עם מרדכי יצהר | 16:45 הדלקת נרות'),
   ('יריחו – ארמונות החשמונאים והורדוס', '08:45–13:00 | והשכונה היהודית ואלישע | 40 ₪'),
   ('שבי שומרון – ארכאולוג ליום אחד', '10:00–15:00 | סינון עפר וגילוי אוצרות'),
   ('אריאל – מתחברים בקפה', '17:00–19:30 | סדנת דונאטס וקפה קהילתי')]),
 ('d09', 'יום רביעי | 9.12', 'כ״ט כסלו', 6, ART + '3.png', (.4, .55), [
   ('יריחו – בית הכנסת העתיק נערן', '08:45–12:00 | טבילה במעיין וביקור בחווה חלוצית | 40 ₪'),
   ('שבי שומרון – ארכאולוג ליום אחד', '10:00–15:00 | בהרשמה מראש'),
   ('סיורים בעקבות המכבים', 'צפון השומרון: גנים, כדים ונעה | גבע, שא־נור ותל דותן')]),
 ('d10', 'יום חמישי | 10.12', 'ל׳ כסלו', 7, HERE + '/build/halah.jpg', (.5, .5), [
   ('חוות הל״ה, גוש עציון', '15:00 יצירה | 15:45 שיחה | 16:00 ״שוליית האור״ והדלקת נרות'),
   ('אריאל – פסטיבל האורות והגבורה', '17:00–21:00 | פארק הנחל | כניסה חופשית'),
   ('שומרון – סיור עששיות', '19:00 | הדלקת נרות בתחנת הרכבת בסבסטיה')]),
 ('d11', 'יום שישי | 11.12', 'א׳ טבת', 8, HERE + '/build/drone.jpg', (.5, .5), [
   ('חוות אל קרן – יום הולדת שנה לחווה', '10:30 שירי חנוכה והלל | 11:15 שיחה | 11:30 ״האוצר שבי״'),
   ('אריאל חוגגת חנוכה בטבע', '9:00–13:00 | מסלול טיול, תחנות פעילות והתנסות אתגרית')]),
]

def wrap(d, text, f, maxw):
    out, line = [], ''
    for w in text.split(' '):
        if not w: continue
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=f, direction='rtl') > maxw and line: out.append(line); line = w
        else: line = t
    return out + [line]

def menorah(im, cx, base, n):
    d = ImageDraw.Draw(im); step = 40
    xs = sorted([cx + (k - 3.5) * step + (24 if k >= 4 else -24) for k in range(8)], reverse=True)
    d.rounded_rectangle((xs[-1] - 12, base, xs[0] + 12, base + 9), 4, fill=(255, 255, 255))
    d.rectangle((cx - 4, base - 92, cx + 4, base), fill=(255, 255, 255))
    for k, x in enumerate(xs): d.rounded_rectangle((x - 7, base - 58, x + 7, base), 4, fill=((255, 255, 255) if k < n else (110, 130, 155)))
    glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
    fl = [(cx, base - 104)] + [(x, base - 70) for x in xs[:n]]
    for x, y in fl: gd.ellipse((x - 22, y - 34, x + 22, y + 16), fill=(255, 190, 80, 200))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    for x, y in fl: d.ellipse((x - 8, y - 14, x + 8, y + 10), fill=(255, 215, 110)); d.ellipse((x - 3, y - 6, x + 3, y + 5), fill=(255, 250, 225))

def story(key, head, sub, n, bgp, cen, items):
    bg = Image.open(bgp).convert('RGB')
    bg = ImageOps.fit(bg, (W, H), Image.LANCZOS, centering=cen)
    if min(Image.open(bgp).size) < 700: bg = bg.filter(ImageFilter.GaussianBlur(1.2))
    bg = ImageEnhance.Color(bg).enhance(1.08).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
    for y in range(H):
        a = 215 * max(0, 1 - y / 760) ** 1.3 + 235 * min(1, max(0, (y - 820) / 520)) ** 1.05
        gd.line((0, y, W, y), fill=NIGHT + (int(min(240, a)),))
    bg.alpha_composite(g); d = ImageDraw.Draw(bg); R = W - 80
    d.text((W // 2, 120), 'חנוכה ביהודה ושומרון', font=F(46), fill=LB, anchor='ma', direction='rtl')
    f = F(110 if n else 120)
    while d.textlength(head, font=f, direction='rtl') > W - 140: f = F(f.size - 4)
    d.text((W // 2 + 4, 200 + 6), head, font=f, fill=(0, 0, 0, 150), anchor='ma', direction='rtl')
    d.text((W // 2, 200), head, font=f, fill='white', anchor='ma', direction='rtl')
    tag = sub + (f' | נר {["","ראשון","שני","שלישי","רביעי","חמישי","שישי","שביעי","שמיני"][n]}' if n else '')
    tw = d.textlength(tag, font=F(44), direction='rtl')
    d.rectangle((W // 2 - tw / 2 - 28, 345, W // 2 + tw / 2 + 28, 415), fill=BLUE)
    d.text((W // 2, 380), tag, font=F(44), fill='white', anchor='mm', direction='rtl')
    if n: menorah(bg, W // 2, 560, n)
    # event cards, stacked from the bottom up
    cards = []
    for title, det in items:
        ft, fd = F(52), F(38)
        det = re.sub(r'(\d{1,2}:\d\d)–(\d{1,2}:\d\d)', r'\1 עד \2', det)   # RTL flips 'a–b' ranges
        tl = wrap(d, title, ft, W - 230); dl = wrap(d, det.replace(' | ', '  ·  '), fd, W - 230)
        h = 30 + len(tl) * 62 + 14 + len(dl) * 52 + 10; cards.append((tl, dl, h))
    y = 1720 - sum(c[2] for c in cards) - 22 * (len(cards) - 1)
    for tl, dl, h in cards:
        card = Image.new('RGBA', (W - 140, h), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
        cd.rounded_rectangle((0, 0, W - 141, h - 1), 26, fill=NAVY + (225,))
        cd.rectangle((W - 152, 22, W - 141, h - 22), fill=LB)
        yy = 30
        for l in tl: cd.text((W - 190, yy), l, font=F(52), fill='white', anchor='ra', direction='rtl'); yy += 62
        yy += 14
        for l in dl: cd.text((W - 190, yy), l, font=F(38), fill=(205, 225, 240), anchor='ra', direction='rtl'); yy += 52
        bg.alpha_composite(card, (70, int(y))); y += h + 22
    bg.alpha_composite(LOGO, ((W - LOGO.width) // 2, 1760))
    bg.convert('RGB').save(HERE + f'/story-{key}.jpg', quality=93)

for args in DAYS: story(*args)
sheet = Image.new('RGB', (len(DAYS) * 280 + 10, 480 + 20), (20, 20, 20))
for k, a in enumerate(DAYS): sheet.paste(Image.open(HERE + f'/story-{a[0]}.jpg').resize((270, 480)), (10 + k * 280, 10))
sheet.save('/tmp/claude-0/-home-user-The-tur/1a5819ee-0cc0-5045-b086-4a8a80216453/scratchpad/ys.jpg'); print('ok')
