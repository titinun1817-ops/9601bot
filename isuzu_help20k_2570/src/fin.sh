#!/bin/bash
# V=2 for the soft version. overlay frames in $WORK/w/f + base.mp4 + mix.wav -> $1 (phone-safe H.264)
ffmpeg -v error -y -i $WORK/w/base$V.mp4 -framerate 30 -i $WORK/w/f$V/%04d.png -i $WORK/w/mix$V.wav -filter_complex "[0][1]overlay=format=auto,format=yuv420p[v];[2]loudnorm=I=-14:TP=-1.5:LRA=11[a]" -map '[v]' -map '[a]' -t 20 -c:v libx264 -preset medium -profile:v main -level 4.1 -crf 20 -maxrate 10M -bufsize 20M -r 30 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart $1
