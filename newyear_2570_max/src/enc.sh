# enc.sh vN outfile : concat + loudness + encode
k=$1;ls seg/${k}_*.mkv | sed "s#^#file '#;s#\$#'#" > c_$k.txt
ffmpeg -v error -y -f concat -safe 0 -i c_$k.txt -i mix_$k.wav -map 0:v -map 1:a -vf "scale=in_range=tv:out_range=tv,format=yuv420p" -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:v libx264 -preset fast -profile:v high -level 4.2 -crf 18 -maxrate 18M -bufsize 30M -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart tmp_$k.mp4 && mv tmp_$k.mp4 $2 && echo DONE $k
