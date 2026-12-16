"""Client's own edit of the Tzvika Mor reel (Drive) + the animated party lower-third for Mor.
The edit has the picture on top (0-~1480) with the client's captions at ~1190-1320 and black below, client: the title sits small on the
right, just above the captions, at the opening, once Mor is on screen."""
import os, sys, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../2026-12-lower-thirds'); import make as LT
T0 = 1.5; BASE = 1165; K = 0.78   # after the short Eitan cutaway (0.97-1.47); Mor on screen 1.47-22.47
LT.render('../2026-12-reel-tzvika-mor-titled/src/title', 'צביקה מור', 'חבר כנסת, הציונות הדתית', 1080, 1920, 50, BASE, K)   # client: small, right side, just above the captions
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', HERE + '/src/edit.mp4', '-itsoffset', str(T0), '-i', HERE + '/src/title.mov',
                '-filter_complex', '[0:v][1:v]overlay=0:0:eof_action=pass[v]', '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '17',
                '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', HERE + '/tzvika-mor-reel-titled.mp4'], check=True)
