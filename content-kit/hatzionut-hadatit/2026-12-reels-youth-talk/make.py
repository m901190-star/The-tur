"""Two reels from Smotrich's talk to youth groups in the Knesset (IMG_4546, 13:53, iPhone HLG HDR 1920x1080).
Raw cuts only (no titles/design), 16:9, original audio + loudnorm only (no noise reduction). Cuts on sentence boundaries (transcript.txt).
reel1 'חוקית אבל לא לגיטימית': 92.4-102.2 + 324.5-354.9
reel2 'מפגינים בלי אלימות ובלי ניבולי פה': 732.8-741.3 (hook) + 545.0-567.7 + 583.1-602.0"""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/IMG_4546.MOV'; OUT = HERE + '/out/'
REELS = {'reel1-legit': [(92.15, 102.45), (324.35, 355.25)],
         'reel2-protest': [(732.6, 741.6), (544.85, 568.0), (582.85, 602.4)]}
TONE = 'zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p'
AF = 'loudnorm=I=-14:TP=-1.5:LRA=11'
os.makedirs(OUT, exist_ok=True); os.makedirs(HERE + '/work/seg', exist_ok=True)
for k, segs in REELS.items():
    parts = []
    for i, (a, b) in enumerate(segs):   # per-segment input seek (memory), tonemap HLG->SDR, then concat
        p = HERE + f'/work/seg/{k}_{i}.mp4'; d = b - a
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(d), '-i', SRC, '-vf', TONE, '-r', '30000/1001',
                        '-af', f'afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast',
                        '-c:a', 'pcm_s16le', '-ar', '48000', p.replace('.mp4', '.mov')], check=True)
        parts.append(p.replace('.mp4', '.mov'))
    lst = HERE + f'/work/seg/{k}.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', AF, '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                    '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', OUT + f'youth-{k}.mp4'], check=True)
    print('ok', k)
