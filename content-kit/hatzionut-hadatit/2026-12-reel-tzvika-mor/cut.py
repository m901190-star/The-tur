"""Tzvika Mor maiden speech reel: Smotrich thanks -> 'Eitan, we waited two years for you' (crying) -> ... -> 'ומדינתנו.'
Source: Knesset channel 99, 1280x720 25fps. Times are raw seconds in src/mor.mp4.
Outputs: tzvika-mor-reel-16x9.mp4 (1920x1080) and tzvika-mor-reel-9x16.mp4 (1080x1920, locked crop per camera shot,
full frame height, no zoom / no camera moves)."""
import os, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/mor.mp4'
W0, H0, FPS = 1280, 720, 25

# pieces kept (raw seconds). Long silent pauses trimmed, the emotional beats kept.
SEG = [
    (561.95, 594.60),   # "ולבסוף אני רוצה להודות... ובמיוחד לך חבר הכנסת בצלאל סמוטריץ'..." + "איתן שלנו, שנתיים חיכינו לך" + ~9 s of him choked up
    (613.55, 619.50),   # cutaway: Eitan in the gallery
    (628.95, 651.00),   # "דרישה מממשלת ישראל לשחרר אותך..." -> "...להביאם לקבר ישראל" + 3 s pause
    (656.95, 662.80),   # "אני מוסר לכם משפחות יקרות תנחומים וחיבוק"
    (670.20, 777.95),   # cutaway Smotrich -> "זכינו בחייך..." ... "עם פלאי פלאים." (client: end here)
    (1890.40, 1900.60), # applause at the end of the speech: gallery, then Eitan clapping
]
APPLAUSE_GAIN_DB = 8  # applause is ~18 dB below speech on the feed; lift it a little
# camera shots (raw start times, from scene detection) -> crop centre x for the 9:16 version
SHOTS = [(0, 590), (570.68, 940), (579.44, 590), (613.24, 855), (622.72, 590), (632.80, 855), (639.40, 590),
         (670.16, 940), (675.12, 590), (693.76, 560), (698.16, 855), (702.72, 590), (721.36, 855), (726.08, 590),
         (735.36, 855), (741.36, 590), (753.60, 940), (759.32, 590), (770.56, 940), (775.32, 590),
         (1890.36, 1040), (1894.76, 760)]
SMOT_SHOT_X = 940  # Smotrich/Strook bench shot: blur the 'צבי מור' seat plate under Smotrich so he isn't mislabelled
PLATE = (940, 425, 1095, 505)  # covers both the wide and the tighter bench framing
CW = 405

def cx_at(t):
    c = SHOTS[0][1]
    for s, x in SHOTS:
        if t >= s - 1e-3: c = x
    return c

def h169():
    parts = []
    for i, (a, b) in enumerate(SEG):
        p = f'{HERE}/src/seg{i}.mp4'; d = b - a; last = i == len(SEG) - 1
        fo = 1.2 if last else 0.06
        af = f'afade=t=in:d=0.04,afade=t=out:st={d - fo:.2f}:d={fo}' + (f',volume={APPLAUSE_GAIN_DB}dB' if last else '')
        vf = 'setsar=1' + (f',fade=t=out:st={d - 0.8:.2f}:d=0.8' if last else '')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-i', SRC, '-t', f'{d:.2f}',
                        '-vf', vf, '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-r', '25',
                        '-af', af, '-c:a', 'pcm_s16le', '-ar', '48000',
                        p.replace('.mp4', '.mkv')], check=True)
        parts.append(p.replace('.mp4', '.mkv'))
    lst = HERE + '/src/list.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', HERE + '/src/joined.mkv'], check=True)
    # blur the seat plate in the Smotrich bench shots (output-time ranges)
    starts = np.cumsum([0] + [b - a for a, b in SEG]); rng = []
    ends = [s for s, _ in SHOTS[1:]] + [1e9]
    for (s, x), e in zip(SHOTS, ends):
        if x != SMOT_SHOT_X: continue
        for i, (a, b) in enumerate(SEG):
            lo, hi = max(a, s), min(b, e)
            if hi > lo: rng.append((starts[i] + lo - a, starts[i] + hi - a))
    en = '+'.join(f'between(t,{a:.2f},{b:.2f})' for a, b in rng)
    x0, y0, x1, y1 = PLATE
    fc = (f'[0:v]split[m][c];[c]crop={x1-x0}:{y1-y0}:{x0}:{y0},gblur=sigma=20[bl];'
          f"[m][bl]overlay={x0}:{y0}:enable='{en}'[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + '/src/joined.mkv', '-filter_complex', fc, '-map', '[v]', '-map', '0:a',
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-c:a', 'copy', HERE + '/src/blurred.mkv'], check=True)
    print('plate blur ranges', rng)
    # loudness normalise only
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + '/src/blurred.mkv', '-vf', 'scale=1920:1080:flags=lanczos,setsar=1',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000',
                    HERE + '/tzvika-mor-reel-16x9.mp4'], check=True)

def v916():
    # map output time -> raw time
    starts = np.cumsum([0] + [b - a for a, b in SEG])
    src = HERE + '/src/blurred.mkv'
    n = W0 * H0 * 3
    rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{CW}x{H0}', '-r', str(FPS), '-i', '-',
                           '-i', HERE + '/tzvika-mor-reel-16x9.mp4', '-map', '0:v', '-map', '1:a',
                           '-vf', 'scale=1080:1920:flags=lanczos,setsar=1', '-c:v', 'libx264', '-crf', '17', '-preset', 'slow',
                           '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', '-shortest',
                           HERE + '/tzvika-mor-reel-9x16.mp4'], stdin=subprocess.PIPE)
    k = 0
    while True:
        b = rd.stdout.read(n)
        if len(b) < n: break
        im = np.frombuffer(b, np.uint8).reshape(H0, W0, 3).copy()
        t = k / FPS; si = int(np.searchsorted(starts, t, side='right') - 1); si = min(si, len(SEG) - 1)
        raw = SEG[si][0] + (t - starts[si]); cx = cx_at(raw)
        x = int(round(cx - CW / 2)); x = max(0, min(W0 - CW, x))
        wr.stdin.write(np.ascontiguousarray(im[:, x:x + CW]).tobytes()); k += 1
    wr.stdin.close(); wr.wait(); rd.wait()

if __name__ == '__main__':
    h169(); v916()
