"""Yesha Council reel: the councils strike + emergency protest at the Finance Ministry (Sunday 10:00).
Atmosphere, no talking: security-vehicle convoy footage from the 17.12 protest (../2026-12-protest-reel/src), real siren sound
from the convoy clips, red/blue siren strobes on the opening and closing beats, text beats taken from the press release.
Music: Splice 'Called Out' (Audio Imperia), already licensed for the protest reel. No '!'. White logo, Haim font."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
SRC = HERE + '/../2026-12-protest-reel/src/'; MUSIC = HERE + '/../2026-12-protest-reel/work/music2.wav'
WK, OUT = HERE + '/work/', HERE + '/out/'
for p in ('png', 'seg'): os.makedirs(WK + p, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
NAVY, RED, WHITE = (23, 64, 104), (214, 64, 58), (255, 255, 255)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)

N = [0]
def save(im):
    N[0] += 1; p = WK + f'png/{N[0]:03d}.png'; im.save(p); return p

def boxes(lines, y, size=88, color=NAVY, first=None):
    """one box per line, centred; first line can take another colour"""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size); lh = int(size * 1.34)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f, direction='rtl'); yy = y + i * lh; bx = (W - tw) / 2 - 32
        d.rectangle((bx, yy, bx + tw + 64, yy + lh - 10), fill=((first if first and i == 0 else color)) + (242,))
        d.text((W / 2, yy + lh / 2 - 5), ln, font=f, fill=WHITE, anchor='mm', direction='rtl')
    return save(im)

def big(t, y, size=190, color=WHITE):
    """large word with a soft shadow, no box"""
    im = Image.new('RGBA', (W, H)); f = F(size)
    sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).text((W / 2 + 4, y + 8), t, font=f, fill=(0, 0, 0, 200), anchor='mm', direction='rtl')
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).text((W / 2, y), t, font=f, fill=color, anchor='mm', direction='rtl'); return save(im)

def small(t, y, size=50):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    d.text((W / 2, y), t, font=F(size), fill=WHITE, anchor='mm', direction='rtl', stroke_width=5, stroke_fill=(0, 0, 0)); return save(im)

def glow(cx, col):
    im = Image.new('RGBA', (W, H)); ImageDraw.Draw(im).ellipse((cx - 700, -700, cx + 700, 700), fill=col + (150,))
    return save(im.filter(ImageFilter.GaussianBlur(220)))
RED_GLOW, BLUE_GLOW = glow(0, (235, 30, 30)), glow(W, (30, 90, 255))

# (file, in, out, siren-audio?, strobe?, [(start, png)])  - every text beat is the release's own wording
SEG = []
def seg(f, a, b, amb=False, strobe=False, ov=()): SEG.append((f, a, b, amb, strobe, list(ov)))

seg('IMG_3576.MOV', 22.0, 25.2, amb=True, strobe=True, ov=[(0.2, boxes(['השבת'], 1150, 96, RED)),
                                                           (0.7, boxes(['התרעה מודיעינית חמורה'], 1310, 88))])
seg('IMG_3575.MOV', 2.0, 5.2, amb=True, strobe=True, ov=[(0.1, boxes(['יחידות מובחרות הוקפצו', 'ליהודה ושומרון'], 1220, 88))])
seg('IMG_3523.MOV', 1.8, 5.2, ov=[(0.1, boxes(['לא הרחק מ־'], 1000, 80, RED)),
                                  (0.4, boxes(['פתח תקווה'], 1140, 92)), (0.8, boxes(['ראש העין'], 1270, 92)),
                                  (1.2, boxes(['מודיעין'], 1400, 92)), (1.6, boxes(['ירושלים'], 1530, 92))])
seg('IMG_3502.MOV', 0.0, 3.2, ov=[(0.1, boxes(['תקציבי הביטחון', 'לשנת 2026'], 1180, 88)),
                                  (0.6, boxes(['טרם הועברו'], 1420, 100, RED))])
seg('IMG_3506.MOV', 0.0, 2.6, ov=[(0.0, big('30 שנה', 1150, 200)), (0.5, boxes(['תחת ממשלות ימין ושמאל'], 1330, 80))])
seg('IMG_3546.MOV', 0.3, 3.5, ov=[(0.1, boxes(['המדינה העבירה', 'את תקציבי הביטחון', 'לרשויות ביהודה ושומרון'], 1200, 80))])
seg('IMG_3494.MOV', 0.0, 2.2, ov=[(0.0, big('השנה', 1120, 190)), (0.4, boxes(['נאלצו הרשויות לממן', 'את מערכי ההגנה מכספן'], 1290, 76))])
seg('IMG_3576.MOV', 4.0, 6.6, amb=True, ov=[(0.1, boxes(['והגיעו לקצה', 'גבול יכולתן הכלכלית'], 1250, 84))])
seg('IMG_3466.MOV', 1.0, 4.4, ov=[(0.1, boxes(['מערכי הביטחון'], 1220, 92)), (0.5, boxes(['בפני סכנת קריסה'], 1360, 92, RED))])
seg('IMG_3467.MOV', 0.4, 4.5, ov=[(0.1, boxes(['מי שמפקיר את', 'ביטחון יהודה ושומרון', 'מפקיר את ביטחון', 'המדינה כולה'], 1080, 80)),
                                  (0.9, small('ראשי הרשויות ביהודה ושומרון', 1650, 46))])
seg('IMG_3576.MOV', 10.5, 14.6, amb=True, strobe=True, ov=[(0.0, big('יום ראשון', 1050, 170)),
                                                           (0.4, boxes(['הרשויות ביו״ש מושבתות'], 1200, 84, RED)),
                                                           (0.9, boxes(['הפגנת חירום', 'מול משרד האוצר'], 1330, 84)),
                                                           (1.4, boxes(['10:00'], 1590, 84, RED))])
seg('IMG_3575.MOV', 5.2, 8.2, amb=True, strobe=True, ov=[(0.1, boxes(['אל תחכו לאסון'], 1180, 100, RED)),
                                                         (0.8, boxes(['אנחנו מתריעים עכשיו'], 1330, 92))])

# logo on top all the way, bigger centred logo over the last beat
LG = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LG = LG.crop(LG.getbbox())
def logo_png(h, y, grad):
    lg = LG.resize((int(LG.width * h / LG.height), h), Image.LANCZOS); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    if grad:
        for yy in range(330): d.line((0, yy, W, yy), fill=(0, 0, 0, int(140 * (1 - yy / 330) ** 1.6)))
    im.alpha_composite(lg, ((W - lg.width) // 2, y)); return save(im)
TOP = logo_png(110, 70, True)

def run(c): r = subprocess.run(c, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); assert r.returncode == 0, r.stderr[-1500:]
def aac_index(f):
    s = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'a', '-show_entries', 'stream=index,codec_name', '-of', 'csv=p=0', f],
                       capture_output=True, text=True).stdout.split()
    return [int(x.split(',')[0]) for x in s if x.endswith('aac')][0]

parts = []
for i, (f, a, b, amb, strobe, ov) in enumerate(SEG):
    d = b - a; p = WK + f'seg/{i:02d}.mp4'; parts.append(p)
    ins = ['-ss', str(a), '-t', str(d), '-i', SRC + f]
    fl = [f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,'
          f'eq=contrast=1.14:saturation=0.82:brightness=-0.05,vignette=PI/4.5[v0]']; k = 0; n = 1
    if strobe:   # siren: red then blue flash, 1.25 cycles a second
        ins += ['-loop', '1', '-t', str(d), '-i', RED_GLOW, '-loop', '1', '-t', str(d), '-i', BLUE_GLOW]
        fl.append(f"[v0][1:v]overlay=0:0:enable='lt(mod(t,0.8),0.22)'[s1];[s1][2:v]overlay=0:0:enable='between(mod(t,0.8),0.4,0.62)'[v1]")
        k, n = 1, 3
    for j, (s, png) in enumerate(ov):
        ins += ['-loop', '1', '-t', str(d), '-i', png]
        fl.append(f'[{n}:v]format=rgba,fade=t=in:st={s}:d=0.18:alpha=1[t{j}];[v{k}][t{j}]overlay=0:0[v{k + 1}]'); k += 1; n += 1
    fl.append(f'[0:{aac_index(SRC + f)}]aresample=48000,aformat=channel_layouts=stereo,highpass=f=90,loudnorm=I=-20:TP=-2:LRA=11,'
              f'volume={1 if amb else 0},afade=t=in:d=0.05,afade=t=out:st={d - 0.08:.2f}:d=0.08[a]')
    run(['ffmpeg', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', f'[v{k}]', '-map', '[a]', '-t', str(d),
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', p])
    print('seg', i, f, round(d, 1))

open(WK + 'list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
TOT = sum(b - a for _, a, b, *_ in SEG)
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', WK + 'list.txt', '-i', TOP, '-stream_loop', '-1', '-i', MUSIC,
     '-filter_complex', f'[0:v][1:v]overlay=0:0,fade=t=out:st={TOT - 0.6:.2f}:d=0.6[v];'
     f'[2:a]atrim=0:{TOT:.2f},volume=0.85,afade=t=in:d=0.2,afade=t=out:st={TOT - 1.8:.2f}:d=1.8[mus];'
     '[0:a][mus]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]', '-map', '[v]', '-map', '[a]',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
     '-movflags', '+faststart', OUT + 'yesha-strike-reel.mp4'])
print('done', OUT + 'yesha-strike-reel.mp4', round(TOT, 1))
