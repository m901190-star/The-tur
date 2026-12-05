"""Yesha Chanukah summary reel (1080x1920, ~31s): one segment per area, the client's footage where it exists
(farm videos, Ariel drone, Jericho menorah photo, Givat Zeev cover), Chanukah art from the carousel for the opening
and for Shomron. Licensed Splice bed from the kit. Yesha palette, white logo, no '!'."""
import os, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
MUSIC = KIT + '/hatzionut-hadatit/2026-11-reel-bnei-akiva-visit/music/bed_115.wav'
ART = HERE + '/../2026-12-post-chanukah-happened-here/ai/'
W, H, FPS = 1080, 1920, 30
NAVY, BLUE, LB, NIGHT = (23, 64, 104), (37, 102, 162), (39, 164, 209), (10, 24, 42)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def cl(t): return max(0., min(1., t))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO_S = LOGO.resize((int(LOGO.width * 80 / LOGO.height), 80), Image.LANCZOS)
LOGO_L = LOGO.resize((int(LOGO.width * 200 / LOGO.height), 200), Image.LANCZOS)

# segments: (duration, [(kind, path, start, centering)...], place-pill, title, lines)
SEG = [
 (3.4, [('img', ART + '6.png', 0, (.6, .55))], None, None, None),                                 # opening title (drawn separately)
 (5.6, [('vid', HERE + '/src/04-rujum-anaka/video.mov', .5, (.5, .5)), ('vid', HERE + '/src/03-halah-farm/video.mov', 0, (.5, .5))],
  'גוש עציון', 'חוויות בחוות', ['אבן דרך 6.12', 'רוג׳ום א־נאקה 8.12', 'הל״ה 10.12', 'אל קרן 11.12', 'כניסה חופשית']),
 (4.2, [('img', HERE + '/src/11-jericho/menorah.jpg', 0, (.5, .5))], 'יריחו', 'בחנוכה מאירים את יריחו',
  ['סיורי בוקר 7, 8, 9.12', 'מעברות הירדן וארמונות החשמונאים', 'בית הכנסת העתיק נערן']),
 (4.4, [('img', ART + '3.png', 0, (.4, .55)), ('img', ART + '2.png', 0, (.5, .6))], 'שומרון', 'מדליקים את האור בשומרון',
  ['ארכאולוג ליום אחד, שלישי ורביעי', 'בעקבות המכבים 9.12', 'סיור עששיות בסבסטיה 10.12']),
 (4.2, [('vid', HERE + '/src/09-ariel-spokes/park-atgari-2.mp4', 1, (.5, .5))], 'אריאל', 'חנוכה באריאל',
  ['פסטיבל האורות והגבורה 10.12', 'חנוכה בטבע 11.12']),
 (3.8, [('vid', HERE + '/src/07-unlabeled/b.mov', 0, (.5, .5)), ('vid', HERE + '/src/07-unlabeled/a.mov', 3, (.5, .5))],
  'בקעת הירדן', 'מדליקים את האור בבקעה', ['כל החג, ביישובים ובשטח']),
 (3.0, [('img', HERE + '/src/01-givat-zeev/cover.jpg', 0, (.5, .78), 2.0)], 'גבעת זאב', 'חנוכה בגבעת זאב', ['כל האירועים בחוברת']),
 (3.4, [('end', None, 0, None)], None, None, None),
]
XF = .25

# ---------------- sources ----------------
def kb(img, p, z0, z1, cen):
    z = z0 + (z1 - z0) * p; iw, ih = img.size; ar = W / H
    cw = min(iw, ih * ar) / z; ch = cw / ar
    x0 = min(max(0, cen[0] * iw - cw / 2), iw - cw); y0 = min(max(0, cen[1] * ih - ch / 2), ih - ch)
    return img.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC)
IMGC = {}
def vid_frames(path, start, n):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{start:.2f}', '-i', path, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out, last = [], None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombytes('RGB', (W, H), b)
        out.append(last)
    p.stdout.close(); p.wait(); return out

