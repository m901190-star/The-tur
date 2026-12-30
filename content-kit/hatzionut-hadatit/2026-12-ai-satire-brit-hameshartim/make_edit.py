"""Edit of out/raw_v1.mp4: erase the AI name tag letters on the soldier (tracked box, work/track.json),
then add a 2 s Religious Zionism end card (white logo on NIGHT). Output 1080x1920 out/brit-hameshartim-final.mp4."""
import json, os, subprocess
from PIL import Image, ImageFilter, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/work'
tr = {int(k): v for k, v in json.load(open(W + '/track.json')).items()}
os.makedirs(W + '/fx', exist_ok=True)
for n in range(1, 362):
    im = Image.open(f'{W}/fr/{n:04d}.png').convert('RGB')
    if n >= 240:
        if n <= 333: _, x, y, w, h = tr[n]
        else: x, y, w, h = 10, 1225, 205, 60
        m = max(3, int(h * 0.12)); box = (int(x - m), int(y - m), int(x + w + m), int(min(1280, y + h + m)))
        reg = im.crop(box); k = max(3, int(h * 0.38)) | 1
        fixed = reg.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(max(3, k - 2) | 1)).filter(ImageFilter.GaussianBlur(max(1.5, h * 0.09)))
        mask = Image.new('L', reg.size, 0); ImageDraw.Draw(mask).rectangle((m, m, reg.width - m, reg.height + 20 if box[3] >= 1280 else reg.height - m), fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(m * 0.6))
        im.paste(Image.composite(fixed, reg, mask), box[:2])
    im.save(f'{W}/fx/{n:04d}.png')
# end card
NIGHT = (10, 26, 30)
card = Image.new('RGB', (1080, 1920), NIGHT)
lg = Image.open(H + '/../2026-12-yt-avatar/src/logo_white.png').convert('RGBA'); lw = 760
lg = lg.resize((lw, int(lg.height * lw / lg.width)), Image.LANCZOS)
card.paste(lg, ((1080 - lw) // 2, (1920 - lg.height) // 2), lg); card.save(W + '/endcard.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', W + '/fx/%04d.png', '-i', H + '/out/raw_v1.mp4',
    '-loop', '1', '-t', '2.2', '-framerate', '24', '-i', W + '/endcard.png', '-filter_complex',
    '[0:v]scale=1080:1920:flags=lanczos,format=yuv420p,setsar=1[a];[2:v]format=yuv420p,setsar=1,fps=24[b];'
    '[a][b]xfade=transition=fade:duration=0.5:offset=14.55[v];'
    '[1:a]apad=pad_dur=2.2,afade=t=out:st=14.3:d=2.4,atrim=0:16.75[au]',
    '-map', '[v]', '-map', '[au]', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', H + '/out/brit-hameshartim-final.mp4'], check=True)
print('ok')
