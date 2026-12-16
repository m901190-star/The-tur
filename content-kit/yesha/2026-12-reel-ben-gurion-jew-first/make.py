"""Yesha reel 9:16: Ben-Gurion 'I am a Jew first, and only then an Israeli' (archival voice) over the client's footage.
Voice: ben-gurion-voice.m4a (cut from the client's screen recording, 40.1 s). No zoom / camera moves. Captions RTL (Haim).
Segments are rendered one by one (cover-crop for video, blurred-backdrop panel for landscape stills/archive),
concatenated, then text overlays (PIL PNGs) and the voice are laid on."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.abspath(HERE + '/../..')
M = HERE + '/src/media/'; T = HERE + '/src/tmp/'; os.makedirs(T, exist_ok=True)
W, H, FPS = 1080, 1920, 30
BLUE, NAVY, GOLD = (37, 102, 162), (23, 64, 104), (246, 190, 90)
F = lambda s: ImageFont.truetype(KIT + '/fonts/HaimClassicv2FM-Bold.ttf', s, layout_engine=ImageFont.Layout.RAQM)
ARCH = HERE + '/../2026-11-reel-29-november/archive/'
END = 42.0
# (start, end, kind, source, source-in, credit)
SEG = [(0.0, 6.6, 'arch', HERE + '/src/recording.mp4', 9.0, ''),
       (6.6, 10.4, 'vid', M + 'v16.mov', 0.8, ''),
       (10.4, 12.0, 'vid', M + 'v13.mov', 0.0, ''),
       (12.0, 14.2, 'vid', M + 'v14.mov', 0.0, ''),
       (14.2, 18.6, 'still', M + 'p_hebron.webp', 0, ''),
       (18.6, 22.0, 'still', ARCH + 'bengurion_declaration.jpg', 0, 'צילום: לע״מ'),
       (22.0, 26.6, 'vid', M + 'v15.mov', 2.0, ''),
       (26.6, 28.8, 'vid', M + 'v08.mov', 1.0, ''),
       (28.8, 30.8, 'vid', M + 'v10.mov', 3.0, ''),
       (30.8, 33.9, 'vid', M + 'v03.mov', 0.0, ''),
       (33.9, 37.4, 'still', M + 'p_telaviv.jpg', 0, ''),
       (37.4, 38.9, 'vid', M + 'v05.mov', 0.0, ''),
       (38.9, END, 'vid', M + 'v02.mov', 0.0, '')]
CAPS = [(0.3, 5.2, 'אני יהודי תחילה\nורק אחר כך ישראלי'), (6.8, 13.8, 'כי המדינה, לפי הכרתי, נוצרה\nלמען העם היהודי כולו ובזכותו'),
        (14.3, 18.2, 'הדבר שקיים את העם היהודי\nבכל הדורות'), (19.3, 21.2, 'והביא ליצירת מדינה'),
        (22.3, 26.2, 'היה החזון המשיחי\nשל נביאי ישראל'), (27.3, 30.2, 'חזון גאולה\nיהודית ואנושית'),
        (31.8, 37.2, 'מדינת ישראל היא עכשיו\nמכשיר הגשמה'), (37.4, 40.0, 'של חזון משיחי זה')]

def run(c): subprocess.run(c, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an']

def seg(i, a, b, kind, src, ss, _):
    out = f'{T}s{i:02d}.mp4'; d = b - a
    if kind == 'vid':
        vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration={d}'
        run(['ffmpeg', '-y', '-ss', str(ss), '-i', src, '-t', str(d), '-vf', vf, '-t', str(d)] + ENC + [out])
    elif kind == 'arch':   # archive panel cropped out of the screen recording (no UI, no burned subtitles)
        crop = 'crop=588:296:0:140'
        fc = (f'[0:v]{crop},split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.18[bg];'
              f'[b]scale={W}:-2,unsharp=5:5:0.6[fg];[bg][fg]overlay=0:(H-h)/2-140,setsar=1')
        run(['ffmpeg', '-y', '-ss', str(ss), '-i', src, '-t', str(d), '-filter_complex', fc, '-t', str(d)] + ENC + [out])
    else:                  # landscape still: full-width panel over its own blurred, darkened copy
        im = Image.open(src).convert('RGB')
        bg = im.resize((round(im.width * H / im.height), H), Image.LANCZOS); x0 = (bg.width - W) // 2
        bg = bg.crop((x0, 0, x0 + W, H)).filter(ImageFilter.GaussianBlur(40)).point(lambda v: int(v * .62))
        fg = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
        bg.paste(fg, (0, (H - fg.height) // 2 - 140)); p = f'{T}s{i:02d}.png'; bg.save(p)
        run(['ffmpeg', '-y', '-loop', '1', '-i', p, '-t', str(d)] + ENC + [out])
    return out

def overlay_png(name, draw):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); draw(im); p = f'{T}{name}.png'; im.save(p); return p

def stxt(im, xy, t, f, fill='white', anchor='ma'):
    s = Image.new('RGBA', (W, H)); ImageDraw.Draw(s).text((xy[0] + 3, xy[1] + 5), t, font=f, fill=(0, 0, 0, 220), anchor=anchor, direction='rtl')
    im.alpha_composite(s.filter(ImageFilter.GaussianBlur(4))); ImageDraw.Draw(im).text(xy, t, font=f, fill=fill, anchor=anchor, direction='rtl')

def cap(t):
    def dr(im):
        f = F(70); y = 1390
        for l in t.split('\n'):
            d = ImageDraw.Draw(im); tw = d.textlength(l, font=f, direction='rtl'); a, b = f.getbbox('אב')[1], f.getbbox('אב')[3]
            d.rectangle((W / 2 - tw / 2 - 22, y + a - 14, W / 2 + tw / 2 + 22, y + b + 16), fill=BLUE + (235,))
            d.text((W / 2, y), l, font=f, fill='white', anchor='ma', direction='rtl'); y += 104
    return dr

def credit(t):
    return lambda im: stxt(im, (W - 40, 1830), t, F(30), (225, 230, 235), 'ra')

def main():
    parts = [seg(i, *s) for i, s in enumerate(SEG)]
    with open(T + 'list.txt', 'w') as f: f.writelines(f"file '{p}'\n" for p in parts)
    run(['ffmpeg', '-y', '-f', 'concat', '-safe', '0', '-i', T + 'list.txt', '-c', 'copy', T + 'base.mp4'])
    ovs = []   # (png, start, end)
    ovs.append((HERE + '/overlay-hook.png', 0.0, 2.6))
    ovs.append((HERE + '/overlay-lowerthird.png', 2.6, 6.4))
    ovs.append((overlay_png('arch_note', credit('ארכיון')), 0.0, 6.6))
    for k, (a, b, t) in enumerate(CAPS): ovs.append((overlay_png(f'cap{k}', cap(t)), a, b))
    for i, s in enumerate(SEG):
        if s[5]: ovs.append((overlay_png(f'cr{i}', credit(s[5])), s[0], s[1]))
    ovs.append((HERE + '/overlay-endcard.png', 40.2, END))
    cmd = ['ffmpeg', '-y', '-i', T + 'base.mp4', '-i', HERE + '/ben-gurion-voice.m4a']
    for p, _, _ in ovs: cmd += ['-i', p]
    fc = '[0:v]'
    fc_parts, last = [], '0:v'
    # darken the last shot under the end card
    fc_parts.append(f"[0:v]eq=brightness=0:eval=frame,fade=t=out:st={END - 0.5}:d=0.5[v0]"); last = 'v0'
    fc_parts.append(f"[{last}]drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill:enable='gte(t,40.0)'[vd]"); last = 'vd'
    for k, (p, a, b) in enumerate(ovs):
        fc_parts.append(f"[{last}][{k + 2}:v]overlay=0:0:enable='between(t,{a},{b})'[o{k}]"); last = f'o{k}'
    fc_parts.append("[1:a]apad,atrim=0:%s,loudnorm=I=-14:TP=-1.5:LRA=11[a]" % END)
    cmd += ['-filter_complex', ';'.join(fc_parts), '-map', f'[{last}]', '-map', '[a]', '-t', str(END),
            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', HERE + '/yesha-ben-gurion-reel-9x16.mp4']
    r = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    if r.returncode: print(r.stderr.decode()[-3000:]); sys.exit(1)
    print('ok')

if __name__ == '__main__': main()