def end_card(t):
    im = Image.new('RGBA', (W, H), NIGHT + (255,)); d = ImageDraw.Draw(im)
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(g); gd.ellipse((W / 2 - 600, 500, W / 2 + 600, 1500), fill=BLUE + (120,))
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(160)))
    e = eo(t / .5); a = int(255 * e)
    d.text((W // 2, 640 + int((1 - e) * 30)), 'כל האירועים, השעות', font=F(78), fill=(255, 255, 255, a), anchor='ma', direction='rtl')
    d.text((W // 2, 740 + int((1 - e) * 30)), 'וההרשמה', font=F(78), fill=(255, 255, 255, a), anchor='ma', direction='rtl')
    e2 = eo((t - .35) / .5); tx = 'בערוץ הטלגרם של מועצת יש״ע'; f = F(56); tw = d.textlength(tx, font=f, direction='rtl')
    if e2 > 0:
        d.rectangle((W / 2 - tw / 2 - 30, 880, W / 2 + tw / 2 + 30, 970), fill=LB + (int(255 * e2),))
        d.text((W // 2, 925), tx, font=f, fill=(255, 255, 255, int(255 * e2)), anchor='mm', direction='rtl')
    e3 = eo((t - .7) / .5)
    if e3 > 0:
        l = LOGO_L.copy(); l.putalpha(l.getchannel('A').point(lambda v: int(v * e3))); im.alpha_composite(l, ((W - l.width) // 2, 1150))
        d.text((W // 2, 1400), 'חנוכה שמח מיהודה ושומרון', font=F(52), fill=(220, 230, 240, int(255 * e3)), anchor='ma', direction='rtl')
    return im

# ---------------- overlays ----------------
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(H): sd.line((0, y, W, y), fill=NIGHT + (int(min(235, 140 * max(0, 1 - y / 520) ** 1.5 + 235 * min(1, max(0, (y - 980) / 620)) ** 1.1)),))
def text_img(t, f, fill):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); bb = d0.textbbox((0, 0), t, font=f, anchor='ls', direction='rtl')
    im = Image.new('RGBA', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width - 20 + 3, 20 - bb[1] + 5), t, font=f, fill=(0, 0, 0, 150), anchor='rs', direction='rtl')
    d.text((im.width - 20, 20 - bb[1]), t, font=f, fill=fill, anchor='rs', direction='rtl'); return im
def fade(img, e): g = img.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e))); return g
def pill(t):
    f = F(46); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d0.textlength(t, font=f, direction='rtl')
    im = Image.new('RGBA', (int(tw + 60), 78), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width, 78), fill=LB + (255,)); d.text((im.width // 2, 40), t, font=f, fill='white', anchor='mm', direction='rtl'); return im
OV = []
for dur, src, place, title, lines in SEG:
    if not place: OV.append(None); continue
    ft = F(96); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    while d0.textlength(title, font=ft, direction='rtl') > W - 140: ft = F(ft.size - 4)
    OV.append((pill(place), text_img(title, ft, (255, 255, 255)), [text_img(l, F(54), (215, 232, 245)) for l in lines]))
TITLE1 = text_img('חנוכה', F(190), (255, 255, 255)); TITLE2 = text_img('ביהודה ושומרון', F(110), (255, 255, 255))
SUB = pill('אירועים לכל המשפחה')

def overlay(im, k, t, dur):
    if SEG[k][2] is None:
        if k == 0:   # opening
            e = eo((t - .2) / .5); im.alpha_composite(fade(TITLE1, e), ((W - TITLE1.width) // 2, 1080 + int((1 - e) * 40)))
            e = eo((t - .45) / .5); im.alpha_composite(fade(TITLE2, e), ((W - TITLE2.width) // 2, 1290 + int((1 - e) * 40)))
            e = eo((t - .8) / .4); im.alpha_composite(fade(SUB, e), ((W - SUB.width) // 2, 1450))
        return
    p, tt, ls = OV[k]; R = W - 70
    e = eo((t - .05) / .35); im.alpha_composite(fade(p, e), (R - p.width + int((1 - e) * 60), 1130))
    e = eo((t - .2) / .4); im.alpha_composite(fade(tt, e), (R - tt.width + 20, 1225 + int((1 - e) * 30)))
    y = 1225 + tt.height + 10
    for i, l in enumerate(ls):
        e = eo((t - .55 - i * .22) / .35)
        if e > 0:
            im.alpha_composite(fade(l, e), (R - l.width + 20 + int((1 - e) * 50), y))
            ImageDraw.Draw(im).rectangle((R + 14, y + 26, R + 22, y + l.height - 18), fill=LB + (int(255 * e),))
        y += l.height - 6

# ---------------- render ----------------
def seg_frames(k):
    dur, src = SEG[k][0], SEG[k][1]; n = int(round(dur * FPS)); per = n // len(src); frames = []
    for j, sp in enumerate(src):
        kind, path, st, cen = sp[:4]; zz = sp[4] if len(sp) > 4 else 1.0
        m = per if j < len(src) - 1 else n - per * (len(src) - 1)
        if kind == 'vid':
            vf = vid_frames(path, st, m)
            frames += [ImageEnhance.Color(f).enhance(1.08).resize((int(W * (1 + .04 * i / m)), int(H * (1 + .04 * i / m)))).crop((0, 0, W, H)) if f else Image.new('RGB', (W, H)) for i, f in enumerate(vf)]
        elif kind == 'img':
            if path not in IMGC: IMGC[path] = ImageEnhance.Color(Image.open(path).convert('RGB')).enhance(1.06)
            frames += [kb(IMGC[path], i / m, zz, zz * 1.12, cen) for i in range(m)]
        else: frames += [None] * m
    return frames
TOTAL = sum(s[0] for s in SEG); NT = int(round(TOTAL * FPS))
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-ss', '0', '-t', str(TOTAL), '-i', MUSIC, '-map', '0:v', '-map', '1:a',
                        '-af', f'afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.5}:d=1.5,volume=-2dB',
                        '-c:v', 'libx264', '-crf', '20', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                        '-shortest', '-movflags', '+faststart', HERE + '/yesha-chanukah-reel.mp4'], stdin=subprocess.PIPE)
PREV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]
starts = np.cumsum([0] + [s[0] for s in SEG]); prev_last = None; gi = 0
for k in range(len(SEG)):
    frames = seg_frames(k) if not PREV or any(starts[k] - .1 <= q < starts[k + 1] for q in PREV) else [None] * int(round(SEG[k][0] * FPS))
    for i, base in enumerate(frames):
        t = i / FPS; gt = starts[k] + t; gi += 1
        if PREV and not any(abs(gt - q) < .02 for q in PREV):
            continue
        im = end_card(t) if SEG[k][1][0][0] == 'end' else base.convert('RGBA')
        if SEG[k][1][0][0] != 'end': im.alpha_composite(SHADE); overlay(im, k, t, SEG[k][0])
        if k > 0 and SEG[k][1][0][0] != 'end': im.alpha_composite(LOGO_S, ((W - LOGO_S.width) // 2, 1780))
        if t < XF and prev_last is not None: im = Image.blend(prev_last, im, t / XF)
        rgb = im.convert('RGB')
        if PREV: rgb.resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{gt:.1f}.jpg'); continue
        enc.stdin.write(rgb.tobytes())
        if i == len(frames) - 1: prev_last = im
enc.stdin.close(); enc.wait(); print('done', round(TOTAL, 1))
