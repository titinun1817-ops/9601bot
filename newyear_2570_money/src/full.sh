seq ${1:-0} ${2:-7} | xargs -P4 -I{} python3 comp.py {}
O=/workspace/9601bot/newyear_2570_money; mkdir -p $O/out $O/src $O/boards; ls seg*.mkv | sed "s/^/file /" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -vf "scale=in_range=tv:out_range=tv,format=yuv420p" -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:v libx264 -preset fast -profile:v high -level 4.2 -crf 18 -maxrate 18M -bufsize 30M -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -ar 48000 -movflags +faststart n.mp4 && mv n.mp4 $O/out/newyear-2570-money-v2.mp4 && echo DONE
