# WORK=<scratch> bash render.sh out.mp4   (after cam.py and mix.py)
set -e
[ -n "$SKIPOV" ] || { rm -f $WORK/ov/*.png;for k in 0 1 2 3;do node ov.cjs $k 4 & done;wait; }
(cd $WORK/base; ls [0-9]*.mp4 | sed "s/.*/file '&'/" >l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy all.mp4)
ffmpeg -v error -y -i $WORK/base/all.mp4 -framerate 30 -i $WORK/ov/%05d.png -i $WORK/mix.wav -filter_complex "[0][1]overlay=format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v]" -map "[v]" -map 2:a -c:v libx264 -profile:v high -preset fast -crf 21 -maxrate 14M -bufsize 20M -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart $1
