"""Split-screen 1080x1920, FULL answer: Smotrich from the Knesset channel 99 feed (src/full.mp4, faction meeting 21.12.26) on top,
Noa Shpigel / Haaretz (noa.mp4) at the bottom. Sync by audio xcorr: noa_t = full_t - 847.24.
Range: full 835.0 ('אני מאוד מנסה להבין...') -> 1123.6 ('הלוואי, הלוואי ונבין את זה.'). Noa's camera starts at 847.24, so the
first 12.2 s hold her first frame. Audio = Knesset feed. Personal account -> no party logo; footage credited to ערוץ הכנסת."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
OFF = 847.24; S0, S1 = 835.0, 1123.6; D = S1 - S0; HOLD = OFF - S0
NIGHT, TEAL, LT = (10, 26, 30), (80, 146, 153), (105, 180, 189)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
ov = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rectangle((0, 957, 1080, 963), fill=LT)
def tag(y, s, fill):
    f = F(44); tw = d.textlength(s, font=f, direction='rtl'); R = 1040
    d.rectangle((R - tw - 44, y, R, y + 70), fill=fill); d.text((R - 22, y + 37), s, font=f, fill='white', anchor='rm', direction='rtl')
tag(860, 'בצלאל סמוטריץ׳', TEAL)
tag(1820, 'נועה שפיגל, הארץ', NIGHT)
f = F(26); s = 'צילום: ערוץ הכנסת'
d.text((42, 912), s, font=f, fill=(0, 0, 0, 150), anchor='lm', direction='rtl'); d.text((40, 910), s, font=f, fill=(255, 255, 255, 220), anchor='lm', direction='rtl')
os.makedirs(HERE + '/work', exist_ok=True); ov.save(HERE + '/work/overlay-full.png')
fc = ('[0:v]crop=720:640:270:30,scale=1080:960:flags=lanczos,setsar=1[top];'
      f'[1:v]crop=720:640:0:170,scale=1080:960:flags=lanczos,setsar=1,tpad=start_mode=clone:start_duration={HOLD:.3f}[bot];'
      '[top][bot]vstack=shortest=1[v0];[v0][2:v]overlay=0:0,format=yuv420p[v];'
      f'[0:a]afade=t=in:d=0.08,afade=t=out:st={D-0.3:.2f}:d=0.3,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
out = HERE + '/out/smotrich-noa-shpigel-split-full.mp4'; os.makedirs(HERE + '/out', exist_ok=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y',
    '-ss', str(S0), '-t', f'{D:.3f}', '-i', HERE + '/src/full.mp4',
    '-ss', '0', '-t', f'{D-HOLD:.3f}', '-i', HERE + '/src/noa.mp4',
    '-i', HERE + '/work/overlay-full.png',
    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-r', '30', '-t', f'{D:.3f}',
    '-c:v', 'libx264', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('ok', out)
