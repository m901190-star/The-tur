"""Yesha reel (1080x1920): 'מאות מתפללים נכנסו באור יום לקבר יוסף שבשכם / בתום תפילת חנוכה וראש חודש פצחו בריקודים'.
Client footage only (src/v1-v4.mov), natural sound (singing) loudness-normalised, no music. Order: prayer in tallitot (v4) ->
the tomb dome (v1) -> dancing (v2, v3). White Yesha logo top. Text verbatim from client, no '!'."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
BLUE, GOLD = (37, 102, 162), (255, 196, 92)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
os.makedirs(HERE + '/chk', exist_ok=True); O = HERE + '/chk/'

def layer(lines, y0):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh); y = y0
    for t, s, c, box in lines:
        f = F(s)
        if box:
            bb = d.textbbox((W / 2, y), t, font=f, anchor='ma', direction='rtl')
            d.rounded_rectangle((bb[0] - 34, bb[1] - 20, bb[2] + 34, bb[3] + 22), 16, fill=box)
        else:
            ds.text((W / 2, y), t, font=f, fill=(0, 0, 0, 230), anchor='ma', direction='rtl')
        d.text((W / 2, y), t, font=f, fill=c, anchor='ma', direction='rtl'); y += int(s * 1.18) + (24 if box else 0)
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im); return sh

# static: shade + logo
st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
for y in range(H):
    a = 150 * max(0, 1 - y / 420) ** 1.5 + 215 * min(1, max(0, (y - 1050) / 700)) ** 1.4
    sd.line((0, y, W, y), fill=(0, 0, 0, int(min(225, a))))
lg = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
lg = lg.resize((int(lg.width * 96 / lg.height), 96), Image.LANCZOS); st.alpha_composite(lg, ((W - lg.width) // 2, 120))
st.save(O + 'o_static.png')
layer([('מאות מתפללים נכנסו', 92, 'white', None), ('באור יום', 104, GOLD, None),
       ('לקבר יוסף שבשכם', 92, 'white', None)], 1230).save(O + 'o_a.png')
layer([('בתום תפילת חנוכה וראש חודש', 58, 'white', BLUE + (255,)), ('פצחו', 118, 'white', None),
       ('בריקודים', 140, GOLD, None)], 1190).save(O + 'o_b.png')

S = HERE + '/src/'
clips = ['v4', 'v1', 'v2', 'v3']
durs = [float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', S + c + '.mov'])) for c in clips]
XF = .4; offs = []; acc = durs[0]
for d in durs[1:]: offs.append(acc - XF); acc += d - XF
TOTAL = acc
A0, A1 = .3, offs[1] - .2          # title A until the dome clip ends
B0, B1 = offs[1] + .5, TOTAL - .1  # title B over the dancing
args = ['ffmpeg', '-v', 'error', '-y']
for c in clips: args += ['-i', S + c + '.mov']
args += ['-loop', '1', '-i', O + 'o_static.png', '-loop', '1', '-i', O + 'o_a.png', '-loop', '1', '-i', O + 'o_b.png']
fc = []
for i in range(4):
    fc.append(f'[{i}:v]fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},'
              f'eq=saturation=1.12:contrast=1.04,unsharp=5:5:0.7,setsar=1,format=yuv420p[v{i}]')
    fc.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-1.5[a{i}]')
prev = 'v0'
for i, o in enumerate(offs, 1):
    fc.append(f'[{prev}][v{i}]xfade=transition=fade:duration={XF}:offset={o:.3f}[x{i}]'); prev = f'x{i}'
fc.append('[a0][a1]acrossfade=d=0.4[ab1];[ab1][a2]acrossfade=d=0.4[ab2];[ab2][a3]acrossfade=d=0.4,afade=t=out:st=%.2f:d=0.8,loudnorm=I=-14:TP=-1.5[aout]' % (TOTAL - .8))
fc.append(f'[4:v]format=rgba,trim=duration={TOTAL:.2f}[st]')
fc.append(f'[5:v]format=rgba,trim=duration={A1 + .1:.2f},fade=in:st={A0}:d=0.5:alpha=1,fade=out:st={A1 - .4:.2f}:d=0.4:alpha=1[ta]')
fc.append(f'[6:v]format=rgba,trim=duration={TOTAL:.2f},fade=in:st={B0:.2f}:d=0.5:alpha=1[tb]')
fc.append(f'[{prev}][st]overlay=0:0[s1];[s1][ta]overlay=0:0:enable=\'lte(t,{A1 + .05:.2f})\'[s2];'
          f'[s2][tb]overlay=0:0:enable=\'gte(t,{B0:.2f})\',fade=out:st={TOTAL - .5:.2f}:d=0.5,format=yuv420p[vout]')
args += ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]', '-t', f'{TOTAL:.2f}',
         '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
         HERE + '/yesha-joseph-tomb-reel.mp4']
subprocess.run(args, check=True); print('ok', round(TOTAL, 2), offs)
