#!/bin/bash
# usage: master.sh <frames> <out.mp4>
J=$(ffmpeg -hide_banner -nostats -i mix.wav -af acompressor=threshold=-14dB:ratio=3:attack=4:release=90,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/{/,/}/p')
g(){ echo "$J" | grep "\"$1\"" | grep -oE '\-?[0-9.]+' | tail -1; }
ffmpeg -v error -y -i mix.wav -af "acompressor=threshold=-14dB:ratio=3:attack=4:release=90,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" master.wav
ffmpeg -v error -y -framerate 30 -i $1/%05d.jpg -i master.wav -c:v libx264 -preset fast -crf 18 -maxrate 14M -bufsize 20M -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $2
