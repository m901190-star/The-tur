"""Reel: Smotrich's selfie call to this week's Saturday-night protest (Begin, Tel Aviv, 20:30).
Same design as last week's reel (../2026-12-reel-protest-speech): slanted kinetic bar-stack, docked mini tag, takeover end card,
same music (Splice Moving Mountains loop, ../2026-12-reel-protest-speech/work/music3.wav), same voice chain as last week.
B-roll: last week's 26.12 Begin rally atmosphere (client's Drive footage, yellow/green flag clips already removed), audio unused."""
import os, sys, shutil, subprocess, math
NOMUS = '--no-music' in sys.argv
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
SRC = HERE + '/src/selfie.mp4'; RALLY = HERE + '/../2026-12-rally-tlv-atmosphere/out/rally-26-12-atmosphere.mp4'; MUS = HERE + '/../2026-12-reel-protest-speech/work/music3.wav'
W, H, FPS = 1080, 1920, 30; DUR = 36.6
NIGHT, DEEP, TEAL, LT, PALE = (10, 26, 30), (43, 81, 85), (80, 146, 153), (105, 180, 189), (173, 213, 217)
def F(s): return ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
BROLL = [(17.70, 22.30, 2.0), (25.50, 29.60, 20.0), (29.60, 31.60, 0.0)]   # faces in the crowd / hugs / flags (client: less of Smotrich's back)
T_IN, T_OUT, T_END = 14.2, 19.6, 32.2
def clamp(x): return max(0., min(1., x))
def out_back(t): t = clamp(t); c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def out_cubic(t): t = clamp(t); return 1 - (1 - t) ** 3
def in_cubic(t): t = clamp(t); return t ** 3
BARS = [('מוצאי שבת', 96, TEAL, 'white'), ('20:30', 210, 'white', NIGHT), ('בגין, תל אביב', 88, NIGHT, 'white')]
_cache = {}
def bar_img(s, size, bg, fg):
    k = (s, size)
    if k not in _cache:
        f = F(size); d = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d.textlength(s, font=f, direction='rtl')
        bb = f.getbbox('אב20:', direction='rtl'); th = bb[3] - bb[1]; ph, pv = int(size * .42), int(size * .2)
        im = Image.new('RGBA', (int(tw + 2 * ph), int(th + 2 * pv)), bg if isinstance(bg, tuple) and len(bg) == 4 else (bg if bg != 'white' else (255, 255, 255)) + (255,) if bg != 'white' else (255, 255, 255, 255))
        ImageDraw.Draw(im).text((im.width / 2, im.height / 2 + size * .04), s, font=f, fill=fg, anchor='mm', direction='rtl')
        _cache[k] = im
    return _cache[k]
def shear(im, k=.2):
    w2 = im.width + int(im.height * k)
    return im.transform((w2, im.height), Image.AFFINE, (1, k, -im.height * k, 0, 1, 0), resample=Image.BICUBIC)
def stack(canvas, t0, t, R, Y, sc, align='right', gap=0):
    """bars slide in from the right edge, staggered; R = right edge (or centre for align='center')"""
    y = Y
    for i, (s, size, bg, fg) in enumerate(BARS):
        b = shear(bar_img(s, int(size * sc), bg, fg))
        p = out_back((t - t0 - i * .09) / .45)
        if p <= 0: y += b.height + gap; continue
        x_target = R - b.width if align == 'right' else R - b.width / 2
        x = x_target + (1 - p) * (W - x_target + 40)
        sh = Image.new('RGBA', b.size, (0, 0, 0, 0)); sh.putalpha(b.split()[-1].point(lambda v: v * .5))
        canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)), (int(x) + 8, int(y) + 14)); canvas.alpha_composite(b, (int(x), int(y)))
        y += b.height + gap
