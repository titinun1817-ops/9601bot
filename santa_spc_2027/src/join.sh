# five clips -> one, slide cuts alternate direction (starts must match SL in pose.js)
cd $WORK/clips; x="transition=slideleft:duration=0.133333";y="transition=slideright:duration=0.133333"
ffmpeg -v error -y -i s0.mp4 -i s1.mp4 -i s2.mp4 -i s3.mp4 -i s4.mp4 -filter_complex "[0][1]xfade=$x:offset=5.966667[a];[a][2]xfade=$y:offset=10.9[b];[b][3]xfade=$x:offset=14.2[c];[c][4]xfade=$y:offset=19.866667,trim=duration=25.5[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 14 base.mp4
ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 base.mp4
