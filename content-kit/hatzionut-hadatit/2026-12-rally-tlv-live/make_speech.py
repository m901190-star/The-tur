"""Smotrich rally speech 26.12, merged from two broadcast recordings of the same YouTube live stream:
  src/full_speech.mp4 (client, 1080p, many frozen/silent dropouts) + src/yt3-212041.ts (ours, 720p, fewer dropouts).
Alignment by audio cross-correlation (corr 0.93-0.99). Content-continuous joins switch source only.
Three spots are missing from BOTH recordings: those joins get an audio crossfade + a short crowd cutaway so the cut doesn't show."""
import os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
FULL, YT = HERE + '/src/full_speech.mp4', HERE + '/src/yt3-212041.ts'
ATM = HERE + '/../2026-12-rally-tlv-atmosphere/src/'
# groups of content-continuous pieces: (source, in, out)
O1, O2, O3, O4, O5 = 121.9745, 73.3983, 32.3037, 7.8732, -11.4487   # yt3 = full + O (fine xcorr)
GROUPS = [
  [(YT, 136.80, 138.08), (FULL, 0.0, 4.30)],                       # ערב טוב לרוב היהודי
  # ~20 s missing in BOTH recordings here (broadcast dropout) -> real cut
  [(FULL, 42.10, 91.60), (YT, 91.60 + O1, 142.47 + O2), (FULL, 142.47, 150.39), (YT, 150.39 + O2, 193.58 + O3),
   (FULL, 193.58, 194.46), (YT, 194.46 + O3, 196.21 + O3), (FULL, 196.21, 208.64), (FULL, 216.90, 221.82), (FULL, 237.99, 243.00)],
  # ~2.5 s missing in both -> real cut
  [(FULL, 245.52, 247.87), (YT, 247.87 + O4, 268.36 + O5)],          # אתם תפגשו אותנו כאן ובארץ
  # ~2.5 s missing in both -> real cut
  [(FULL, 270.80, 272.40)],                                          # שלום בארץ
]
CUTAWAY = [(YT, 180.5), (YT, 183.5), (YT, 244.0)]   # wide stage shots from the same broadcast feed
XF, CA = 0.35, 1.6   # crossfade at real cuts, cutaway length
ins, fc, n = [], [], 0
def add(src, a, b):
    global n
    ins.extend(['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', src])
    fc.append(f'[{n}:v]scale=1920:1080:flags=lanczos,fps=30,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{n}];'
              f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.02:.3f}:d=0.02[a{n}]')
    n += 1; return n - 1
gl, glen = [], []
for g in GROUPS:
    ids = [add(*p) for p in g]
    k = len(gl)
    fc.append(''.join(f'[v{i}][a{i}]' for i in ids) + f'concat=n={len(ids)}:v=1:a=1[gv{k}][ga{k}]')
    gl.append(k); glen.append(sum(p[2] - p[1] for p in g))
# join groups with crossfades
cv, ca, t, joins = 'gv0', 'ga0', glen[0], []
for k in range(1, len(gl)):
    off = t - XF
    fc.append(f'[{cv}][gv{k}]xfade=transition=fade:duration={XF}:offset={off:.3f}[xv{k}];[{ca}][ga{k}]acrossfade=d={XF}[xa{k}]')
    cv, ca = f'xv{k}', f'xa{k}'; joins.append(off + XF / 2); t = off + glen[k]
# cutaways (video only) centred on each real cut
for j, (tc, (src, a)) in enumerate(zip(joins, CUTAWAY)):
    ins.extend(['-ss', f'{a}', '-t', f'{CA}', '-i', src]); i = n; n += 1
    st = tc - CA / 2
    fc.append(f'[{i}:v]fps=30,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=1.05,format=yuv420p,'
              f'setpts=PTS-STARTPTS+{st:.3f}/TB[c{j}];[{cv}][c{j}]overlay=0:0:eof_action=pass:enable=\'between(t,{st:.3f},{st + CA:.3f})\'[cv{j}]')
    cv = f'cv{j}'
fc.append(f'[{cv}]fade=t=in:d=0.3,fade=t=out:st={t - 0.6:.3f}:d=0.6,format=yuv420p[v];[{ca}]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={t - 0.6:.3f}:d=0.6[a]')
out = HERE + '/out/smotrich-rally-speech-26-12-full.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('ok', out, round(t, 2), 'cuts at', [round(x, 2) for x in joins])
