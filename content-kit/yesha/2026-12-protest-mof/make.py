"""Yesha Council atmosphere reel: the 20.12 security-budget protest of the Yesha council heads.
Mostly atmosphere (flags, the stage banner, the 'בושה' chant) with four short lines from the stage, in the speakers' own words.
No subtitles, no name titles (user's call). Music: Splice 'Called Out', ducked under the speech. White logo, Haim font, no '!'."""
import os, subprocess, sys
STRIPE = '--stripe' in sys.argv     # news-style stripe for the whole reel (as in the Joseph's Tomb reel), implies no music
NOMUSIC = '--no-music' in sys.argv or STRIPE   # clean version: natural sound only, user adds music himself
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
SRC = HERE + '/src/'; MUSIC = HERE + '/../2026-12-protest-reel/work/music2.wav'
WK, OUT = HERE + '/work/', HERE + '/out/'
for p in ('png', 'seg'): os.makedirs(WK + p, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
NAVY, LB, WHITE = (23, 64, 104), (39, 164, 209), (255, 255, 255)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
N = [0]
def save(im):
    N[0] += 1; p = WK + f'png/{N[0]:03d}.png'; im.save(p); return p

def boxes(lines, y, size=92, color=NAVY, first=None):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size); lh = int(size * 1.34)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f, direction='rtl'); yy = y + i * lh; bx = (W - tw) / 2 - 34
        d.rectangle((bx, yy, bx + tw + 68, yy + lh - 10), fill=((first if first and i == 0 else color)) + (242,))
        d.text((W / 2, yy + lh / 2 - 5), ln, font=f, fill=WHITE, anchor='mm', direction='rtl')
    return save(im)

# kind: 'amb' = natural crowd sound under music, 'chant' = crowd chant up front, 'talk' = a line from the stage (music ducks)
SEG = []
def seg(f, a, b, kind='amb', ov=()): SEG.append((f'IMG_{f}.MOV', a, b, kind, list(ov)))

seg(3714, 0.3, 3.3)                      # stage banner + flags
seg(3697, 0.0, 1.6)
seg(3704, 0.0, 8.85, 'chant')             # "... לא פחות מבושה  בושה בושה בושה"
seg(3699, 1.0, 3.2)
seg(3762, 15.7, 20.9, 'talk')            # דם תושבי יהודה ושומרון הוא לא הפקר והוא לא יהיה הפקר
seg(3737, 0.4, 3.0)
seg(3703, 0.3, 2.6)
seg(3743, 15.3, 20.7, 'talk')            # הדם שלנו הוא לא פחות אדום מהדם של כל תושבי מדינת ישראל
seg(3740, 4.0, 7.0)
seg(3734, 0.5, 2.8)
seg(3817, 0.0, 6.2, 'talk')              # אתם תאפשרו לנו ביטחון, כי ביטחון זה חיים. ואם אין חיים, אין מדינה
seg(3717, 0.5, 3.0)
seg(3702, 0.0, 2.6)
seg(3741, 148.6, 155.6, 'talk')          # המבחן שלנו הוא לא בדיבורים, הוא במעשים. ראש הממשלה עכשיו תוכיח
seg(3714, 5.5, 10.5, ov=[] if STRIPE else [(0.5, boxes(['לא מפקירים', 'את הביטחון'], 1240, 112, NAVY, LB))])

