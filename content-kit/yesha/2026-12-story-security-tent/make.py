"""Yesha Council stories, 21.12: the council heads' 'security tent' opposite the PM's office (client press release + media).
1 video story: the bullet-proof bus convoy. 2 photo stories: the tent, the security bus. All text from the release.
White Yesha logo, Haim font, Yesha palette, no '!'."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
S, WK, OUT = HERE + '/src/', HERE + '/work/', HERE + '/out/'
os.makedirs(WK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
NAVY, BLUE, LB, ICE, DEEP = (23, 64, 104), (37, 102, 162), (39, 164, 209), (232, 242, 248), (14, 42, 71)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
LG = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); LG = LG.crop(LG.getbbox())

def logo(im, h=120, y=90):
    lg = LG.resize((int(LG.width * h / LG.height), h), Image.LANCZOS); im.alpha_composite(lg, ((W - lg.width) // 2, y))

def shade(im, top=420, bottom=0, a_top=170, a_bot=210):
    g = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(g)
    for y in range(H):
        a = a_top * max(0, 1 - y / top) ** 1.4 if top else 0
        if bottom: a = max(a, a_bot * min(1, max(0, (y - (H - bottom)) / bottom)) ** 1.2)
        d.line((0, y, W, y), fill=DEEP + (int(a),))
    im.alpha_composite(g)

def boxes(im, lines, y, size, color=NAVY, first=None, align='c'):
    d = ImageDraw.Draw(im); f = F(size); lh = int(size * 1.34)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f, direction='rtl'); yy = y + i * lh; bx = (W - tw) / 2 - 34
        c = first if (first and i == 0) else color
        d.rectangle((bx, yy, bx + tw + 68, yy + lh - 10), fill=c + (245,))
        d.text((W / 2, yy + lh / 2 - 5), ln, font=f, fill='white', anchor='mm', direction='rtl')
    return y + len(lines) * lh

def tag(im, text, y, size=56):
    d = ImageDraw.Draw(im); f = F(size); tw = d.textlength(text, font=f, direction='rtl')
    d.rectangle(((W - tw) / 2 - 30, y, (W + tw) / 2 + 30, y + size * 1.45), fill=(255, 255, 255, 255))
    d.text((W / 2, y + size * .72), text, font=f, fill=NAVY, anchor='mm', direction='rtl')

def cover(path, focus_x=.5):
    im = ImageOps.exif_transpose(Image.open(path)).convert('RGBA'); s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im.width - W) * focus_x); return im.crop((x, 0, x + W, H))

# --- story 2: the tent
im = cover(S + 'tent.jpg', .42); shade(im, top=700, a_top=200); logo(im)
tag(im, 'כעת מול משרד רה״מ', 260)
y = boxes(im, ['ראשי הרשויות העבירו', 'את לשכותיהם', 'ל״מאהל הביטחון״'], 370, 80, NAVY, None)
shade(im, top=0, bottom=560, a_bot=225)
boxes(im, ['לא נזוז מכאן', 'עד להעברת', 'תקציבי הביטחון'], 1500, 82, BLUE, LB)
im.convert('RGB').save(OUT + 'story-2-tent.jpg', quality=93)

# --- story 3: the security bus (landscape photo as a card on the Yesha gradient)
bg = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H; d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - t) + DEEP[i] * t) for i in range(3)) + (255,))
bus = ImageOps.exif_transpose(Image.open(S + 'bus.jpg')).convert('RGBA')
cw = W - 80; ch = int(bus.height * cw / bus.width); card = bus.resize((cw, ch), Image.LANCZOS)
cx, cy = 40, 720
sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rectangle((cx + 10, cy + 20, cx + cw + 10, cy + ch + 20), fill=(0, 0, 0, 150))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); bg.alpha_composite(card, (cx, cy))
ImageDraw.Draw(bg).rectangle((cx, cy, cx + cw - 1, cy + ch - 1), outline=LB + (255,), width=6)
logo(bg)
tag(bg, '״אוטובוס הביטחון״', 300)
boxes(bg, ['שיירת אוטובוסים ממוגני ירי', 'חונה בין הכנסת למשרדי הממשלה'], 440, 62, BLUE)
boxes(bg, ['היום המועד האחרון', 'לאישור תקציבי הביטחון', 'לשנת 2026'], 1420, 80, NAVY, LB)
bg.convert('RGB').save(OUT + 'story-3-bus.jpg', quality=93)

# --- story 4: the tents along the road (landscape photo as a card)
bg = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H; d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - t) + DEEP[i] * t) for i in range(3)) + (255,))
st = ImageOps.exif_transpose(Image.open(S + 'street.jpg')).convert('RGBA')
st = st.crop((0, int(st.height * .18), st.width, int(st.height * .82)))      # trim empty sky / asphalt
cw = W - 80; ch = int(st.height * cw / st.width); card = st.resize((cw, ch), Image.LANCZOS)
cx, cy = 40, 760
sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rectangle((cx + 10, cy + 20, cx + cw + 10, cy + ch + 20), fill=(0, 0, 0, 150))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); bg.alpha_composite(card, (cx, cy))
ImageDraw.Draw(bg).rectangle((cx, cy, cx + cw - 1, cy + ch - 1), outline=LB + (255,), width=6)
logo(bg)
tag(bg, '״מאהל הביטחון״', 300)
boxes(bg, ['ראשי הרשויות הודיעו', 'כי לא יעזבו עד', 'להעברת התקציבים'], 420, 80, NAVY, None)
boxes(bg, ['ביטחונם של למעלה', 'מחצי מיליון אזרחי ישראל', 'אינו נתון למשא ומתן'], 1330, 74, BLUE, LB)
bg.convert('RGB').save(OUT + 'story-4-tents.jpg', quality=93)

# --- story 5: the tent banner (landscape photo as a card)
bg = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / H; d.line((0, y, W, y), fill=tuple(int(NAVY[i] * (1 - t) + DEEP[i] * t) for i in range(3)) + (255,))
bn = ImageOps.exif_transpose(Image.open(S + 'banner.jpg')).convert('RGBA')
bn = bn.crop((int(bn.width * .22), int(bn.height * .2), bn.width, int(bn.height * .92)))   # the banner side of the tent
cw = W - 80; ch = int(bn.height * cw / bn.width); card = bn.resize((cw, ch), Image.LANCZOS)
cx, cy = 40, 700
sh = Image.new('RGBA', (W, H)); ImageDraw.Draw(sh).rectangle((cx + 10, cy + 20, cx + cw + 10, cy + ch + 20), fill=(0, 0, 0, 150))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); bg.alpha_composite(card, (cx, cy))
ImageDraw.Draw(bg).rectangle((cx, cy, cx + cw - 1, cy + ch - 1), outline=LB + (255,), width=6)
logo(bg)
tag(bg, 'ראשי הרשויות בהצהרה משותפת', 300)
boxes(bg, ['במשך למעלה משלושים שנה', 'מדינת ישראל מתקצבת את מערכי', 'הביטחון ביישובי יהודה ושומרון'], 410, 58, BLUE)
boxes(bg, ['עצירת התקציבים', 'משמעותה הפקרת חייהם', 'של ילדינו ותושבינו'], 1430, 76, NAVY, LB)
bg.convert('RGB').save(OUT + 'story-5-banner.jpg', quality=93)

# --- story 1: video of the convoy, 15 s, silent track (the clip has no audio)
ov = Image.new('RGBA', (W, H)); shade(ov, top=520, bottom=640, a_top=190, a_bot=230); logo(ov)
tag(ov, 'כעת מול משרד רה״מ', 300)
boxes(ov, ['ראשי הרשויות במועצת יש״ע', 'הגיעו בשיירת אוטובוסים', 'ממוגני ירי'], 1380, 72, NAVY, None)
ov.save(WK + 'ov1.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', '15', '-i', S + 'video.mov', '-loop', '1', '-i', WK + 'ov1.png', '-f', 'lavfi', '-t', '15', '-i', 'anullsrc=r=48000:cl=stereo', '-filter_complex',
                f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps=30,unsharp=5:5:0.6,eq=contrast=1.05[v];'
                '[1:v]format=rgba,fade=t=in:st=0.2:d=0.4:alpha=1[o];[v][o]overlay=0:0:shortest=1,fade=t=out:st=14.4:d=0.6[vo]'
                , '-map', '[vo]', '-map', '2:a', '-t', '15',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                '-movflags', '+faststart', OUT + 'story-1-convoy.mp4'], check=True)

# --- one combined story: convoy video (6 s) -> tent -> bus -> tents, slow push-in on the stills, crossfades, music bed
MUSIC = HERE + '/../2026-12-protest-reel/work/music2.wav'   # Splice 'Called Out', licensed for Yesha reels
STILLS = [OUT + 'story-2-tent.jpg', OUT + 'story-5-banner.jpg', OUT + 'story-3-bus.jpg', OUT + 'story-4-tents.jpg']
V, D, XF = 6.0, 5.0, 0.4
ins = ['-t', str(V), '-i', S + 'video.mov', '-loop', '1', '-i', WK + 'ov1.png']
for p in STILLS: ins += ['-loop', '1', '-t', str(D), '-i', p]
TOT = V + len(STILLS) * (D - XF)
ins += ['-i', MUSIC]
fc = [f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps=30,unsharp=5:5:0.6[v0r];'
      f'[1:v]format=rgba,trim=duration={V}[o];[v0r][o]overlay=0:0,format=yuv420p,settb=1/30[s0]']
for i in range(len(STILLS)):
    n = int(D * 30)
    fc.append(f'[{i + 2}:v]scale={W * 2}:{H * 2},zoompan=z=\'1+0.05*on/{n}\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d={n}:s={W}x{H}:fps=30,'
              f'trim=duration={D},format=yuv420p,setsar=1,settb=1/30[s{i + 1}]')
prev, off = 's0', V - XF
for i in range(1, len(STILLS) + 1):
    fc.append(f'[{prev}][s{i}]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]'); prev = f'x{i}'; off += D - XF
fc.append(f'[{prev}]fade=t=out:st={TOT - 0.5:.2f}:d=0.5[v]')
fc.append(f'[{len(STILLS) + 2}:a]atrim=0:{TOT:.2f},afade=t=in:d=0.3,afade=t=out:st={TOT - 1.5:.2f}:d=1.5,loudnorm=I=-15:TP=-1.5[a]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-t', f'{TOT:.2f}',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', OUT + 'story-security-tent-all.mp4'], check=True)
print('done', round(TOT, 1))
