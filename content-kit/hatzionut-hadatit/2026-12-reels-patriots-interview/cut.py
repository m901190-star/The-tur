"""Cut reels from the client's Patriots (Channel 14) interview (src/interview.mp4, 720x576 SAR 64:45 = 16:9).
Client: no zoom in/out (he frames in CapCut) -> full broadcast frame, only resampled to square-pixel 1920x1080.
Cut points from the vidIQ word-timed transcript (transcript.md); every cut sits in a pause."""
import subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = {  # name: (start, end, what)
    '1-netanyahu-likud': (63.95, 125.45, 'חיזוק לנתניהו + פרגון לליכודניקים'),
    '2-not-legit': (195.75, 232.55, 'אהבתנו למדינה איננה על תנאי - נסלק את ממשלת המיעוט, אין לה רוב יהודי'),
    '3-hypocrite-world': (271.45, 327.52, 'העולם הצבוע אוהב אותנו חלשים + מיליארדים לרש"פ -> עד "אי אפשר לגנוב את המדינה מהעם לאורך זמן" (לקוח: לא לקטוע אחרי המיליארדים)'),
    '4-sharon-bennett-asher': (390.55, 423.05, 'כמו שרון ובנט - יעקב אשר הוציא את עצמו מהמחנה'),
    '5-three-things-asher': (515.15, 536.05, 'אמרתי ליעקב אשר שלושה דברים - שלא תעיז לשקר'),
    '6-commission': ([(781.10, 785.36), (811.98, 832.45)], None, 'ועדה לחיסול חשבונות - נחזור לשלטון, נפזר אותה ונגרוס את מסקנותיה (שני קטעים, קאט באמצע)'),
}
for name in (sys.argv[1:] or CLIPS):
    a, b, _ = CLIPS[name]; segs = a if isinstance(a, list) else [(a, b)]
    out = f'{HERE}/patriots-reel-{name}.mp4'; parts = []
    for k, (a, b) in enumerate(segs):
        p = f'{HERE}/src/_part{k}.mp4'; parts.append(p)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-i', f'{HERE}/src/interview.mp4', '-t', str(b - a),   # input seek: fades are timed from the clip start (old output-seek made the fade-out land 3 s early)
            '-vf', 'yadif=deint=interlaced,scale=1920:1080:flags=lanczos,setsar=1', '-af', 'afade=t=in:d=0.06,afade=t=out:st=%.2f:d=0.1' % (b - a - 0.1),
            '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', '25', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', p], check=True)
    lst = f'{HERE}/src/_list.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', out], check=True)
    print(name, round(sum(b - a for a, b in segs), 2), os.path.getsize(out) // 1024, 'KB')
