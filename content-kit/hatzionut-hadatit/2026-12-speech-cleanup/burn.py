"""Burn the approved subtitles (smotrich-speech-clean.srt) into smotrich-speech-clean.mp4 -> smotrich-speech-subtitled.mp4.
ASS via libass (fribidi + harfbuzz for Hebrew), Haim font, white text on a party-night box."""
import re, subprocess, sys, os
FD = os.path.abspath(os.path.dirname(__file__) + '/../../fonts')
MV = int(os.environ.get('MV', 40)); FS = int(os.environ.get('FS', 58))
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Haim Classic v2 FM,{FS},&H00FFFFFF,&H00FFFFFF,&H281E1A0A,&H00000000,0,0,0,0,100,100,0,0,3,14,0,2,60,60,{MV},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def t(s): h, m, r = s.split(':'); sec, ms = r.split(','); return f'{int(h)}:{m}:{sec}.{ms[:2]}'
ev = []
for b in open('smotrich-speech-clean.srt', encoding='utf-8').read().strip().split('\n\n'):
    l = b.split('\n'); a, c = l[1].split(' --> '); ev.append(f'Dialogue: 0,{t(a)},{t(c)},S,,0,0,0,,\u202b{l[2]}\u202c')
open('src/subs.ass', 'w', encoding='utf-8').write(hdr + '\n'.join(ev) + '\n')
vf = f"ass=src/subs.ass:fontsdir={FD}"
if len(sys.argv) > 1:   # preview frame at given second
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', sys.argv[1], '-i', 'smotrich-speech-clean.mp4', '-vf', vf.replace('ass=', f'setpts=PTS+{sys.argv[1]}/TB,ass=') , '-frames:v', '1', sys.argv[2]], check=True)
else:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'smotrich-speech-clean.mp4', '-vf', vf, '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', 'smotrich-speech-subtitled.mp4'], check=True)
