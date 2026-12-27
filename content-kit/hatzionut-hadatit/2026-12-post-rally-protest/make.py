"""Carousel 1080x1350 (6 slides) of Smotrich's post after the 26.12 rally. Text is his exact wording, split by paragraph,
no quote marks. Pull-line per slide is an exact substring of that paragraph. Backgrounds: client's own rally footage frames.
Personal account -> no party logo. No text on faces (cover photo sits above the text panel)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1350
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (234, 242, 243), (200, 32, 40)
def HAIM(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
def BODY(s, wgt=600):
    f = ImageFont.truetype(FD + 'NotoSansHebrew-VF.ttf', s, layout_engine=ImageFont.Layout.RAQM)
    try: f.set_variation_by_axes([wgt])
    except Exception: pass
    return f
SLIDES = [
 ('f4291', 'הרוב הציוני',
  'שמחתי להשתתף אתמול בהפגנת ההמונים נגד ממשלת המיעוט שהוקמה עם אויבי ישראל תומכי טרור. התמלאתי גאווה להיות חלק מהרוב הציוני ושאבתי תקווה מהעוצמות והאמונה שזרמו כמו חשמל בקהל ההמונים.'),
 ('f4289', 'לא נקבל הטפות מוסר צבועות',
  'לא נקבל הטפות מוסר צבועות ממי שהובילו כאן אלימות ממוסדת במשך ארבע שנים וקראו לפירוק צה"ל, הכלכלה והמדינה, ולא מתקשורת מוטה שמאתרגת את ממשלת המיעוט ומנסה לשלול את הלגיטימציה של המחאה נגדה עוד בטרם החלה.'),
 ('f4294', 'אינם חלק מאיתנו',
  'קומץ האנרכיסטים שידו אתמול אבנים וזיקוקים לעבר השוטרים והשחיתו רכוש אינם חלק מאיתנו והם פוגעים במחאה הלגיטימית וברבבות רבבות של ציבור כואב ואכפתי שהגיע למחות נגד ממשלת המיעוט שהוקמה בשקרים ובהונאה עם אויבי ישראל.'),
 ('f4276', 'יד מכוונת',
  'לא אופתע אם תימצא יד מכוונת בקרב מתנגדי המחאה, או אפילו בקרב אויבי ישראל, שמעודדת את האלימות בשולי מחאת ההמונים כדי לשלול את הלגיטימציה שלה ולהביא לדעיכתה.'),
 ('f4298', 'הכל מצולם ומתועד',
  'הכל מצולם ומתועד וחלק מאחריותה של משטרת ישראל לאפשר את חופש המחאה הדמוקרטי הוא לשים את ידה עוד השבוע על כל הפורעים שפוגעים במחאה, להביא אותם בפני שופט ולהרחיק אותם מההפגנה בכדי לאפשר לכולנו להמשיך למחות עד לנפילת ממשלת המיעוט מבלי שכולנו נואשם באלימות שאינה קשורה אלינו בשום צורה ואופן.'),
 ('f4302', 'אחריות ואיפוק',
  'במקביל, אני קורא למשטרת ישראל לגלות אחריות ואיפוק למול המחאה הלגיטימית ולא להיכנע לחרחור האלימות של שר המשטרה גולן שמטרתו היא לייצר דה לגיטימציה לעצם המחאה נגד ממשלת ההונאה.'),
]
for _, pull, body in SLIDES: assert pull in body, pull

def cover_fit(im, w, h, cy=0.4):
    s = max(w / im.width, h / im.height); im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    y = int((im.height - h) * cy); x = (im.width - w) // 2
    return im.crop((x, y, x + w, y + h))
def duotone(im, dark=NIGHT, light=TEAL, amt=1.0):
    g = ImageOps.grayscale(im); g = ImageOps.autocontrast(g, cutoff=2)
    return ImageOps.colorize(g, dark, light)
def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=font, direction='rtl') <= maxw: cur = t
        else: lines.append(cur); cur = w_
    lines.append(cur); return lines
def slant_box(d, x0, y0, x1, y1, fill, k=18):
    d.polygon([(x0 + k, y0), (x1, y0), (x1 - k, y1), (x0, y1)], fill=fill)
def progress(d, i, n, y=70):
    gw, gap = 64, 10; total = n * gw + (n - 1) * gap; x = W - 70 - total
    for j in range(n):   # RTL: first segment on the right
        xx = W - 70 - (j + 1) * gw - j * gap
        d.rounded_rectangle((xx, y, xx + gw, y + 7), 3, fill=(255, 255, 255, 235) if j <= i else (255, 255, 255, 70))
def sig(d, y=108):
    d.text((W - 70, y), 'בצלאל סמוטריץ׳', font=HAIM(40), fill='white', anchor='ra', direction='rtl')

os.makedirs(HERE + '/out', exist_ok=True)
sheet = []
for i, (bg, pull, body) in enumerate(SLIDES):
    src = Image.open(f'{HERE}/src/{bg}.jpg').convert('RGB')
    if i == 0:
        # cover: real photo on top 58%, colour kept, fading into NIGHT panel
        ph = cover_fit(src, W, 900, cy=0.36); ph = ImageEnhance.Contrast(ph).enhance(1.08)
        im = Image.new('RGB', (W, H), NIGHT); im.paste(ph, (0, 0))
        g = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(g)
        for y in range(480, 820): gd.line((0, y, W, y), fill=int(255 * ((y - 480) / 340) ** 1.4))
        gd.rectangle((0, 820, W, H), fill=255); im = Image.composite(Image.new('RGB', (W, H), NIGHT), im, g)
        top = Image.new('L', (W, H), 0); td = ImageDraw.Draw(top)
        for y in range(0, 230): td.line((0, y, W, y), fill=int(170 * (1 - y / 230)))
        im = Image.composite(Image.new('RGB', (W, H), NIGHT), im, top)
        im = im.convert('RGBA'); d = ImageDraw.Draw(im)
        fP = HAIM(96); y0 = 760
    else:
        b = duotone(cover_fit(src, W, H, 0.35)).filter(ImageFilter.GaussianBlur(3))
        im = Image.blend(b, Image.new('RGB', (W, H), NIGHT), 0.55).convert('RGBA')
        v = Image.new('L', (W, H), 0); vd = ImageDraw.Draw(v)
        for y in range(H): vd.line((0, y, W, y), fill=int(120 + 110 * (y / H)))
        im = Image.composite(Image.new('RGBA', (W, H), NIGHT + (255,)), im, v)
        d = ImageDraw.Draw(im)
        ov = Image.new('RGBA', (W, H)); ImageDraw.Draw(ov).text((50, H - 30), f'{i + 1:02d}', font=HAIM(340), fill=(255, 255, 255, 22), anchor='ls', direction='ltr')
        im.alpha_composite(ov); d = ImageDraw.Draw(im)   # big faint numeral
        fP = HAIM(104); y0 = 330
    if i == 0: progress(d, i, len(SLIDES), y=H - 70); sig(d, y=H - 130)   # cover: keep the top clear of his head
    else: progress(d, i, len(SLIDES)); sig(d)
    # pull line: slanted marker boxes, right aligned
    pl = wrap(d, pull, fP, W - 200); y = y0
    for ln in pl:
        tw = d.textlength(ln, font=fP, direction='rtl'); bh = int(fP.size * 1.18)
        slant_box(d, W - 70 - tw - 70, y, W - 70, y + bh, TEAL)
        d.text((W - 105, y + bh / 2 + fP.size * .05), ln, font=fP, fill='white', anchor='rm', direction='rtl'); y += bh + 14
    y += 34; d.rectangle((W - 70 - 120, y, W - 70, y + 8), fill=RED); y += 46
    # body paragraph
    fs = 36 if i == 0 else (50 if len(body) < 230 else 45)
    fB = BODY(fs, 560); lh = int(fs * 1.55)
    for ln in wrap(d, body, fB, W - 140):
        d.text((W - 70, y), ln, font=fB, fill=ICE if i else (234, 242, 243), anchor='ra', direction='rtl'); y += lh
    assert y < H - 50, (i, y)
    out = f'{HERE}/out/slide-{i + 1}.jpg'; im.convert('RGB').save(out, quality=93); sheet.append(out)
sh = Image.new('RGB', (6 * 360, 450), 'white')
for k, p in enumerate(sheet): sh.paste(Image.open(p).resize((360, 450)), (k * 360, 0))
sh.save(HERE + '/out/sheet.jpg', quality=88); print('ok')
