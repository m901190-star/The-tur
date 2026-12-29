"""Smotrich, no-confidence speech 28.12.2026 (Knesset 99 feed, 1280x720, single shot).
Short version (16:9, no captions) + 4 vertical reels. Cut points snapped to sentence boundaries from transcript.txt.
'פספוס' at 1:46 of the short version = the slip 'דאוני הארכת המעצר' -> drop the aside 'אגב כל הפרוטוקולים ... פומביים' (271.64-276.25)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/speech.mp4'; OUT = HERE + '/out/'
FD = HERE + '/../../fonts/'
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10,26,30),(43,81,85),(80,146,153),(105,180,189),(173,213,217),(234,242,243),(200,32,40)
SLIP = (271.64, 276.25)
def drop(segs, cut=SLIP):
    o = []
    for a, b in segs:
        if a < cut[0] < b: o += [(a, cut[0]), (cut[1], b)]
        else: o.append((a, b))
    return o
SHORT = drop([(7.2, 55.3), (154.8, 189.3), (248.7, 379.1)])
REELS = {'reel1': [(7.2, 55.3), (159.7, 231.8)], 'reel2': drop([(252.8, 342.8)]),
         'reel3': [(343.2, 438.6)], 'reel4': [(467.5, 565.5)]}
AF = 'loudnorm=I=-14:TP=-1.5:LRA=11'  # original audio, level only (Moshe: no noise reduction)
def graph(segs, vpost):
    f, n = '', len(segs)
    for i, (a, b) in enumerate(segs):
        d = b - a
        f += (f'[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];'
              f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a{i}];')
    f += ''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac];[vc]{vpost}[vo];[ac]{AF}[ao]'
    return f
def run(segs, vpost, out, extra_in=()):
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', SRC]
    for e in extra_in: cmd += ['-i', e]
    cmd += ['-filter_complex', graph(segs, vpost), '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
            '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
# vertical header panel (top 440 px); video below: crop above the burned-in Knesset 99 banner (y<555), centred on the podium
def header(out):
    W = 1080; im = Image.new('RGB', (W, 440), NIGHT); d = ImageDraw.Draw(im)
    F = lambda s: ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
    R = W - 70
    d.text((R, 70), 'מליאת הכנסת · 28.12.2026', font=F(40), fill=LT, anchor='ra', direction='rtl')
    d.text((R, 140), 'הצעת', font=F(96), fill='white', anchor='ra', direction='rtl')
    X2 = R - d.textlength('הצעת', font=F(96), direction='rtl') - 46
    s = 'אי אמון'; bb = d.textbbox((X2, 140), s, font=F(96), anchor='ra', direction='rtl')
    d.polygon([(bb[2] + 18, bb[1] - 14), (bb[0] - 22, bb[1] - 8), (bb[0] - 16, bb[3] + 16), (bb[2] + 22, bb[3] + 10)], fill=RED)
    d.text((X2, 140), s, font=F(96), fill='white', anchor='ra', direction='rtl')
    d.text((R, 280), 'בממשלת המיעוט', font=F(84), fill=PALE, anchor='ra', direction='rtl')
    d.rectangle((0, 432, W, 440), fill=TEAL)
    im.save(out)
import sys
os.makedirs(OUT, exist_ok=True); os.makedirs(HERE + '/work', exist_ok=True)
header(HERE + '/work/header.png')
cv = Image.new('RGB', (1080, 1920), NIGHT); cv.paste(Image.open(HERE + '/work/header.png'), (0, 0)); cv.save(HERE + '/work/canvas.png')
if not os.path.exists(OUT + 'no-confidence-short.mp4'): run(SHORT, 'null', OUT + 'no-confidence-short.mp4')
VP = 'crop=404:555:398:0,scale=1080:1480:flags=lanczos,unsharp=5:5:0.6,setsar=1[vv];[1:v][vv]overlay=0:440'
for k, segs in REELS.items():
    if len(sys.argv) > 1 and sys.argv[1] == 'header': break
    run(segs, 'null', OUT + f'no-confidence-{k}-raw.mp4')  # raw cut only, per Moshe: no header/design
print('ok')