LG = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LG = LG.crop(LG.getbbox())
def logo_png(h, y):
    lg = LG.resize((int(LG.width * h / LG.height), h), Image.LANCZOS); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for yy in range(330): d.line((0, yy, W, yy), fill=(0, 0, 0, int(140 * (1 - yy / 330) ** 1.6)))
    im.alpha_composite(lg, ((W - lg.width) // 2, y)); return save(im)
TOP = logo_png(110, 70)

BLUE = (37, 102, 162)
def stripe(tag, lines, y0, size):
    """news lower third: white tag box (blue text) over a full-width translucent blue band (white text)"""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    f = F(size); lh = int(size * 1.22); by = y0 + 104; bh = lh * len(lines) + 56
    d.rectangle((0, by, W, by + bh), fill=BLUE + (215,)); y = by + 30
    for t in lines: d.text((W / 2, y), t, font=f, fill='white', anchor='ma', direction='rtl'); y += lh
    ft = F(50); tw = d.textlength(tag, font=ft, direction='rtl')
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rectangle((W / 2 - tw / 2 - 44, y0 + 8, W / 2 + tw / 2 + 44, by - 6), fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(10)); sh.alpha_composite(im); im = sh; d = ImageDraw.Draw(im)
    d.rectangle((W / 2 - tw / 2 - 44, y0, W / 2 + tw / 2 + 44, by - 14), fill=WHITE)
    d.text((W / 2, (y0 + by - 14) / 2 + 2), tag, font=ft, fill=BLUE, anchor='mm', direction='rtl')
    return save(im)
STRIPE_PNG = stripe('הפגנת חירום', ['ראשי הרשויות ותושבי יהודה ושומרון', 'הפגינו היום למען תקציבי הביטחון'], 1240, 56)

def run(c): r = subprocess.run(c, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); assert r.returncode == 0, r.stderr[-1500:]
def aac_index(f):
    s = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index,codec_name', '-of', 'csv=p=0', f],
                       capture_output=True, text=True).stdout.split()
    return [int(x.split(',')[0]) for x in s if x.endswith('aac')][0]

VOL = {'amb': 0.3, 'chant': 1.0, 'talk': 1.0}
parts, t, duck = [], 0.0, []
for i, (f, a, b, kind, ov) in enumerate(SEG):
    d = b - a; p = WK + f'seg/{i:02d}.mp4'; parts.append(p)
    if kind != 'amb': duck.append((t, t + d, 0.18 if kind == 'talk' else 0.4))
    t += d
    ins = ['-ss', str(a), '-t', str(d), '-i', SRC + f]
    fl = [f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,'
          f'eq=contrast=1.08:saturation=1.05,vignette=PI/5[v0]']; k = 0
    for j, (s, png) in enumerate(ov):
        ins += ['-loop', '1', '-t', str(d), '-i', png]
        fl.append(f'[{j + 1}:v]format=rgba,fade=t=in:st={s}:d=0.25:alpha=1[t{j}];[v{k}][t{j}]overlay=0:0[v{k + 1}]'); k += 1
    fl.append(f'[0:{aac_index(SRC + f)}]aresample=48000,aformat=channel_layouts=stereo,highpass=f=90,loudnorm=I=-18:TP=-2:LRA=11,'
              f'volume={VOL[kind]},afade=t=in:d=0.08,afade=t=out:st={d - 0.12:.2f}:d=0.12[a]')
    run(['ffmpeg', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', f'[v{k}]', '-map', '[a]', '-t', str(d),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', p])
    print('seg', i, f, kind, round(d, 1))
TOT = t

# music envelope: 0.8 normally, ramps (0.3s) down to the duck level over each spoken / chanted segment
def env():
    e = '0.8'
    for s, x, lv in duck:
        r = f'clip(min((t-{s - 0.3:.2f})/0.3,({x + 0.3:.2f}-t)/0.3),0,1)'
        e = f'({e})*(1-(1-{lv})*{r})'
    return e
open(WK + 'list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
if NOMUSIC:
    ex = ['-loop', '1', '-t', f'{TOT:.2f}', '-i', STRIPE_PNG] if STRIPE else []
    sv = f'[2:v]format=rgba,fade=t=in:st=0.3:d=0.3:alpha=1[st];[0:v][1:v]overlay=0:0[lv];[lv][st]overlay=0:0' if STRIPE else '[0:v][1:v]overlay=0:0'
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', WK + 'list.txt', '-i', TOP, *ex,
         '-filter_complex', f'{sv},fade=t=out:st={TOT - 0.7:.2f}:d=0.7[v];'
         f'[0:a]afade=t=out:st={TOT - 1:.2f}:d=1,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]', '-map', '[v]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT + ('yesha-protest-20-12-reel-stripe-no-music.mp4' if STRIPE else 'yesha-protest-20-12-reel-no-music.mp4')])
    print('done (no music)', round(TOT, 1)); sys.exit()
open(WK + 'list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', WK + 'list.txt', '-i', TOP, '-stream_loop', '-1', '-i', MUSIC,
     '-filter_complex', f'[0:v][1:v]overlay=0:0,fade=t=out:st={TOT - 0.7:.2f}:d=0.7[v];'
     f"[2:a]atrim=0:{TOT:.2f},volume='{env()}':eval=frame,afade=t=in:d=0.3,afade=t=out:st={TOT - 2:.2f}:d=2[mus];"
     '[0:a][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]', '-map', '[v]', '-map', '[a]',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT + 'yesha-protest-20-12-reel.mp4'])
print('done', round(TOT, 1))
