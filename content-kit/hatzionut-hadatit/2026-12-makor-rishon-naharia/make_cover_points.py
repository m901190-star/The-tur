"""Reel covers 1080x1920 for the two extended Naharia points (Bezalel's personal accounts - no party logo).
Frames are real stills from inside each clip; headlines are his exact words from the transcript.
Text sits inside the 4:5 grid band (285-1635), below the face."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

COVERS = {
    # name: (time, crop x-centre in source px, kicker, [box lines])
    'point-2-murkavut-lo-bilbul': (242.0, 880, 'צריך לדעת לקרוא לאור, אור, ולחושך, חושך',
                                   ['מורכבות', 'איננה בלבול']),
    'point-3-gvulot-hamecha-golan': (936.0, 860, 'יאיר גולן, אלה השיטות שלו',
                                     ['להיות בשליטה עצמית', 'ולא לשחק לידיהם']),
    # alt cover for the same reel, the anti-violence line (finger raised at 730.5 'לא נרים יד')
    'point-3-lo-narim-yad': (731.0, 900, 'לא נשחית את המידות של עצמנו',
                             ['חס וחלילה', 'לא נרים יד']),
}

def frame(t):
    p = f'{HERE}/work/pc/full-{t:.0f}.png'
    if not os.path.exists(p):
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(t), '-i', HERE + '/src/full.mp4', '-frames:v', '1', p], check=True)
    return Image.open(p).convert('RGB')

def render(name, t, cx, kicker, lines):
    im = Image.new('RGBA', (W, H), NIGHT + (255,))
    fr = frame(t)
    cw = 980; x0 = max(0, min(1920 - cw, cx - cw // 2))
    fr = fr.crop((x0, 0, x0 + cw, 1080))
    S = W / cw * 1.0; fr = fr.resize((W, round(1080 * S)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
    fr = ImageEnhance.Color(fr).enhance(.8); fr = ImageEnhance.Contrast(fr).enhance(1.05)
    PY = 90
    ph = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ph.paste(fr, (0, PY))
    a = np.clip((PY + fr.height - 60 - yy) / 330, 0, 1) * np.clip((yy - PY) / 220, 0, 1) ** .8
    ph.putalpha(Image.fromarray((a * 255).astype(np.uint8))); im.alpha_composite(ph)
    # night/teal vignette pulls the bright cyan stage backdrop into the party palette
    v = np.clip(1 - np.exp(-((xx - 540) / 520) ** 2 - ((yy - 620) / 620) ** 2) * 1.1, 0, 1) * 175
    tint = Image.new('RGBA', (W, H), NIGHT + (255,)); tint.putalpha(Image.fromarray(v.astype(np.uint8))); im.alpha_composite(tint)
    d = ImageDraw.Draw(im); C = W / 2
    def box(y, s_, size, fill, fg='white'):
        f = F(size); tw = d.textlength(s_, font=f, direction='rtl'); bb = f.getbbox('נכנע', direction='rtl'); h = bb[3] - bb[1] + int(size * .42)
        d.rectangle((C - tw / 2 - 30, y, C + tw / 2 + 30, y + h), fill=fill); d.text((C, y + h / 2 + 2), s_, font=f, fill=fg, anchor='mm', direction='rtl'); return y + h
    y = 1150
    ks = 52
    while d.textlength(kicker, font=F(ks), direction='rtl') > W - 160: ks -= 2
    f = F(ks); d.text((C, y), kicker, font=f, fill=PALE, anchor='ma', direction='rtl'); y += 52 + 34
    size = 118
    while max(d.textlength(l, font=F(size), direction='rtl') for l in lines) > W - 140: size -= 4
    y = box(y, lines[0], size, TEAL) + 12
    y = box(y, lines[1], size, 'white', fg=NIGHT) + 30
    d.rectangle((C - 60, y, C + 60, y + 6), fill=LT); y += 30
    d.text((C, y), 'בצלאל סמוטריץ׳ | ועידת החינוך, נהריה', font=F(40), fill='white', anchor='ma', direction='rtl'); y += 50
    print(name, 'size', size, 'bottom', y)
    os.makedirs(HERE + '/out/points', exist_ok=True)
    im.convert('RGB').save(f'{HERE}/out/points/cover-{name}.jpg', quality=93)

os.makedirs(HERE + '/work/pc', exist_ok=True)
import sys
for k, v in COVERS.items():
    if len(sys.argv) < 2 or k in sys.argv[1:]: render(k, *v)
