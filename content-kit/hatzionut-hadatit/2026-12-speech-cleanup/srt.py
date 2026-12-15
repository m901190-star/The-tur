"""Subtitles (SRT) for smotrich-speech-clean.mp4 with the approved press text (press-text-final.md).
Timing: vidIQ word times of the raw file (src/transcript.json), mapped through the cut segments of cut.py,
aligned to the final text word by word (difflib on normalised tokens, gaps interpolated)."""
import json, re, difflib

SEG = [(26.10, 163.79), (171.95, 202.63), (266.83, 339.60), (344.10, 458.30)]
off, o = [], 0.0
for a, b in SEG: off.append(o); o += b - a
def tmap(t):
    for (a, b), of in zip(SEG, off):
        if a - 0.05 <= t <= b + 0.05: return of + min(max(t, a), b) - a
    return None
words = []   # (out_start, out_end, word)
for ln in json.load(open('src/transcript.json'))['result']['lines']:
    toks = ln['words'].split(); i = 0
    while i < len(toks):
        m = re.fullmatch(r'([\d.]+)(?:-([\d.]+))?', toks[i]); s = float(m[1]); e = float(m[2]) if m[2] else None; w = toks[i + 1]; i += 2
        words.append([s, e, w])
for k, w in enumerate(words):
    if w[1] is None: w[1] = words[k + 1][0] if k + 1 < len(words) else w[0] + .4
asr = [(tmap(s), tmap(e), w) for s, e, w in words if tmap(s) is not None and tmap(e) is not None]
norm = lambda w: re.sub(r'[^א-ת0-9]', '', w).replace('ו', '').replace('י', '')
txt = open('press-text-final.md').read().split()
A, B = [norm(w) for _, _, w in asr], [norm(w) for w in txt]
T = [None] * len(txt)
for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
    for j in range(blk.size): T[blk.b + j] = (asr[blk.a + j][0], asr[blk.a + j][1])
known = [i for i, t in enumerate(T) if t]
print('matched', len(known), 'of', len(txt))
for i in range(len(txt)):   # interpolate unmatched words between their matched neighbours
    if T[i]: continue
    p = max([k for k in known if k < i], default=None); n = min([k for k in known if k > i], default=None)
    t0 = T[p][1] if p is not None else 0; t1 = T[n][0] if n is not None else t0 + 1
    gp = p if p is not None else -1; gn = n if n is not None else len(txt)
    s = t0 + (t1 - t0) * (i - gp - 1) / (gn - gp - 1); e = t0 + (t1 - t0) * (i - gp) / (gn - gp - 1); T[i] = (s, e)
# captions: per sentence, DP split into lines of <= 42 chars, prefer breaks after commas, never after a glue word
GLUE = {'את', 'של', 'עם', 'על', 'מול', 'בין', 'כל', 'ראש', 'ארצות', 'מדינת', 'רצועת', 'ממשלת', 'תוכנית', 'כמו', 'אל', 'לבין', 'מן', 'מאז', 'לפני', 'אחת', 'כך', 'זו', 'הזו', 'ללא', 'עוד', 'גם', 'לא', 'שום', 'שהוא', 'הוא', 'אני', 'ראש', 'שרי', 'עד', 'כדי', 'מה', 'אחר', 'הנשיא', '20', 'מבית', 'הנורא', 'עקרונות', 'הטרור', 'ופירוז', 'פירוק', 'כוחות', 'חופש', 'הישגי', 'גורמים', 'לחצים', 'מסכת'}
sents, cur = [], []
for i, w in enumerate(txt):
    cur.append(i)
    if w[-1] in '.:' or i == len(txt) - 1: sents.append(cur); cur = []
caps = []
for sn in sents:
    n = len(sn); best = [0] + [1e18] * n; prv = [0] * (n + 1)
    for e in range(1, n + 1):
        for b in range(e - 1, -1, -1):
            L = len(' '.join(txt[j] for j in sn[b:e]))
            if L > 42 and e - b > 1: break
            last = txt[sn[e - 1]]; pen = 0 if e == n else (0 if last[-1] == ',' else (400 if last.strip(',') in GLUE else 60))
            c = best[b] + (42 - L) ** 2 * .15 + pen + 30
            if c < best[e]: best[e], prv[e] = c, b
    e, parts = n, []
    while e > 0: parts.append(sn[prv[e]:e]); e = prv[e]
    caps += parts[::-1]
def ts(t): t = max(t, 0); return f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'
out = []
for k, c in enumerate(caps):
    s = T[c[0]][0] - .05; e = T[c[-1]][1] + .25
    if k + 1 < len(caps): e = min(e, T[caps[k + 1][0]][0] - .07)
    text = ' '.join(txt[j] for j in c).rstrip(',')
    out.append(f'{k + 1}\n{ts(s)} --> {ts(e)}\n{text}\n')
open('smotrich-speech-clean.srt', 'w', encoding='utf-8').write('\n'.join(out)); print(len(caps), 'captions')
