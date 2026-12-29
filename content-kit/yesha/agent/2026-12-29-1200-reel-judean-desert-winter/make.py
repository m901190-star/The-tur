# Yesha | reel 9:16 | Judean Desert in winter: green day -> sunset -> dusk. Footage: Moshe (13 iPhone clips, src/, not in git).
# Brand overlays rendered with the Signature kit, edited with ffmpeg. Silent track: add music in Instagram.
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../kit')
from yesha_kit import *
from PIL import Image

W, H = 1080, 1920
# (clip, start, duration, overlay-kind, text lines)
SEG = [
    ('IMG_4201', 1.0, 3.2, 'hook', ['מדבר יהודה', 'בחורף']),
    ('IMG_4229', 0.5, 2.8, 'line', ['אחרי הגשם']),
    ('IMG_4197', 0.0, 2.5, 'line', ['העדרים יוצאים למרעה']),
    ('IMG_4228', 0.0, 1.9, None, []),
    ('IMG_4151', 0.3, 2.8, 'line', ['השבילים מוריקים']),
    ('IMG_4227', 0.0, 2.4, 'line', ['ולקראת ערב']),
    ('IMG_4245', 6.0, 5.0, 'line', ['שקיעה במדבר']),
    ('IMG_4246', 6.8, 2.2, None, []),
    ('IMG_4247', 0.0, 2.8, 'end', ['יהודה ושומרון', 'גם בחורף']),
]

def overlay(kind, lines, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if kind == 'hook':
        put(im, vgrad(W, H, [(0, 0), (0.45, 0), (0.72, 0.75), (1, 0.85)]), DEEP)
        headline3d(im, (W - M, 1260), lines[0], 150, depth=14)
        headline3d(im, (W - M, 1430), lines[1], 150, depth=14, face_top=LB, face_bot=MID)
    elif kind == 'line':
        put(im, vgrad(W, H, [(0, 0), (0.62, 0), (0.85, 0.7), (1, 0.8)]), DEEP)
        shard(im, [(W - M - 10, 1452), (W - M, 1452), (W - M, 1560), (W - M - 10, 1560)], LB, 1, shadow=False)
        headline3d(im, (W - M - 34, 1450), lines[0], 92, depth=9)
    elif kind == 'end':
        put(im, vgrad(W, H, [(0, 0.35), (0.3, 0.2), (0.55, 0.65), (1, 0.9)]), DEEP)
        lg = Image.open(ROOT + '/clients/yesha/logo_white.png').convert('RGBA'); lw = 300
        lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
        im.alpha_composite(lg, (W // 2 - lw // 2, 640))
        headline3d(im, (W / 2, 1150), lines[0], 120, depth=12, anchor='mm')
        headline3d(im, (W / 2, 1300), lines[1], 120, depth=12, anchor='mm', face_top=LB, face_bot=MID)
    im.save(path)

def logo_ov(path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); logo(im, y=90, w=170); im.save(path)

os.makedirs(HERE + '/ov', exist_ok=True)
parts = []
for i, (clip, ss, dur, kind, lines) in enumerate(SEG):
    out = f'{HERE}/ov/seg{i}.mp4'
    vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,"
          "eq=contrast=1.06:saturation=1.12,colorbalance=bs=0.04:bm=0.01")
    cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(ss), '-t', str(dur), '-i', f'{HERE}/src/{clip}.mov']
    if kind:
        png = f'{HERE}/ov/ov{i}.png'; overlay(kind, lines, png)
        cmd += ['-loop', '1', '-t', str(dur), '-i', png, '-filter_complex',
                f"[0:v]{vf}[v];[1:v]format=rgba,fade=in:st=0.15:d=0.35:alpha=1,fade=out:st={dur-0.25}:d=0.25:alpha=1[o];[v][o]overlay=0:0,format=yuv420p[out]",
                '-map', '[out]']
    else:
        cmd += ['-vf', vf + ',format=yuv420p']
    cmd += ['-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', out]
    subprocess.run(cmd, check=True); parts.append(out)

with open(HERE + '/ov/list.txt', 'w') as f:
    for p in parts: f.write(f"file '{p}'\n")
logo_ov(HERE + '/ov/logo.png')
total = sum(s[2] for s in SEG)
endstart = total - SEG[-1][2]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', HERE + '/ov/list.txt',
                '-loop', '1', '-i', HERE + '/ov/logo.png', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
                '-filter_complex', f"[0:v][1:v]overlay=0:0:enable='lt(t,{endstart})',fade=out:st={total-0.6}:d=0.6,format=yuv420p[v]",
                '-map', '[v]', '-map', '2:a', '-t', str(total), '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', HERE + '/yesha-reel-judean-desert-winter.mp4'], check=True)

# cover (9:16) from the green canyon clip
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '2.0', '-i', HERE + '/src/IMG_4201.mov', '-frames:v', '1',
                '-vf', f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}', HERE + '/ov/cover_src.png'], check=True)
cv = grade_photo(Image.open(HERE + '/ov/cover_src.png'), W, H, 0.5)
put(cv, vgrad(W, H, [(0, 0.45), (0.15, 0), (0.5, 0), (0.75, 0.8), (1, 0.92)]), DEEP)
logo(cv, y=90, w=170)
headline3d(cv, (W - M, 1270), 'מדבר יהודה', 160, depth=15)
headline3d(cv, (W - M, 1450), 'בחורף', 160, depth=15, face_top=LB, face_bot=MID)
text(cv, (W - M, 1660), 'מהבוקר הירוק ועד השקיעה', 48, ICE)
finish(cv, HERE + '/cover.jpg', g=5)
print('ok', total)
