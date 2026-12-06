"""RZ: Smotrich Chanukah at the Finance Ministry - atmosphere mix of the client's 4 phone clips (vertical 478x850).
Natural sound throughout (static gain per clip, short crossfades), no music, optional title (TITLE=1).
Cut list chosen from a contact sheet: doughnut hand-out (v1, v2), the gathering (v3), the speech wide (v4)."""
import os, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
W, H, FPS, SR = 1080, 1920, 30, 48000
# v2: cuts fall in pauses between sentences (Scribe word timings) - nobody is cut mid-word.
CUTS = [('v1', .9, 6.8),      # 'אין דיאטה, לחם איטלקי' ... 'תודה רבה. אני גם שמח.'
        ('v2', 12.7, 8.9),    # compliment: '...יצאת כוכב ובאמת היה לב ארי. תודה רבה.'
        ('v2', 35.9, 2.7),    # 'חנוכה שמח'
        ('v3', 11.8, 16.1),   # first blessing only: 'ברוך אתה... להדליק נר של חנוכה' + 'אמן' (ends 27.9, before the 2nd blessing)
        ('v3', 41.4, 12.8)]   # the crowd singing, to the natural pause at 54.2
XF = .2
TITLE = os.environ.get('TITLE') == '1'
OUT = HERE + ('/smotrich-chanukah-finance-ministry-title.mp4' if TITLE else '/smotrich-chanukah-finance-ministry.mp4')
parts = []
for i, (v, s, d) in enumerate(CUTS):
    p = HERE + f'/_p{i}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{s}', '-t', f'{d}', '-i', HERE + f'/src/{v}.mp4',
                    '-vf', f'scale={W}:{H}:flags=lanczos,fps={FPS},eq=saturation=1.08:contrast=1.04,unsharp=5:5:0.5',
                    '-af', f'aresample={SR},loudnorm=I=-18:TP=-2:linear=true', '-ac', '2',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-c:a', 'pcm_s16le', p], check=True)
    parts.append((p, d))
# chain with xfade / acrossfade
cmd = ['ffmpeg', '-v', 'error', '-y']
for p, _ in parts: cmd += ['-i', p]
fc, off, lv, la = [], 0, '[0:v]', '[0:a]'
for i in range(1, len(parts)):
    off += parts[i - 1][1] - XF
    fc.append(f'{lv}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[v{i}]')
    fc.append(f'{la}[{i}:a]acrossfade=d={XF}[a{i}]'); lv, la = f'[v{i}]', f'[a{i}]'
total = off + parts[-1][1]
vf = f'{lv}fade=t=in:st=0:d=0.3,fade=t=out:st={total - .6:.2f}:d=0.6'
if TITLE:
    open(HERE + '/_t.png', 'wb')
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
    for y in range(0, 520): d.line((0, y, W, y), fill=(14, 26, 28, int(170 * (1 - y / 520) ** 1.5)))
    d.text((W // 2 + 3, 150 + 5), 'הדלקת נרות חנוכה', font=F(92), fill=(0, 0, 0, 160), anchor='ma', direction='rtl')
    d.text((W // 2, 150), 'הדלקת נרות חנוכה', font=F(92), fill='white', anchor='ma', direction='rtl')
    f = F(64); t = 'במשרד האוצר'; bb = d.textbbox((W // 2, 265), t, font=f, anchor='ma', direction='rtl')
    d.rectangle((bb[0] - 22, bb[1] - 12, bb[2] + 22, bb[3] + 16), fill=(105, 180, 189)); d.text((W // 2, 265), t, font=f, fill=(14, 26, 28), anchor='ma', direction='rtl')
    im.save(HERE + '/_t.png'); cmd += ['-loop', '1', '-t', f'{total}', '-i', HERE + '/_t.png']
    ti = len(parts)
    vf = f'{lv}[{ti}:v]overlay=0:0:enable=\'between(t,0.3,4.5)\',fade=t=in:st=0:d=0.3,fade=t=out:st={total - .6:.2f}:d=0.6'
fc.append(vf + '[vo]'); fc.append(f'{la}afade=t=out:st={total - .6:.2f}:d=0.6[ao]')
cmd += ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p',
        '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT]
subprocess.run(cmd, check=True)
for p, _ in parts: os.remove(p)
if TITLE: os.remove(HERE + '/_t.png')
print('done', round(total, 1), OUT)
