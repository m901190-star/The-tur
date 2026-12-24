"""Yesha IG stories (9:16): winter day on the farms - Ein Etzion farm (rain from the deck) and Avichai farm (wood stove).
Client's footage with its own sound (rain / crackling, static gain only). Hebrew sticker-style title + farm tag,
a small animated rain-cloud, white Yesha logo. No '!' (Yesha rule). usage: python3 make.py ein|avichai"""
import os, sys, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
HAIM = KIT + '/fonts/HaimClassicv2FM-Bold.ttf'
W, H, FPS = 1080, 1920, 30
NAVY, BLUE, LB = (23, 64, 104), (37, 102, 162), (39, 164, 209)
WARM = (255, 170, 70)
def F(s): return ImageFont.truetype(HAIM, s, layout_engine=ImageFont.Layout.RAQM)
def ease(t): t = max(0., min(1., t)); return 1 - (1 - t) ** 3
def back(t):  # small overshoot for a sticker 'pop'
    t = max(0., min(1., t)); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

WHICH = sys.argv[1] if len(sys.argv) > 1 else 'ein'
if WHICH == 'ein':
    SRC = HERE + '/src/ein-etzion.mov'; OUT = HERE + '/yesha-story-ein-etzion-winter.mp4'
    TAG = 'חוות עין עציון'; L1, L2 = 'יום חורפי', 'בחווה'; SUB = 'גשם, עננים ושקט של בוקר'; ACC = LB; ICON = 'rain'
    TY = 230
else:
    SRC = HERE + '/src/avichai.mov'; OUT = HERE + '/yesha-story-avichai-winter.mp4'
    TAG = 'חוות אביחי'; L1, L2 = 'בחוץ חורף', 'בפנים חם'; SUB = 'האח דולקת בחווה'; ACC = WARM; ICON = 'rain'
    TY = 200
DUR = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', SRC], capture_output=True, text=True).stdout)

