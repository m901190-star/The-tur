"""RZ reel (1080x1920): farewell to Yossi Cohen after 5.5 years as faction secretary - a technical, temporary goodbye.
Client video as-is (src/v.mov), party logo top-right, opening title + closing card on the lower (table) area so no
text sits on faces. Smotrich's voice untouched: static gain only to -14 LUFS. Emotional Splice orchestral bed underneath, swelling on the closing card."""
import os, subprocess, json, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'; SRC = HERE + '/src/v.mov'
W, H, FPS = 1080, 1920, 30
ACC, SEC, PANEL = (105, 180, 189), (80, 146, 153), (43, 81, 85)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def eo(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC]))
HOLD = 2.5; TOTAL = DUR + HOLD
LOGO = Image.open(KIT + '/clients/hatzionut-hadatit/logo.png').convert('RGBA'); LOGO = LOGO.crop(LOGO.getbbox())
LOGO = LOGO.resize((210, int(LOGO.height * 210 / LOGO.width)), Image.LANCZOS)
SHADE = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(SHADE)
for y in range(H): sd.line((0, y, W, y), fill=PANEL + (int(235 * min(1, max(0, (y - 1150) / 520)) ** 1.3),))
def txt(t, s, fill):
    f = F(s); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); bb = d0.textbbox((0, 0), t, font=f, anchor='ls', direction='rtl')
    im = Image.new('RGBA', (bb[2] - bb[0] + 60, bb[3] - bb[1] + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((im.width - 30, 30 - bb[1]), t, font=f, fill=(0, 0, 0, 255), anchor='rs', direction='rtl')
    a = im.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .6)); g = Image.new('RGBA', im.size, (0, 0, 0, 0)); g.putalpha(a)
    ImageDraw.Draw(g).text((im.width - 30, 30 - bb[1]), t, font=f, fill=fill, anchor='rs', direction='rtl'); return g
def pill(t, s, bg, fg='white'):
    f = F(s); d0 = ImageDraw.Draw(Image.new('L', (1, 1))); tw = d0.textlength(t, font=f, direction='rtl')
    i = Image.new('RGBA', (int(tw + 80), int(s * 1.6)), (0, 0, 0, 0)); d = ImageDraw.Draw(i)
    d.rounded_rectangle((0, 0, i.width - 1, i.height - 1), 14, fill=bg + (255,))
    d.text((i.width // 2, i.height // 2 + 3), t, font=f, fill=fg, anchor='mm', direction='rtl'); return i
# opening
O1 = txt('תודה יוסי', 140, (255, 255, 255)); O2 = pill('5.5 שנים כמזכיר הסיעה', 56, SEC)
# closing
C1 = txt('בהצלחה יוסי', 130, (255, 255, 255)); C2 = pill('ולהתראות בקרוב', 60, ACC, PANEL)
def fade(i, e): g = i.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e))); return g
def block(im, items, t0, t1, gt):
    if not (t0 <= gt <= t1 + .01): return
    out = 1 - eo((gt - (t1 - .5)) / .5)
    for k, (img, y) in enumerate(items):
        e = eo((gt - t0 - .25 * k) / .55) * out; im.alpha_composite(fade(img, e), ((W - img.width) // 2, y + int((1 - e) * 36)))
def sh(gt, a, b): return min(eo((gt - a) / .5), 1 - eo((gt - (b - .5)) / .5)) if a <= gt <= b else 0
CL0 = DUR - 3.5
PREV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]
MIX_ONLY = os.environ.get('MIX_ONLY')
OUT = HERE + '/rz-yossi-cohen-farewell.mp4'; VS = HERE + '/v-silent.mp4'
if MIX_ONLY: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', OUT, '-an', '-c:v', 'copy', VS], check=True)
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    if not PREV:
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', HERE + '/v-silent.mp4'], stdin=subprocess.PIPE)
    n = int(round(TOTAL * FPS)); last = None
    for i in range(n):
        gt = i / FPS
        b = p.stdout.read(W * H * 3) if last is None or gt < DUR else b''
        if len(b) == W * H * 3: last = Image.frombytes('RGB', (W, H), b)
        if PREV and not any(abs(gt - q) < .02 for q in PREV): continue
        im = last.convert('RGBA')
        s = max(sh(gt, .2, 5.0), sh(gt, CL0, TOTAL + 1))
        if s: im.alpha_composite(fade(SHADE, s))
        block(im, [(O1, 1400), (O2, 1580)], .4, 5.0, gt)
        block(im, [(C1, 1400), (C2, 1575)], CL0 + .2, TOTAL + 1, gt)
        im.alpha_composite(LOGO, (W - LOGO.width - 60, 70))
        if gt < .3: im = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), im, gt / .3)
        if gt > TOTAL - .5: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (gt - (TOTAL - .5)) / .5)
        if PREV: im.convert('RGB').resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{gt:05.1f}.jpg'); continue
        enc.stdin.write(im.convert('RGB').tobytes())
    p.stdout.close()
    if PREV: raise SystemExit
    enc.stdin.close(); enc.wait()
m = subprocess.run(['ffmpeg', '-i', SRC, '-af', 'loudnorm=print_format=json', '-vn', '-f', 'null', '-'], capture_output=True, text=True).stderr
I = float(json.loads(re.search(r'\{[^{}]*"input_i"[^{}]*\}', m).group(0))['input_i']); g = -14 - I
MUS = HERE + '/music/when_we_were_kids.wav'  # Splice: When_We_Were_Kids_80_Gmaj_PL (Prime Loops)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VS, '-i', SRC, '-i', MUS, '-i', MUS, '-filter_complex',
                f'[1:a]volume={g:.2f}dB,apad,atrim=0:{TOTAL},afade=t=out:st={DUR - 1.2}:d=1.2[v];'
                f'[2:a]aformat=sample_rates=48000:channel_layouts=stereo[m1];[3:a]aformat=sample_rates=48000:channel_layouts=stereo[m2];'
                f'[m1][m2]acrossfade=d=3[mm];[mm]atrim=0:{TOTAL},afade=t=in:d=1.5,afade=t=out:st={TOTAL - 2.5}:d=2.5,'
                f"volume='if(lt(t,{CL0}),0.30,0.30+0.40*min(1,(t-{CL0})/1.5))':eval=frame[m];"
                '[v][m]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false[a]',
                '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                OUT], check=True)
os.remove(HERE + '/v-silent.mp4'); print('done', TOTAL, 'gain', round(g, 2))
