cd /tmp/claude-0/s/116196149655/scratchpad
x="transition=slideleft:duration=0.14";y="transition=slideright:duration=0.14"
ffmpeg -v error -y -i clips/s1.mp4 -i clips/s2.mp4 -i clips/s3.mp4 -i clips/s4.mp4 -i clips/s5.mp4 -filter_complex "[0][1]xfade=$x:offset=4.63[a];[a][2]xfade=$y:offset=8.08[b];[b][3]xfade=$x:offset=12.63[c];[c][4]xfade=$y:offset=18.33,tpad=stop_mode=clone:stop_duration=1,trim=duration=25[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 14 clips/base.mp4
ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 clips/base.mp4
