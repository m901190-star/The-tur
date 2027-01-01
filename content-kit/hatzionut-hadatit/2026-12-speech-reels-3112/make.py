"""Raw vertical reels from Smotrich's speech 31.12 (Drive IMG_5734.MOV, 1920x1080 60fps).
Raw material only (no titles/captions/logo). Voice: loudnorm only, no noise reduction.
Every cut sits in the silence between full sentences (word-timed whisper, work/words.json)."""
import json, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = HERE + '/src/speech.mov'
W = json.load(open(HERE + '/work/words.json')); WORDS = [w for g in W for w in g['w']]
def snap(a, b):
    """a = start of first word, b = end of last word -> padded but never into a neighbouring word"""
    prev = max([w[1] for w in WORDS if w[1] <= a + 0.05] or [0]); nxt = min([w[0] for w in WORDS if w[0] >= b - 0.05] or [1e9])
    return max(a - 0.4, (prev + a) / 2), min(b + 1.2, nxt - 0.15)   # client: never clipped at the end -> let the last word ring out
REELS = {   # name: list of (first word start, last word end) segments, joined in order
    '1-gibui-lalochamim':      [(8.10, 61.63)],                       # full backing for soldiers vs. the minority gov't that slandered them ... לעולם לא נפנה לכם עורף
    '2-gibui-mefakdim-ofir':   [(92.27, 140.31)],                     # I back the commanders ... trust in MAG Itai Ofir
    '3-iran-hashlamat-mesima': [(141.79, 161.99), (209.85, 225.37)],  # another strike on Iran is necessary ... full backing to finish the mission, no coalition/opposition
    '4-trump':                 [(162.65, 208.81)],                    # Trump's leadership ... hope Eisenkot won't weaken him / prevent a necessary strike
    '5-ein-yamin-veein-smol':  [(297.73, 336.75), (341.19, 362.21)],  # no right and left (ends on 'תודה רבה' so nothing is clipped): Zionist majority vs. a minority ... we'll topple the minority gov't
    '6-chasrei-achrayut':      [(274.61, 296.43)],
    '7-gibui-full-ofir':       [(25.22, 140.31)],                     # client text: 'מול ממשלת מיעוט מבולבלת...' through trust in MAG Itai Ofir, one continuous take
    'iran-sync-full':          [(141.79, 225.37)],                    # full Iran sync (client statement), one continuous take                    # irresponsible people who threw away 3 right-wing seats
}
os.makedirs(HERE + '/out', exist_ok=True)
import sys
WIDE = '--wide' in sys.argv
CROP = 'scale=1920:1080,setsar=1,fps=30' if WIDE else 'crop=608:1080:656:0,scale=1080:1920:flags=lanczos,setsar=1,fps=30'
ONLY = [a for a in __import__('sys').argv[1:] if not a.startswith('--')]
for name, segs in REELS.items():
    if ONLY and name not in ONLY: continue
    ins, fc, labs = [], [], ''
    for i, (a, b) in enumerate(segs):
        s, e = snap(a, b); ins += ['-ss', f'{s:.3f}', '-t', f'{e - s:.3f}', '-i', SRC]
        fc.append(f'[{i}:v]{CROP},setpts=PTS-STARTPTS[v{i}];[{i}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={e - s - 0.3:.3f}:d=0.3[a{i}]')
        labs += f'[v{i}][a{i}]'
    fc.append(f'{labs}concat=n={len(segs)}:v=1:a=1[vc][ac];[ac]loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    out = f'{HERE}/out/speech-3112-{name}' + ('-wide' if WIDE else '') + '.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[vc]', '-map', '[a]',
                    '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
    print(name, round(sum(snap(a, b)[1] - snap(a, b)[0] for a, b in segs), 1))
