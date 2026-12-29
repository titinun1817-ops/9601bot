#!/bin/bash
# mix.sh <source.mp4> <music.wav> <frames dir> <out.mp4>
ffmpeg -v error -y -framerate 30 -i "$3/%04d.jpg" -i "$1" -i "$2" -filter_complex "
[1:a]aresample=48000,highpass=f=80,volume=-5dB,afade=t=in:d=0.08,afade=t=out:st=13.4:d=0.6,apad=whole_dur=18.5,asplit[v][k];
[2:a]atrim=0:18.5,volume=6dB,afade=t=in:d=0.6,afade=t=out:st=17:d=1.5[m0];
[m0][k]sidechaincompress=threshold=0.03:ratio=2.4:attack=60:release=700[m];
[v][m]amix=inputs=2:normalize=0,atrim=0:18.5,alimiter=limit=0.84:level=0[a]" \
-map 0:v -map "[a]" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -t 18.5 -movflags +faststart "$4"
