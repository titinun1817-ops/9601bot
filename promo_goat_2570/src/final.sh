#!/bin/bash
# overlay frames (4 workers) + picture + sound -> MP4. usage: WORK=dir ./final.sh clip outname
set -e; k=$1; O=$WORK/ov_$k; mkdir -p $O; rm -f $O/*.png
n=$(python3 -c "import json;print(round(json.load(open('$WORK/times.json'))['$k']['D']*30))")
p=(); for i in 0 1 2 3; do OUT=$O node ov.cjs $k $((n*i/4)) $((n*(i+1)/4)) & p+=($!); done; for x in ${p[@]}; do wait $x; done
[ $(ls $O | wc -l) = $n ] || { echo missing frames; exit 1; }
ffmpeg -nostdin -v error -y -i $WORK/foot_$k.mp4 -framerate 30 -i $O/%04d.png -i $WORK/mix_$k.wav -filter_complex "[1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[g];[0:v][g]overlay=format=auto,format=yuv420p[v]" -map "[v]" -map 2:a -frames:v $n -c:v libx264 -preset fast -profile:v main -level 4.1 -crf 20 -maxrate 10M -bufsize 20M -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart ../out/$2.mp4
ffmpeg -nostdin -v error -i ../out/$2.mp4 -f null - && ffprobe -v error -show_entries stream=codec_name,profile,width,height,r_frame_rate,channels:format=duration,size -of csv=p=0 ../out/$2.mp4
ffmpeg -nostdin -v error -y -i ../out/$2.mp4 -vf "fps=2,scale=216:-2,tile=10x5" -frames:v 1 $WORK/qa_$k.jpg; echo DONE $k
