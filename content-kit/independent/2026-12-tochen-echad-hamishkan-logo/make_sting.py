"""Option 8: 2.5 s logo sting, 1920x1080. Letters rise in, the roof drops onto them, the lights come on, the flag pops.
Built by slicing the final white logo: flag / roof band (with the capitals) / letters."""
import os, subprocess, numpy as np
from PIL import Image, ImageEnhance, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1920, 1080, 30, 2.6
lg = Image.open(HERE + '/hamishkan-logo-white.png'); lg = lg.resize((1500, round(lg.height * 1500 / lg.width)), Image.LANCZOS)
a = np.array(lg)[..., 3]; widths = (a > 128).sum(axis=1)
roof_rows = np.where(widths > lg.width * .8)[0]; r_top = roof_rows.min()
flag_bot = r_top; cut = int(roof_rows.min() + (lg.height * .19))          # roof band incl. underside + capitals
cut = max(cut, roof_rows.max() + 1)
flag = lg.crop((0, 0, lg.width, flag_bot)); roof = lg.crop((0, flag_bot, lg.width, cut)); letters = lg.crop((0, cut, lg.width, lg.height))
dim_roof = ImageEnhance.Brightness(roof).enhance(.55)
X, Y = (W - lg.width) // 2, (H - lg.height) // 2 + 20
BG = Image.new('RGBA', (W, H), (14, 26, 44, 255))
glow = Image.new('L', (W, H)); g = Image.new('L', roof.size); g.paste(roof.split()[3]); glow.paste(g, (X, Y + flag_bot + 25))
glow = glow.filter(ImageFilter.GaussianBlur(40))
ease = lambda t: 1 - (1 - min(max(t, 0), 1)) ** 3
def back(t):   # ease-out with a small overshoot
    t = min(max(t, 0), 1); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
p = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-movflags', '+faststart', HERE + '/options/8-logo-sting.mp4'],
                     stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for f in range(int(DUR * FPS)):
    t = f / FPS; fr = BG.copy()
    k = ease((t - .0) / .45); L = letters.copy(); L.putalpha(L.split()[3].point(lambda v: int(v * k)))
    fr.alpha_composite(L, (X, Y + cut + int((1 - k) * 60)))
    kr = back((t - .35) / .5)
    if t > .35:
        on = ease((t - .9) / .35); R = Image.blend(dim_roof, roof, on)
        fr.alpha_composite(R, (X, Y + flag_bot - int((1 - kr) * 420)))
        if on > 0:
            gl = Image.new('RGBA', (W, H), (255, 190, 110, 0)); gl.putalpha(glow.point(lambda v: int(v * .35 * on * (1.4 - .4 * on)))); fr.alpha_composite(gl)
    kf = back((t - 1.15) / .4)
    if t > 1.15:
        F = flag.resize((flag.width, max(1, int(flag.height * min(kf, 1.1)))), Image.LANCZOS); fr.alpha_composite(F, (X, Y + flag_bot - F.height))
    if t > DUR - .3: fr = Image.blend(fr, BG, ease((t - (DUR - .3)) / .3) * 0)   # hold (no fade, easy to cut)
    p.stdin.write(fr.tobytes())
p.stdin.close(); p.wait(); print('ok')
