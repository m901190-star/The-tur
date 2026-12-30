"""Reel: Knesset clip (0-16.5s: speech + walk to the podium) -> the new spokesman's screenshots -> photo -> RZ end card.
1080x1920 30fps. Source audio loudnorm only; under the cards: room ambience from the clip + a low hit on each cut."""
import os, subprocess, math
from PIL import Image, ImageFilter, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/work'; O = H + '/out'
NIGHT, RED = (10, 26, 30), (200, 32, 40)
FONT = '/home/user/The-tur/content-kit/fonts/HaimClassicv2FM-Bold.ttf'
FPS = 30; CLIP_END = 16.5
CARDS = [('shots/01_mlukadim.jpg', 3.2, None), ('shots/02_c14.jpg', 3.2, None),
         ('shots/03_c14_storm.jpg', 4.2, None), ('shots/04_photo_with_raed_salah.jpg', 3.8, 'ינאל ג׳בארין עם ראאד סלאח')]
os.makedirs(W + '/cards', exist_ok=True)
def card_frames(path, dur, label, idx):
    src = Image.open(H + '/' + path).convert('RGB')
    bg = src.resize((1080, int(src.height * 1080 / src.width))).resize((1080, 1920)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new('RGB', (1080, 1920), NIGHT), 0.72)
    out = W + f'/cards/c{idx}'; os.makedirs(out, exist_ok=True); n = int(dur * FPS)
    for f in range(n):
        p = f / max(1, n - 1); s = 1.0 + 0.06 * p                      # slow push-in
        pop = min(1, f / 5); s *= 0.94 + 0.06 * (1 - (1 - pop) ** 3)    # quick pop on entry
        w = int(1000 * s); h = int(src.height * w / src.width)
        if h > 1500: h = int(1500 * s); w = int(src.width * h / src.height)
        fr = bg.copy(); im = src.resize((w, h), Image.LANCZOS)
        sh = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((30, 30, w + 30, h + 30), fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(18)); y = (1920 - h) // 2 - (60 if label else 0)
        fr.paste(sh, ((1080 - w) // 2 - 30, y - 18), sh); fr.paste(im, ((1080 - w) // 2, y))
        if label:
            d = ImageDraw.Draw(fr); fnt = ImageFont.truetype(FONT, 64); tw = d.textlength(label, font=fnt, direction='rtl')
            by = y + h + 40; d.rectangle(((1080 - tw) / 2 - 30, by, (1080 + tw) / 2 + 30, by + 100), fill=RED)
            d.text((540, by + 50), label, font=fnt, fill='white', anchor='mm', direction='rtl')
        fr.save(f'{out}/{f:04d}.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', f'{out}/%04d.png', '-c:v', 'libx264', '-crf', '17',
                    '-pix_fmt', 'yuv420p', W + f'/card{idx}.mp4'], check=True)
for i, (p, d, l) in enumerate(CARDS): card_frames(p, d, l, i)
# end card
end = Image.new('RGB', (1080, 1920), NIGHT); lg = Image.open(H + '/../2026-12-yt-avatar/src/logo_white.png').convert('RGBA')
lg = lg.resize((760, int(lg.height * 760 / lg.width)), Image.LANCZOS); end.paste(lg, (160, (1920 - lg.height) // 2), lg); end.save(W + '/end.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', '2.2', '-framerate', str(FPS), '-i', W + '/end.png',
                '-vf', 'fade=t=in:d=0.4', '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', W + '/end.mp4'], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-t', str(CLIP_END), '-i', H + '/src/speaker.mov', '-vf', 'fps=30,format=yuv420p',
                '-an', '-c:v', 'libx264', '-crf', '17', W + '/clip.mp4'], check=True)
vids = [W + '/clip.mp4'] + [W + f'/card{i}.mp4' for i in range(len(CARDS))] + [W + '/end.mp4']
open(W + '/v.txt', 'w').write(''.join(f"file '{v}'\n" for v in vids))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', W + '/v.txt', '-c', 'copy', W + '/video.mp4'], check=True)
cards_len = sum(d for _, d, _ in CARDS); total = CLIP_END + cards_len + 2.2
cuts = [CLIP_END]; t = CLIP_END
for _, d, _ in CARDS: t += d; cuts.append(t)
hits = ''.join(f"[h{i}]" for i in range(len(cuts)))
fc = (f"[0:a]atrim=0:{CLIP_END},asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={CLIP_END-0.3}:d=0.3[a0];"
      f"[0:a]atrim=11.6:20.9,asetpts=PTS-STARTPTS,aloop=loop=2:size=2000000,atrim=0:{cards_len+2.2},volume=0.35,"
      f"afade=t=in:d=0.3,afade=t=out:st={cards_len}:d=2.2[amb];")
for i, c in enumerate(cuts):
    fc += (f"aevalsrc='0.9*sin(2*PI*(48+60*exp(-t*9))*t)*exp(-t*5)':d=1.2:s=48000,aformat=channel_layouts=stereo,"
           f"adelay={int((c-CLIP_END)*1000)}|{int((c-CLIP_END)*1000)}[h{i}];")
fc += f"[amb]{hits}amix=inputs={len(cuts)+1}:normalize=0[bed];[a0][bed]concat=n=2:v=0:a=1,alimiter=limit=0.89[aout]"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', H + '/src/speaker.mov', '-i', W + '/video.mp4', '-filter_complex', fc,
                '-map', '1:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest',
                '-movflags', '+faststart', O + '/yanal-spokesman-reel.mp4'], check=True)
print('ok', total)
