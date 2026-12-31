#!/bin/bash
# usage: render.sh [ss] [t] out
cd "$(dirname "$0")"; python3 bg.py
SS=${1:-0}; T=${2:-760}; OUT=${3:-out/smotrich-radio90.mp4}
python3 bars.py $SS $T | ffmpeg -v error -y -loop 1 -framerate 30 -i work/bg.png -f rawvideo -pix_fmt rgba -s 1400x180 -r 30 -i - -ss $SS -t $T -i src/audio.mp3 -filter_complex \
"[0:v][1:v]overlay=260:850:shortest=1,format=yuv420p[v];[2:a]loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
