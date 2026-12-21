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
    f.set_variation_by_name('Medium'); return f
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
    """IG text-tool look: white, thin black outline, one size, emoji after the last line (on its left in RTL)"""
    d = ImageDraw.Draw(im); f = F(size); lh = int(size * 1.22); cx = im.width / 2
    for i, ln in enumerate(lines):
        yy = y + i * lh; tw = d.textlength(ln, font=f, direction='rtl')
        e = emoji(emo, int(size * 0.95)) if (emo and i == len(lines) - 1) else None
        x = cx + (e.width + 10) / 2 if e else cx
        d.text((x, yy), ln, font=f, fill='white', anchor='mm', direction='rtl', stroke_width=3, stroke_fill='black')
        if e: im.alpha_composite(e, (int(x - tw / 2 - 10 - e.width), int(yy - e.height / 2 + 2)))

def logo(im, h=96, y=80):
    lg = LG.resize((int(LG.width * h / LG.height), h), Image.LANCZOS)
    sh = Image.new('RGBA', (W, H)); sh.alpha_composite(Image.new('RGBA', lg.size, (0, 0, 0, 0)), (0, 0))
    a = lg.split()[3].filter(ImageFilter.GaussianBlur(6)); s2 = Image.new('RGBA', lg.size, (0, 0, 0, 0)); s2.putalpha(a.point(lambda v: v * .6))
    im.alpha_composite(s2, ((W - lg.width) // 2 + 2, y + 3)); im.alpha_composite(lg, ((W - lg.width) // 2, y))

SLIDES = [
    ('tent.jpg', .2, .5, [('⛺', ['כעת מול משרד רה״מ:', 'ראשי הרשויות במועצת יש״ע', 'העבירו את הלשכות', 'ל״מאהל הביטחון״'], 110)]),
    ('banner.jpg', .55, .5, [('💪', ['לא נזוז מכאן', 'עד להעברת תקציבי הביטחון'], 503)]),
    ('bus.jpg', .5, .5, [('🚌', ['אוטובוסים ממוגני ירי חונים', 'בין הכנסת למשרדי הממשלה'], 503)]),
    ('street.jpg', .5, .55, [('⏰', ['היום המועד האחרון', 'לאישור תקציבי הביטחון לשנת 2026'], 220),
                             ('🛡', ['ביטחונם של למעלה מחצי מיליון', 'אזרחי ישראל אינו נתון למשא ומתן'], 860)]),
]
SQ = 1080; SIZE = 60                      # square carousel, one text size everywhere (like the IG text tool)
def square(path, fx, fy):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGBA'); s = SQ / min(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - SQ) * fx); y = int((im.height - SQ) * fy); return im.crop((x, y, x + SQ, y + SQ))
for i, (f, fx, fy, blocks) in enumerate(SLIDES, 1):
    im = square(S + f, fx, fy)
    for emo, lines, y in blocks: text(im, lines, y, SIZE, emo)
    im.convert('RGB').save(OUT + f'post-{i}.jpg', quality=93)
print('square done')
raise SystemExit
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
