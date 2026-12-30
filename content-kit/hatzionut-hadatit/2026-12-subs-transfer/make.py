"""Burn the captions read from the low-res captioned copy (src/a.mp4, captions.txt keyed by work/segs.json segment index)
onto the clean copy src/b.mp4. Caption k lasts from its segment start until the next caption starts (max +0.4 s past its own end).
a -> b offset +0.19 s (audio xcorr). Output out/subtitled.mp4."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/work'
segs = json.load(open(H + '/segs.json')); OFF = 0.19; FPS = 10
FONT = ImageFont.truetype(H + '/../../fonts/HaimClassicv2FM-Bold.ttf', 42, layout_engine=ImageFont.Layout.RAQM)
caps = []
for line in open(H + '/captions.txt', encoding='utf-8'):
    k, t = line.rstrip('\n').split('|'); k = int(k); caps.append([segs[k][0] / FPS + OFF, (segs[k][1] + 1) / FPS + OFF, t.split('/')])
caps.append([276.4 + OFF, 277.2, ['את זה']])
for i in range(len(caps) - 1):
    gap = caps[i + 1][0] - caps[i][1]
    caps[i][1] = caps[i + 1][0] if gap < 1.5 else caps[i][1] + 0.3
VW, VH = 540, 960; CX, CY = 292, 388
os.makedirs(W + '/png', exist_ok=True)
def render(lines, p):
    im = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(im); lh = 46
    y0 = CY - lh * len(lines) / 2
    sh = Image.new('RGBA', (VW, VH), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for j, l in enumerate(lines):
        ds.text((CX + 2, y0 + j * lh + lh / 2 + 3), l, font=FONT, fill=(0, 0, 0, 200), anchor='mm', direction='rtl', stroke_width=4, stroke_fill=(0, 0, 0, 200))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(2))); d = ImageDraw.Draw(im)
    for j, l in enumerate(lines):
        d.text((CX, y0 + j * lh + lh / 2), l, font=FONT, fill='white', anchor='mm', direction='rtl', stroke_width=3, stroke_fill=(20, 20, 20))
    im.save(p)
Image.new('RGBA', (VW, VH), (0, 0, 0, 0)).save(W + '/png/blank.png')
import shutil
sq = W + '/seq'; shutil.rmtree(sq, ignore_errors=True); os.makedirs(sq)
pngs = []
for i, (st, en, lines) in enumerate(caps):
    p = f'{W}/png/{i:03d}.png'; render(lines, p); pngs.append((st, en, p))
N = int(277.2 * FPS) + 2
for n in range(N):
    t = n / FPS; src = W + '/png/blank.png'
    for st, en, p in pngs:
        if st <= t < en: src = p; break
    os.symlink(src, f'{sq}/{n:05d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', H + '/src/b.mp4', '-framerate', str(FPS), '-i', W + '/seq/%05d.png',
    '-filter_complex', '[1:v]fps=30,format=rgba[o];[0:v][o]overlay=0:0:shortest=1:format=auto,format=yuv420p[v]',
    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'copy', '-movflags', '+faststart', H + '/out/subtitled.mp4'], check=True)
print('ok', len(caps))
