"""Yesha Council protest reel (17.12.2026): security vehicles block the road between the Knesset and the Interior Ministry.
Original sound only (no narration). On-screen text explains; facts come word for word from the press release.
Speech subtitles come from the transcript (ivrit-ai whisper) - check spelling before publishing. No '!'. White logo, Haim font."""
import os, json, subprocess
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
SRC, WK, OUT = HERE + '/src/', HERE + '/work/', HERE + '/out/'
os.makedirs(WK + 'png', exist_ok=True); os.makedirs(WK + 'seg', exist_ok=True); os.makedirs(OUT, exist_ok=True)
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H = 1080, 1920
NAVY, LB, RED, WHITE = (23, 64, 104), (39, 164, 209), (214, 64, 58), (255, 255, 255)
F = lambda s: ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
TR = json.load(open(WK + 'transcript.json'))
CP = 'copy_9D05878F-E07A-477A-A6DC-5AF51B1B6963'

def wrap(d, s, f, width):
    out, cur = [], ''
    for w in s.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f, direction='rtl') <= width or not cur: cur = t
        else: out.append(cur); cur = w
    return out + [cur]

N = [0]
def save(im):
    N[0] += 1; p = WK + f'png/{N[0]:03d}.png'; im.save(p); return p

def card(text, y=560, size=92, color=NAVY, accent=None):
    """Explainer text: white letters on navy boxes, one box per line."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size)
    lines = wrap(d, text, f, W - 200)
    lh = int(size * 1.32)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f, direction='rtl'); yy = y + i * lh
        bx = (W - tw) / 2 - 30
        d.rectangle((bx, yy, bx + tw + 60, yy + lh - 8), fill=(accent if (accent and i == 0) else color) + (240,))
        d.text((W / 2, yy + lh / 2 - 4), ln, font=f, fill=WHITE, anchor='mm', direction='rtl')
    return save(im)

def sub(text, y=1430, size=64):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size)
    for i, ln in enumerate(wrap(d, text, f, W - 140)):
        d.text((W / 2, y + i * int(size * 1.2)), ln, font=f, fill=WHITE, anchor='mm', direction='rtl',
               stroke_width=7, stroke_fill=(0, 0, 0))
    return save(im)

def chunks(name, t0, t1, maxc=24, override=None):
    """Subtitle chunks (start, end, text) from word timings inside [t0, t1], relative to t0."""
    ws = [w for s in TR[name] for w in s['w'] if t0 - .05 <= w[0] < t1]
    out, cur = [], []
    for w in ws:
        txt = ' '.join(x[2].strip() for x in cur + [w])
        if cur and (len(txt) > maxc or cur[-1][2].strip()[-1:] in ',.?'):
            out.append(cur); cur = [w]
        else: cur.append(w)
    if cur: out.append(cur)
    res = []
    for i, c in enumerate(out):
        a = c[0][0] - t0; b = (out[i + 1][0][0] - t0) if i + 1 < len(out) else min(c[-1][1] + .4, t1) - t0
        txt = ' '.join(x[2].strip() for x in c).rstrip('.,')
        if override: txt = override.get(txt, txt)
        res.append((max(a, 0), b, txt))
    return res

# (file, in, out, crop centre x for 16:9 sources or None, [overlays (start, end, png)])
SEG = []
def seg(f, a, b, cx=None, ov=(), subs=None, fixes=None):
    o = list(ov)
    if subs:
        for s, e, t in chunks(subs, a, b, override=fixes): o.append((s, e, sub(t)))
    SEG.append((f, a, b, cx, o))

seg('IMG_3576.MOV', 23.8, 29.2, ov=[(0, 9, card('מצב חירום', y=470, size=150, color=RED)),
                                    (1.2, 9, card('עשרות רכבי ביטחון מיהודה ושומרון', y=720))])
seg('IMG_3502.MOV', 0, 3.4, ov=[(0, 9, card('חסמו את הכביש בין הכנסת למשרד הפנים', y=620))])
seg('IMG_3506.MOV', 0, 2.6, ov=[(0, 9, card('תקציבי הביטחון לשנת 2026 טרם הועברו', y=620))])
seg('IMG_3537.MOV', 10.1, 18.7, subs='IMG_3537', fixes={'לידי האויב שנטע מסביבנו': 'לידי האויב'})
seg('IMG_3546.MOV', 0, 4.3, ov=[(0, 9, card('אם הממשלה לא תעביר מיידית את תקציבי הביטחון', y=520)),
                               (1.4, 9, card('בשבוע הבא ייסגרו מוקדי החירום ביו״ש', y=900, color=RED))])
seg(CP + '.mov', 0, 10.8, cx=1054, subs=CP)
seg('IMG_3515.MOV', 1.4, 9.7, cx=760, subs='IMG_3515')
seg('IMG_3515.MOV', 19.8, 23.1, cx=760, subs='IMG_3515')
seg('IMG_3507.MOV', 0, 3.6, ov=[(0, 9, card('רק השבוע התרחשו ביו״ש', y=600)),
                               (.6, 9, card('75 אירועי טרור', y=860, size=130, color=RED))])
seg('IMG_3518.MOV', 1.45, 8.95, cx=1000, subs='IMG_3518', fixes={"חבר 'ה, לא מדובר פה": "חבר'ה, לא מדובר פה", "חבר'ה, לא מדובר פה": "חבר'ה, לא מדובר פה"})
seg('IMG_3513.MOV', 5.2, 10.1, cx=1040, subs='IMG_3513')
seg('IMG_3536.MOV', 15.6, 19.0, subs='IMG_3536')
seg('IMG_3537.MOV', 28.6, 32.1, subs='IMG_3537')
seg('IMG_3576.MOV', 10.5, 14.6, ov=[(0, 9, card('אסור לחכות לרצח הבא', y=760, size=110))])

# top logo for the whole reel
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((int(LOGO.width * 110 / LOGO.height), 110), Image.LANCZOS)
top = Image.new('RGBA', (W, H)); td = ImageDraw.Draw(top)
for y in range(330): td.line((0, y, W, y), fill=(0, 0, 0, int(140 * (1 - y / 330) ** 1.6)))
top.alpha_composite(LOGO, ((W - LOGO.width) // 2, 70)); TOP = save(top)

def run(cmd): r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); assert r.returncode == 0, r.stderr[-1500:]

parts = []
for i, (f, a, b, cx, ov) in enumerate(SEG):
    d = b - a; p = WK + f'seg/{i:02d}.mp4'; parts.append(p)
    v = f'crop=608:1080:{cx - 304}:0,scale={W}:{H}' if cx else f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
    fl = [f'[0:v]{v},setsar=1,fps=30,eq=contrast=1.05:saturation=1.08[v0]']
    ins = ['-ss', str(a), '-t', str(d), '-i', SRC + f]
    for k, (s, e, png) in enumerate(ov):
        ins += ['-i', png]
        fl.append(f'[v{k}][{k + 1}:v]overlay=0:0:enable=\'between(t,{s:.2f},{min(e, d):.2f})\'[v{k + 1}]')
    ai = subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index,codec_name','-of','csv=p=0',SRC+f],capture_output=True,text=True).stdout.split()
    ai = [int(x.split(',')[0]) for x in ai if x.endswith('aac')][0]
    fl.append(f'[0:{ai}]aresample=48000,loudnorm=I=-15:TP=-1.5:LRA=11,afade=t=in:d=0.03,afade=t=out:st={d - .05:.2f}:d=0.05[a]')
    run(['ffmpeg', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', f'[v{len(ov)}]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
         '-ar', '48000', '-t', str(d), p])
    print('seg', i, f, round(d, 1))

open(WK + 'list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', WK + 'list.txt', '-i', TOP,
     '-filter_complex', '[0:v][1:v]overlay=0:0[v]', '-map', '[v]', '-map', '0:a',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
     '-movflags', '+faststart', OUT + 'yesha-protest-reel.mp4'])
print('done', OUT + 'yesha-protest-reel.mp4')
