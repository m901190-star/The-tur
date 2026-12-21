"""Yesha: native-Instagram-style slides of the security-tent photos. White text with a black outline (Noto Sans Hebrew bold,
like the IG Classic font on phones), an emoji per slide, small white logo. Text from the client's release, no '!'.
Outputs each slide as a jpg + a slideshow video with the music bed."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
S, WK, OUT = HERE + '/src/', HERE + '/work/', HERE + '/out/slides/'
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
def F(s):
    f = ImageFont.truetype(KIT + '/fonts/NotoSansHebrew-VF.ttf', s, layout_engine=ImageFont.Layout.RAQM)
    f.set_variation_by_name('Bold'); return f
EMO = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
LG = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LG = LG.crop(LG.getbbox())

def emoji(ch, size):
    im = Image.new('RGBA', (160, 160)); ImageDraw.Draw(im).text((80, 80), ch, font=EMO, embedded_color=True, anchor='mm')
    im = im.crop(im.getbbox()); return im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)

def bg_for(path, focus=.5):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGBA')
    if im.height / im.width >= 1.2:                       # portrait: full bleed
        s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        x = int((im.width - W) * focus); return im.crop((x, 0, x + W, H))
    s = H / im.height; b = im.resize((round(im.width * s), H), Image.LANCZOS)   # landscape: blurred fill + whole photo
    x = int((b.width - W) * focus); b = b.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(40))
    b = Image.blend(b, Image.new('RGBA', (W, H), (0, 0, 0, 255)), .35)
    ph = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS); b.alpha_composite(ph, (0, (H - ph.height) // 2)); return b

def text(im, lines, y, size, emo=None):
    d = ImageDraw.Draw(im); f = F(size); lh = int(size * 1.28)
    for i, ln in enumerate(lines):
        yy = y + i * lh
        d.text((W / 2, yy), ln, font=f, fill='white', anchor='mm', direction='rtl', stroke_width=max(6, size // 9), stroke_fill='black')
        if emo and i == 0:
            e = emoji(emo, int(size * 1.05)); tw = d.textlength(ln, font=f, direction='rtl')
            im.alpha_composite(e, (int(W / 2 + tw / 2 + 18), int(yy - e.height / 2)))

def logo(im, h=96, y=80):
    lg = LG.resize((int(LG.width * h / LG.height), h), Image.LANCZOS)
    sh = Image.new('RGBA', (W, H)); sh.alpha_composite(Image.new('RGBA', lg.size, (0, 0, 0, 0)), (0, 0))
    a = lg.split()[3].filter(ImageFilter.GaussianBlur(6)); s2 = Image.new('RGBA', lg.size, (0, 0, 0, 0)); s2.putalpha(a.point(lambda v: v * .6))
    im.alpha_composite(s2, ((W - lg.width) // 2 + 2, y + 3)); im.alpha_composite(lg, ((W - lg.width) // 2, y))

SLIDES = [
    ('tent.jpg', .42, [('⛺', ['כעת מול משרד רה״מ'], 330, 84), (None, ['ראשי הרשויות במועצת יש״ע', 'העבירו את הלשכות', 'ל״מאהל הביטחון״'], 470, 66)]),
    ('banner.jpg', .6, [('🗣', ['לא נזוז מכאן'], 420, 92), (None, ['עד להעברת', 'תקציבי הביטחון'], 1500, 80)]),
    ('bus.jpg', .5, [('🚌', ['אוטובוסים ממוגני ירי'], 420, 80), (None, ['חונים לאורך הכביש', 'בין הכנסת למשרדי הממשלה'], 1480, 66)]),
    ('street.jpg', .5, [('⏰', ['היום המועד האחרון'], 420, 84), (None, ['לאישור תקציבי הביטחון', 'לשנת 2026'], 540, 72),
                        ('🛡', ['ביטחונם של למעלה מחצי מיליון'], 1440, 62), (None, ['אזרחי ישראל', 'אינו נתון למשא ומתן'], 1530, 62)]),
]
paths = []
for i, (f, foc, blocks) in enumerate(SLIDES, 1):
    im = bg_for(S + f, foc); logo(im)
    for emo, lines, y, sz in blocks: text(im, lines, y, sz, emo)
    p = OUT + f'slide-{i}.jpg'; im.convert('RGB').save(p, quality=93); paths.append(p)

# slideshow video, 4 s a slide, gentle push-in, crossfades, music bed
MUSIC = HERE + '/../2026-12-protest-reel/work/music2.wav'
D, XF = 4.0, 0.35; TOT = len(paths) * D - (len(paths) - 1) * XF; n = int(D * 30)
ins = []; fc = []
for i, p in enumerate(paths):
    ins += ['-loop', '1', '-t', str(D), '-i', p]
    fc.append(f"[{i}:v]scale={W * 2}:{H * 2},zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,"
              f'trim=duration={D},format=yuv420p,setsar=1,settb=1/30[s{i}]')
prev, off = 's0', D - XF
for i in range(1, len(paths)):
    fc.append(f'[{prev}][s{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]'); prev = f'x{i}'; off += D - XF
fc.append(f'[{prev}]fade=t=out:st={TOT - 0.4:.2f}:d=0.4[v]')
fc.append(f'[{len(paths)}:a]atrim=0:{TOT:.2f},afade=t=in:d=0.3,afade=t=out:st={TOT - 1.2:.2f}:d=1.2,loudnorm=I=-15:TP=-1.5[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-i', MUSIC, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-t', f'{TOT:.2f}', '-c:v', 'libx264', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', OUT + 'slides-security-tent.mp4'], check=True)
print('done', round(TOT, 1))
