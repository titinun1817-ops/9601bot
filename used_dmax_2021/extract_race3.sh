#!/bin/bash
# Racing grade (no plate blur, for ads): hard contrast, crushed blacks, cool shadows / warm highlights, crisp detail, light bloom, heavy vignette
DL=$1; set -e
GR="eq=contrast=1.24:saturation=1.18:gamma=0.98,curves=all='0/0 0.12/0.06 0.5/0.5 0.85/0.9 1/1',colorbalance=rs=-0.06:gs=-0.01:bs=0.07:rh=0.05:gh=0.01:bh=-0.04,unsharp=13:13:1.0,unsharp=5:5:0.5,format=gbrp,split[a][b];[b]curves=all='0/0 0.66/0 1/1',gblur=sigma=30[g];[a][g]blend=all_mode=screen:all_opacity=0.5,vignette=angle=PI/5.5,format=yuv420p"
shot(){ n=$1; src=$2; ss=$3; d=$4; z=$5; cx=${6:-0}; cy=${7:-0}
  mkdir -p rframes/$n; rm -f rframes/$n/*.jpg
  W=$(python3 -c "print(int(round(1080*$z/2)*2))"); H=$(python3 -c "print(int(round(1920*$z/2)*2))")
  ffmpeg -v error -y -ss $ss -t $d -i $DL/$src.mov -filter_complex "[0]fps=30,scale=$W:$H:flags=lanczos,crop=1080:1920:$cx:$cy,$GR" -q:v 2 rframes/$n/%04d.jpg
  echo "$n $(ls rframes/$n | wc -l)"; }
shot g1 8566 1.0 0.34 1.2
shot g2 8561 10.2 0.34 1
shot g3 8565 2.5 0.34 1
shot g4 8570 1.0 1.70 1
shot g5 8562 3.5 1.50 1
shot g6 8568 1.0 1.15 1
shot g7 8569 1.5 0.95 1
shot g8 8564 1.0 3.15 1
shot g9 8572 0.5 2.75 1.15 162 144
shot g10 8571 0.5 1.40 1
shot g11 8567 1.0 2.90 1
shot g12 8561 35.5 2.55 1
shot g13 8565 0.2 1.20 1
shot g14 8563 0.3 4.10 1
shot g15 8561 3.5 4.00 1
shot g16 8569 1.6 4.15 1
