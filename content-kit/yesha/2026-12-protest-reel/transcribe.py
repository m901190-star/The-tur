import json, sys, wave, numpy as np
def load(f):
    w=wave.open(f); return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
from faster_whisper import WhisperModel
m = WhisperModel('ivrit-ai/whisper-large-v3-turbo-ct2', device='cpu', compute_type='int8', cpu_threads=4)
W = 'content-kit/yesha/2026-12-protest-reel/work/'
out = {}
for line in open(W + 'offsets.txt'):
    name, off, dur = line.split()
    segs, _ = m.transcribe(load(W + f'aud/{name}.wav'), language='he', word_timestamps=True, vad_filter=False, beam_size=5)
    out[name] = [{'s': s.start, 'e': s.end, 't': s.text, 'w': [(w.start, w.end, w.word) for w in s.words]} for s in segs]
    print('##', name, flush=True)
    for s in out[name]: print(f"{s['s']:6.1f}-{s['e']:6.1f} {s['t']}", flush=True)
json.dump(out, open(W + 'transcript.json', 'w'), ensure_ascii=False)
