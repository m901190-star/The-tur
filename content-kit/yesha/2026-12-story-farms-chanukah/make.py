"""Yesha story (1080x1920, ~15s): 'חוגגים חג אורים בחוות' - three farm menorah lightings, one segment each,
farm name per segment, co-brand Yesha | Farms Union (white) like the Eshet Hayil collab. Client's own photos/video only.
ASSUMED mapping (in the order sent): a.jpg = דבש מסלע, b.jpg = רם, v.mov = סלע רימון."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H, FPS = 1080, 1920, 30
NAVY, BLUE, LB, NIGHT = (23, 64, 104), (37, 102, 162), (39, 164, 209), (10, 24, 42)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def eo(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
SEG = [('img', HERE + '/src/a.jpg', 'דבש מסלע', (.53, .45), 4.6), ('img', HERE + '/src/b.jpg', 'רם', (.5, .45), 4.6),
       ('vid', HERE + '/src/v.mov', 'סלע רימון', None, 5.2)]
TOTAL = sum(s[4] for s in SEG)
# co-brand
def lg(p, h):
    i = Image.open(p).convert('RGBA'); i = i.crop(i.getbbox()); return i.resize((int(i.width * h / i.height), h), Image.LANCZOS)
YE = lg(KIT + '/clients/yesha/logo_white.png', 96); UN = lg(KIT + '/yesha/2026-11-reel-eshet-hayil/src/igud_hachavot_white.png', 102)
gap = 40; COB = Image.new('RGBA', (UN.width + YE.width + 2 * gap + 3 + 40, 142), (0, 0, 0, 0))
COB.alpha_composite(UN, (20, 20)); COB.alpha_composite(YE, (20 + UN.width + 2 * gap + 3, 23))
ImageDraw.Draw(COB).rectangle((20 + UN.width + gap, 34, 20 + UN.width + gap + 2, 108), fill=(255, 255, 255, 220))
sh = COB.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .45)); C2 = Image.new('RGBA', COB.size, (0, 0, 0, 0)); C2.paste((0, 0, 0, 255), (0, 0), sh); C2.alpha_composite(COB); COB = C2
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(H): sd.line((0, y, W, y), fill=NIGHT + (int(min(230, 170 * max(0, 1 - y / 600) ** 1.4 + 230 * min(1, max(0, (y - 1150) / 600)) ** 1.2)),))
def txt(t, f, fill):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); bb = d0.textbbox((0, 0), t, font=f, anchor='ls', direction='rtl')
    im = Image.new('RGBA', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width - 20 + 3, 20 - bb[1] + 5), t, font=f, fill=(0, 0, 0, 160), anchor='rs', direction='rtl')
    d.text((im.width - 20, 20 - bb[1]), t, font=f, fill=fill, anchor='rs', direction='rtl'); return im
T1 = txt('חוגגים', F(104), (255, 255, 255)); T2 = txt('חג אורים בחוות', F(104), (255, 255, 255))
def tag(t):
    f = F(60); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d0.textlength(t, font=f, direction='rtl')
    i = Image.new('RGBA', (int(tw + 110), 100), (0, 0, 0, 0)); d = ImageDraw.Draw(i)
    d.rectangle((0, 0, i.width, 100), fill=BLUE + (255,)); d.rectangle((i.width - 12, 0, i.width, 100), fill=LB + (255,))
    d.text((i.width - 40, 52), 'חוות ' + t if False else t, font=f, fill='white', anchor='rm', direction='rtl'); return i
LBL = txt('חוות', F(44), (200, 225, 245))
def fade(i, e): g = i.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e))); return g
def frames(kind, path, cen, n):
    if kind == 'img' and Image.open(path).width > Image.open(path).height:   # landscape: blurred fill + full-width photo
        src = ImageEnhance.Color(Image.open(path).convert('RGB')).enhance(1.1)
        bg = ImageOps.fit(src, (W // 6, H // 6)).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC)
        bg = Image.blend(bg, Image.new('RGB', (W, H), NIGHT), .45); out = []
        for i in range(n):
            z = 1.18 + .10 * i / n; pw = int(W * z); p = src.resize((pw, int(src.height * pw / src.width)), Image.BICUBIC)
            m = Image.new('L', p.size, 255); md = np.asarray(m, np.float32).copy(); r = 120
            md[:r] *= np.linspace(0, 1, r)[:, None]; md[-r:] *= np.linspace(1, 0, r)[:, None]
            f = bg.copy(); f.paste(p, (int((W - pw) * .56), 560 - (p.height - 1200) // 2 - 220), Image.fromarray(md.astype(np.uint8))); out.append(f)
        return out
    if kind == 'img':
        src = ImageEnhance.Color(Image.open(path).convert('RGB')).enhance(1.1); out = []
        for i in range(n):
            z = 1 + .10 * i / n; iw, ih = src.size; ar = W / H; cw = min(iw, ih * ar) / z; ch = cw / ar
            x0 = min(max(0, cen[0] * iw - cw / 2), iw - cw); y0 = min(max(0, cen[1] * ih - ch / 2), ih - ch)
            out.append(src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC))
        return out
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}',
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out, last = [], None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombytes('RGB', (W, H), b)
        out.append(last)
    return out
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', HERE + '/yesha-story-farms-chanukah.mp4'], stdin=subprocess.PIPE)
PREV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]; gt0 = 0; prev = None
for kind, path, name, cen, dur in SEG:
    n = int(round(dur * FPS)); TG = tag(name)
    for i, fr in enumerate(frames(kind, path, cen, n)):
        t = i / FPS; gt = gt0 + t
        if PREV and not any(abs(gt - q) < .02 for q in PREV): continue
        im = fr.convert('RGBA'); im.alpha_composite(SHADE)
        e = eo((gt - .2) / .5); im.alpha_composite(fade(T1, e), ((W - T1.width) // 2, 330 + int((1 - e) * 30)))
        e = eo((gt - .4) / .5); im.alpha_composite(fade(T2, e), ((W - T2.width) // 2, 450 + int((1 - e) * 30)))
        e = eo((t - .15) / .4)
        im.alpha_composite(fade(LBL, e), (W - 80 - LBL.width + 20, 1440))
        im.alpha_composite(fade(TG, e), (W - 80 - TG.width + int((1 - e) * 80), 1500))
        im.alpha_composite(COB, ((W - COB.width) // 2, 120))
        if t < .3 and prev is not None: im = Image.blend(prev, im, t / .3)
        if gt < .3: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, gt / .3)
        if gt > TOTAL - .5: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (gt - (TOTAL - .5)) / .5)
        if PREV: im.convert('RGB').resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{gt:.1f}.jpg'); continue
        enc.stdin.write(im.convert('RGB').tobytes())
        if i == n - 1: prev = im
    gt0 += dur
enc.stdin.close(); enc.wait(); print('done', TOTAL)