# ---------- static parts ----------
def sticker(text, size, fg, bg, pad=(34, 18), rot=0):
    f = F(size); d0 = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    tw = d0.textlength(text, font=f, direction='rtl'); bb = d0.textbbox((0, 0), text, font=f, anchor='ls', direction='rtl'); th = bb[3] - bb[1]
    w, h = int(tw + 2 * pad[0]), th + 2 * pad[1]
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).rounded_rectangle((24, 26, 20 + w, 22 + h), 22, fill=150); sh = sh.filter(ImageFilter.GaussianBlur(8))
    im.paste((0, 0, 0, 255), (0, 0), sh)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), 22, fill=bg + (255,))
    d.text((20 + w // 2, 20 + pad[1] - bb[1]), text, font=f, fill=fg, anchor='ms', direction='rtl')
    return im.rotate(rot, resample=Image.BICUBIC, expand=True)
TAGIMG = sticker('📍 ' + TAG if False else TAG, 46, NAVY, (255, 255, 255), rot=2)
T1 = sticker(L1, 118, (255, 255, 255), NAVY, pad=(40, 26), rot=-2)
T2 = sticker(L2, 118, NAVY, ACC if WHICH == 'avichai' else (255, 255, 255), pad=(40, 26), rot=1.5)
SUBIMG = Image.new('RGBA', (W, 90), (0, 0, 0, 0)); sd = ImageDraw.Draw(SUBIMG)
sd.text((W // 2 + 3, 48), SUB, font=F(54), fill=(0, 0, 0, 170), anchor='mm', direction='rtl'); sd.text((W // 2, 45), SUB, font=F(54), fill='white', anchor='mm', direction='rtl')
def _logo(p, h):
    im = Image.open(p).convert('RGBA'); im = im.crop(im.getbbox()); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
# co-branding (client): Yesha (right) | JSR (left), both white
YE = _logo(KIT + '/clients/yesha/logo_white.png', 140); JS = _logo(HERE + '/logo_jsr_white.png', 130)
GAP = 46; LOGO = Image.new('RGBA', (YE.width + JS.width + 2 * GAP + 4, 140), (0, 0, 0, 0))
LOGO.alpha_composite(JS, (0, 5)); LOGO.alpha_composite(YE, (JS.width + 2 * GAP + 4, 0))
ImageDraw.Draw(LOGO).rectangle((JS.width + GAP, 22, JS.width + GAP + 3, 118), fill=(255, 255, 255, 220))
lsh = Image.new('RGBA', (LOGO.width + 60, LOGO.height + 60), (0, 0, 0, 0)); lsh.paste((0, 0, 0, 255), (30, 30), LOGO.getchannel('A'))
lsh = lsh.filter(ImageFilter.GaussianBlur(10)); lsh.putalpha(lsh.getchannel('A').point(lambda v: int(v * .5)))
TOPSHADE = Image.new('RGBA', (W, 700), (0, 0, 0, 0)); td = ImageDraw.Draw(TOPSHADE)
for y in range(700): td.line((0, y, W, y), fill=(0, 0, 0, int(120 * (1 - y / 700) ** 1.5)))

def cloud(t):
    """white rounded cloud with falling drops (loop)"""
    c = Image.new('RGBA', (260, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    bob = 6 * math.sin(t * 2.2)
    for (x0, y0, x1, y1) in [(30, 70, 150, 170), (90, 30, 210, 150), (150, 80, 240, 170), (40, 110, 230, 180)]:
        d.ellipse((x0, y0 + bob, x1, y1 + bob), fill=(255, 255, 255, 250))
    for k, x in enumerate([70, 115, 160, 205]):
        ph = (t * 1.6 + k * .27) % 1
        y = 185 + bob + ph * 95; a = int(255 * (1 - ph))
        d.rounded_rectangle((x - 6, y, x + 6, y + 30), 6, fill=LB + (a,))
    return c

def frame_overlay(im, t):
    im.alpha_composite(TOPSHADE)
    # farm tag pops first
    e = back((t - .25) / .35)
    if e > 0:
        g = TAGIMG.resize((max(1, int(TAGIMG.width * e)), max(1, int(TAGIMG.height * e))), Image.BICUBIC)
        im.alpha_composite(g, (W - 70 - g.width, TY - g.height // 2 + 10))
    y = TY + 60
    for k, s in enumerate((T1, T2)):
        e = back((t - .55 - k * .2) / .4)
        if e <= 0: y += s.height - 18; continue
        g = s.resize((max(1, int(s.width * e)), max(1, int(s.height * e))), Image.BICUBIC)
        x = (W - g.width) // 2 + (40 if k == 0 else -30)
        im.alpha_composite(g, (x, y + (s.height - g.height) // 2)); y += s.height - 18
    e = ease((t - 1.2) / .5)
    if e > 0:
        g = SUBIMG.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * e))); im.alpha_composite(g, (0, y + 6))
    # cloud near the title (left)
    e = ease((t - .9) / .5)
    if e > 0:
        c = cloud(t); c.putalpha(c.getchannel('A').point(lambda v: int(v * e))); im.alpha_composite(c, (40, TY - 150))
    im.alpha_composite(lsh, ((W - lsh.width) // 2, 1690 - lsh.height // 2)); im.alpha_composite(LOGO, ((W - LOGO.width) // 2, 1690 - LOGO.height // 2))
    return im

p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', SRC, '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},unsharp=5:5:0.6',
                      '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', SRC,
                        '-map', '0:v', '-map', '1:a', '-af', 'volume=6dB', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
PREV = [float(x) for x in os.environ.get('PREVIEW', '').split(',') if x]; i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    t = i / FPS; i += 1
    if PREV and not any(abs(t - q) < .02 for q in PREV): continue
    im = frame_overlay(Image.frombytes('RGB', (W, H), b).convert('RGBA'), t)
    if t > DUR - .4: im = Image.blend(im, Image.new('RGBA', (W, H), (0, 0, 0, 255)), (t - (DUR - .4)) / .4)
    if PREV: im.convert('RGB').resize((360, 640)).save(os.environ['PREVIEW_OUT'] + f'_{WHICH}_{t:.1f}.jpg'); continue
    enc.stdin.write(im.convert('RGB').tobytes())
enc.stdin.close(); enc.wait(); print('done', OUT, round(DUR, 1))
