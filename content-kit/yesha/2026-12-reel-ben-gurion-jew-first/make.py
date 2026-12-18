"""Yesha reel 9:16: Ben-Gurion 'I am a Jew first, and only then an Israeli' (archival voice) over the client's footage.
Voice: ben-gurion-voice.m4a (cut from the client's screen recording, 40.1 s). Voice only (no Ben-Gurion on screen); every shot slowly zooms in or out. One-line RTL captions (Haim). Yesha logo throughout.
Segments are rendered one by one (cover-crop for video, blurred-backdrop panel for landscape stills/archive),
concatenated, then text overlays (PIL PNGs) and the voice are laid on.
Requested by the client: no archive picture, motion on every shot, logo all the way, captions in a single line."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
M = HERE + '/src/media/'; T = HERE + '/src/tmp/'; os.makedirs(T, exist_ok=True)
W, H, FPS = 1080, 1920, 30
BLUE, NAVY, GOLD = (37, 102, 162), (23, 64, 104), (246, 190, 90)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
ARCH = HERE + '/../2026-11-reel-29-november/archive/'
OFF = 1.2   # voice file has 1.2 s of room noise and a click before the first word; start straight on speech
END = 42.0 - OFF
# (start, end, kind, source, source-in, credit)
# opener over Israeli flags (client request): v02 at half speed, then v03
SEG = [(0.0 + OFF, 3.9, 'slow', M + 'v02.mov', 0.0, ''),
       (3.9, 6.6, 'vid', M + 'v03.mov', 0.2, ''),
       (6.6, 10.4, 'vid', M + 'v16.mov', 0.8, ''),
       (10.4, 12.0, 'vid', M + 'v13.mov', 0.0, ''),
       (12.0, 14.2, 'vid', M + 'v14.mov', 0.0, ''),
       (14.2, 18.6, 'still', M + 'p_hebron.webp', 0, ''),
       (18.6, 22.0, 'vid', M + 'v08.mov', 4.5, ''),
       (22.0, 26.6, 'vid', M + 'v15.mov', 2.0, ''),
       (26.6, 28.8, 'vid', M + 'v06.mov', 0.0, ''),   # v08 already used at 18.6
       (28.8, 30.8, 'vid', M + 'v10.mov', 3.0, ''),
       (30.8, 33.9, 'vid', M + 'v11.mp4', 27.0, ''),  # v03 moved to the opener
       (33.9, 37.4, 'still', M + 'p_telaviv.jpg', 0, ''),
       (37.4, 38.9, 'vid', M + 'v05.mov', 0.0, ''),
       (38.9, END + OFF, 'vid', M + 'v11.mp4', 21.5, '')]  # v02 moved to the opener
SEG = [(a - OFF, b - OFF) + tuple(r) for a, b, *r in SEG]
# speech spans (silencedetect) split into single lines in proportion to their length
CUES = [(0.34, 5.37, ['אני יהודי תחילה', 'ורק אחר כך ישראלי']),
        (7.16, 13.94, ['כי המדינה, לפי הכרתי, נוצרה', 'למען העם היהודי כולו ובזכותו']),
        (14.42, 18.28, ['הדבר שקיים את העם היהודי', 'בכל הדורות']),
        (19.45, 21.54, ['והביא ליצירת מדינה']),
        (22.55, 27.52, ['היה החזון המשיחי', 'של נביאי ישראל']),
        (27.72, 30.6, ['חזון גאולה יהודית ואנושית']),
        (31.8, 37.2, ['מדינת ישראל היא עכשיו', 'מכשיר הגשמה']),
        (37.4, 39.85, ['של חזון משיחי זה'])]
CAPS = []
for a, b, ls in CUES:
    a, b = max(0.05, a - OFF), b - OFF
    tot = sum(len(l) for l in ls); t = a
    for l in ls:
        e = t + (b - a) * len(l) / tot; CAPS.append((round(t, 2), round(e, 2) if l != ls[-1] else b + 0.2, l)); t = e

def run(c): subprocess.run(c, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an']

def zoom(i, d):
    """slow push-in on even shots, pull-out on odd ones (input is 2x so the crop never runs out)"""
    n = max(1, round(d * FPS)); z = f'(1+0.12*on/{n})' if i % 2 == 0 else f'(1.12-0.12*on/{n})'
    return f"zoompan=z='{z}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS}"

def seg(i, a, b, kind, src, ss, _):
    out = f'{T}s{i:02d}.mp4'; d = b - a
    if kind == 'slow':   # half speed (short clip stretched over the line)
        vf = (f'setpts=2*PTS,scale={2*W}:{2*H}:force_original_aspect_ratio=increase,crop={2*W}:{2*H},setsar=1,fps={FPS},'
              f'tpad=stop_mode=clone:stop_duration={d},trim=duration={d},{zoom(i, d)}')
        run(['ffmpeg', '-y', '-ss', str(ss), '-i', src, '-vf', vf, '-t', str(d)] + ENC + [out])
    elif kind == 'vid':
        vf = (f'scale={2*W}:{2*H}:force_original_aspect_ratio=increase,crop={2*W}:{2*H},setsar=1,'
              f'tpad=stop_mode=clone:stop_duration={d},trim=duration={d},{zoom(i, d)}')
        run(['ffmpeg', '-y', '-ss', str(ss), '-i', src, '-t', str(d), '-vf', vf, '-t', str(d)] + ENC + [out])
    else:                  # landscape still: full-bleed 9:16 crop, then the same slow zoom
        im = Image.open(src).convert('RGB')
        if 'telaviv' in src:  # hazy: lift contrast and colour
            from PIL import ImageEnhance
            im = ImageEnhance.Contrast(im).enhance(1.35); im = ImageEnhance.Color(im).enhance(1.25); im = ImageEnhance.Brightness(im).enhance(1.05)
        if 'telaviv' in src:  # skyline is wide and soft: whole photo as a panel over its blurred copy, frame zooms
            bg = im.resize((round(im.width * 2 * H / im.height), 2 * H), Image.LANCZOS); x0 = (bg.width - 2 * W) // 2
            bg = bg.crop((x0, 0, x0 + 2 * W, 2 * H)).filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * .7))
            fg = im.resize((2 * W, round(im.height * 2 * W / im.width)), Image.LANCZOS)
            bg.paste(fg, (0, (2 * H - fg.height) // 2 - 200)); p = f'{T}s{i:02d}.png'; bg.save(p)
            run(['ffmpeg', '-y', '-loop', '1', '-framerate', str(FPS), '-i', p, '-vf', zoom(i, d).replace('0.12', '0.18'), '-t', str(d)] + ENC + [out]); return out
        cw = round(im.height * W / H); x0 = (im.width - cw) // 2
        im = im.crop((x0, 0, x0 + cw, im.height)).resize((2 * W, 2 * H), Image.LANCZOS)
        p = f'{T}s{i:02d}.png'; im.save(p)
        run(['ffmpeg', '-y', '-loop', '1', '-framerate', str(FPS), '-i', p, '-vf', zoom(i, d), '-t', str(d)] + ENC + [out])
    return out

def overlay_png(name, draw):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(im); p = f'{T}{name}.png'; im.save(p); return p

def stxt(im, xy, t, f, fill='white', anchor='ma'):
    s = Image.new('RGBA', (W, H)); ImageDraw.Draw(s).text((xy[0] + 3, xy[1] + 5), t, font=f, fill=(0, 0, 0, 220), anchor=anchor, direction='rtl')
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(4))); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')

def cap(t):
    def dr(im):
        f = F(64); y = 1440
        for l in [t]:
            d = ImageDraw.Draw(im); tw = d.textlength(l, font=f, direction='rtl'); a, b = f.getbbox('אב')[1], f.getbbox('אב')[3]
            d.rectangle((W / 2 - tw / 2 - 22, y + a - 14, W / 2 + tw / 2 + 22, y + b + 16), fill=BLUE + (235,))
            d.text((W / 2, y), l, font=f, fill='white', anchor='ma', direction='rtl'); y += 104
    return dr

def corner_logo(im):
    lg = Image.open(KIT + '/clients/yesha/logo_white.png').convert('RGBA'); lg = lg.crop(lg.getbbox())
    lg = lg.resize((170, round(lg.height * 170 / lg.width)), Image.LANCZOS)
    sh = Image.new('RGBA', im.size); sh.alpha_composite(Image.new('RGBA', lg.size, (0, 0, 0, 150)), (W - 60 - lg.width + 3, 105))
    m = Image.new('L', im.size); m.paste(lg.split()[3], (W - 60 - lg.width + 3, 105)); sh.putalpha(m.point(lambda v: v * 150 // 255))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5))); im.alpha_composite(lg, (W - 60 - lg.width, 100))

def who(im):   # small speaker tag, low on the frame, under the caption line
    d = ImageDraw.Draw(im); f1, f2 = F(40), F(30); R = W - 60; y = 1560
    for t, f, col, dy in [('דוד בן גוריון', f1, BLUE, 0), ('ראש הממשלה הראשון', f2, NAVY, 58)]:
        tw = d.textlength(t, font=f, direction='rtl'); a, b = f.getbbox('אב')[1], f.getbbox('אב')[3]
        d.rectangle((R - tw - 22, y + dy + a - 10, R + 12, y + dy + b + 12), fill=col + (235,))
        d.text((R - 6, y + dy), t, font=f, fill='white', anchor='ra', direction='rtl')

def credit(t):
    return lambda im: stxt(im, (W - 40, 1830), t, F(30), (225, 230, 235), 'ra')

def main():
    parts = [seg(i, *s) for i, s in enumerate(SEG)]
    with open(T + 'list.txt', 'w') as f: f.writelines(f"file '{p}'\n" for p in parts)
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', T + 'list.txt', '-c', 'copy', T + 'base.mp4'])
    ovs = []   # (png, start, end)
    ovs.append((overlay_png('who', who), 0.0, 5.2))
    ovs.append((overlay_png('arch_note', credit('הקלטת ארכיון')), 0.0, 5.2))
    ovs.append((overlay_png('logo', corner_logo), 0.0, END - 1.8))
    for k, (a, b, t) in enumerate(CAPS): ovs.append((overlay_png(f'cap{k}', cap(t)), a, b))
    for i, s in enumerate(SEG):
        if s[5]: ovs.append((overlay_png(f'cr{i}', credit(s[5])), s[0], s[1]))
    ovs.append((HERE + '/overlay-endcard.png', END - 1.8, END))
    cmd = ['ffmpeg', '-y', '-i', T + 'base.mp4', '-i', HERE + '/ben-gurion-voice.m4a', '-i', HERE + '/src/music_hope_quartett.wav']
    for p, _, _ in ovs: cmd += ['-i', p]
    fc = '[0:v]'
    fc_parts, last = [], '0:v'
    # darken the last shot under the end card
    fc_parts.append(f"[0:v]eq=brightness=0:eval=frame,fade=t=out:st={END - 0.5}:d=0.5[v0]"); last = 'v0'
    fc_parts.append(f"[{last}]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill:enable='gte(t,%s)'" % (END - 2.0) + "[vd]"); last = 'vd'
    for k, (p, a, b) in enumerate(ovs):
        fc_parts.append(f"[{last}][{k + 3}:v]overlay=0:0:enable='between(t,{a},{b})'[o{k}]"); last = f'o{k}'
    # voice up front, Splice string-quartet bed underneath (looped once with a crossfade so it runs to the end card)
    fc_parts.append(f"[1:a]atrim=start={OFF},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,"
                    f"loudnorm=I=-15:TP=-2:LRA=11,aresample=48000,apad,atrim=0:{END}[vo]")
    fc_parts.append("[2:a]asplit[m1][m2];[m1]atrim=0:33.2[m1t];[m1t][m2]acrossfade=d=1.5")   # loop once so the bed lasts
    fc_parts[-1] += f",afade=t=in:d=1.5,adelay=1000|1000,volume=0.16,aresample=48000,apad,atrim=0:{END},afade=t=out:st={END - 1.5}:d=1.5[mu]"
    fc_parts.append(f"[vo][mu]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89,atrim=0:{END}[a]")
    cmd += ['-filter_complex', ';'.join(fc_parts), '-map', f'[{last}]', '-map', '[a]', '-t', str(END),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', HERE + '/yesha-ben-gurion-reel-9x16.mp4']
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode: print(r.stderr.decode()[-3000:]); sys.exit(1)
    print('ok')

if __name__ == '__main__': main()
