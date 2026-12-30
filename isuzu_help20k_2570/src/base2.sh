#!/bin/bash
# WORK=<scratch> with footage in $WORK/raw/<clip>.mp4 -> $WORK/w/base2.mp4 (20 s, no text; soft look: warm, bright, slow push, soft wipes)
set -e; cd $WORK/w
# clip  in  len(on screen)  zoom (top-aligned: >1 moves the car down, clear of the text)
SH=("093219 0.4 3.10 1.18" "094506 1.0 1.25 1.08" "093246 5.6 1.70 1.15" "094014 1.2 2.50 1.1" "094425 4.2 2.30 1" "092941 4.6 2.15 1" "092526 0.3 2.90 1.18" "094152 1.0 4.10 1")
i=0
for s in "${SH[@]}"; do set -- $s; L=$(python3 -c "print($3+0.34)")
ffmpeg -v error -y -ss $2 -i $WORK/raw/$1.mp4 -t $L -an -vf "fps=30,scale=1080:1920,scale=w='2*trunc(540*$4*(1+0.05*t/$L))':h=-2:eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:0,eq=contrast=0.97:brightness=0.035:saturation=1.06,colorbalance=rm=0.03:bm=-0.03:rh=0.02:bh=-0.02,setsar=1,tpad=stop_mode=clone:stop_duration=1,trim=duration=$L,setpts=PTS-STARTPTS" -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p q$i.mp4 &
i=$((i+1)); [ $((i%4)) = 0 ] && wait; done; wait
python3 - "${SH[@]}" > fc2.txt <<'P'
import sys
L=[float(s.split()[2]) for s in sys.argv[1:]]
o=0;p='[0:v]';f=[];cuts=[]
for i in range(1,len(L)):
    o+=L[i-1];cuts.append(o)
    f.append(f"{p}[{i}:v]xfade=transition={'smoothleft' if i%2 else 'smoothright'}:duration=0.34:offset={o:.3f}[x{i}]");p=f'[x{i}]'
print(';'.join(f)+f";{p}trim=duration=20[v]")
P
ffmpeg -v error -y $(for k in 0 1 2 3 4 5 6 7; do echo -i q$k.mp4; done) -filter_complex_script fc2.txt -map '[v]' -r 30 -c:v libx264 -preset veryfast -crf 14 -pix_fmt yuv420p base2.mp4
