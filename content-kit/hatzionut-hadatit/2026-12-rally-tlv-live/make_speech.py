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
O3b = 24.05   # 216.9-221.8 stretch
# the client file's picture freezes ~0.4 s before each of its audio dropouts: those tails come from yt3
GROUPS = [
  [(YT, 136.80, 138.08), (FULL, 0.0, 4.30)],                       # ערב טוב לרוב היהודי
  # cut: dropout (~20 s missing in both) + the "ציונות" chant removed at client request -> straight to "גדי איזנקוט"
  [(FULL, 62.68, 91.60), (YT, 91.60 + O1, 142.47 + O2), (FULL, 142.47, 148.65)],   # ...אתה מנסה להטיל דופי בציבור ההמונים הזה
  # next sentence ("אתה מנסה להש... גזענות") loses ~1.7 s mid-sentence in BOTH recordings, then ~1.9 s more -> dropped whole; real cut
  [(FULL, 196.21, 208.18), (YT, 208.18 + O3, 240.95), (FULL, 216.90, 221.40), (YT, 221.40 + O3b, 245.87), (FULL, 237.99, 243.00)],
  # ~2.5 s missing in both -> real cut
  [(FULL, 245.52, 247.42), (YT, 247.42 + O4, 268.36 + O5)],          # אתם תפגשו אותנו כאן ובארץ
  # ~2.5 s missing in both -> real cut
  [(FULL, 270.80, 272.40)],                                          # שלום בארץ
]
CUTAWAY = [(YT, 180.5), (YT, 188.0), (YT, 183.5), (YT, 244.0)]
XFS = [0.35, 0.10, 0.35, 0.35]   # crossfade per join (short where the next group starts on a word)   # wide stage shots from the same broadcast feed
XF, CA = 0.35, 1.6   # crossfade at real cuts, cutaway length
ins, fc, n = [], [], 0
def add(src, a, b):
    global n
    g = ',volume=12dB' if src == YT else ''   # client file is ~12 dB hotter (measured on 4 overlaps: 11.6-12.7 dB)
    ins.extend(['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', src])
    fc.append(f'[{n}:v]scale=1920:1080:flags=lanczos,fps=30,setsar=1,format=yuv420p,setpts=PTS-STARTPTS[v{n}];'
              f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS{g},afade=t=in:d=0.02,afade=t=out:st={b - a - 0.02:.3f}:d=0.02[a{n}]')
    n += 1; return n - 1
gl, glen, ytspans = [], [], []
gstart = 0.0
for gi, g in enumerate(GROUPS):
    if gi: gstart += glen[-1] - XFS[gi - 1]
    tt = gstart
    for pi, p_ in enumerate(g):
        if p_[0] == YT and not (gi == 0 and pi == 0): ytspans.append((tt, tt + p_[2] - p_[1]))
        tt += p_[2] - p_[1]
    ids = [add(*p) for p in g]
    k = len(gl)
    fc.append(''.join(f'[v{i}][a{i}]' for i in ids) + f'concat=n={len(ids)}:v=1:a=1[gv{k}][ga{k}]')
    gl.append(k); glen.append(sum(p[2] - p[1] for p in g))
# join groups with crossfades
cv, ca, t, joins = 'gv0', 'ga0', glen[0], []
for k in range(1, len(gl)):
    xf = XFS[k - 1]; off = t - xf
    fc.append(f'[{cv}][gv{k}]xfade=transition=fade:duration={xf}:offset={off:.3f}[xv{k}];[{ca}][ga{k}]acrossfade=d={xf}[xa{k}]')
    cv, ca = f'xv{k}', f'xa{k}'; joins.append(off + xf / 2); t = off + glen[k]
# video covers: the two recordings are different cameras, so never flash the other camera; wide stage shots (yt3) cover
# every real cut and every stretch where the audio comes from yt3. Min 1.6 s each, overlapping ones merged.
spans = ([(tc - CA / 2, tc + CA / 2) for tc in joins] + [(a_ - 0.4, max(b_ + 0.4, a_ + 1.6)) for a_, b_ in ytspans]
         + [(joins[1], joins[1] + 2.65)])   # client file's picture is smeared for ~2.5 s after its dropout at 196.2
spans.sort(); merged = []
for a_, b_ in spans:
    if merged and a_ <= merged[-1][1] + 0.8: merged[-1] = (merged[-1][0], max(merged[-1][1], b_))
    else: merged.append((a_, b_))
if t - merged[-1][1] < 1.5: merged[-1] = (merged[-1][0], t)   # no sub-1.5 s flash of the close-up at the very end
WIDE = [(178.6, 190.0), (242.0, 250.8)]   # live wide stage shots in yt3
pool = [(w0, w1) for w0, w1 in WIDE]; covers = []
for a_, b_ in merged:
    dur = b_ - a_
    for k_, (w0, w1) in enumerate(pool):
        if w1 - w0 >= dur: covers.append((a_, dur, YT, w0)); pool[k_] = (w0 + dur, w1); break
    else: raise SystemExit(f'not enough wide footage for {a_:.2f}+{dur:.2f}')
print('covers', [(round(c[0], 2), round(c[1], 2)) for c in covers])
for j, (st, dur, src, a) in enumerate(covers):
    ins.extend(['-ss', f'{a}', '-t', f'{dur}', '-i', src]); i = n; n += 1
    CA_ = dur
    fc.append(f'[{i}:v]fps=30,scale=1920:1080:flags=lanczos,setsar=1,eq=contrast=1.05,format=yuv420p,'
              f'setpts=PTS-STARTPTS+{st:.3f}/TB[c{j}];[{cv}][c{j}]overlay=0:0:eof_action=pass:enable=\'between(t,{st:.3f},{st + CA_:.3f})\'[cv{j}]')
    cv = f'cv{j}'
fc.append(f'[{cv}]fade=t=in:d=0.3,fade=t=out:st={t - 0.6:.3f}:d=0.6,format=yuv420p[v];[{ca}]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={t - 0.6:.3f}:d=0.6[a]')
out = HERE + '/out/smotrich-rally-speech-26-12-full.mp4'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out], check=True)
print('ok', out, round(t, 2), 'cuts at', [round(x, 2) for x in joins])
