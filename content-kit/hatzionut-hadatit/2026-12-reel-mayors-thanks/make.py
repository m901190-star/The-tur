"""Reel: Judea & Samaria local-authority heads thank Smotrich (and Orit Strook) — event footage from the client (Drive, 27.12.2026).
Vertical 1080x1920. Each head says complete sentences only (word-timestamped cuts, never mid-sentence). B-roll from the event as
intro, cutaways and outro. Music: Splice loops (piano theme Dmaj 90bpm + tremolo strings texture + orchestral percussion).
Titles per head: TITLES dict (name, role) — filled once the client supplies the names (we don't identify people by face)."""
import os, subprocess, json, re, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); S = HERE + '/src/'; WK = HERE + '/work/'
FD = HERE + '/../../fonts/'
W, H, FPS = 1080, 1920, 30
NIGHT, DEEP, TEAL, LT, PALE, ICE, RED = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217), (234, 242, 243), (200, 32, 40)
NOMUSIC = '--no-music' in sys.argv

INTRO = [('4371', 0.0, 3.30)]
HOOK = ('4385', 16.55, 18.98)   # teaser after the handshake: איזה מזל שיש לנו משוגעים כמוך. (said by Ganz at the end)
TDUR = 5.5                      # title on screen (s)                               # hook: Smotrich's handshake/embrace in the audience (no hug clip in the folder)
HEADS = [  # clip, in, out  — sentence-complete
  ('4367', 0.40, 13.55),   # זה הזמן להגיד תודה רבה לבצלאל, לאורית ... בשם תושבי יהודה ושומרון, תודה.
  ('4362', 2.20, 14.72),   # תודה גדולה לבצלאל סמוטריץ' ולמפלגת הציונות הדתית ... בארץ ישראל.
  ('4364', 0.00, 8.12),    # תודה לבצלאל ולאורית על קדנציה מופלאה ... תודה רבה לכם.
  ('4370', 1.50, 17.22),   # בשם תושבי קדומים ... שנות דור קדימה. לא היה דבר כזה מאז הקמת המדינה.
  ('4365', 0.00, 9.80),    # תודה על מהפכה גדולה ... צפון השומרון לתיקון ההתנתקות.
  ('4366', 14.80, 22.00),  # אתם עשיתם את הבלתי-ייאמן ... בתולדות המדינה.
  ('4369', 1.90, 16.45),   # עיר האבות מודה ומוקירה ... להרחבת העיר, לביסוסה, להרחבתה.
  ('4363', 1.00, 18.55),   # בצלאל סמוטריץ', אורית סטרוק וכל הצוות ... למקום אחר לגמרי.
  ('4361', 21.75, 25.75),  # הצלחה רבה ותודה על כל מה שעשיתם לקרני שומרון ולהתיישבות כולה.
  ('4368', 21.80, 30.30),  # אז אנחנו רוצים להגיד לכם תודה ענקית בשם תושבי אריאל ... ברור לנו שאתם עוד תחזרו.
  ('4385', 6.45, 19.90),   # (from the stage) אם לפני עשר שנים ... איזה מזל שיש לנו משוגעים כמוך. תודה.
]
OUTRO = [('4386', 0.0, 3.25)]                               # Smotrich & Strook applauding (video only, no photos per client)
# cutaways over a head's audio: (head clip, at clip-time, length, source, source-in)   — never during the title (first 3.6 s)
CUTS = [('4367', 5.8, 3.0, '4372', 2.4), ('4362', 8.3, 2.8, '4374', 0.3), ('4370', 14.5, 2.7, '4391', 0.2),
        ('4363', 6.6, 3.6, '4373', 0.4)]   # event video only (client: no photos)
PHOTO_CX = {'IMG_4377': .50, 'IMG_4383': .40, 'IMG_4387': .55, 'IMG_4384': .45}
TITLES = {   # names/roles from the client (28.12)
  '4367': ('ישראל גנץ', 'יו״ר מועצת יש״ע היוצא וראש מועצת בנימין'),
  '4362': ('גיא יפרח', 'ראש עיריית מעלה אדומים'),
  '4364': ('אור פירון', 'ראש מועצת אורנית'),
  '4370': ('עוזיאל ותיק', 'ראש מועצת קדומים'),
  '4365': ('יוסי דגן', 'ראש מועצת שומרון'),
  '4366': ('שי אלון', 'יו״ר מועצת יש״ע הנכנס וראש מועצת בית אל'),
  '4369': ('ישראל ברמסון', 'ראש מועצת קריית ארבע'),
  '4363': ('דובי שפלר', 'ראש מועצת אפרת'),   # name from Efrat council protocol 9.6.2026 — client to confirm
  '4361': ('יהונתן קוזניץ', 'ראש מועצת קרני שומרון'),
  '4368': ('יאיר שטבון', 'ראש עיריית אריאל'),
  '4385': ('ישראל גנץ', 'יו״ר מועצת יש״ע היוצא וראש מועצת בנימין'),
}

