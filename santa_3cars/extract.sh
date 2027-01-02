#!/bin/bash
# usage: extract.sh <footage dir> <frames out dir>
F=$1; W=$2
x(){ mkdir -p $W/$1; rm -f $W/$1/*; ffmpeg -v error -threads 2 -ss $3 -t $4 -i $F/$2 -vf "fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,${6:+scale=iw*$6:-2,}crop=1080:1920:(iw-1080)/2:${6:+0*}(ih-1920)/2,${7:+curves=all='$7',}eq=contrast=1.04:saturation=1.12:brightness=0.02:gamma=${5:-1.12}" -q:v 2 $W/$1/%04d.jpg; }
export -f x
x a0 c493/162904.mp4 2.6 4.0 1.12 '' '0/0 0.2/0.27 0.45/0.58 0.75/0.85 1/1' & x a1 c493/162639.mp4 0.5 2.7 1.12 '' '0/0 0.2/0.27 0.45/0.58 0.75/0.85 1/1' & x a2 c493/162752.mp4 0.5 2.3 1.10 '' '0/0 0.2/0.27 0.45/0.58 0.75/0.85 1/1' & x a3 c493/162525.mp4 3.6 2.6 1.12 '' '0/0 0.2/0.27 0.45/0.58 0.75/0.85 1/1' & wait
x b1 c9950/143355.mp4 3.2 2.2 & x b2 c9950/143525.mp4 0.2 1.6 & x b3 c9950/143413.mp4 0.4 2.8 & x c1 c1701/5363.mov 1.0 1.8 1.16 1.1 & wait
x c2 c1701/5371.mov 0.2 1.2 & x c3 c1701/5380.mov 0.4 2.7 1.16 1.1 & x c4 c1701/5366.mov 1.0 2.0 1.16 & wait
