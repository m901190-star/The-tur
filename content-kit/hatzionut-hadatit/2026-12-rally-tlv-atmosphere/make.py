"""Atmosphere reel, rally 26.12.2026 (Begin, Tel Aviv), client footage from Drive folder 'הפגנה 26/12/26'.
No music (client adds his own); natural crowd sound and the shouts kept. Personal account -> no logo.
Clips with yellow / green flags (4274 end, 4284, 4285, 4288, 4292) are left out."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H, FPS = 1080, 1920, 30
NIGHT, TEAL, LT, PALE = (10, 26, 30), (80, 146, 153), (105, 180, 189), (173, 213, 217)
# (clip, in, dur, move, speed, flash_on_cut)
# v2 (client): focus on the hugs and the shouts to Smotrich; never cut mid-phrase; no text at all.
SEQ = [('4289', 0.0, 2.0, 'push', 1.0, False),   # flags, crowd roaring
       ('4276', 16.7, 5.0, 'push', 1.0, True),   # chant "היי סמוטריץ'" as he arrives (whole chant)
       ('4277', 0.0, 3.0, 'none', 1.0, False),   # "אוהבים אותך!" + greeting
       ('4286', 0.0, 6.17, 'pull', 1.0, True),   # "אוהבים אותך!" (whole)
       ('4291', 3.5, 3.6, 'push', 1.0, False),   # smiling in the crowd, ends on "סמוטריץ'"
       ('4294', 0.0, 5.6, 'none', 1.0, False),   # "אוהבים אותך!" (whole)
       ('4295', 3.8, 3.3, 'push', 1.0, True),    # hug + "אוהבים אותך!"
       ('4298', 3.0, 4.0, 'none', 1.0, False),   # walking through the crowd
       ('4301', 0.0, 1.77, 'push', 1.0, True),   # hug, "אוהב אותך"
       ('4302', 0.0, 1.9, 'none', 1.0, False),   # "וואלה, תודה, סמוטריץ'" photo with kids
       ('4306', 10.0, 3.05, 'push', 1.0, False), # "חולים עליך, חולים עליך, סמוטריץ'"
       ('4300', 0.0, 2.36, 'pull', 1.0, True)]   # walking toward camera, "אוהבים אותך!"
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
os.makedirs(HERE + '/work', exist_ok=True); os.makedirs(HERE + '/out', exist_ok=True)
# small location tag for the opening seconds
im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
t1, t2 = 'מוצאי שבת', 'בגין, תל אביב'; f1, f2 = F(58), F(46)
w = max(d.textlength(t1, font=f1, direction='rtl'), d.textlength(t2, font=f2, direction='rtl')) + 70
x1 = W - 64; d.rectangle((x1 - w, 1480, x1, 1562), fill=TEAL); d.rectangle((x1 - w, 1562, x1, 1634), fill=NIGHT)
d.text((x1 - 35, 1522), t1, font=f1, fill='white', anchor='rm', direction='rtl'); d.text((x1 - 35, 1599), t2, font=f2, fill=PALE, anchor='rm', direction='rtl')
im.save(HERE + '/work/tag.png')
ins, fc, vl, al = [], [], [], []
for i, (c, a, dur, mv, sp, fl) in enumerate(SEQ):
    ins += ['-ss', f'{a}', '-t', f'{dur}', '-i', f'{HERE}/src/IMG_{c}.MOV']
    z = {'push': f'1.0+0.07*t/{dur}', 'pull': f'1.07-0.07*t/{dur}', 'none': '1.03'}[mv]
    v = (f'[{i}:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},'
         f"scale=w='trunc({W}*({z})/2)*2':h='trunc({H}*({z})/2)*2':eval=frame,crop={W}:{H},setsar=1,"
         'eq=contrast=1.12:saturation=0.92:brightness=-0.02:gamma=0.97,'
         'colorbalance=rs=-0.04:bs=0.05:rh=0.02:bh=-0.02,vignette=PI/4.5,noise=alls=7:allf=t')
    if fl: v += ',fade=t=in:st=0:d=0.12:color=white'
    fc.append(v + f',trim=duration={dur},setpts=PTS-STARTPTS,format=yuv420p[v{i}]')
    fc.append(f'[{i}:a]atrim=duration={dur},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={dur-0.04}:d=0.04[a{i}]')
    vl.append(f'[v{i}]'); al.append(f'[a{i}]')
n = len(SEQ); total = sum(s[2] for s in SEQ)
fc.append(''.join(x + y for x, y in zip(vl, al)) + f'concat=n={n}:v=1:a=1[vc][ac]')
fc.append(f'[vc]fade=t=out:st={total-0.4}:d=0.4,format=yuv420p[v]')
fc.append(f'[ac]loudnorm=I=-16:TP=-2,afade=t=out:st={total-0.6}:d=0.6[a]')
out = HERE + '/out/rally-26-12-atmosphere.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins,
                '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium',
                '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', out], check=True)
print('ok', out, round(total, 2))
