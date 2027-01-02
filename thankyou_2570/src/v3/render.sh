# WORK=<scratch with raw/ vo.wav> PHOTOS=<dir 1..20.jpg> bash render.sh out.mp4   (after cam.py 0..18 grid, mix.py, node ov.cjs k 4 for k=0..3)
set -e
(cd $WORK/base3; ls [0-9]*.mp4 | sed "s/.*/file '&'/" >l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy all.mp4)
ffmpeg -v error -y -i $WORK/base3/all.mp4 -framerate 30 -i $WORK/ov/%05d.png -i $WORK/mix3.wav -filter_complex "[0][1]overlay=format=auto,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v]" -map "[v]" -map 2:a -c:v libx264 -profile:v high -preset fast -crf 21 -maxrate 14M -bufsize 20M -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -shortest -movflags +faststart $1
