"""Clean cut of Smotrich's speech (client's Drive file, 7:47 raw).
Removed (vidIQ word-timed transcript + energy check):
  0:00-0:26   setup chatter before 'אזרחי ישראל'
  2:44-2:52   false start 'כלל שני, לא סליחה' + side talk -> resumes at 'ככל שייכנסו'
  3:23-4:27   first take of 'בשלב מסוים...' + teleprompter stop -> keep the second, full take
  5:40-5:44   stumble 'הזהרנו ערב הבחירות' x2 -> keep the second
  after 'תודה רבה'"""
import subprocess, os
SEG = [(26.10, 163.79), (171.95, 202.63), (266.83, 339.60), (344.10, 458.30)]
os.makedirs('src', exist_ok=True); L = []
for k, (a, b) in enumerate(SEG):
    p = f'src/_p{k}.mp4'; L.append(f"file '{os.path.basename(p)}'")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-i', 'src/speech.mp4', '-t', f'{b - a:.3f}', '-map', '0:v:0', '-map', '0:a:0',
        '-af', f'afade=t=in:d=0.04,afade=t=out:st={b - a - 0.06:.3f}:d=0.06', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', '30',
        '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', p], check=True)
open('src/_list.txt', 'w').write('\n'.join(L) + '\n')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'src/_list.txt', '-c', 'copy', '-movflags', '+faststart', 'smotrich-speech-clean.mp4'], check=True)
