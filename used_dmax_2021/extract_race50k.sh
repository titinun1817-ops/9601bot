#!/bin/bash
# usage: extract_v2.sh <dl dir> ; writes frames50k/<name>/%04d.jpg (1080x1920, graded, plates NOT blurred)
DL=$1; set -e
G="eq=contrast=1.08:saturation=1.10:brightness=0.005,unsharp=5:5:0.45,vignette=PI/5"
shot(){ n=$1; src=$2; ss=$3; d=$4
  mkdir -p frames50k/$n; rm -f frames50k/$n/*.jpg
  ffmpeg -v error -y -ss $ss -t $d -i $DL/$src.mov -vf "fps=30,scale=1080:1920:flags=lanczos,$G" -q:v 2 frames50k/$n/%04d.jpg
  echo "$n $(ls frames50k/$n | wc -l)"; }
shot g1 8562 5.0 3.80
shot g2 8566 0.3 1.90
shot g3 8563 0.8 1.95
shot g4 8570 1.0 2.15
shot g5 8561 6.2 3.75
shot g6 8569 0.3 4.75
shot g7 8568 0.3 3.55
shot g8 8565 1.0 2.00
shot g9 8567 0.3 4.50
shot g10 8572 0.0 4.20
shot g11 8573 0.0 2.20
