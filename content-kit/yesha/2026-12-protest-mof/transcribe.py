# local Hebrew transcription of all clips (faster-whisper, ivrit-ai turbo) -> work/transcript.json
import json, glob, os, wave, numpy as np
from faster_whisper import WhisperModel
os.environ.setdefault('HF_HUB_OFFLINE', '1')
H = os.path.dirname(os.path.abspath(__file__)); W = H + '/work/'
def load(f): w = wave.open(f); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel('ivrit-ai/whisper-large-v3-turbo-ct2', device='cpu', compute_type='int8', cpu_threads=4)
out = json.load(open(W + 'transcript.json')) if os.path.exists(W + 'transcript.json') else {}
for f in sorted(glob.glob(W + 'aud/*.wav'), key=os.path.getsize):
    n = os.path.basename(f)[:-4]
    if n in out: continue
    segs, _ = m.transcribe(load(f), language='he', word_timestamps=True, vad_filter=False, beam_size=5)
    out[n] = [{'s': s.start, 'e': s.end, 't': s.text, 'w': [(w.start, w.end, w.word) for w in s.words]} for s in segs]
    print('##', n, flush=True)
    for s in out[n]: print(f"{s['s']:6.1f}-{s['e']:6.1f} {s['t']}", flush=True)
    json.dump(out, open(W + 'transcript.json', 'w'), ensure_ascii=False)