def frame(t):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if 0.4 <= t < T_IN:                                          # client: small tag from the start too
        stack(im, 0.4, t, W - 40, 1430, .5)
    if T_IN <= t < T_OUT + .5:                                    # intro kinetic stack
        if t < T_OUT: stack(im, T_IN, t, W - 50, 1180, 1.0)
        else:
            q = in_cubic((t - T_OUT) / .4); tmp = Image.new('RGBA', (W, H)); stack(tmp, -9, 9, W - 50, 1180, 1.0)
            im.alpha_composite(tmp, (int(q * 900), 0))
    if T_OUT + .3 <= t < T_END:                                  # docked mini tag
        stack(im, T_OUT + .3, t, W - 40, 1430, .5)
    if t >= T_END:                                               # takeover end card
        a = out_cubic((t - T_END) / .5)
        g = Image.new('RGBA', (W, H)); gd = ImageDraw.Draw(g)
        for yy in range(900, H, 8): gd.rectangle((0, yy, W, yy + 8), fill=NIGHT + (int(a * 235 * clamp((yy - 900) / 450)),))
        im.alpha_composite(g)
        d = ImageDraw.Draw(im); p = out_cubic((t - T_END - .1) / .5)
        d.text((W / 2, 1080 + (1 - p) * 60), 'נתראה שם', font=F(120), fill=(255, 255, 255, int(255 * p)), anchor='ma', direction='rtl')
        lw = 300 * out_cubic((t - T_END - .35) / .5); d.rectangle((W / 2 - lw / 2, 1225, W / 2 + lw / 2, 1233), fill=LT)
        stack(im, T_END + .45, t, W / 2, 1275, .92, align='center')
    return im
# render the title layer as a PNG sequence (identical frames are hard-linked)
seq = HERE + '/work/titles'; shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)
N = int(round(DUR * FPS)); last_key = None; last_path = None
def key(t):
    if T_IN + 1.2 <= t < T_OUT: return 'hold'
    if T_OUT + 1.2 <= t < T_END: return 'dock'
    if t >= T_END + 1.8: return 'end'
    if 1.6 <= t < T_IN: return 'dock0'
    if t < 0.4: return 'empty'
    return None
for n in range(N):
    t = n / FPS; k = key(t); p = f'{seq}/{n:05d}.png'
    if k is not None and k == last_key: os.link(last_path, p); continue
    frame(t).save(p, compress_level=1); last_key, last_path = k, p
print('titles rendered')
ins = ['-i', SRC]
for a, b, s in BROLL: ins += ['-ss', f'{s:.2f}', '-t', f'{b - a:.2f}', '-i', RALLY]
nb = len(BROLL); iT, iM = nb + 1, nb + 2
ins += ['-framerate', str(FPS), '-i', f'{seq}/%05d.png', '-i', MUS]
fc = [f'[0:v]scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.06,unsharp=5:5:0.5,setsar=1,fps={FPS},tpad=stop_mode=clone:stop_duration=3[v0]']
cur = 'v0'
for i, (a, b, s) in enumerate(BROLL, 1):
    fc.append(f'[{i}:v]scale={W}:{H},setsar=1,fps={FPS},setpts=PTS-STARTPTS+{a}/TB[b{i}]')
    fc.append(f"[{cur}][b{i}]overlay=0:0:eof_action=pass:enable='between(t,{a},{b})'[o{i}]"); cur = f'o{i}'
fc.append(f'[{cur}][{iT}:v]overlay=0:0,format=yuv420p[v]')
fc.append('[0:a]aresample=48000,loudnorm=I=-15:TP=-2:LRA=11,apad[vo]')   # client: original voice, loudnorm only (no noise reduction)
bx = '+'.join(f'between(t,{a},{b})' for a, b, s in BROLL)
fc.append(f"[{iM}:a]loudnorm=I=-16:TP=-2,lowpass=f=5000,equalizer=f=2800:t=q:w=1.2:g=-5,volume='0.07+0.04*({bx})+0.08*gte(t,{T_END})':eval=frame,afade=t=in:d=0.6[mu]")
if NOMUS: fc[-1] = f'[{iM}:a]anullsink'; fc.append('[vo]loudnorm=I=-14:TP=-1.5:LRA=11[a]')
else: fc.append('[vo][mu]amix=inputs=2:duration=longest:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
out = HERE + ('/out/smotrich-protest-call-2-no-music.mp4' if NOMUS else '/out/smotrich-protest-call-2.mp4')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', f'{DUR}',
                '-c:v', 'libx264', '-crf', '20', '-maxrate', '10M', '-bufsize', '20M', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', out], check=True)
print('ok', out)
