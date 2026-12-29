c=$1;o=$2
for k in 0 1 2 3; do echo "file part${c}_$k.mp4"; done > l$c.txt
ffmpeg -v error -y -f concat -safe 0 -i l$c.txt -i mix$c.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v main -level 4.1 -crf 20 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -ac 2 -shortest -movflags +faststart $o
ffmpeg -v error -i $o -f null - && echo decode-ok
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of csv=p=0 $o
ffmpeg -nostats -hide_banner -i $o -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"
