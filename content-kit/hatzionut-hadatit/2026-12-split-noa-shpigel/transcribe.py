import os, sys, json, wave, numpy as np
os.environ['HF_HUB_OFFLINE'] = '1'
from faster_whisper import WhisperModel
m = WhisperModel('ivrit-ai/whisper-large-v3-turbo-ct2', device='cpu', compute_type='int8')
for n in sys.argv[1:]:
    w = wave.open(f'{n}.wav'); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language='he', beam_size=1, vad_filter=False)
    out = [[round(s.start, 2), round(s.end, 2), s.text.strip()] for s in segs]
    json.dump(out, open(f'{n}.json', 'w'), ensure_ascii=False)
    print('==', n); [print(s, e, t) for s, e, t in out]
