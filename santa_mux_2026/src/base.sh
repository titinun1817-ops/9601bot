cd /tmp/claude-0/s/116196149655/scratchpad
G="eq=contrast=1.05:saturation=1.12,fps=30,settb=AVTB,format=yuv420p"
s(){ ffmpeg -v error -y -ss $2 -t $3 -i foot/p$1.mp4 -an -vf "setpts=(PTS-STARTPTS)*$6,tpad=stop_mode=clone:stop_duration=1,trim=duration=$4,$7$G" -c:v libx264 -preset veryfast -crf 14 clips/s$5.mp4; }
SH="scale=1124:1998,crop=1080:1920:x='22+20*between(t,1.92,2.5)*sin(t*75)*exp(-(t-1.92)*6)':y='39+24*between(t,1.92,2.5)*cos(t*62)*exp(-(t-1.92)*6)',"
s 3 10.7 5 4.77 1 1 "" & s 2 32.2 4 3.59 2 1 "" & s 3 15.6 5 4.69 3 1 "$SH" & s 3 33 6 5.84 4 1 "" & s 2 19.8 4.2 6.74 5 1.6 "minterpolate=fps=30:mi_mode=blend," & wait
x="transition=slideleft:duration=0.14";y="transition=slideright:duration=0.14"
ffmpeg -v error -y -i clips/s1.mp4 -i clips/s2.mp4 -i clips/s3.mp4 -i clips/s4.mp4 -i clips/s5.mp4 -filter_complex "[0][1]xfade=$x:offset=4.63[a];[a][2]xfade=$y:offset=8.08[b];[b][3]xfade=$x:offset=12.63[c];[c][4]xfade=$y:offset=18.33,tpad=stop_mode=clone:stop_duration=1,trim=duration=25[v]" -map "[v]" -c:v libx264 -preset veryfast -crf 14 clips/base.mp4
ffprobe -v error -show_entries stream=nb_frames,duration -of csv=p=0 clips/base.mp4
