"""Reel: Smotrich's selfie call to the Saturday-night protest in Tel Aviv (20:30).
- Voice: classic cleanup only (high-pass, light denoise, EQ for 'mic' presence, gentle compression, loudnorm). No AI voice processing.
- B-roll: the client-approved atmosphere footage of the 1.12 rally opposite the Knesset (../2026-12-reels-rally/rz-rally-atmosphere.mp4,
  already cleared: no Ben Gvir, no yellow flags), labelled as such. Its audio is not used.
- Music: Splice 'FL_CA_KIT05_DEMO.wav' (cinematic), under the voice. Personal account -> no party logo. No captions (client adds them)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
SRC = HERE + '/src/speech.mov'; RALLY = HERE + '/../2026-12-reels-rally/rz-rally-atmosphere.mp4'; MUS = HERE + '/work/music.wav'
W, H = 1080, 1920; DUR = 62.1
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
# (out_start, out_end, rally_src_start) - each over a line about the protest itself
BROLL = [(4.26, 10.10, 5.0),     # 'ניפגש כולנו בהפגנת ענק, במחאה ענקית נגד ממשלת המיעוט...'
         (34.78, 39.45, 11.0),   # 'אנחנו לא ניתן להם. אנחנו נבוא ונמחה... אבל נמחה באצילות'
         (44.34, 47.30, 2.6),    # 'אנחנו שומרים על הטהרה והניקיון של המחאה'
         (51.40, 55.90, 19.0)]   # 'שתסלק את הממשלה הרעה הזאת ותחזיר את מדינת ישראל...'
M0 = 70.67 - DUR - 2.4           # music runs out on its own ending
os.makedirs(HERE + '/work', exist_ok=True); os.makedirs(HERE + '/out', exist_ok=True)

def layer(name, draw):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(ImageDraw.Draw(im), im); im.save(f'{HERE}/work/{name}.png'); return f'{HERE}/work/{name}.png'
def shadow_box(im, box, fill, r=0):
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 10, box[2], box[3] + 10), r, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(im).rounded_rectangle(box, r, fill=fill)
def badge(d, im):   # the call to action, bottom of the 4:5 band (on the shirt, never the face)
    t1, t2 = 'מוצאי שבת', '20:30 · תל אביב'
    f1, f2 = F(64), F(54); w = max(d.textlength(t1, font=f1, direction='rtl'), d.textlength(t2, font=f2, direction='rtl')) + 90
    x1 = W - 60; x0 = x1 - w; y0 = 1400
    shadow_box(im, (x0, y0, x1, y0 + 96), TEAL); shadow_box(im, (x0, y0 + 96, x1, y0 + 180), NIGHT)
    d = ImageDraw.Draw(im); d.text((x1 - 45, y0 + 50), t1, font=f1, fill='white', anchor='rm', direction='rtl'); d.text((x1 - 45, y0 + 139), t2, font=f2, fill=PALE, anchor='rm', direction='rtl')
def label(d, im):   # honest label on the archive B-roll
    s = 'מתוך ההפגנה מול הכנסת, 1.12'; f = F(38); w = d.textlength(s, font=f, direction='rtl')
    shadow_box(im, (W - 60 - w - 44, 300, W - 60, 364), (10, 26, 30, 200), 10)
    ImageDraw.Draw(im).text((W - 82, 333), s, font=f, fill='white', anchor='rm', direction='rtl')
def endcard(d, im):
    shadow_box(im, (90, 1250, 990, 1600), (10, 26, 30, 225), 26)
    d = ImageDraw.Draw(im); C = W / 2
    d.text((C, 1290), 'נתראה שם', font=F(110), fill='white', anchor='ma', direction='rtl')
    d.rectangle((C - 70, 1430, C + 70, 1436), fill=LT)
    d.text((C, 1462), 'מוצאי שבת · 20:30 · תל אביב', font=F(56), fill=PALE, anchor='ma', direction='rtl')
L_BADGE = layer('badge', badge); L_LABEL = layer('label', label); L_END = layer('end', endcard)

ins = ['-i', SRC]
for a, b, s in BROLL: ins += ['-ss', f'{s:.2f}', '-t', f'{b - a:.2f}', '-i', RALLY]
nb = len(BROLL)
ins += ['-loop', '1', '-t', f'{DUR}', '-i', L_BADGE, '-loop', '1', '-t', f'{DUR}', '-i', L_LABEL, '-loop', '1', '-t', f'{DUR}', '-i', L_END,
        '-ss', f'{M0:.2f}', '-t', f'{DUR + 0.5}', '-i', MUS]
iB, iL, iE, iM = nb + 1, nb + 2, nb + 3, nb + 4
fc = [f'[0:v]scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.06:brightness=0.01,unsharp=5:5:0.5,setsar=1,fps=30[v0]']
cur = 'v0'
for i, (a, b, s) in enumerate(BROLL, 1):
    fc.append(f'[{i}:v]scale={W}:{H},setsar=1,fps=30,setpts=PTS-STARTPTS+{a}/TB[b{i}]')
    fc.append(f"[{cur}][b{i}]overlay=0:0:eof_action=pass:enable='between(t,{a},{b})'[o{i}]"); cur = f'o{i}'
bexpr = '+'.join(f'between(t,{a},{b})' for a, b, s in BROLL)
fc.append(f"[{cur}][{iL}:v]overlay=0:0:enable='{bexpr}'[ol]")
fc.append(f"[ol][{iB}:v]overlay=0:0:enable='between(t,1.6,55.9)'[ob]")
fc.append(f"[{iE}:v]format=rgba,fade=t=in:st=56.0:d=0.35:alpha=1[ee];[ob][ee]overlay=0:0:enable='gte(t,56)',format=yuv420p[v]")
# voice: mic-like cleanup
fc.append('[0:a]highpass=f=85,afftdn=nf=-28:nr=10,equalizer=f=220:t=o:w=1.2:g=-3,equalizer=f=3200:t=o:w=1.4:g=3.5,'
          'equalizer=f=9500:t=o:w=1.5:g=1.5,acompressor=threshold=-22dB:ratio=3:attack=8:release=140:makeup=2,'
          'loudnorm=I=-15:TP=-2:LRA=9,aresample=48000[vo]')
fc.append(f'[{iM}:a]aresample=48000,loudnorm=I=-16:TP=-2,volume=0.17,afade=t=in:d=1.2,afade=t=out:st={DUR - 2.2}:d=2.2[mu]')
fc.append('[vo][mu]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
out = HERE + '/out/smotrich-protest-call-reel.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', f'{DUR}',
                '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', out], check=True)
print('ok', out)
