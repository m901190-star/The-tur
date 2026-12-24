"""Yesha x Farms Union reel (1080x1920): 'הדלקת נרות בפאתי יריחו - נר שלישי תשפ"ז'.
Client footage only (src/v*.mov + src/photo.jpg). Fire dreidel / star / letters, menorah lighting at the farm.
Co-brand Farms Union | Yesha (white) at the top. Farm tags per client: v4-v7 = חוות לכתחילה (מזרח בנימין),
v2 = חוות נווה אורי (גוש עציון), v1 + photo = חוות שער המלך (בקעת הירדן). Music bed + natural sound underneath."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
MUSIC = KIT + '/hatzionut-hadatit/2026-11-reel-hadassah-wounded/music/guitar_neptune_F.wav'
W, H, FPS = 1080, 1920, 30
BLUE, LB, NIGHT, GOLD = (37, 102, 162), (39, 164, 209), (10, 24, 42), (255, 196, 92)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def eo(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
S = HERE + '/src/'
CUTS = [('v6', 1.0, 5.0), ('v5', 3.0, 4.0), ('v4', 1.0, 4.0), ('v7', 9.0, 3.5), ('v7', 15.5, 3.0),
        ('v4', 49.0, 4.5), ('v2', 0.5, 4.0), ('v1', 0.0, 4.0), ('v1', 30.0, 3.5), ('photo', 0, 5.0)]
TOTAL = sum(c[2] for c in CUTS); XF = .3
def lg(p, h):
    i = Image.open(p).convert('RGBA'); i = i.crop(i.getbbox()); return i.resize((int(i.width * h / i.height), h), Image.LANCZOS)
YE = lg(KIT + '/clients/yesha/logo_white.png', 86); UN = lg(KIT + '/yesha/2026-11-reel-eshet-hayil/src/igud_hachavot_white.png', 92)
gap = 36; COB = Image.new('RGBA', (UN.width + YE.width + 2 * gap + 3 + 40, 132), (0, 0, 0, 0))
COB.alpha_composite(UN, (20, 20)); COB.alpha_composite(YE, (20 + UN.width + 2 * gap + 3, 23))
ImageDraw.Draw(COB).rectangle((20 + UN.width + gap, 32, 20 + UN.width + gap + 2, 100), fill=(255, 255, 255, 220))
sh = COB.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * .5)); C2 = Image.new('RGBA', COB.size, (0, 0, 0, 0)); C2.paste((0, 0, 0, 255), (0, 0), sh); C2.alpha_composite(COB); COB = C2
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(H): sd.line((0, y, W, y), fill=(0, 0, 0, int(min(220, 160 * max(0, 1 - y / 520) ** 1.4 + 210 * min(1, max(0, (y - 1250) / 600)) ** 1.3))))
def txt(t, f, fill):
    d0 = ImageDraw.Draw(Image.new('L', (1, 1))); bb = d0.textbbox((0, 0), t, font=f, anchor='ls', direction='rtl')
    im = Image.new('RGBA', (bb[2] - bb[0] + 60, bb[3] - bb[1] + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width - 30, 30 - bb[1]), t, font=f, fill=(0, 0, 0, 255), anchor='rs', direction='rtl')
    a = im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .7)); g = Image.new('RGBA', im.size, (0, 0, 0, 0)); g.putalpha(a)
    d = ImageDraw.Draw(g); d.text((im.width - 30, 30 - bb[1]), t, font=f, fill=fill, anchor='rs', direction='rtl'); return g
def pill(t, s, bg, fg='white'):
    f = F(s); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d0.textlength(t, font=f, direction='rtl')
    i = Image.new('RGBA', (int(tw + 90), int(s * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(i)
    d.rounded_rectangle((0, 0, i.width - 1, i.height - 1), i.height // 2, fill=bg + (255,))
    d.text((i.width // 2, i.height // 2 + 3), t, font=f, fill=fg, anchor='mm', direction='rtl'); return i
T1 = txt('הדלקת נרות', F(118), (255, 255, 255)); T2 = txt('בפאתי יריחו', F(118), GOLD)
P1 = pill('נר שלישי · תשפ״ז', 54, BLUE)
def tag(name, region):
    f1, f2 = F(62), F(40); d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    w = int(max(d0.textlength(name, font=f1, direction='rtl') + 90, d0.textlength(region, font=f2, direction='rtl') + 60))
    i = Image.new('RGBA', (w, 168), (0, 0, 0, 0)); d = ImageDraw.Draw(i)
    d.rectangle((0, 0, w, 100), fill=BLUE + (255,)); d.rectangle((w - 12, 0, w, 100), fill=LB + (255,))
    d.text((w - 40, 52), name, font=f1, fill='white', anchor='rm', direction='rtl')
    d.rectangle((w - 12 - int(d0.textlength(region, font=f2, direction='rtl') + 40), 100, w, 160), fill=(255, 255, 255, 235))
    d.text((w - 32, 131), region, font=f2, fill=BLUE, anchor='rm', direction='rtl'); return i
def fade(i, e): g = i.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e))); return g
def frames(name, ss, dur):
    n = int(round(dur * FPS))
    if name == 'photo':
        src = ImageEnhance.Brightness(Image.open(S + 'photo.jpg').convert('RGB')).enhance(1.08); iw, ih = src.size; out = []
        for i in range(n):
            z = 1.0 + .08 * i / n; ch = ih / z; cw = ch * W / H; cx = .40 * iw; x0 = min(max(0, cx - cw / 2), iw - cw); y0 = (ih - ch) * .55
            out.append(src.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC))
        return out
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', S + name + '.mov', '-vf',
                          f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},eq=saturation=1.12:contrast=1.04,unsharp=5:5:0.6',
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    out, last = [], None
    for _ in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: last = Image.frombytes('RGB', (W, H), b)
        out.append(last)
    return out
OUT = HERE + '/yesha-jericho-chanukah-reel.mp4'
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', HERE + '/v-silent.mp4'], stdin=subprocess.PIPE)
PREV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]; gt0 = 0; prev = None
END0 = TOTAL - CUTS[-1][2]
TG = {k: tag(*k) for k in [('חוות לכתחילה', 'מזרח בנימין'), ('חוות נווה אורי', 'גוש עציון'), ('חוות שער המלך', 'בקעת הירדן')]}
TAGS = [(6.3, 24.0, ('חוות לכתחילה', 'מזרח בנימין'), 1500), (24.0, 28.0, ('חוות נווה אורי', 'גוש עציון'), 1500),
        (28.0, END0, ('חוות שער המלך', 'בקעת הירדן'), 1500), (END0 + .9, TOTAL + 1, ('חוות שער המלך', 'בקעת הירדן'), 1080)]
for ci, (name, ss, dur) in enumerate(CUTS):
    fr_ = frames(name, ss, dur) if not PREV or any(gt0 <= q < gt0 + dur for q in PREV) else [None] * int(round(dur * FPS))
    for i, fr in enumerate(fr_):
        t = i / FPS; gt = gt0 + t
        if PREV and not any(abs(gt - q) < .02 for q in PREV): continue
        im = fr.convert('RGBA'); im.alpha_composite(SHADE)
        # opening title (first 6s) and end card
        if gt < 6.2 or gt >= END0:
            base = .3 if gt < 6.2 else END0 + .3; out_e = 1 - eo((gt - 5.6) / .5) if gt < 6.2 else 1
            for k, (img, y) in enumerate([(T1, 1290), (T2, 1420)]):
                e = eo((gt - base - .2 * k) / .5) * out_e; im.alpha_composite(fade(img, e), ((W - img.width) // 2, y + int((1 - e) * 30)))
            e = eo((gt - base - .5) / .5) * out_e; im.alpha_composite(fade(P1, e), ((W - P1.width) // 2, 1600))
        for a, b, k, y in TAGS:
            if a <= gt < b:
                e = eo((gt - a) / .45) * (1 - eo((gt - (b - .3)) / .3) if b < TOTAL else 1); T = TG[k]
                im.alpha_composite(fade(T, e), (W - 70 - T.width + int((1 - e) * 90), y))
        im.alpha_composite(COB, ((W - COB.width) // 2, 110))
        if t < XF and prev is not None: im = Image.blend(prev, im, t / XF)
        if gt < .3: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, gt / .3)
        if gt > TOTAL - .6: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (gt - (TOTAL - .6)) / .6)
        if PREV: im.convert('RGB').resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{gt:05.1f}.jpg'); continue
        enc.stdin.write(im.convert('RGB').tobytes())
        if i == len(fr_) - 1: prev = im
    gt0 += dur
enc.stdin.close(); enc.wait()
if PREV: raise SystemExit
# audio: natural sound per cut (low) + music bed
ins, fl, k = [], [], 0
for name, ss, dur in CUTS:
    if name == 'photo':
        fl.append(f'anullsrc=r=48000:cl=stereo,atrim=0:{dur}[a{k}]')
    else:
        ins += ['-ss', str(ss), '-t', str(dur), '-i', S + name + '.mov']; j = len(ins) // 6 - 1
        fl.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-24,afade=t=in:d=0.15,afade=t=out:st={dur - .2}:d=0.2,atrim=0:{dur},apad=whole_dur={dur}[a{k}]')
    k += 1
nm = len(ins) // 6
fl.append(''.join(f'[a{i}]' for i in range(k)) + f'concat=n={k}:v=0:a=1,volume=0.55[nat]')
fl.append(f'[{nm}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{TOTAL},afade=t=in:d=0.6,afade=t=out:st={TOTAL - 2}:d=2,volume=0.5[mus]')
fl.append('[nat][mus]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[out]')
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-stream_loop', '-1', '-i', MUSIC, '-i', HERE + '/v-silent.mp4', '-filter_complex', ';'.join(fl),
                '-map', f'{nm + 1}:v', '-map', '[out]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(TOTAL), '-movflags', '+faststart', OUT], check=True)
os.remove(HERE + '/v-silent.mp4'); print('done', TOTAL)
