"""Split-screen 1080x1920: Smotrich (IMG_4029) on top, Noa Shpigel / Haaretz (noa.mp4) at the bottom.
Sync by audio xcorr: noa_t = s_t - 16.458. Range = s 16.1 ('אזרחים ישראלים בחרו בהם') -> 122.1 ('הילדים שלי לא מתבלבלים.'),
the last moment the Smotrich camera has. Audio = Smotrich camera. Personal account -> no party logo."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
OFF = 16.458; S0, S1 = 16.1, 122.1
NIGHT, TEAL, LT = (10, 26, 30), (80, 146, 153), (105, 180, 189)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
ov = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rectangle((0, 957, 1080, 963), fill=LT)
def tag(y, s, fill):
    f = F(44); tw = d.textlength(s, font=f, direction='rtl'); R = 1040
    d.rectangle((R - tw - 44, y, R, y + 70), fill=fill); d.text((R - 22, y + 37), s, font=f, fill='white', anchor='rm', direction='rtl')
tag(860, 'בצלאל סמוטריץ׳', TEAL)
tag(1820, 'נועה שפיגל, הארץ', NIGHT)
os.makedirs(HERE + '/work', exist_ok=True); ov.save(HERE + '/work/overlay.png')
D = S1 - S0
fc = ('[0:v]crop=1080:960:0:60,setsar=1[top];'
      '[1:v]crop=720:640:0:170,scale=1080:960:flags=lanczos,setsar=1[bot];'
      '[top][bot]vstack[v0];[v0][2:v]overlay=0:0,format=yuv420p[v];'
      f'[0:1]afade=t=in:d=0.08,afade=t=out:st={D-0.25:.2f}:d=0.25,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]')
out = HERE + '/out/smotrich-noa-shpigel-split.mp4'; os.makedirs(HERE + '/out', exist_ok=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y',
    '-ss', str(S0), '-t', f'{D:.3f}', '-i', HERE + '/src/IMG_4029.MOV',
    '-ss', f'{S0-OFF:.3f}', '-t', f'{D:.3f}', '-i', HERE + '/src/noa.mp4',
    '-i', HERE + '/work/overlay.png',
    '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-r', '30',
    '-c:v', 'libx264', '-crf', '21', '-maxrate', '8M', '-bufsize', '16M', '-preset', 'medium',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('ok', out)