def run(a): subprocess.run(a, check=True)
import wave, numpy as np
def tight(c, a, b, pre=0.05, post=0.14, gap=0.40, keep=0.16):
    """Speech-only sub-ranges inside [a,b]: drop dead air before/after and shrink pauses >gap to `keep` (never cuts inside words)."""
    w = wave.open(WK + f'IMG_{c}.wav'); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    if w.getnchannels() == 2: x = x.reshape(-1, 2).mean(1)
    h = sr // 100; seg = x[int(a * sr):int(b * sr)]; n = len(seg) // h
    db = 20 * np.log10(np.sqrt((seg[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-3)
    loud = db > np.percentile(db, 90) - 13
    idx = np.where(loud)[0]; runs = []; st = idx[0]; pv = idx[0]
    for i in idx[1:]:
        if (i - pv) / 100 > gap: runs.append((st, pv)); st = i
        pv = i
    runs.append((st, pv))
    out = []
    for k, (i, j) in enumerate(runs):
        s0 = a + i / 100 - (pre if k == 0 else keep / 2); e0 = a + (j + 1) / 100 + (post if k == len(runs) - 1 else keep / 2)
        out.append((max(a, s0), min(b, e0)))
    return out
def lufs(src, a, b):
    o = subprocess.run(['ffmpeg', '-nostats', '-ss', str(a), '-t', str(b - a), '-i', src, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
GRADE = 'eq=contrast=1.06:saturation=1.04,unsharp=5:5:0.4'
def vclip(src, a, d, out, audio=True, gain=0.0):
    vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},{GRADE},setsar=1,format=yuv420p'
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(a), '-t', str(d), '-i', src, '-vf', vf]
    if audio: cmd += ['-af', f'highpass=f=80,afftdn=nf=-30,volume={gain:.2f}dB,afade=t=in:d=0.04,afade=t=out:st={d - 0.06:.3f}:d=0.06', '-ar', '48000', '-ac', '2']
    else: cmd += ['-an']
    run(cmd + ['-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-c:a', 'aac', '-b:a', '256k', out])
def photo(name, d, out, zoom_in=True):
    im = Image.open(WK + name + '.jpg'); cw = round(im.height * W / H); cx = int(im.width * PHOTO_CX.get(name, .5))
    x0 = min(max(0, cx - cw // 2), im.width - cw); im.crop((x0, 0, x0 + cw, im.height)).resize((1296, 2304), Image.LANCZOS).save(WK + name + '_v.png')
    n = round(d * FPS); z = f"'1+0.08*on/{n}'" if zoom_in else f"'1.08-0.08*on/{n}'"
    run(['ffmpeg', '-loglevel', 'error', '-y', '-loop', '1', '-i', WK + name + '_v.png', '-vf',
         f"zoompan=z={z}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps={FPS},{GRADE},setsar=1,format=yuv420p",
         '-t', f'{d}', '-an', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', out])

def title_png(name, role, out):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    fN = ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', 66, layout_engine=ImageFont.Layout.RAQM)
    fR = ImageFont.truetype(FD + 'NotoSansHebrew-VF.ttf', 38, layout_engine=ImageFont.Layout.RAQM)
    try: fR.set_variation_by_axes([600])
    except Exception: pass
    R, y = W - 70, 1380
    nw = d.textlength(name, font=fN, direction='rtl'); rw = d.textlength(role, font=fR, direction='rtl')
    d.polygon([(R - nw - 60, y), (R + 20, y), (R + 6, y + 96), (R - nw - 74, y + 96)], fill=TEAL + (245,))
    d.text((R - 14, y + 50), name, font=fN, fill='white', anchor='rm', direction='rtl')
    d.rectangle((R - rw - 30, y + 106, R + 6, y + 166), fill=NIGHT + (235,))
    d.text((R - 12, y + 137), role, font=fR, fill=ICE, anchor='rm', direction='rtl')
    d.rectangle((R + 6 - 8, y + 106, R + 6, y + 166), fill=RED)
    im.save(out)

os.makedirs(WK + 'seg', exist_ok=True); os.makedirs(HERE + '/out', exist_ok=True)
parts, t, heads_t = [], 0.0, {}
for c, a, b in INTRO:
    p = WK + f'seg/i_{c}.mp4'; vclip(S + f'IMG_{c}.MOV', a, b - a, p, audio=False); parts.append((p, b - a, False)); t += b - a
c, a, b = HOOK; g = -16.0 - lufs(S + f'IMG_{c}.MOV', a, b)
for k, (x0, x1) in enumerate(tight(c, a, b)):
    p = WK + f'seg/k_{k}.mp4'; vclip(S + f'IMG_{c}.MOV', x0, x1 - x0, p, gain=g); parts.append((p, x1 - x0, True)); t += x1 - x0
HEADMAP = {}   # clip -> list of (src_in, src_out, out_t) to map cutaway clip-times
for c, a, b in HEADS:
    g = -16.0 - lufs(S + f'IMG_{c}.MOV', a, b); heads_t[c] = (t, a); HEADMAP[c] = []
    for k, (x0, x1) in enumerate(tight(c, a, b)):
        p = WK + f'seg/h_{c}_{k}.mp4'; vclip(S + f'IMG_{c}.MOV', x0, x1 - x0, p, gain=g); parts.append((p, x1 - x0, True)); HEADMAP[c].append((x0, x1, t)); t += x1 - x0
for c, a, b in OUTRO:
    p = WK + f'seg/o_{c}.mp4'; vclip(S + f'IMG_{c}.MOV', a, b - a, p, audio=False); parts.append((p, b - a, False)); t += b - a
T = t
# cutaway clips
cuts = []
for k, (c, at, d, src, si) in enumerate(CUTS):
    p = WK + f'seg/c{k}.mp4'
    if src.startswith('IMG_'): photo(src, d, p, zoom_in=k % 2 == 0)
    else: vclip(S + f'IMG_{src}.MOV', si, d, p, audio=False)
    for x0, x1, tt in HEADMAP[c]:
        if x0 <= at < x1: st = tt + at - x0; break
    else: st = HEADMAP[c][-1][2]
    st = max(st, heads_t[c][0] + TDUR + 0.15)
    hend = HEADMAP[c][-1][2] + HEADMAP[c][-1][1] - HEADMAP[c][-1][0]
    if st + d > hend - 0.3: st = hend - 0.3 - d
    if st < heads_t[c][0] + TDUR + 0.15: continue   # no room after the title
    cuts.append((p, st, d))
# music bed
mus = WK + 'music.wav'
if not NOMUSIC:
    sp = WK + 'splice/'
    run(['ffmpeg', '-loglevel', 'error', '-y', '-stream_loop', '-1', '-i', sp + 'piano.wav', '-stream_loop', '-1', '-i', sp + 'trem.wav', '-stream_loop', '-1', '-i', sp + 'perc.wav',
         '-filter_complex', f'[0:a]volume=0dB[p];[1:a]volume=-13dB,afade=t=in:d=3[s];[2:a]volume=-9dB,adelay=10667|10667,afade=t=in:st=10.6:d=2[d];'
         f'[p][s][d]amix=inputs=3:normalize=0,atrim=0:{T:.3f},afade=t=out:st={T - 3:.3f}:d=3,aresample=48000[m]', '-map', '[m]', '-ac', '2', mus])
# assemble
ins, fc = [], []
for i, (p, d, hasA) in enumerate(parts):
    ins += ['-i', p]
    fc.append(f'[{i}:v]setpts=PTS-STARTPTS[v{i}]')
    fc.append(f'[{i}:a]asetpts=PTS-STARTPTS[a{i}]' if hasA else f'anullsrc=r=48000:cl=stereo,atrim=0:{d:.3f}[a{i}]')
n = len(parts)
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[cv][va]')
cv = 'cv'
for k, (p, st, d) in enumerate(cuts):
    j = n + k; ins += ['-i', p]
    fc.append(f'[{j}:v]setpts=PTS-STARTPTS+{st:.3f}/TB[cw{k}];[{cv}][cw{k}]overlay=0:0:eof_action=pass:enable=\'between(t,{st:.3f},{st + d:.3f})\'[ov{k}]'); cv = f'ov{k}'
j = n + len(cuts)
for c, (name, role) in TITLES.items():
    tp = WK + f'title_{c}.png'; title_png(name, role, tp); t0 = heads_t[c][0] + 0.3
    hend = HEADMAP[c][-1][2] + HEADMAP[c][-1][1] - HEADMAP[c][-1][0]; td = min(TDUR, hend - t0 - 0.3)
    ins += ['-loop', '1', '-t', f'{T:.3f}', '-i', tp]
    fc.append(f"[{j}:v]format=rgba,fade=t=in:st={t0:.3f}:d=0.25:alpha=1,fade=t=out:st={t0 + td - 0.35:.3f}:d=0.35:alpha=1[tt{j}];[{cv}][tt{j}]overlay=0:0:enable='between(t,{t0:.3f},{t0 + td:.3f})'[tv{j}]"); cv = f'tv{j}'; j += 1
fc.append(f'[{cv}]fade=t=in:d=0.4,fade=t=out:st={T - 0.8:.3f}:d=0.8,format=yuv420p[v]')
if NOMUSIC:
    fc.append('[va]alimiter=limit=0.89[a]')
else:
    ins += ['-i', mus]
    # duck: loud in intro/outro, low under voices
    hs, he = sum(b - a for _, a, b in INTRO), T - sum(b - a for _, a, b in OUTRO)
    vol = f"if(lt(t,{hs - 0.5:.2f}),1,if(gt(t,{he:.2f}),1,0.2))"
    fc.append(f"[{j}:a]volume='{vol}':eval=frame[mb];[va][mb]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]")
out = HERE + ('/out/mayors-thanks-no-music.mp4' if NOMUSIC else '/out/mayors-thanks.mp4')
run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', f'{T:.3f}',
     '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
print('ok', out, round(T, 2)); json.dump({c: round(v[0], 2) for c, v in heads_t.items()}, open(WK + 'heads_t.json', 'w'))
