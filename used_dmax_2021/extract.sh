#!/bin/bash
# usage: extract.sh <dl dir> ; writes frames/<name>/%04d.jpg (1080x1920, graded, plate-blurred)
DL=$1; set -e
G="eq=contrast=1.06:saturation=1.12:brightness=0.01,unsharp=5:5:0.4"
shot(){ # name src start dur zoom blur(x,y,w,h or -)
  n=$1; src=$2; ss=$3; d=$4; z=$5; b=$6
  mkdir -p frames/$n; rm -f frames/$n/*.jpg
  W=$(python3 -c "print(int(round(1080*$z/2)*2))"); H=$(python3 -c "print(int(round(1920*$z/2)*2))")
  base="fps=30,scale=$W:$H:flags=lanczos,crop=1080:1920:0:0,$G"
  if [ "$b" = "-" ]; then
    ffmpeg -v error -y -ss $ss -t $d -i $DL/$src.mov -vf "$base" -q:v 2 frames/$n/%04d.jpg
  else
    IFS=, read x y w h <<< "$b"
    ffmpeg -v error -y -ss $ss -t $d -i $DL/$src.mov -filter_complex "[0]$base,split[a][b];[b]crop=$w:$h:$((x-w/2)):$((y-h/2)),boxblur=lr=16:lp=3:cr=8:cp=3[p];[a][p]overlay=$((x-w/2)):$((y-h/2))" -q:v 2 frames/$n/%04d.jpg
  fi
  echo "$n $(ls frames/$n | wc -l)"
}
shot f1 8570 1.0 2.70 1 -
shot f2 8562 3.5 1.50 1 627,1188,130,70
shot f3 8566 1.0 1.15 1.2 -
shot f4 8569 1.5 0.95 1 232,1272,130,76
shot f6 8564 1.0 2.55 1 872,1200,150,86
shot f7 8565 1.5 1.20 1 -
