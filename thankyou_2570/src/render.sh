#!/bin/bash
# WORK=<scratch with raw/ vo.wav logo.png> PHOTOS=<dir 1..20.jpg> bash render.sh out.mp4
set -e; cd "$(dirname "$0")"; mkdir -p $WORK/seg $WORK/cap
python3 cap.py & python3 shots.py & python3 mix.py & wait; node cap.cjs
python3 - "$1" <<'P'
import subprocess as sp,sys
from edl import *
a=['ffmpeg','-v','error','-y','-f','concat','-i',W+'/seg/l.txt','-i',W+'/logo.png'];f=["[0][1]overlay=W-w-50:90[v0]"]
for i,(s,e,y,_) in enumerate(C):
    a+=['-loop','1','-framerate','30','-t',str(DUR),'-i',f'{W}/cap/{i}.png']
    f.append(f"[{i+2}]format=rgba,fade=in:st={s}:d=0.1:alpha=1[c{i}];[v{i}][c{i}]overlay=0:'{y-240}+50*pow(1-min(1,max(0,(t-{s})/0.2)),3)':enable='between(t,{s},{e-.01})'[v{i+1}]")
a+=['-i',W+'/mix.wav','-filter_complex',';'.join(f),'-map',f'[v{len(C)}]','-map',f'{len(C)+2}:a']+'-c:v libx264 -preset fast -profile:v main -level 4.1 -crf 20 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -movflags +faststart -t'.split()+[str(DUR),sys.argv[1]]
sp.run(a,check=True)
P
