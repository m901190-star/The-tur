"""Reel: hook (her own complete sentence, 44.40-49.18 of the Captions edit) + full clip, 5 s name title after the hook.
Source: src/captions.mp4 (user's Captions-app edit of the Knesset 99 footage, captions already burned in)."""
import os, subprocess
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FD = HERE + '/../../fonts/'
W, H = 1080, 1920
NIGHT, TEAL, ICE, RED = (10, 26, 30), (80, 146, 153), (234, 242, 243), (200, 32, 40)
SRC = HERE + '/src/captions.mp4'
HA, HB = 44.40, 49.18; HL = HB - HA
TSTART, TDUR = HL + 0.30, 5.0
def title_png(name, role, out, y=1530):
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    fN = ImageFont.truetype(FD + 'HaimClassicv2FM-Bold.ttf', 66, layout_engine=ImageFont.Layout.RAQM)
    fR = ImageFont.truetype(FD + 'NotoSansHebrew-VF.ttf', 38, layout_engine=ImageFont.Layout.RAQM)
    try: fR.set_variation_by_axes([600])
    except Exception: pass
    R = W - 70
    nw = d.textlength(name, font=fN, direction='rtl'); rw = d.textlength(role, font=fR, direction='rtl')
    d.polygon([(R - nw - 60, y), (R + 20, y), (R + 6, y + 96), (R - nw - 74, y + 96)], fill=TEAL + (245,))
    d.text((R - 14, y + 50), name, font=fN, fill='white', anchor='rm', direction='rtl')
    d.rectangle((R - rw - 30, y + 106, R + 6, y + 166), fill=NIGHT + (235,))
    d.text((R - 12, y + 137), role, font=fR, fill=ICE, anchor='rm', direction='rtl')
    d.rectangle((R + 6 - 8, y + 106, R + 6, y + 166), fill=RED)
    im.save(out)
title_png('מהא כרכבי סבאח', 'חברת הכנסת מטעם הרשימה המשותפת', HERE + '/work/title.png')
fc = (f"[0:v]trim={HA}:{HB},setpts=PTS-STARTPTS[hv];[0:a]atrim={HA}:{HB},asetpts=PTS-STARTPTS,afade=t=in:d=0.04,afade=t=out:st={HL-0.06}:d=0.06[ha];"
      f"[0:v]setpts=PTS-STARTPTS[mv];[0:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.04[ma];"
      f"[hv][ha][mv][ma]concat=n=2:v=1:a=1[v][a];"
      f"[1:v]fade=t=in:st={TSTART}:d=0.25:alpha=1,fade=t=out:st={TSTART+TDUR-0.3}:d=0.3:alpha=1[t];"
      f"[v][t]overlay=0:0:enable='between(t,{TSTART},{TSTART+TDUR})'[vo]")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', SRC, '-loop', '1', '-t', '70', '-i', HERE + '/work/title.png',
                '-filter_complex', fc, '-map', '[vo]', '-map', '[a]', '-shortest', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', HERE + '/out/karkabi-hook-reel.mp4'], check=True)
print('ok', HL)
