"""Yesha Council protest reel (17.12.2026): security vehicles block the road between the Knesset and the Interior Ministry.
No narration. Speakers keep their own voice; b-roll is muted (no crowd chatter) and carries the music bed (Splice: Called Out, Audio Imperia)
(Splice: ESM Cinematic Underscore 'Hazard', ducked under speech). Explainer text sits low so it does not hide the picture.
No speech subtitles (the client writes them). Speaker titles from SPEAKERS. No '!'. White logo, Haim font."""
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

def card(text, y=1300, size=92, color=NAVY, accent=None):
    """Explainer text: white letters on navy boxes, one box per line."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F(size)
    lines = text.split('|') if '|' in text else wrap(d, text, f, W - 200)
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

def title(name, role, y=1420):
    """Lower third: name on white, role on navy below it, right-aligned (RTL)."""
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); R = W - 60
    f1, f2 = F(74), F(48)
    w1 = d.textlength(name, font=f1, direction='rtl'); w2 = d.textlength(role, font=f2, direction='rtl')
    d.rectangle((R - w1 - 50, y, R, y + 104), fill=WHITE + (245,))
    d.text((R - 25, y + 52), name, font=f1, fill=NAVY, anchor='rm', direction='rtl')
    d.rectangle((R - w2 - 40, y + 104, R, y + 176), fill=NAVY + (245,))
    d.text((R - 20, y + 140), role, font=f2, fill=WHITE, anchor='rm', direction='rtl')
    return save(im)

# who speaks in which clip (client to confirm); clips without an entry get no title yet
SPEAKERS = {
    CP: ('ישראל גנץ', 'ראש מועצת בנימין ויו״ר מועצת יש״ע'),
    'IMG_3537': ('ירון רוזנטל', 'ראש המועצה האזורית גוש עציון'),
    'IMG_3515': ('ישראל ברמסון', 'ראש המועצה המקומית קריית ארבע'),
    'IMG_3518': ('יאיר שטבון', 'ראש עיריית אריאל'),
    'IMG_3513': ('אלירם אזולאי', 'ראש המועצה האזורית הר חברון'),
    'IMG_3536': ('אלירם אזולאי', 'ראש המועצה האזורית הר חברון'),
}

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
BRIDGE = os.environ.get('BRIDGE', 'ומה עם הביטחון|של היהודים|ביהודה ושומרון?')
def seg(f, a, b, cx=None, ov=(), subs=None, fixes=None, amb=False):
    o = list(ov)
    if subs and subs in SPEAKERS: o.append((0, 9, title(*SPEAKERS[subs])))
    SEG.append((f, a, b, cx, o, 'amb' if amb else bool(subs)))

seg('IMG_3576.MOV', 18.6, 26.0, amb=True, ov=[(0, 2.2, card(BRIDGE, y=1240, size=92)),
                                    (2.2, 9, card('מצב חירום', y=1150, size=150, color=RED)),
                                    (3.4, 9, card('עשרות רכבי ביטחון מיהודה ושומרון', y=1380))])
seg('IMG_3502.MOV', 0, 3.4, ov=[(0, 9, card('חסמו את הכביש בין הכנסת למשרד הפנים', y=1300))])
seg('IMG_3506.MOV', 0, 2.6, ov=[(0, 9, card('תקציבי הביטחון לשנת 2026 טרם הועברו', y=1300))])
seg('IMG_3537.MOV', 10.5, 15.75, subs='IMG_3537')
seg('IMG_3537.MOV', 16.2, 18.7, subs='IMG_3537')
seg('IMG_3546.MOV', 0, 4.3, ov=[(0, 9, card('אם הממשלה לא תעביר מיידית את תקציבי הביטחון', y=1060)),
                               (1.4, 9, card('בשבוע הבא ייסגרו מוקדי הביטחון ביו״ש', y=1440, color=RED))])
seg(CP + '.mov', 0, 10.8, cx=1054, subs=CP)
seg('IMG_3575.MOV', 2.0, 7.0, amb=True)  # security vehicles, sirens only
seg('IMG_3515.MOV', 2.15, 6.55, cx=760, subs='IMG_3515')
seg('IMG_3515.MOV', 6.9, 9.7, cx=760, subs='IMG_3515')
seg('IMG_3515.MOV', 19.8, 23.1, cx=760, subs='IMG_3515')
seg('IMG_3507.MOV', 0, 3.6, ov=[(0, 9, card('רק השבוע התרחשו ביו״ש', y=1180)),
                               (.6, 9, card('75 אירועי טרור', y=1440, size=130, color=RED))])
seg('IMG_3518.MOV', 1.95, 8.95, cx=1000, subs='IMG_3518', fixes={"חבר 'ה, לא מדובר פה": "חבר'ה, לא מדובר פה", "חבר'ה, לא מדובר פה": "חבר'ה, לא מדובר פה"})
seg('IMG_3513.MOV', 5.2, 10.1, cx=1040, subs='IMG_3513')
seg('IMG_3536.MOV', 16.1, 19.0, subs='IMG_3536')
seg('IMG_3537.MOV', 28.8, 32.1, subs='IMG_3537')
seg('IMG_3576.MOV', 10.5, 14.6, amb=True, ov=[(0, 9, card('אסור לחכות לרצח הבא', y=1380, size=110))])

# top logo for the whole reel
LOGO = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((int(LOGO.width * 110 / LOGO.height), 110), Image.LANCZOS)
top = Image.new('RGBA', (W, H)); td = ImageDraw.Draw(top)
for y in range(330): td.line((0, y, W, y), fill=(0, 0, 0, int(140 * (1 - y / 330) ** 1.6)))
top.alpha_composite(LOGO, ((W - LOGO.width) // 2, 70)); TOP = save(top)

def run(cmd): r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True); assert r.returncode == 0, r.stderr[-1500:]

# hook: opening of the Ben-Gurion reel (flags, "אני יהודי תחילה, ורק אחר כך ישראלי"), its captions + speaker tag
BG = KIT + '/yesha/2026-12-reel-ben-gurion-jew-first/'; BGT = BG + 'src/tmp/'; HOOK_D = 4.9
HOOK = WK + 'seg/hook.mp4'
run(['ffmpeg', '-y', '-i', BGT + 's00.mp4', '-i', BGT + 's01.mp4', '-ss', '1.2', '-i', BG + 'ben-gurion-voice.m4a',
     '-i', BGT + 'cap0.png', '-i', BGT + 'cap1.png', '-i', BGT + 'who.png', '-i', BGT + 'arch_note.png',
     '-filter_complex', '[0:v][1:v]concat=n=2:v=1[c];'
     "[c][3:v]overlay=0:0:enable='between(t,0.05,2.05)'[o1];[o1][4:v]overlay=0:0:enable='between(t,2.05,4.6)'[o2];"
     "[o2][5:v]overlay=0:0[o3];[o3][6:v]overlay=0:0,fps=30,format=yuv420p[v];"
     f'[2:a]afade=t=in:d=0.02,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{HOOK_D},afade=t=out:st={HOOK_D - 0.15}:d=0.15[a]',
     '-map', '[v]', '-map', '[a]', '-t', str(HOOK_D), '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p',
     '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', HOOK])
parts = [HOOK]
for i, (f, a, b, cx, ov, voice) in enumerate(SEG):
    d = b - a; p = WK + f'seg/{i:02d}.mp4'; parts.append(p)
    v = f'crop=608:1080:{cx - 304}:0,scale={W}:{H}' if cx else f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
    fl = [f'[0:v]{v},setsar=1,fps=30,eq=contrast=1.05:saturation=1.08[v0]']
    ins = ['-ss', str(a), '-t', str(d), '-i', SRC + f]
    for k, (s, e, png) in enumerate(ov):
        ins += ['-i', png]
        fl.append(f'[v{k}][{k + 1}:v]overlay=0:0:enable=\'between(t,{s:.2f},{min(e, d):.2f})\'[v{k + 1}]')
    ai = subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index,codec_name','-of','csv=p=0',SRC+f],capture_output=True,text=True).stdout.split()
    ai = [int(x.split(',')[0]) for x in ai if x.endswith('aac')][0]
    fl.append(f'[0:{ai}]aresample=48000,highpass=f=90,{'' if voice == 'amb' else 'afftdn=nr=10,'}loudnorm=I={-21 if voice == 'amb' else -15}:TP=-1.5:LRA=11,volume={1 if voice else 0},afade=t=in:d=0.03,afade=t=out:st={d - .05:.2f}:d=0.05[a]')
    run(['ffmpeg', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', f'[v{len(ov)}]', '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
         '-ar', '48000', '-t', str(d), p])
    print('seg', i, f, round(d, 1))

open(WK + 'list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
TOT = sum(b - a for _, a, b, *_ in SEG) + HOOK_D
run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', WK + 'list.txt', '-i', TOP, '-stream_loop', '-1', '-i', WK + 'music2.wav',
     '-filter_complex', '[0:v][1:v]overlay=0:0[v];[0:a]asplit=2[vo][key];'
     f'[2:a]atrim=0:{TOT - HOOK_D:.2f},volume=0.75,afade=t=in:d=0.3,afade=t=out:st={TOT - HOOK_D - 2.5:.2f}:d=2.5,adelay={int(HOOK_D * 1000)}:all=1,apad,atrim=0:{TOT:.2f}[mus];'  # music kicks in after the Ben-Gurion hook
     '[mus][key]sidechaincompress=threshold=0.02:ratio=12:attack=40:release=500:makeup=1[duck];'
     '[vo][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]', '-map', '[v]', '-map', '[a]',
     '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
     '-movflags', '+faststart', OUT + 'yesha-protest-reel.mp4'])
print('done', OUT + 'yesha-protest-reel.mp4')
